#!/usr/bin/python3
# MiaoBreak · Jeffry＆Lumos
"""望远喵 · a small, offline desktop break timer."""
import argparse
import os
import signal
import sqlite3
import sys
import time

# A 2D card doesn't need an OpenGL context or software rendering drivers.
os.environ.setdefault("GDK_GL", "disable")
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gio, GLib, Gtk

from card import Card, ICON, STATUS
from desktop import APP_ID, APP_PATH, INTERFACE, Screen, Tray, acquire, call
from focus import Focus, duration
from schedule import Schedule, BREAK_SECONDS
from settings import load_interval, save_interval
from surprise import Box, album_path

APP_VERSION = "v1.5"


class MiaoBreak:
    def __init__(self, bus, focus=None):
        self.schedule = Schedule(minutes=load_interval())
        self.focus = focus or Focus()
        from series_sync import load_catalog
        catalog = load_catalog()
        self.box = Box(album_path(), catalog=catalog)
        self.preview_box = Box(catalog=catalog)
        self.series_busy = self.version_busy = False
        self.sync_message = ""
        self.version_message = ""
        self.focus_timer = self.clock_timer = 0
        self.window = None
        self.timer = self.preview_timer = 0
        self.screen = Screen(bus)
        self.screen.on_change = self.screen_changed
        self.screen.watch_sleep(self.finish_focus, self.resume_from_sleep)
        self.tray = Tray(ICON, self.command)
        self.schedule.screen_changed(self.screen.active())
        previous = os.environ.pop("MIAOBREAK_NEXT", "")
        if previous.isdecimal() and len(previous) <= 12 and not self.schedule.locked:
            remaining = int(previous) - time.time()
            if 0 < remaining < self.schedule.remaining:
                self.schedule.deadline = self.schedule.clock() + remaining
        if os.environ.pop("MIAOBREAK_CONTINUE_FOCUS", "") == "1" and not self.schedule.locked:
            try:
                self.focus.continue_after_update()
            except (OSError, sqlite3.Error) as exc:
                print(f"无法接续专注计时：{exc}", file=sys.stderr)
            if self.focus.running:
                self.track_focus()
        self.refresh()
        bus.register_object(APP_PATH, INTERFACE, self.receive, None, None)

    @property
    def title(self):
        if self.schedule.paused:
            return "已暂停提醒"
        if self.schedule.locked:
            return "屏幕已锁定"
        if self.schedule.phase == "resting":
            return "正在休息"
        when = time.localtime(time.time() + self.schedule.remaining)
        return time.strftime("下次提醒  %H:%M", when)

    def close(self):
        if self.clock_timer:
            GLib.source_remove(self.clock_timer)
            self.clock_timer = 0
        if self.preview_timer:
            GLib.source_remove(self.preview_timer)
            self.preview_timer = 0
        if self.window:
            self.window.destroy()
            self.window = None

    def show(self, mode, kitten=None):
        self.close()
        if mode == "resting":
            kitten = self.box.draw()
        elif mode == "preview":
            kitten = self.preview_box.draw()
        self.window = Card(mode, self.title, self.command, self.focus, self.schedule.minutes,
                           kitten=kitten, collection=self.box)
        if mode == "album":
            self.refresh_sync_status()
        self.window.show_all()
        if mode == "resting":
            # Do not spend any of the break drawing the kitten or loading GTK.
            self.schedule.deadline = self.schedule.clock() + BREAK_SECONDS
        else:
            self.window.present()
        if mode == "preview":
            self.preview_end = time.monotonic() + BREAK_SECONDS
            self.preview_timer = GLib.timeout_add(1000, self.update_preview)
        elif self.focus.running and mode in (*STATUS, "history"):
            self.clock_timer = GLib.timeout_add(1000, self.update_clock)

    @property
    def syncing(self):
        return self.series_busy or self.version_busy

    def refresh_sync_status(self):
        if self.window and self.window.mode == "album":
            version = f"当前 {APP_VERSION}"
            if self.version_message:
                version += f" · {self.version_message}"
            self.window.sync_status(self.syncing, self.sync_message, version)

    def update_series(self):
        if self.syncing:
            return
        import threading
        from series_sync import latest_release, sync, version_number
        current, keys = self.box.catalog, self.box.saved_keys
        self.series_busy = self.version_busy = True
        self.sync_message = "正在从 GitHub 检查新系列…"
        self.version_message = "正在检查最新版本…"
        self.refresh_sync_status()

        def version_worker():
            try:
                latest = latest_release()
                local, remote = version_number(APP_VERSION), version_number(latest)
                if local < remote:
                    result = "有新版本"
                elif local > remote:
                    result = "本机版本较新"
                else:
                    result = "已是最新"
                message = f"最新正式版 {latest} · {result}"
            except Exception:
                message = "最新版本检查失败"
            GLib.idle_add(self.finish_version, message)

        def series_worker():
            catalog = None
            try:
                catalog = sync(current, keys)
                message = "已是最新系列"
                if catalog:
                    added = len(catalog.album) - len(current.album)
                    message = f"新来了 {added} 只小猫，休息时来相遇吧！" if added else "盲盒内容已更新"
            except ValueError:
                message = "更新包校验失败，已保留原有盲盒"
            except Exception:
                message = "更新失败，请检查网络或存储空间后重试"
            GLib.idle_add(self.finish_sync, catalog, message)

        threading.Thread(target=version_worker, daemon=True).start()
        threading.Thread(target=series_worker, daemon=True).start()

    def finish_version(self, message):
        self.version_busy = False
        self.version_message = message
        self.refresh_sync_status()
        return False

    def finish_sync(self, catalog, message):
        self.series_busy = False
        self.sync_message = message
        first_new = len(self.box.catalog.titles)
        if catalog:
            self.box.set_catalog(catalog)
            self.preview_box.set_catalog(catalog)
            if self.window and self.window.mode == "album":
                self.window.catalog = catalog
                page = first_new if first_new < len(catalog.titles) else self.window.page
                self.window.turn_page(page)
        self.refresh_sync_status()
        return False

    def update_clock(self):
        self.window.update_focus()
        return True

    def track_focus(self):
        self.focus_timer = GLib.timeout_add_seconds(60, self.checkpoint)
        self.tray.update_focus(True, self.focus.elapsed)

    def checkpoint(self):
        # While the panel is closed, the focus timer wakes just once a minute.
        try:
            self.focus.save()
        except (OSError, sqlite3.Error) as exc:
            print(f"专注记录暂时无法写入：{exc}", file=sys.stderr)
        self.tray.update_focus(self.focus.running, self.focus.elapsed)
        return True

    def finish_focus(self):
        if not self.focus.running:
            return
        if self.focus_timer:
            GLib.source_remove(self.focus_timer)
            self.focus_timer = 0
        try:
            self.focus.save(finish=True)
        except (OSError, sqlite3.Error) as exc:
            print(f"未能保存整段专注记录：{exc}", file=sys.stderr)
        self.tray.update_focus(False, 0)

    def change_focus(self, action):
        running = self.focus.running
        start = not running if action == "focus-toggle" else action == "focus-start"
        if start and (self.schedule.locked or self.schedule.phase == "resting"):
            return "休息结束后再开始专注吧"
        if start != running:
            elapsed = self.focus.elapsed
            if start:
                self.focus.start()
                self.track_focus()
            else:
                self.finish_focus()
            if self.window and self.window.mode in (*STATUS, "history"):
                self.show(self.window.mode)
                if not start and elapsed and self.window.mode in STATUS:
                    self.window.info.set_text(f"辛苦啦！这次专注了 {duration(elapsed)}")
        return self.focus.summary()

    def update_preview(self):
        left = self.preview_end - time.monotonic()
        if left <= 0:
            self.preview_timer = 0
            self.close()
            return False
        self.window.update_break(left)
        return True

    def refresh(self):
        if self.timer:
            GLib.source_remove(self.timer)
            self.timer = 0
        resting = self.schedule.phase == "resting"
        self.tray.update(self.title, self.schedule.paused, resting)
        if resting:
            if not self.window or self.window.mode != "resting":
                self.show("resting")
            self.window.update_break(self.schedule.remaining)
        delay = self.schedule.next_tick_ms()
        if delay is not None:
            self.timer = GLib.timeout_add(delay, self.tick)

    def tick(self):
        self.timer = 0
        if self.schedule.phase != "resting" and self.screen.active():
            self.screen_changed(True)
            return False
        if self.schedule.tick(self.screen.idle_for):
            self.close()
        elif self.schedule.phase == "waiting" and self.window and self.window.mode in STATUS:
            # A skipped cycle leaves the current window and album untouched.
            self.window.mode = "waiting"
            self.window.headline.set_text(self.title)
        self.refresh()
        return False

    def screen_changed(self, locked):
        if self.schedule.locked != locked:
            self.close()
            if locked:
                self.finish_focus()
            self.schedule.screen_changed(locked)
            self.refresh()

    def resume_from_sleep(self):
        self.close()
        self.finish_focus()
        self.schedule.screen_changed(self.screen.active())
        self.schedule.restart()
        self.refresh()

    def command(self, action, key=None):
        phase = self.schedule.phase
        if action in ("focus-start", "focus-stop", "focus-toggle"):
            try:
                return self.change_focus(action)
            except (OSError, sqlite3.Error) as exc:
                print(f"无法读取专注记录：{exc}", file=sys.stderr)
                if self.window and self.window.mode in STATUS:
                    self.window.info.set_text("专注记录不可用，请检查本地存储空间")
                return "专注记录不可用"
        if action == "focus-status":
            return self.focus.summary()
        if action == "status":
            result = f"{self.title} · 每 {self.schedule.minutes} 分钟提醒"
            return result + " · " + self.focus.summary() if self.focus.running else result
        if action == "save-settings" and self.window and self.window.mode == "settings":
            minutes = self.window.read_minutes()
            if minutes is None:
                return self.title
            try:
                save_interval(minutes)
            except OSError as exc:
                print(f"无法保存提醒设置：{exc}", file=sys.stderr)
                self.window.settings_error("保存失败，请检查配置目录的写入权限")
                return self.title
            self.schedule.change_interval(minutes)
            self.refresh()
            self.show(self.schedule.phase)
            self.window.info.set_text(f"已保存，每 {minutes} 分钟提醒一次")
            return self.title
        if action == "update-series" and self.window and self.window.mode == "album":
            self.update_series()
        elif action == "gallery":
            # Only an unlocked album card may select a kitten. Never draw here.
            if self.window and self.window.mode == "album" and key in self.box.seen:
                self.show("gallery", self.box.catalog.cats[key])
        elif action == "replay" and self.window and self.window.mode == "gallery":
            self.window.play_animation()
        elif action in ("close", "album") and self.window and self.window.mode == "gallery":
            self.show("album", self.window.kitten)
        elif action == "quit":
            self.finish_focus()
            Gtk.main_quit()
        elif action == "toggle" or action in ("pause", "resume"):
            paused = not self.schedule.paused if action == "toggle" else action == "pause"
            if self.schedule.paused != paused:
                show_status = self.window and self.window.mode in STATUS
                self.close()
                self.schedule.pause(paused)
                self.refresh()
                if show_status:
                    self.show(self.schedule.phase)
        elif action == "break":
            self.schedule.remind()
            self.refresh()
        elif action == "snooze" and phase == "resting":
            self.close()
            self.schedule.snooze()
            self.refresh()
        elif action == "close":
            self.close()
            if phase == "resting":
                self.schedule.restart()
                self.refresh()
        elif action in ("show", "preview", "history", "settings", "album") and not self.schedule.locked:
            if phase == "resting":
                self.window.present()
            else:
                self.show(phase if action == "show" else action)
        return self.title

    def receive(self, bus, sender, path, interface, method, params, invocation):
        action, = params.unpack()
        if action not in ACTIONS:
            invocation.return_dbus_error(APP_ID + ".Invalid", "未知命令")
            return
        result = self.command(action)
        invocation.return_value(GLib.Variant("(s)", (result,)))


