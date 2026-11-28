"""Unit tests for GPU admission control. Run: python3 -m unittest tests/unit/test_gpu_slots.py"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "hub"))
from services.gpu_slots import GpuSlots  # noqa: E402


class Running:
    def __init__(self, n=0):
        self.n = n

    def __call__(self):
        return self.n


class GpuSlotTests(unittest.TestCase):
    def test_limit_enforced(self):
        r = Running(0)
        s = GpuSlots(4, r)
        self.assertTrue(all(s.try_reserve(f"u{i}") for i in range(4)))
        self.assertFalse(s.try_reserve("u5"), "fifth GPU must be refused")

    def test_running_containers_count_toward_limit(self):
        s = GpuSlots(2, Running(2))
        self.assertFalse(s.try_reserve("a"))

    def test_release_frees_slot(self):
        s = GpuSlots(1, Running(0))
        self.assertTrue(s.try_reserve("a"))
        self.assertFalse(s.try_reserve("b"))
        s.release("a")
        self.assertTrue(s.try_reserve("b"))

    def test_same_user_idempotent(self):
        s = GpuSlots(1, Running(0))
        self.assertTrue(s.try_reserve("a"))
        self.assertTrue(s.try_reserve("a"))

    def test_status(self):
        s = GpuSlots(4, Running(1))
        s.try_reserve("a")
        st = s.status()
        self.assertEqual((st["limit"], st["running"], st["free"]), (4, 1, 2))


if __name__ == "__main__":
    unittest.main()
