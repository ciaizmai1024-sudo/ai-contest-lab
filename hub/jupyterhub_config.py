"""JupyterHub configuration (Phase 1). All paths/values come from environment variables."""
import asyncio
import json
import logging
import os
import sys
import tempfile
import threading

from dockerspawner import DockerSpawner

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from services.gpu_slots import GpuSlots  # noqa: E402
from services.kernel_limits import limit_notebook_threads  # noqa: E402
from services.portal_logout import PortalStopServerHandler  # noqa: E402
from services.resource_monitor import ResourceMonitor, ResourceProbeError  # noqa: E402

c = get_config()  # noqa: F821
# Narrow internal Portal operation: stop only the server named by the Portal's authenticated user.
c.JupyterHub.extra_handlers = [(r"/internal/portal-stop-server", PortalStopServerHandler)]

DATA_DIR = os.environ["DATA_DIR"]          # same absolute path inside hub and on host
HUB_STATE = os.path.join(DATA_DIR, "hub")
USERS_DIR = os.path.join(DATA_DIR, "users")
NB_UID = int(os.environ.get("NOTEBOOK_UID", "1000"))
NB_GID = int(os.environ.get("NOTEBOOK_GID", "1000"))

c.JupyterHub.authenticator_class = "gateway_auth.GatewayAuthenticator"
# Authorization is decided by the portal (active flag + password). No second allow-list here.
c.Authenticator.allow_all = True
c.Authenticator.enable_auth_state = True   # carries gpu_allowed from the portal
c.JupyterHub.bind_url = "http://:8000"
c.JupyterHub.hub_ip = "0.0.0.0"
# Static address (see docker-compose.yml). Used in JUPYTERHUB_API_URL given to notebook servers.
c.JupyterHub.hub_connect_ip = os.environ.get("HUB_IP", "172.28.10.10")
c.JupyterHub.cookie_secret_file = os.path.join(HUB_STATE, "cookie_secret")
c.JupyterHub.db_url = "sqlite:///" + os.path.join(HUB_STATE, "jupyterhub.sqlite")
c.JupyterHub.allow_named_servers = False
c.JupyterHub.shutdown_on_logout = False
c.JupyterHub.cleanup_servers = False          # keep running servers when hub restarts
c.ConfigurableHTTPProxy.should_start = True
c.Spawner.start_timeout = 300
c.Spawner.http_timeout = 120
c.Spawner.default_url = "/lab"

class ContestDockerSpawner(DockerSpawner):
    """Release only this spawn's reservation, even when Docker startup raises."""
    async def start(self):
        try:
            return await super().start()
        finally:
            GPU_SLOTS.release(self.user.name)


c.JupyterHub.spawner_class = ContestDockerSpawner
# One student image for CPU and GPU. GPU is a per-spawn resource choice (see _choose_device).
c.DockerSpawner.image = os.environ.get("NOTEBOOK_IMAGE", "ai-contest-notebook:stable")
c.DockerSpawner.use_internal_hostname = True
c.DockerSpawner.network_name = os.environ.get("DOCKER_NETWORK", "ai-contest-network")
c.DockerSpawner.name_template = "nb-{username}"
c.DockerSpawner.remove = True                  # container removed on stop; data lives in volume
c.DockerSpawner.debug = False
c.DockerSpawner.notebook_dir = "/home/jovyan/work"
# IMPORTANT: use {raw_username} (validated to [a-z0-9_] by the portal), not {username}.
# {username} is DockerSpawner's escaped name ("stutest_a" -> "stutest-5fa") and would create
# a different, root-owned host directory than the one prepared in pre_spawn_hook.
c.DockerSpawner.volumes = {os.path.join(USERS_DIR, "{raw_username}"): {"bind": "/home/jovyan/work", "mode": "rw"}}
c.DockerSpawner.extra_create_kwargs = {"user": f"{NB_UID}:{NB_GID}"}
c.DockerSpawner.mem_limit = os.environ.get("NB_CPU_MEM_LIMIT", "2G")
c.DockerSpawner.cpu_limit = float(os.environ.get("NB_CPU_LIMIT", "2"))
BASE_HOST_CONFIG = {
    "pids_limit": 512,
    "cap_drop": ["ALL"],
    "security_opt": ["no-new-privileges:true"],
    "privileged": False,
}
c.DockerSpawner.extra_host_config = dict(BASE_HOST_CONFIG)

