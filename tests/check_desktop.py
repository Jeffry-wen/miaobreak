"""Optional GTK smoke tests. All desktop services, including Lock, are doubles."""
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from focus import Focus
from miaobreak import GLib, Gtk, MiaoBreak
from settings import load_interval


def find_button(widget, text):
    if isinstance(widget, Gtk.Button):
        if widget.get_label() == text:
            return widget
        child = widget.get_child()
        if isinstance(child, Gtk.Box) and any(
                isinstance(label, Gtk.Label) and label.get_text() == text for label in child):
            return widget
    if isinstance(widget, Gtk.Container):
        for child in widget:
            match = find_button(child, text)
            if match:
                return match
    return None


class DesktopTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        env = patch.dict(os.environ, {"XDG_CONFIG_HOME": tmp.name})
        env.start()
        self.addCleanup(env.stop)
        self.now = 0
        focus = Focus(Path(tmp.name) / "focus.db", clock=lambda: self.now)
        with patch("miaobreak.Screen") as screen, patch("miaobreak.Tray"):
            screen.return_value.active.return_value = False
            self.app = MiaoBreak(Mock(), focus)

    def tearDown(self):
        app = self.app
        app.close()
        app.finish_focus()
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

    def test_settings_update_without_stopping_focus(self):
        app = self.app
        app.command("focus-start")
        self.now += 95
        app.command("settings")
        self.assertEqual(app.window.entry.get_text(), "60")
        app.window.presets[30].clicked()
        self.assertEqual(app.window.entry.get_text(), "30")
        app.window.entry.set_text("37")
        self.click("保存设置")
        self.assertAlmostEqual(app.schedule.remaining, 2220, delta=2)
        self.assertEqual(load_interval(), 37)
        self.assertEqual(app.focus.elapsed, 95)
        app.command("settings")
        self.assertEqual(app.window.entry.get_text(), "37")
        app.window.presets[20].clicked()
        self.click("取消")
        self.assertEqual(load_interval(), 37)
        self.assertEqual(app.schedule.minutes, 37)

    def test_settings_failure_and_pause(self):
        app = self.app
        app.command("pause")
        app.command("settings")
        for invalid in ("", "0", "2.5", "1441"):
            app.window.entry.set_text(invalid)
            self.click("保存设置")
            self.assertEqual(app.window.mode, "settings")
            self.assertIn("整数", app.window.note.get_text())
        app.window.entry.set_text("15")
        with patch("miaobreak.save_interval", side_effect=PermissionError()):
            self.click("保存设置")
            self.assertIn("保存失败", app.window.note.get_text())
            self.assertEqual(app.schedule.minutes, 60)
        app.window.entry.emit("activate")
        self.assertEqual(app.schedule.minutes, 15)
        self.assertEqual(app.window.mode, "paused")
        self.assertFalse(app.timer)
        self.click("恢复提醒")
        self.assertAlmostEqual(app.schedule.remaining, 900, delta=1)

    def test_large_reminder_on_current_monitor(self):
        self.app.command("break")
        window = self.app.window
        display = window.get_display()
        geometry = display.get_monitor_at_window(window.get_window()).get_geometry()
        w, h = window.card.get_size_request()
        self.assertAlmostEqual(w * h / (geometry.width * geometry.height), .8, delta=.004)
        self.assertFalse(window.focus_badge.get_visible())
        self.click("推迟 5 分钟")
        self.assertEqual(window.blink_timer, 0)

    def test_focus_runs_while_hidden_and_history_survives_reopen(self):
        app = self.app
        deadline = app.schedule.deadline
        app.command("show")
        self.click("开始专注")
        self.assertTrue(app.clock_timer)
        app.command("close")
        self.assertFalse(app.clock_timer)
        self.now += 140
        self.assertIn("00:02:20", app.command("focus-status"))
        app.command("show")
        self.click("结束专注")
        self.assertEqual(app.focus.today(), 140)
        self.assertEqual(app.schedule.deadline, deadline)
        self.click("专注记录")
        self.assertEqual(app.window.mode, "history")
        self.click("返回")
        self.assertEqual(Focus(app.focus.path).history()[0][1], 140)

    def test_focus_survives_snooze_and_stops_on_lock(self):
        app = self.app
        app.command("focus-toggle")
        self.now += 60
        app.checkpoint()
        app.command("break")
        self.assertTrue(app.window.focus_badge.get_visible())
        self.click("推迟 5 分钟")
        self.assertTrue(app.focus.running)
        self.now += 5
        app.screen.on_change(True)
        self.now += 40
        app.screen.on_change(False)
        self.assertFalse(app.focus.running)
        self.assertFalse(app.focus_timer)
        self.assertEqual(app.focus.today(), 65)

    def test_sleep_saves_without_restarting_focus_on_wake(self):
        app = self.app
        app.command("pause")
        app.command("focus-start")
        self.now = 64
        sleep, wake = app.screen.watch_sleep.call_args.args
        sleep()
        self.now += 7200
        wake()
        self.assertEqual(app.focus.today(), 64)
        self.assertFalse(app.focus.running)
        self.assertTrue(app.schedule.paused)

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
