"""GPU admission control (not a hard VRAM partition: the RTX 3080 has no MIG).

Counts running notebook containers that hold a GPU device request, plus servers reserved
during spawn, and refuses GPU to a new server once the configured limit is reached.
Refused students still get a CPU notebook (see jupyterhub_config.py)."""
import threading
from typing import Callable, Set


class GpuSlots:
    def __init__(self, limit: int, count_running: Callable[[], int]):
        self.limit = limit
        self._count_running = count_running
        self._reserved: Set[str] = set()
        self._lock = threading.Lock()

    def try_reserve(self, user: str) -> bool:
        with self._lock:
            if user in self._reserved:
                return True
            in_use = self._count_running() + len(self._reserved)
            if in_use >= self.limit:
                return False
            self._reserved.add(user)
            return True

    def release(self, user: str) -> None:
        with self._lock:
            self._reserved.discard(user)

    def status(self) -> dict:
        with self._lock:
            running = self._count_running()
            return {"limit": self.limit, "running": running, "reserved": sorted(self._reserved),
                    "free": max(0, self.limit - running - len(self._reserved))}
