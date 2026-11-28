"""Minimal, fail-closed host resource probes for JupyterHub admission.

No privileged container and no host service is introduced. CPU/memory are read from the Hub's
/proc view, disk from the DATA_DIR bind mount, notebook container memory from Docker stats, and GPU
telemetry from a short-lived, networkless, read-only notebook-image probe with a GPU device request.
The GPU probe does not reserve VRAM after exit and cannot promise a hard VRAM partition.
"""
import os
import shutil
import time


class ResourceProbeError(RuntimeError):
    def __init__(self, message, snapshot=None):
        super().__init__(message)
        self.snapshot = snapshot


def _mem_available_mb(path="/proc/meminfo"):
    vals = {}
    with open(path, encoding="ascii") as f:
        for line in f:
            if ":" in line:
                k, v = line.split(":", 1)
                vals[k] = int(v.strip().split()[0])
    if "MemAvailable" not in vals:
        raise ResourceProbeError("MemAvailable missing in /proc/meminfo")
    return vals["MemAvailable"] // 1024


def _cpu_percent(interval=0.1):
    """Sample host-visible aggregate CPU busy percentage from /proc/stat."""
    def read():
        with open("/proc/stat", encoding="ascii") as f:
            fields = f.readline().split()[1:]
        values = [int(x) for x in fields]
        idle = values[3] + (values[4] if len(values) > 4 else 0)
        return sum(values), idle
    a_total, a_idle = read()
    time.sleep(max(0.0, interval))
    b_total, b_idle = read()
    total_delta, idle_delta = b_total - a_total, b_idle - a_idle
    if total_delta <= 0:
        return None
    return round(100.0 * (total_delta - idle_delta) / total_delta, 1)


def _docker_snapshot():
    """Count notebook containers and sum their Docker-reported memory, without stopping them."""
    client = None
    try:
        import docker
        client = docker.DockerClient(base_url="unix://var/run/docker.sock", timeout=5)
        containers = client.containers.list(filters={"name": "nb-"})
        gpu = memory = 0
        rows, stats_errors = [], 0
        for ctr in containers:
            attrs = ctr.attrs
            requested = bool((attrs.get("HostConfig") or {}).get("DeviceRequests"))
            gpu += int(requested)
            usage = None
            try:
                stats = ctr.stats(stream=False)
                usage = int((stats.get("memory_stats") or {}).get("usage", 0))
                memory += usage
            except Exception:
                stats_errors += 1
            rows.append({"gpu_requested": requested, "memory_usage_bytes": usage})
        return {"notebook_count": len(containers), "gpu_notebook_count": gpu,
                "notebook_memory_usage_bytes": memory, "memory_stats_errors": stats_errors,
                "memory_stats_complete": stats_errors == 0, "notebooks": rows}
    except Exception as exc:  # Docker socket is required for spawning; fail closed on unknown state.
        raise ResourceProbeError(f"Docker资源状态不可读取: {type(exc).__name__}: {str(exc)[:160]}") from exc
    finally:
        if client is not None:
            with __import__("contextlib").suppress(Exception):
                client.close()


def _disk(path):
    usage = shutil.disk_usage(path)
    total = usage.total
    # df's user-available capacity excludes reserved blocks; use it for safe admission.
    st = os.statvfs(path)
    available_user = st.f_bavail * st.f_frsize
    pct = 100.0 * (1.0 - available_user / total) if total else 100.0
    return {"path": path, "total_bytes": total, "free_bytes": usage.free,
            "available_bytes": available_user, "used_percent_including_reserved": round(pct, 2)}


