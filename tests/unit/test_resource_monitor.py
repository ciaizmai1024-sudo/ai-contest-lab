import os
import tempfile
import unittest
from unittest.mock import patch

from hub.services.resource_monitor import ResourceMonitor, ResourceProbeError, gpu_probe


class ResourceMonitorTests(unittest.TestCase):
    def setUp(self):
        defaults = {
            "hub.services.resource_monitor._cpu_percent": 10.0,
            "hub.services.resource_monitor._docker_snapshot": {
                "notebook_count": 0, "gpu_notebook_count": 0,
                "notebook_memory_usage_bytes": 0, "notebooks": []},
        }
        self._patches = []
        for target, value in defaults.items():
            p = patch(target, return_value=value)
            p.start()
            self._patches.append(p)

    def tearDown(self):
        for p in self._patches:
            p.stop()

    def monitor(self, **kw):
        d = tempfile.mkdtemp(prefix="resource-monitor-")
        kw.setdefault("min_disk_available_mb", 0)
        return ResourceMonitor(data_dir=d, notebook_image="not-used", **kw)

    def test_host_memory_below_admission_floor_blocks(self):
        m = self.monitor(min_memory_mb=5000)
        with patch("hub.services.resource_monitor._mem_available_mb", return_value=4095):
            with self.assertRaisesRegex(ResourceProbeError, "可用内存仅4095MB"):
                m.admit_cpu()

    def test_default_disk_threshold_is_98_percent(self):
        m = self.monitor()
        self.assertEqual(m.disk_critical_percent, 98)
        disk = {"path": "/tmp", "total_bytes": 100, "free_bytes": 4,
                "available_bytes": 4, "used_percent_including_reserved": 96.0}
        with patch("hub.services.resource_monitor._mem_available_mb", return_value=9000), \
             patch("hub.services.resource_monitor._disk", return_value=disk):
            self.assertTrue(m.admit_cpu()["disk_warning"])
            disk["used_percent_including_reserved"] = 98.0
            with self.assertRaises(ResourceProbeError):
                m.admit_cpu()

    def test_absolute_free_space_blocks_even_below_percent(self):
        m = self.monitor(min_disk_available_mb=5120)
        disk = {"path": "/tmp", "total_bytes": 100 * 1024**3,
                "free_bytes": 4 * 1024**3, "available_bytes": 4 * 1024**3,
                "used_percent_including_reserved": 96.0}
        with patch("hub.services.resource_monitor._mem_available_mb", return_value=9000), \
             patch("hub.services.resource_monitor._disk", return_value=disk):
            with self.assertRaises(ResourceProbeError):
                m.admit_cpu()

    def test_disk_critical_blocks_new_cpu_spawn(self):
        m = self.monitor(disk_critical_percent=95)
        with patch("hub.services.resource_monitor._mem_available_mb", return_value=9000), \
             patch("hub.services.resource_monitor._disk", return_value={
                 "path": "/tmp", "total_bytes": 100, "free_bytes": 5,
                 "available_bytes": 5, "used_percent_including_reserved": 95.0}):
            with self.assertRaisesRegex(ResourceProbeError, "磁盘达到临界水位"):
                m.admit_cpu()

    def test_gpu_probe_failure_falls_back_not_unlimited(self):
        m = self.monitor(min_memory_mb=100, disk_critical_percent=99)
        with patch("hub.services.resource_monitor._mem_available_mb", return_value=9000), \
             patch("hub.services.resource_monitor._disk", return_value={
                 "path": "/tmp", "total_bytes": 100, "free_bytes": 80,
                 "available_bytes": 80, "used_percent_including_reserved": 20.0}), \
             patch("hub.services.resource_monitor.gpu_probe", side_effect=ResourceProbeError("NVML unavailable")):
            self.assertEqual(m.gpu_fallback_reason(), "NVML unavailable")

    def test_low_gpu_free_memory_returns_cpu_fallback_reason(self):
        m = self.monitor(min_memory_mb=100, min_gpu_free_mb=2048, disk_critical_percent=99)
        gpu = {"memory_free_mb": 1700, "memory_total_mb": 12288}
        with patch("hub.services.resource_monitor._mem_available_mb", return_value=9000), \
             patch("hub.services.resource_monitor._disk", return_value={
                 "path": "/tmp", "total_bytes": 100, "free_bytes": 80,
                 "available_bytes": 80, "used_percent_including_reserved": 20.0}), \
             patch("hub.services.resource_monitor.gpu_probe", return_value=gpu):
            self.assertIn("GPU可用显存1700MB", m.gpu_fallback_reason())

    def test_gpu_probe_parses_metrics_only_after_success(self):
        class FakeContainer:
            def run(self, *a, **kw):
                return b"NVIDIA GeForce RTX 3080, 12288, 4096, 8192, 20, 55\n"
            def get(self, name):
                raise RuntimeError("no lingering container")
        class FakeClient:
            containers = FakeContainer()
            def close(self): pass
        class FakeDocker:
            @staticmethod
            def from_env(timeout): return FakeClient()
        class FakeDeviceRequest:
            def __init__(self, **kw): pass
        with patch.dict("sys.modules", {"docker": FakeDocker, "docker.types": type("T", (), {"DeviceRequest": FakeDeviceRequest})}):
            # Docker package import is intentionally mocked; no device is allocated by this unit test.
            r = gpu_probe("image")
        self.assertEqual(r["memory_free_mb"], 8192)
        self.assertEqual(r["temperature_c"], 55)


if __name__ == "__main__":
    unittest.main()