GPU_DEVICE_REQUEST = [{"Driver": "nvidia", "Count": -1, "Capabilities": [["gpu"]]}]
GPU_LIMIT = int(os.environ.get("GPU_CONCURRENCY", "4"))


def _count_gpu_containers():
    """Number of running notebook containers that hold a GPU device request."""
    import docker
    client = docker.DockerClient(base_url="unix://var/run/docker.sock")
    try:
        return sum(bool((ctr.attrs.get("HostConfig") or {}).get("DeviceRequests"))
                   for ctr in client.containers.list(filters={"name": "nb-"}))
    finally:
        client.close()


GPU_SLOTS = GpuSlots(GPU_LIMIT, _count_gpu_containers)
RESOURCE_STATUS_PATH = "/run/ai-contest-resource-status/latest.json"
# several students spawn at the same time, each in its own thread, and all of them publish a
# snapshot; one shared lock plus a unique temporary file keeps that publish race free
_STATUS_LOCK = threading.Lock()
RESOURCE_MONITOR = ResourceMonitor(
    data_dir=DATA_DIR, notebook_image=os.environ.get("NOTEBOOK_IMAGE", "ai-contest-notebook:stable"),
    min_memory_mb=int(os.environ.get("MIN_HOST_MEMORY_AVAILABLE_MB", "4096")),
    warning_memory_mb=int(os.environ.get("HOST_MEMORY_WARNING_MB", "8192")),
    min_gpu_free_mb=int(os.environ.get("MIN_GPU_FREE_MEMORY_MB", "2048")),
    disk_warning_percent=float(os.environ.get("DISK_WARNING_PERCENT", "90")),
    disk_critical_percent=float(os.environ.get("DISK_CRITICAL_PERCENT", "98")),
    min_disk_available_mb=int(os.environ.get("MIN_DISK_AVAILABLE_MB", "5120")))


# Course delivery: curriculum/ is bind mounted read only and listed in curriculum/manifest.json.
# Publishing a course never requires rebuilding this image. Teacher answers are not mounted here.
from services.seeding import seeder_for  # noqa: E402
SEEDER = seeder_for(USERS_DIR)


def _persist_resource_snapshot(snapshot):
    """Publish one aggregate, non-secret metrics snapshot for the teacher portal. The write is
    atomic (unique temp file + rename, serialised by a lock) and a failure to publish must never
    refuse the spawn itself: the teacher then simply sees a slightly older dashboard."""
    if not snapshot:
        return
    directory = os.path.dirname(RESOURCE_STATUS_PATH)
    try:
        os.makedirs(directory, mode=0o755, exist_ok=True)
        with _STATUS_LOCK:
            handle, tmp = tempfile.mkstemp(dir=directory, prefix=".latest-", suffix=".tmp")
            try:
                with os.fdopen(handle, "w", encoding="utf-8") as f:
                    json.dump(snapshot, f, ensure_ascii=False)
                    f.write("\n")
                os.chmod(tmp, 0o644)
                os.replace(tmp, RESOURCE_STATUS_PATH)
            finally:
                if os.path.exists(tmp):
                    os.unlink(tmp)
    except OSError as exc:
        logging.getLogger("ai_contest.hub").warning("resource snapshot not published: %s", exc)


def _prepare_user_dir(spawner, course_group="student"):
    """Create the per-user persistent directory with the notebook uid/gid (never shared)."""
    import re
    if not re.fullmatch(r"[a-z0-9_]{3,32}", spawner.user.name):
        raise ValueError("refusing to create directory for unsafe username")
    path = os.path.join(USERS_DIR, spawner.user.name)
    os.makedirs(path, mode=0o750, exist_ok=True)
    os.chown(path, NB_UID, NB_GID)
    report = SEEDER.seed_user(spawner.user.name, course_group=course_group)
    if report.get("status") != "ok":
        spawner.log.warning("course delivery for %s: %s", spawner.user.name, report)


