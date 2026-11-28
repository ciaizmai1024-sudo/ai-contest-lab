"""Login rate limiting: per-username and per-client-IP sliding window (single process)."""
import threading
import time
from collections import defaultdict, deque

WINDOW_SECONDS = 300
MAX_FAILURES = 5          # per account
MAX_FAILURES_PER_IP = 50  # per client IP (a whole classroom may share a NAT address)


class LoginLimiter:
    def __init__(self, window: int = WINDOW_SECONDS, max_failures: int = MAX_FAILURES):
        self.window = window
        self.max_failures = max_failures
        self._fails: dict[str, deque] = defaultdict(deque)
        self._lock = threading.Lock()

    def _prune(self, q: deque, now: float) -> None:
        while q and now - q[0] > self.window:
            q.popleft()

    def _limit(self, key: str) -> int:
        return MAX_FAILURES_PER_IP if key.startswith("ip:") else self.max_failures

    def blocked(self, key: str) -> bool:
        now = time.monotonic()
        with self._lock:
            q = self._fails[key]
            self._prune(q, now)
            return len(q) >= self._limit(key)

    def record_failure(self, key: str) -> None:
        with self._lock:
            self._fails[key].append(time.monotonic())

    def reset(self, key: str) -> None:
        with self._lock:
            self._fails.pop(key, None)


limiter = LoginLimiter()
