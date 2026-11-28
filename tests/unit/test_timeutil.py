import unittest
from datetime import datetime, timezone

from portal.app.services import timeutil as t


class LocalTimeTests(unittest.TestCase):
    def test_utc_stored_value_displays_teaching_timezone(self):
        self.assertEqual(t.to_local(datetime(2026, 6, 1, 4, 0, tzinfo=timezone.utc)),
                         "2026-06-01 12:00")
        self.assertEqual(t.to_local(None), "")

    def test_teacher_input_becomes_utc_instant(self):
        due = t.from_local("2026-06-01T20:00")
        self.assertEqual(due.astimezone(timezone.utc), datetime(2026, 6, 1, 12, 0, tzinfo=timezone.utc))
        self.assertEqual(due.utcoffset().total_seconds(), 0)
        self.assertIsNone(t.from_local("  "))

    def test_epoch_converts_for_teacher_view(self):
        self.assertEqual(t.to_local_epoch(1780000000), t.to_local(datetime.fromtimestamp(1780000000, timezone.utc)))
        self.assertEqual(t.to_local_epoch(None), "")

    def test_bad_format_rejected(self):
        for bad in ("2026/06/01 20:00", "晚上八点", "2026-06-01 20"):
            with self.assertRaises(ValueError):
                t.from_local(bad)


if __name__ == "__main__":
    unittest.main()
