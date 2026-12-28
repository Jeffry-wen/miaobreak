from datetime import datetime
from pathlib import Path
import tempfile
import unittest

from focus import Focus, duration


class FocusTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "sub" / "focus.sqlite3"
        self.wall = datetime(2026, 12, 28, 8).timestamp()
        self.now = 0
        self.focus = self.reopen()

    def reopen(self):
        return Focus(self.path, clock=lambda: self.now, wall=lambda: self.wall + self.now)

    def test_start_finish_and_reopen(self):
        self.assertEqual(self.focus.today(), 0)
        self.assertFalse(self.path.exists())
        self.focus.start()
        self.now += 3605
        self.focus.start()
        self.assertEqual(self.focus.summary(), "专注中 01:00:05 · 今日专注 01:00:05")
        self.focus.save(finish=True)
        self.now += 1800
        self.focus.save(finish=True)
        self.focus.start()
        self.now += 50
        self.focus.save(finish=True)
        other = self.reopen()
        self.assertEqual(other.today(), 3655)
        self.assertEqual([sec for _, sec in other.history()], [50, 3605])
        self.assertEqual(duration(90061), "25:01:01")

    def test_midnight_splits_totals_but_not_history(self):
        self.wall = datetime(2026, 12, 31, 23, 59, 0).timestamp()
        self.focus.start()
        self.now = 55
        self.assertEqual(self.focus.today(), 55)
        self.now = 73
        self.assertEqual(self.focus.today(), 13)
        self.focus.save(finish=True)
        self.assertEqual(self.focus.today(), 13)
        self.assertEqual(self.focus.history(), [(int(self.wall), 73)])

    def test_upgrade_reuses_one_session_and_never_resumes_a_stale_row(self):
        self.focus.start()
        self.now = 83
        self.focus.save(finish=True)
        self.now += 1
        updated = self.reopen()
        updated.continue_after_update()
        self.assertTrue(updated.running)
        self.assertEqual(updated.elapsed, 84)
        self.assertEqual(updated.today(), 84)
        self.now += 5
        updated.save(finish=True)
        self.assertEqual(updated.history(), [(int(self.wall), 89)])
        self.now += 60
        stale = self.reopen()
        stale.continue_after_update()
        self.assertFalse(stale.running)

    def test_checkpoints_do_not_double_count_or_include_downtime(self):
        self.focus.start()
        self.now = 60
        self.focus.save()
        self.now = 90
        self.assertEqual(self.focus.today(), 90)
        self.assertEqual(self.focus.history(), [])
        recovered = self.reopen()
        self.assertFalse(recovered.running)
        self.assertEqual(recovered.today(), 60)
        self.assertEqual(len(recovered.history()), 1)

    def test_instant_stop_is_ignored_and_wall_clock_does_not_drive_elapsed(self):
        self.focus.start()
        self.focus.save(finish=True)
        self.assertEqual(self.focus.history(), [])
        self.focus.start()
        self.wall += 600
        self.now += 4.8
        self.assertEqual(self.focus.elapsed, 4)