async def _choose_device(spawner):
    """Decide CPU or GPU for this spawn. Never mutate the shared class-level config dicts."""
    state = await spawner.user.get_auth_state() or {}
    # Admission is checked before creating/chowning workdir or starting Docker.
    try:
        snapshot = await asyncio.to_thread(RESOURCE_MONITOR.admit_cpu)
    except ResourceProbeError as exc:
        await asyncio.to_thread(_persist_resource_snapshot, exc.snapshot)
        spawner.log.warning("resource admission refused %s: %s", spawner.user.name, exc)
        raise RuntimeError(str(exc)) from exc
    await asyncio.to_thread(_persist_resource_snapshot, snapshot)
    spawner.extra_host_config = dict(BASE_HOST_CONFIG)
    mode, reason = "cpu", ""
    if state.get("gpu_allowed"):
        if not await asyncio.to_thread(GPU_SLOTS.try_reserve, spawner.user.name):
            reason = f"GPU并发数已达上限 {GPU_LIMIT}"
        else:
            gpu_snapshot, reason = await asyncio.to_thread(RESOURCE_MONITOR.gpu_admission)
            if gpu_snapshot:
                gpu_snapshot["gpu_slot_limit"] = GPU_LIMIT
                gpu_snapshot["gpu_slot_usage"] = await asyncio.to_thread(_count_gpu_containers)
                snapshot = gpu_snapshot
            await asyncio.to_thread(_persist_resource_snapshot, gpu_snapshot)
            if reason:
                GPU_SLOTS.release(spawner.user.name)
            else:
                spawner.extra_host_config["device_requests"] = GPU_DEVICE_REQUEST
                mode = "gpu"
    if reason:
        mode = "cpu-fallback"
    env = limit_notebook_threads({**(spawner.environment or {}), "AI_CONTEST_GPU_MODE": mode})
    if reason:
        env["AI_CONTEST_RESOURCE_NOTICE"] = reason
    if snapshot["memory_warning"]:
        env["AI_CONTEST_HOST_WARNING"] = f"宿主机可用内存 {snapshot['memory_available_mb']}MB，资源紧张"
    if snapshot["disk_warning"]:
        env["AI_CONTEST_DISK_WARNING"] = f"数据盘使用率 {snapshot['disk']['used_percent_including_reserved']}%，请及时告知教师"
    spawner.environment = env
    spawner.log.info("resource admission %s: mem=%sMB disk=%s%% device=%s reason=%s",
                     spawner.user.name, snapshot["memory_available_mb"],
                     snapshot["disk"]["used_percent_including_reserved"], mode, reason or "-")


async def _pre_spawn(spawner):
    try:
        await _choose_device(spawner)
        state = await spawner.user.get_auth_state() or {}
        course_group = "worker" if state.get("role") == "worker" else "student"
        await asyncio.to_thread(_prepare_user_dir, spawner, course_group)
    except BaseException:
        GPU_SLOTS.release(spawner.user.name)
        raise


def _release_slot(spawner):
    GPU_SLOTS.release(spawner.user.name)


c.Spawner.pre_spawn_hook = _pre_spawn
c.Spawner.post_stop_hook = _release_slot

# Idle culler: stop servers that have been inactive for IDLE_TIMEOUT seconds (frees GPU slots).
IDLE_TIMEOUT = int(os.environ.get("IDLE_TIMEOUT", "3600"))
c.JupyterHub.services = [{
    "name": "idle-culler",
    "command": [sys.executable, "-m", "jupyterhub_idle_culler",
                f"--timeout={IDLE_TIMEOUT}", "--cull-every=300", "--concurrency=5"],
}]
c.JupyterHub.load_roles = [{
    "name": "idle-culler-role",
    "scopes": ["list:users", "read:users:activity", "read:servers", "delete:servers"],
    "services": ["idle-culler"],
}]
