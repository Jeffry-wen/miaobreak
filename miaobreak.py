#!/usr/bin/python3
"""望远喵 · a small, offline desktop break timer."""
import argparse
import os
import signal
import sys
import time

# A 2D card doesn't need an OpenGL context or software rendering drivers.
os.environ.setdefault("GDK_GL", "disable")
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gio, GLib, Gtk

from card import Card, ICON
from desktop import APP_ID, APP_PATH, INTERFACE, Screen, Tray, acquire, call
from schedule import Schedule, WARNING


class MiaoBreak:
    def __init__(self, bus):
        self.schedule = Schedule()
        self.window = None
        self.timer = self.preview_timer = self.lock_check = 0
        self.screen = Screen(bus)
        self.screen.on_change = self.screen_changed
        self.screen.watch_resume(self.resume_from_sleep)
        self.tray = Tray(ICON, self.command)
        self.schedule.screen_changed(self.screen.active())
        self.refresh()
        bus.register_object(APP_PATH, INTERFACE, self.receive, None, None)

    @property
    def title(self):
        if self.schedule.paused:
            return "已暂停提醒"
        if self.schedule.locked:
            return "屏幕已锁定"
        if self.schedule.phase == "warning":
            return "休息倒计时中"
        when = time.localtime(time.time() + self.schedule.remaining)
        return time.strftime("下次提醒  %H:%M", when)

    def close(self):
        if self.preview_timer:
            GLib.source_remove(self.preview_timer)
            self.preview_timer = 0
        if self.window:
            self.window.destroy()
            self.window = None

    def show(self, mode):
        self.close()
        self.window = Card(mode, self.title, self.command)
        self.window.show_all()
        if mode != "warning":
            self.window.present()
        if mode == "preview":
            self.preview_end = time.monotonic() + WARNING
            self.preview_timer = GLib.timeout_add(1000, self.update_preview)

    def update_preview(self):
        left = self.preview_end - time.monotonic()
        if left <= 0:
            self.preview_timer = 0
            self.close()
            return False
        self.window.update_warning(left)
        return True

    def refresh(self):
        if self.timer:
            GLib.source_remove(self.timer)
            self.timer = 0
        warning = self.schedule.phase == "warning"
        self.tray.update(self.title, self.schedule.paused, warning)
        if warning:
            if not self.window or self.window.mode != "warning":
                self.show("warning")
            self.window.update_warning(self.schedule.remaining)
        delay = self.schedule.next_tick_ms()
        if delay is not None:
            self.timer = GLib.timeout_add(delay, self.tick)

    def tick(self):
        self.timer = 0
        was_warning = self.schedule.phase == "warning"
        if self.schedule.tick():
            self.request_lock()
        elif not was_warning and self.schedule.phase == "warning" and self.screen.active():
            self.screen_changed(True)
        else:
            self.refresh()
        return False

    def screen_changed(self, locked):
        if self.lock_check:
            GLib.source_remove(self.lock_check)
            self.lock_check = 0
        if self.schedule.locked != locked:
            self.close()
            self.schedule.screen_changed(locked)
            self.refresh()

    def resume_from_sleep(self):
        self.close()
        self.schedule.screen_changed(self.screen.active())
        self.schedule.restart()
        self.refresh()

    def request_lock(self):
        self.close()
        self.schedule.restart()
        self.refresh()
        try:
            self.screen.lock()
        except (GLib.Error, RuntimeError) as exc:
            print(f"锁屏失败：{exc}", file=sys.stderr, flush=True)
            self.show("error")
        else:
            self.lock_check = GLib.timeout_add_seconds(3, self.verify_lock)

    def verify_lock(self):
        self.lock_check = 0
        if not self.schedule.locked:
            if self.screen.active():
                self.screen_changed(True)
            elif not self.window:
                self.show("error")
        return False

    def command(self, action):
        phase = self.schedule.phase
        if action == "quit":
            Gtk.main_quit()
        elif action == "toggle" or action in ("pause", "resume"):
            paused = not self.schedule.paused if action == "toggle" else action == "pause"
            if self.schedule.paused != paused:
                show_status = self.window and self.window.mode in ("waiting", "paused", "snoozed")
                self.close()
                self.schedule.pause(paused)
                self.refresh()
                if show_status:
                    self.show(self.schedule.phase)
        elif action == "break":
            self.schedule.remind()
            self.refresh()
        elif action == "snooze" and phase == "warning":
            self.close()
            self.schedule.snooze()
            self.refresh()
        elif (action == "lock" and phase == "warning") or action == "retry":
            self.request_lock()
        elif action == "close" and phase != "warning":
            self.close()
        elif action in ("show", "preview") and not self.schedule.locked:
            if phase == "warning":
                self.window.present()
            else:
                self.show("preview" if action == "preview" else phase)
        return self.title

    def receive(self, bus, sender, path, interface, method, params, invocation):
        action, = params.unpack()
        if action not in ACTIONS:
            invocation.return_dbus_error(APP_ID + ".Invalid", "未知命令")
            return
        result = self.command(action)
        invocation.return_value(GLib.Variant("(s)", (result,)))


ACTIONS = {
    "show": "打开状态窗口（默认）", "background": "在后台运行",
    "preview": "预览提醒，不触发锁屏", "break": "开始正式的锁屏倒计时",
    "status": "查询运行状态", "pause": "暂停提醒", "resume": "恢复提醒",
    "quit": "退出本次运行", "check": "检查桌面和锁屏接口，不锁屏",
}


def main():
    parser = argparse.ArgumentParser(prog="miaobreak", description="望远喵 · 每小时提醒远眺")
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
        screen.active()
        if not screen.service:
            print("没有检测到兼容的 ScreenSaver 锁屏服务。", file=sys.stderr)
            return 1
        print("桌面检查通过 · " + screen.service[0])
        return 0
    if not acquire(bus):
        reply, = call(bus, APP_ID, APP_PATH, APP_ID, "Command",
                      GLib.Variant("(s)", (action,)), timeout=8000)
        print("望远喵 · " + reply)
        return 0
    if action in ("status", "quit", "pause", "resume"):
        print("望远喵未运行")
        return 0 if action == "quit" else 1
    app = MiaoBreak(bus)
    GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, signal.SIGTERM, Gtk.main_quit)
    app.command(action)
    Gtk.main()
    bus.flush_sync(None)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except GLib.Error as error:
        sys.exit(f"望远喵无法连接桌面服务：{error.message}")
