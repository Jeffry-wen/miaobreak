"""Optional GTK smoke tests. All desktop services, including Lock, are doubles."""
import unittest
from unittest.mock import Mock, patch

from miaobreak import GLib, Gtk, MiaoBreak


def find_button(widget, text):
    if isinstance(widget, Gtk.Button):
        if text in [child.get_text() for child in widget.get_child()
                    if isinstance(child, Gtk.Label)]:
            return widget
    if isinstance(widget, Gtk.Container):
        for child in widget:
            match = find_button(child, text)
            if match:
                return match
    return None


class DesktopTests(unittest.TestCase):
    def setUp(self):
        with patch("miaobreak.Screen") as screen, patch("miaobreak.Tray"):
            screen.return_value.active.return_value = False
            self.app = MiaoBreak(Mock())

    def tearDown(self):
        app = self.app
        app.close()
        for source in (app.timer, app.lock_check):
            if source:
                GLib.source_remove(source)

    def click(self, text):
        button = find_button(self.app.window, text)
        self.assertIsNotNone(button, text)
        button.clicked()

    def test_preview_does_not_touch_timer_or_lock(self):
        app = self.app
        deadline = app.schedule.deadline
        app.command("preview")
        self.click("重新预览")
        self.click("结束预览")
        self.assertEqual(app.schedule.deadline, deadline)
        self.assertIsNone(app.window)
        app.screen.lock.assert_not_called()

    def test_status_controls_and_snooze(self):
        app = self.app
        app.command("show")
        self.click("暂停提醒")
        self.assertEqual(app.timer, 0)
        self.click("恢复提醒")
        self.assertGreater(app.schedule.remaining, 3598)
        self.click("现在休息")
        self.click("推迟 5 分钟")
        self.assertAlmostEqual(app.schedule.remaining, 300, delta=1)
        self.assertIsNone(app.window)
        app.screen.lock.assert_not_called()

    def test_fast_unlock_after_lock_is_not_a_failure(self):
        app = self.app
        app.command("break")
        self.click("立即锁屏")
        app.screen.lock.assert_called_once()
        app.screen.on_change(True)
        app.screen.on_change(False)
        self.assertFalse(app.lock_check)
        self.assertIsNone(app.window)
        self.assertGreater(app.schedule.remaining, 3598)

    def test_lock_failure_offers_retry(self):
        app = self.app
        app.screen.lock.side_effect = RuntimeError("模拟锁屏服务不可用")
        app.command("break")
        self.click("立即锁屏")
        self.assertEqual(app.window.mode, "error")
        app.screen.lock.side_effect = None
        self.click("重试锁屏")
        self.assertEqual(app.screen.lock.call_count, 2)


if __name__ == "__main__":
    unittest.main()
