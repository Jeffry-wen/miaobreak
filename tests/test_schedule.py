import unittest

from schedule import Schedule


class ScheduleTests(unittest.TestCase):
    def setUp(self):
        self.now = 100
        self.timer = Schedule(lambda: self.now)

    def advance(self, seconds):
        self.now += seconds
        return self.timer.tick()

    def test_hour_then_full_countdown_and_one_lock(self):
        self.assertEqual(self.timer.next_tick_ms(), 3600000)
        self.assertFalse(self.advance(3599))
        self.assertEqual(self.timer.phase, "waiting")
        self.assertFalse(self.advance(1))
        self.assertEqual(self.timer.phase, "warning")
        self.assertEqual(self.timer.next_tick_ms(), 1000)
        self.assertFalse(self.advance(19))
        self.assertTrue(self.advance(1))
        self.assertFalse(self.advance(0))
        self.assertEqual(self.timer.remaining, 3600)

    def test_late_timer_still_gets_full_warning(self):
        self.assertFalse(self.advance(3700))
        self.assertEqual(self.timer.remaining, 20)
        self.assertFalse(self.advance(0.75))
        self.assertEqual(self.timer.next_tick_ms(), 250)

    def test_snooze_keeps_full_second_countdown(self):
        self.timer.remind()
        self.advance(13)
        self.timer.snooze()
        self.assertEqual(self.timer.next_tick_ms(), 300000)
        self.assertFalse(self.advance(300))
        self.assertEqual(self.timer.remaining, 20)
        self.assertTrue(self.advance(20))

    def test_manual_lock_cancels_warning_and_unlock_restarts(self):
        self.timer.remind()
        self.timer.screen_changed(True)
        self.assertIsNone(self.timer.next_tick_ms())
        self.assertFalse(self.advance(7200))
        self.timer.screen_changed(False)
        self.assertEqual(self.timer.remaining, 3600)
        self.advance(1)
        self.timer.screen_changed(False)
        self.assertEqual(self.timer.remaining, 3599)

    def test_pause_survives_unlock_and_resume_from_sleep(self):
        self.timer.pause(True)
        self.timer.screen_changed(True)
        self.timer.screen_changed(False)
        self.timer.restart()
        self.assertFalse(self.advance(3601))
        self.assertEqual(self.timer.phase, "paused")
        self.timer.pause(False)
        self.assertEqual(self.timer.remaining, 3600)

    def test_repeat_break_does_not_extend_countdown(self):
        self.timer.remind()
        self.advance(15)
        self.timer.remind()
        self.assertEqual(self.timer.remaining, 5)

    def test_waking_during_countdown_resets_timer(self):
        self.timer.remind()
        self.advance(19)
        self.timer.restart()
        self.assertFalse(self.advance(1))
        self.assertEqual(self.timer.phase, "waiting")

    def test_changed_interval_applies_to_every_new_cycle(self):
        self.advance(30)
        self.timer.change_interval(37)
        self.assertEqual(self.timer.remaining, 37 * 60)
        self.advance(37 * 60)
        self.assertEqual(self.timer.phase, "warning")
        self.assertTrue(self.advance(20))
        self.assertEqual(self.timer.remaining, 37 * 60)
        self.timer.screen_changed(True)
        self.timer.screen_changed(False)
        self.assertEqual(self.timer.remaining, 37 * 60)

    def test_unchanged_value_and_pause(self):
        self.advance(51)
        self.timer.change_interval(60)
        self.assertEqual(self.timer.remaining, 3549)
        self.timer.pause(True)
        self.timer.change_interval(25)
        self.assertEqual(self.timer.phase, "paused")
        self.assertIsNone(self.timer.next_tick_ms())
        self.timer.pause(False)
        self.assertEqual(self.timer.remaining, 1500)