def gpu_probe(image, timeout=8):
    """Query device telemetry inside a disposable GPU container; unknown is never "available"."""
    import docker
    from docker.types import DeviceRequest
    client = docker.from_env(timeout=timeout)
    name = "ai-contest-gpu-probe-" + str(os.getpid()) + "-" + str(time.time_ns())
    output = None
    try:
        output = client.containers.run(
            image,
            command=["timeout", str(timeout), "nvidia-smi", "--query-gpu=name,memory.total,memory.used,memory.free,utilization.gpu,temperature.gpu", "--format=csv,noheader,nounits"],
            name=name, detach=False, remove=True, network_disabled=True, read_only=True,
            cap_drop=["ALL"], security_opt=["no-new-privileges:true"],
            mem_limit="256m", pids_limit=32, user="1000:1000",
            device_requests=[DeviceRequest(driver="nvidia", count=-1, capabilities=[["gpu"]])],
        )
    except Exception as exc:  # Docker/NVML/tooling unavailable: deny GPU, but CPU can continue.
        raise ResourceProbeError(f"GPU telemetry unavailable: {type(exc).__name__}: {str(exc)[:160]}") from exc
    finally:
        try:
            client.containers.get(name).remove(force=True)
        except Exception:
            pass
        client.close()
    text = output.decode("utf-8", "replace").strip() if isinstance(output, bytes) else str(output or "").strip()
    first = next((ln.strip() for ln in text.splitlines() if ln.strip()), "")
    parts = [p.strip() for p in first.split(",")]
    if len(parts) < 6:
        raise ResourceProbeError(f"Unexpected nvidia-smi response: {first[:200]}")
    try:
        return {"name": parts[0], "memory_total_mb": int(parts[1]), "memory_used_mb": int(parts[2]),
                "memory_free_mb": int(parts[3]), "utilization_percent": int(parts[4]),
                "temperature_c": int(parts[5]), "source": "ephemeral GPU probe"}
    except ValueError as exc:
        raise ResourceProbeError(f"Unparseable nvidia-smi response: {first[:200]}") from exc


class ResourceMonitor:
    def __init__(self, *, data_dir, notebook_image, min_memory_mb=4096,
                 warning_memory_mb=8192, min_gpu_free_mb=2048,
                 disk_warning_percent=90, disk_critical_percent=98, min_disk_available_mb=5120):
        self.data_dir = data_dir
        self.notebook_image = notebook_image
        self.min_memory_mb = int(min_memory_mb)
        self.warning_memory_mb = int(warning_memory_mb)
        self.min_gpu_free_mb = int(min_gpu_free_mb)
        self.disk_warning_percent = float(disk_warning_percent)
        self.disk_critical_percent = float(disk_critical_percent)
        self.min_disk_available_mb = int(min_disk_available_mb)

    def host_snapshot(self, *, with_gpu=False):
        mem = _mem_available_mb()
        disk = _disk(self.data_dir)
        snap = {"observed_at": time.time(), "cpu_count": os.cpu_count(),
                "cpu_utilization_percent": _cpu_percent(),
                "load_average": list(os.getloadavg()) if hasattr(os, "getloadavg") else None,
                "memory_available_mb": mem, "memory_warning": mem < self.warning_memory_mb,
                "docker": _docker_snapshot(),
                "disk": disk, "disk_warning": disk["used_percent_including_reserved"] >= self.disk_warning_percent,
                "disk_critical": (disk["used_percent_including_reserved"] >= self.disk_critical_percent or
                                  disk["available_bytes"] < self.min_disk_available_mb * 1024 * 1024)}
        if with_gpu:
            snap["gpu"] = gpu_probe(self.notebook_image)
        return snap

    def admit_cpu(self):
        snap = self.host_snapshot()
        if snap["memory_available_mb"] < self.min_memory_mb:
            raise ResourceProbeError(f"主机可用内存仅{snap['memory_available_mb']}MB，低于启动门槛{self.min_memory_mb}MB", snapshot=snap)
        if snap["disk_critical"]:
            raise ResourceProbeError("宿主机磁盘达到临界水位，已暂停新Notebook启动以保护学生数据", snapshot=snap)
        return snap

    def gpu_admission(self):
        """Return (full snapshot, fallback reason); telemetry errors fail closed for GPU."""
        try:
            snap = self.host_snapshot(with_gpu=True)
        except ResourceProbeError as exc:
            return None, str(exc)
        reason = ""
        if snap["memory_available_mb"] < self.min_memory_mb:
            reason = f"主机可用内存低于{self.min_memory_mb}MB"
        elif snap["disk_critical"]:
            reason = "宿主机磁盘达到临界水位"
        elif snap["gpu"]["memory_free_mb"] < self.min_gpu_free_mb:
            reason = f"GPU可用显存{snap['gpu']['memory_free_mb']}MB，低于门槛{self.min_gpu_free_mb}MB"
        return snap, reason

    def gpu_fallback_reason(self):
        return self.gpu_admission()[1]