ACTIONS = {
    "album": "打开小猫图鉴",
    "settings": "设置提醒间隔",
    "show": "打开状态窗口（默认）", "background": "在后台运行",
    "preview": "试抽小猫，不写入图鉴", "break": f"立即休息 {BREAK_SECONDS} 秒",
    "status": "查询运行状态", "pause": "暂停提醒", "resume": "恢复提醒",
    "quit": "退出本次运行", "check": "检查桌面与空闲检测是否可用",
    "focus-start": "开始专注计时", "focus-stop": "结束专注并保存",
    "focus-status": "查看本次和今日专注时长", "history": "打开专注记录",
}


def main():
    parser = argparse.ArgumentParser(prog="miaobreak", description="望远喵 · 定时提醒远眺")
    parser.add_argument("--version", action="version", version=f"望远喵 · MiaoBreak {APP_VERSION}")
    group = parser.add_mutually_exclusive_group()
    for option, help_text in ACTIONS.items():
        group.add_argument("--" + option, action="store_const", const=option,
                           dest="action", help=help_text)
    action = parser.parse_args().action or "show"
    GLib.set_application_name("望远喵")
    GLib.set_prgname("miaobreak")
    if not Gtk.init_check()[0]:
        print("请在已登录的 Linux 图形桌面中运行。", file=sys.stderr)
        return 1
    bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
    if action == "check":
        screen = Screen(bus)
        if screen.idle_for(load_interval() * 60) is None:
            print("桌面检查通过 · 空闲检测不可用，将按时提醒")
        else:
            print("桌面检查通过 · 空闲检测可用")
        return 0
    if not acquire(bus):
        reply, = call(bus, APP_ID, APP_PATH, APP_ID, "Command",
                      GLib.Variant("(s)", (action,)), timeout=8000)
        print("望远喵 · " + reply)
        return 0
    if action == "focus-status":
        print(Focus().summary())
        return 0
    if action in ("status", "quit", "pause", "resume", "focus-stop"):
        print("望远喵未运行")
        return 0 if action == "quit" else 1
    app = MiaoBreak(bus)
    GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, signal.SIGTERM, Gtk.main_quit)
    app.command(action)
    try:
        Gtk.main()
    finally:
        app.finish_focus()
    bus.flush_sync(None)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except GLib.Error as error:
        sys.exit(f"望远喵无法连接桌面服务：{error.message}")
