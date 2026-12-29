"""Optional GTK smoke tests with temporary user data and desktop service doubles."""
import os
from pathlib import Path
import tempfile
from threading import Event
import time
import unittest
from unittest.mock import Mock, patch

from card import ROYAL_SCENES, scene_name
from desktop import Screen
from focus import Focus
from miaobreak import APP_VERSION, GLib, Gtk, MiaoBreak
from series_sync import parse
from settings import load_interval
from surprise import ALBUM, KEYS, SECRETS, Box, album_path
from gi.repository import Gdk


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


class IdleTests(unittest.TestCase):
    def test_exact_boundary_and_only_a_boolean_returned(self):
        screen = Screen(Mock())
        with patch("desktop.call", side_effect=[(0,), (1199999,), (1200000,)]) as query:
            self.assertIs(screen.idle_for(1200), False)
            self.assertIs(screen.idle_for(1200), False)
            self.assertIs(screen.idle_for(1200), True)
            self.assertEqual([c.args[4] for c in query.call_args_list], ["GetIdletime"] * 3)

    def test_no_partial_xwayland_input_when_mutter_is_missing(self):
        with patch.dict(os.environ, XDG_SESSION_TYPE="wayland"), \
                patch("desktop.call", side_effect=GLib.Error()), patch("desktop.ctypes.CDLL") as lib:
            self.assertIsNone(Screen(Mock()).idle_for(1200))
            lib.assert_not_called()


class DesktopTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        env = patch.dict(os.environ, {"XDG_CONFIG_HOME": tmp.name, "XDG_STATE_HOME": tmp.name})
        env.start()
        self.addCleanup(env.stop)
        self.now = 0
        focus = Focus(Path(tmp.name) / "focus.db", clock=lambda: self.now)
        with patch("miaobreak.Screen") as screen, patch("miaobreak.Tray"):
            screen.return_value.active.return_value = False
            screen.return_value.idle_for.return_value = False
            self.app = MiaoBreak(Mock(), focus)

    def tearDown(self):
        app = self.app
        app.close()
        app.finish_focus()
        if app.timer:
            GLib.source_remove(app.timer)

    def expire(self):
        self.app.schedule.deadline = 0
        GLib.source_remove(self.app.timer)
        self.app.tick()

    def click(self, text):
        button = find_button(self.app.window, text)
        self.assertIsNotNone(button, text)
        button.clicked()

    def wait_until(self, done):
        timeout = time.monotonic() + 6
        while not done() and time.monotonic() < timeout:
            GLib.MainContext.default().iteration(False)
            time.sleep(.005)
        self.assertTrue(done())

    def wait_for_sync(self):
        self.wait_until(lambda: not self.app.syncing)

    def test_one_click_update_opens_page_and_keeps_timer(self):
        app = self.app
        pack = Path(__file__).resolve().parents[1] / "series" / "collection.miao"
        deadline = app.schedule.deadline
        with patch("series_sync.download", return_value=pack.read_bytes()) as download, \
                patch("series_sync.latest_release", side_effect=["v1.10", "v1.4.0"]) as release, \
                patch("miaobreak.APP_VERSION", "v1.4"):
            app.command("album")
            download.assert_not_called()
            release.assert_not_called()
            self.assertEqual(app.window.version_info.get_text(), "当前 v1.4")
            self.click("更新盲盒")
            app.command("update-series")
            self.assertFalse(app.window.sync_button.get_sensitive())
            self.assertIn("正在检查最新版本", app.window.version_info.get_text())
            self.wait_for_sync()
            download.assert_called_once()
            release.assert_called_once()
            self.assertEqual(app.window.version_info.get_text(), "当前 v1.4 · 最新正式版 v1.10 · 有新版本")
            self.assertEqual(app.window.page, 5)
            self.assertEqual(len(app.window.grid.get_children()), 10)
            self.assertIn("新来了", app.window.album_info.get_text())
            self.assertTrue(app.window.sync_button.get_sensitive())
            self.click("更新盲盒")
            self.wait_for_sync()
            self.assertIn("已是最新", app.window.album_info.get_text())
            self.assertEqual(app.window.version_info.get_text(), "当前 v1.4 · 最新正式版 v1.4.0 · 已是最新")
        self.assertIs(app.preview_box.catalog, app.box.catalog)
        self.assertEqual(app.schedule.deadline, deadline)
        self.assertFalse(album_path().exists())
        self.assertFalse(app.box.seen)
        app.box.remaining = [app.box.catalog.extra_keys[0]]
        app.box.until_secret = 6
        app.command("break")
        self.assertTrue(app.window.kitten.png)
        self.click("休息好了")
        app.command("album")
        self.assertEqual(app.window.page, 5)
        self.assertEqual(len(app.box.seen), 1)
        app.window.grid.get_child_at(0, 0).clicked()
        self.assertEqual(app.window.mode, "gallery")
        self.assertTrue(app.window.kitten.png)
        self.click("返回图鉴")
        self.assertEqual(app.window.page, 5)
        self.assertEqual(len(app.box.seen), 1)

    def test_unseen_tiles_do_not_open_gallery_or_disclose_the_cat(self):
        app = self.app
        app.command("album")
        for tile in app.window.grid.get_children():
            self.assertNotIsInstance(tile, Gtk.Button)
        for key in (KEYS[0], SECRETS[0].key, "missing"):
            app.command("gallery", key)
            self.assertEqual(app.window.mode, "album")
        self.assertFalse(album_path().exists())

    def test_hidden_card_theme_on_every_page_including_downloads(self):
        app = self.app
        pack = Path(__file__).resolve().parents[1] / "series" / "collection.miao"
        catalog = parse(pack.read_bytes())
        app.box.set_catalog(catalog)
        app.command("album")
        for page, key in enumerate(catalog.rare):
            expected = ROYAL_SCENES[page % 3]
            cat = catalog.cats[key]
            self.assertEqual(scene_name(catalog, cat), expected)
            app.window.turn_page(page)
            locked = app.window.grid.get_child_at(4, 1)
            self.assertNotIsInstance(locked, Gtk.Button)
            self.assertTrue(locked.get_style_context().has_class("royal-tile"))
            cover, title, subtitle = locked.get_children()
            self.assertTrue(cover.get_style_context().has_class("royal-box"))
            self.assertNotIn(cat.name, title.get_text())
            self.assertEqual(subtitle.get_text(), "等待相遇")
            app.box.obtained[key] = 1700000000
            app.window.turn_page(page)
            unlocked = app.window.grid.get_child_at(4, 1)
            scene, title, date = unlocked.get_child().get_children()
            self.assertTrue(scene.get_style_context().has_class(expected))
            self.assertIn(cat.name, title.get_text())
            self.assertIn("2023-", date.get_text())
            unlocked.clicked()
            self.assertTrue(app.window.stage.get_parent().get_style_context().has_class(expected))
            self.assertTrue(app.window.tag.get_style_context().has_class("secret"))
            app.command("close")
        for cat in catalog.album:
            if cat.key not in catalog.rare:
                self.assertEqual(scene_name(catalog, cat), cat.scene)
        self.assertFalse(album_path().exists())

    def test_replay_preserves_album_draws_focus_deadline_and_selected_page(self):
        app = self.app
        settings = Gtk.Settings.get_default()
        self.addCleanup(settings.set_property, "gtk-enable-animations",
                        settings.get_property("gtk-enable-animations"))
        settings.set_property("gtk-enable-animations", True)
        app.command("focus-start")
        app.box.draw()
        saved = album_path().read_bytes()
        deadline = app.schedule.deadline
        app.box.obtained[SECRETS[2].key] = 1700000000
        app.box.last = ALBUM[0].key
        app.command("album")
        app.window.turn_page(2)
        with patch.object(app.box, "draw") as draw, patch.object(app.preview_box, "draw") as preview:
            tile = app.window.grid.get_child_at(4, 1)
            tile.grab_focus()
            app.window.key_press(app.window, Mock(keyval=Gdk.KEY_Return))
            card = app.window
            self.assertEqual(card.mode, "gallery")
            self.assertEqual(card.kitten, SECRETS[2])
            self.assertIn("2023-", card.info.get_text())
            self.assertIn(app.box.catalog.titles[2], card.info.get_text())
            self.assertFalse(hasattr(card, "progress"))
            self.assertFalse(app.preview_timer)
            self.assertTrue(card.reveal_timer and card.blink_timer)
            original = card.reveal_timer, card.blink_timer
            self.click("重播动效")
            self.assertIs(card, app.window)
            self.assertEqual(card.stage.get_visible_child_name(), "parcel")
            for source in original:
                self.assertIsNone(GLib.MainContext.default().find_source_by_id(source))
            card.key_press(card, Mock(keyval=Gdk.KEY_Escape))
            self.assertFalse(card.reveal_timer or card.blink_timer)
            self.assertEqual(app.window.page, 2)
            self.assertEqual(app.box.last, ALBUM[0].key)
            draw.assert_not_called()
            preview.assert_not_called()
        self.assertEqual(saved, album_path().read_bytes())
        self.assertTrue(app.focus.running)
        self.assertEqual(app.schedule.deadline, deadline)

    def test_gallery_static_on_reduced_motion_and_real_break_has_priority(self):
        app = self.app
        settings = Gtk.Settings.get_default()
        self.addCleanup(settings.set_property, "gtk-enable-animations",
                        settings.get_property("gtk-enable-animations"))
        settings.set_property("gtk-enable-animations", False)
        app.box.obtained = {"wizard": 0}
        app.command("album")
        app.window.grid.get_child_at(4, 1).clicked()
        card = app.window
        self.assertEqual(card.stage.get_visible_child_name(), "cat")
        self.assertIn("旧版已收集", card.info.get_text())
        self.assertIn("隐藏款", card.tag.get_text())
        self.assertFalse(card.blink_timer or card.reveal_timer)
        self.assertIsNone(find_button(card, "重播动效"))
        self.assertFalse(album_path().exists())
        self.expire()
        self.assertEqual(app.window.mode, "resting")
        self.assertEqual(app.schedule.phase, "resting")
        self.assertTrue(album_path().exists())

    def test_opening_runs_once_releases_layers_and_cancels_on_close(self):
        settings = Gtk.Settings.get_default()
        self.addCleanup(settings.set_property, "gtk-enable-animations",
                        settings.get_property("gtk-enable-animations"))
        settings.set_property("gtk-enable-animations", True)
        app = self.app
        app.command("preview")
        card = app.window
        if not card.opening:
            self.skipTest("requires the GTK Cairo bridge")
        self.assertTrue(card.opening.frame)
        self.assertEqual(card.stage.get_visible_child_name(), "parcel")
        deadline = time.monotonic() + 4
        while card.opening.frame and time.monotonic() < deadline:
            GLib.MainContext.default().iteration(False)
            time.sleep(.005)
        self.assertFalse(card.opening.frame)
        self.assertIsNone(card.opening.layers)
        self.assertEqual(card.stage.get_visible_child_name(), "cat")
        self.assertEqual(card.headline.get_text(), card.kitten.greeting)
        self.assertFalse(album_path().exists())
        app.command("break")
        card = app.window
        self.assertTrue(card.opening.frame)
        self.assertAlmostEqual(app.schedule.remaining, 30, delta=1)
        app.command("snooze")
        self.assertFalse(card.opening.frame)
        self.assertIsNone(card.opening.layers)
        self.assertEqual(len(app.box.seen), 1)

    def test_slow_version_failure_does_not_block_series_or_allow_duplicate_click(self):
        app = self.app
        pack = Path(__file__).resolve().parents[1] / "series" / "collection.miao"
        resume = Event()

        def slow_release():
            resume.wait(8)
            raise TimeoutError()

        with patch("series_sync.latest_release", side_effect=slow_release) as release, \
                patch("series_sync.download", return_value=pack.read_bytes()) as download:
            app.command("album")
            self.click("更新盲盒")
            try:
                self.wait_until(lambda: app.window.page == 5)
                self.assertIn("新来了", app.window.album_info.get_text())
                app.command("close")
                app.command("album")
                self.assertIn("正在检查最新版本", app.window.version_info.get_text())
                self.assertFalse(app.window.sync_button.get_sensitive())
                app.command("update-series")
            finally:
                resume.set()
                self.wait_for_sync()
            download.assert_called_once()
            release.assert_called_once()
        self.assertIn("新来了", app.window.album_info.get_text())
        self.assertEqual(app.window.version_info.get_text(), f"当前 {APP_VERSION} · 最新版本检查失败")
        self.assertTrue(app.window.sync_button.get_sensitive())
        self.assertEqual(app.box.catalog.extra_keys, parse(pack.read_bytes()).extra_keys)

    def test_download_error_after_closing_does_not_reopen_album(self):
        app = self.app
        app.command("album")
        with patch("series_sync.download", side_effect=TimeoutError()), \
                patch("series_sync.latest_release", return_value="v0.1"):
            self.click("更新盲盒")
            app.command("close")
            self.wait_for_sync()
        self.assertIsNone(app.window)
        self.assertFalse(album_path().exists())
        app.command("album")
        self.assertIn("更新失败", app.window.album_info.get_text())
        self.assertEqual(app.window.version_info.get_text(), f"当前 {APP_VERSION} · 最新正式版 v0.1 · 本机版本较新")
        self.assertTrue(app.window.sync_button.get_sensitive())

    def test_preview_does_not_touch_timer_or_lock(self):
        app = self.app
        deadline = app.schedule.deadline
        app.command("preview")
        draws = {app.window.kitten.key}
        for _ in KEYS[1:]:
            old = app.window
            self.click("再抽一只")
            self.assertFalse(old.reveal_timer or old.blink_timer)
            draws.add(app.window.kitten.key)
        self.assertEqual(draws, set(KEYS))
        self.assertFalse(album_path().exists())
        self.assertFalse(app.box.seen)
        self.click("结束预览")
        self.assertEqual(app.schedule.deadline, deadline)
        self.assertIsNone(app.window)
        app.screen.lock.assert_not_called()

    def test_one_draw_per_break_after_snooze(self):
        app = self.app
        app.command("break")
        first = app.window.kitten
        deadline = app.schedule.deadline
        for command in ("break", "preview", "show", "album"):
            app.command(command)
            app.refresh()
            self.assertEqual(app.window.kitten, first)
            self.assertEqual(app.schedule.deadline, deadline)
        self.assertEqual(Box(album_path()).seen, {first.key})
        self.click("推迟 5 分钟")
        self.expire()
        self.assertNotEqual(app.window.kitten, first)
        self.assertEqual(len(Box(album_path()).seen), 2)
        app.screen.lock.assert_not_called()

    def test_opening_and_album_do_not_consume_progress(self):
        app = self.app
        app.command("album")
        self.assertFalse(album_path().exists())
        self.click("试抽一只")
        self.click("结束预览")
        app.box.until_secret = 1
        app.box.rare_remaining = [SECRETS[0].key]
        app.command("break")
        self.assertEqual(app.window.kitten, SECRETS[0])
        self.assertTrue(app.window.stage.get_parent().get_style_context().has_class("royal-dusk"))
        self.assertTrue(app.window.tag.get_style_context().has_class("secret"))
        self.click("推迟 5 分钟")
        app.command("album")
        self.assertEqual(Box(album_path()).seen, {SECRETS[0].key})
        self.click("返回")
        self.assertEqual(app.window.mode, "snoozed")

    def test_reveal_obeys_reduced_motion(self):
        settings = Gtk.Settings.get_default()
        original = settings.get_property("gtk-enable-animations")
        self.addCleanup(settings.set_property, "gtk-enable-animations", original)
        settings.set_property("gtk-enable-animations", False)
        self.app.command("preview")
        card = self.app.window
        self.assertFalse(card.reveal_timer or card.blink_timer)
        self.assertEqual(card.stage.get_visible_child_name(), "cat")
        self.assertIn(card.kitten.name, card.tag.get_text())
        self.assertEqual(card.kitten.greeting, card.headline.get_text())

    def test_all_five_pages_buttons_dates_and_keys(self):
        app = self.app
        app.box.obtained = {c.key: 1700000000 for c in ALBUM}
        app.box.obtained["wizard"] = 0
        app.box.last = ALBUM[-1].key
        deadline = app.schedule.deadline
        app.command("album")
        win = app.window
        self.assertEqual(win.page, 4)
        self.assertFalse(win.next_page.get_sensitive())
        for page in reversed(range(5)):
            self.assertEqual(win.page, page)
            tiles = win.grid.get_children()
            self.assertEqual(len(tiles), 10)
            for tile in tiles:
                self.assertIsInstance(tile, Gtk.Button)
                text = tile.get_child().get_children()[-1].get_text()
                self.assertRegex(text, r"^(旧版已收集|\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)$")
            if page:
                self.click("上一页")
        self.assertFalse(win.previous.get_sensitive())
        self.click("下一页")
        win.key_press(win, Mock(keyval=Gdk.KEY_Right))
        self.assertEqual(win.page, 2)
        win.key_press(win, Mock(keyval=Gdk.KEY_Page_Up))
        self.assertEqual(win.page, 1)
        self.assertFalse(album_path().exists())
        self.assertEqual(app.schedule.deadline, deadline)
        app.screen.lock.assert_not_called()

    def test_timed_break_closes_and_keeps_focus_running(self):
        app = self.app
        app.command("focus-start")
        self.expire()
        card = app.window
        self.assertIn("30 秒后自动关闭", card.info.get_text())
        self.assertIsNone(find_button(card, "立即锁屏"))
        self.assertAlmostEqual(app.schedule.remaining, 30, delta=1)
        self.expire()
        app.screen.idle_for.assert_called_once_with(3600)
        app.screen.lock.assert_not_called()
        self.assertFalse(card.reveal_timer or card.blink_timer)
        self.assertIsNone(app.window)
        self.assertTrue(app.focus.running)
        self.assertEqual(app.schedule.phase, "waiting")
        self.assertAlmostEqual(app.schedule.remaining, 3600, delta=1)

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

    def test_idle_skips_draw_and_preserves_open_settings_and_focus(self):
        app = self.app
        app.schedule.change_interval(20)
        app.command("focus-start")
        app.command("settings")
        app.window.entry.set_text("40")
        app.screen.idle_for.return_value = True
        self.expire()
        app.screen.idle_for.assert_called_once_with(1200)
        self.assertEqual(app.window.entry.get_text(), "40")
        self.assertTrue(app.focus.running)
        self.assertFalse(app.box.seen)
        self.assertFalse(album_path().exists())
        self.assertAlmostEqual(app.schedule.remaining, 1200, delta=1)
        app.screen.idle_for.return_value = False
        self.expire()
        self.assertEqual(app.window.mode, "resting")
        self.assertEqual(len(app.box.seen), 1)

    def test_manual_break_bypasses_idle_and_can_end_early(self):
        app = self.app
        app.screen.idle_for.return_value = True
        app.command("break")
        app.screen.idle_for.assert_not_called()
        self.click("休息好了")
        app.screen.lock.assert_not_called()
        self.assertIsNone(app.window)
        self.assertGreater(app.schedule.remaining, 3598)

    def test_escape_closes_break_without_snoozing(self):
        app = self.app
        app.command("break")
        app.window.key_press(app.window, Mock(keyval=Gdk.KEY_Escape))
        self.assertIsNone(app.window)
        self.assertEqual(app.schedule.phase, "waiting")
        app.screen.lock.assert_not_called()


if __name__ == "__main__":
    unittest.main()
