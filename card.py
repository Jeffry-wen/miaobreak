"""Compact desktop controls and a monitor-sized reminder, using native GTK widgets."""
from datetime import datetime
from math import ceil, sqrt
from pathlib import Path

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GLib, Gtk

from focus import duration
from schedule import WARNING
from settings import DEFAULT_MINUTES, MAX_MINUTES, valid_interval

ASSETS = Path(__file__).resolve().parent / "assets"
ICON = ASSETS / "miaobreak.svg"
LARGE = ("warning", "preview")
STATUS = ("waiting", "paused", "snoozed")


def style(widget, name):
    widget.get_style_context().add_class(name)
    return widget


def button(text, icon, callback, size=16):
    widget = Gtk.Button()
    row = Gtk.Box(spacing=7, halign=Gtk.Align.CENTER)
    image = Gtk.Image.new_from_icon_name(icon, Gtk.IconSize.BUTTON)
    image.set_pixel_size(size)
    row.add(image)
    if text:
        row.add(Gtk.Label(label=text))
    widget.add(row)
    widget.connect("clicked", lambda *_: callback())
    return widget


def reminder_size(monitor):
    # Scale area to four fifths, preserving the screen's aspect ratio.
    rect = monitor.get_geometry()
    area = monitor.get_workarea()
    return (min(round(rect.width * sqrt(.8)), area.width),
            min(round(rect.height * sqrt(.8)), area.height))


class Card(Gtk.Window):
    def __init__(self, mode, title, command, focus=None, minutes=DEFAULT_MINUTES):
        super().__init__(title="望远喵", name="miaobreak", decorated=False, resizable=False)
        self.mode = mode
        self.command = command
        self.focus_log = focus
        self.minutes = minutes
        self.blink_timer = 0
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_keep_above(True)
        self.set_focus_on_map(mode != "warning")
        self.set_skip_taskbar_hint(mode == "warning")
        self.set_icon_from_file(str(ICON))
        self.connect("delete-event", self.close_card)
        self.connect("key-press-event", self.key_press)

        sheet = Gtk.CssProvider()
        sheet.load_from_path(str(ASSETS / "style.css"))
        screen = self.get_screen()
        Gtk.StyleContext.add_provider_for_screen(screen, sheet, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.connect("destroy", lambda *_: Gtk.StyleContext.remove_provider_for_screen(screen, sheet))

        self.card = style(Gtk.Box(orientation=Gtk.Orientation.VERTICAL), "card")
        self.add(self.card)
        self.scale = 1
        composed = screen.is_composited() and screen.get_rgba_visual() is not None
        shadow = 32 if composed else 0
        if mode in LARGE:
            display = self.get_display()
            pointer = display.get_default_seat().get_pointer()
            _, x, y = pointer.get_position()
            monitor = display.get_monitor_at_point(x, y)
            w, h = reminder_size(monitor)
            self.scale = min(w / 1060, h / 900)
            area = monitor.get_workarea()
            shadow = min(shadow, (area.width - w) // 2, (area.height - h) // 2)
            self.set_position(Gtk.WindowPosition.NONE)
            self.move(area.x + (area.width - w) // 2 - shadow,
                      area.y + (area.height - h) // 2 - shadow)
            self.card.set_size_request(w, h)
            style(self.card, "large")
            self.large_layout(w, h)
        else:
            self.small_layout(title)
        if composed:
            self.set_visual(screen.get_rgba_visual())
            self.set_border_width(shadow)
            style(self.card, "rounded")
        self.set_focus(None)

    def px(self, size):
        return round(size * self.scale)

    def header(self):
        bar = Gtk.Box(valign=Gtk.Align.START)
        brand = style(Gtk.Label(label="望远喵", valign=Gtk.Align.START), "brand")
        brand.set_margin_start(self.px(32) if self.mode in LARGE else 21)
        brand.set_margin_top(self.px(25) if self.mode in LARGE else 18)
        bar.pack_start(brand, False, False, 0)
        if self.mode == "warning":
            self.focus_badge = style(Gtk.Label(valign=Gtk.Align.START), "focus-badge")
            self.focus_badge.set_no_show_all(True)
            self.focus_badge.set_margin_end(self.px(30))
            self.focus_badge.set_margin_top(self.px(22))
            bar.pack_end(self.focus_badge, False, False, 0)
        if self.mode != "warning":
            close = style(button("", "window-close-symbolic", self.close_card), "close")
            close.set_tooltip_text("关闭窗口")
            close.set_valign(Gtk.Align.START)
            close.set_margin_end(15)
            close.set_margin_top(14)
            bar.pack_end(close, False, False, 0)
        if self.mode in STATUS:
            gear = style(button("", "preferences-system-symbolic",
                                lambda: self.command("settings")), "close")
            gear.set_tooltip_text("提醒设置")
            gear.get_accessible().set_name("提醒设置")
            gear.set_valign(Gtk.Align.START)
            gear.set_margin_end(8)
            gear.set_margin_top(14)
            bar.pack_end(gear, False, False, 0)
        return bar

    def actions(self, parent, left, right):
        row = Gtk.Box(spacing=self.px(18) if self.mode in LARGE else 12, homogeneous=True,
                      margin_top=self.px(24) if self.mode in LARGE else 20)
        parent.add(row)
        icon_size = self.px(24) if self.mode in LARGE else 16
        row.add(button(*left[:2], lambda: self.command(left[2]), icon_size))
        row.add(style(button(*right[:2], lambda: self.command(right[2]), icon_size), "primary"))

    def large_layout(self, width, height):
        px = self.px
        sizes = Gtk.CssProvider()
        sizes.load_from_data(f"""
        #miaobreak .large .brand {{ font-size:{px(23)}px; padding-left:{px(34)}px;
          background-size:{px(26)}px {px(26)}px; }}
        #miaobreak .large .title {{ font-size:{px(48)}px; }}
        #miaobreak .large .step {{ font-size:{px(26)}px; }}
        #miaobreak .large .info {{ font-size:{px(21)}px; }}
        #miaobreak .large .focus-badge {{ font-size:{px(18)}px; }}
        #miaobreak .large button:not(.close) {{
          min-height:{px(64)}px; border-radius:{px(21)}px; }}
        #miaobreak .large button * {{ font-size:{px(22)}px; }}
        #miaobreak .large trough, #miaobreak .large progress {{ min-height:{px(8)}px; }}
        """.encode())
        screen = self.get_screen()
        Gtk.StyleContext.add_provider_for_screen(screen, sizes, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION + 1)
        self.connect("destroy", lambda *_: Gtk.StyleContext.remove_provider_for_screen(screen, sizes))

        hero = Gtk.Overlay()
        scene = style(Gtk.Box(orientation=Gtk.Orientation.VERTICAL), "scene")
        scene_h = min(round(height * .52), round(width * .52))
        scene.set_size_request(width, scene_h)
        self.card.add(hero)
        hero.add(scene)
        unit = scene_h / 460
        kitten = style(Gtk.Box(halign=Gtk.Align.CENTER, valign=Gtk.Align.END,
                               orientation=Gtk.Orientation.VERTICAL), "kitten")
        kitten.set_size_request(round(800 * unit), scene_h)
        self.eyes = style(Gtk.Box(halign=Gtk.Align.CENTER, margin_top=round(216 * unit)), "eyes")
        self.eyes.set_size_request(round(210 * unit), round(64 * unit))
        kitten.add(self.eyes)
        scene.add(kitten)
        hero.add_overlay(self.header())
        if self.get_settings().get_property("gtk-enable-animations"):
            self.blink_timer = GLib.timeout_add(2600, self.blink)
            self.connect("destroy", self.end_blinks)

        body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, halign=Gtk.Align.CENTER,
                       valign=Gtk.Align.CENTER)
        self.card.pack_start(body, True, True, 0)
        body.add(style(Gtk.Label(label="喵～该休息一下啦！"), "title"))
        steps = Gtk.Box(spacing=px(30), halign=Gtk.Align.CENTER, margin_top=px(22))
        body.add(steps)
        for icon, title in (("look", "看看远处"), ("stretch", "起身动一动"), ("water", "喝杯水")):
            if steps.get_children():
                divider = style(Gtk.Box(valign=Gtk.Align.CENTER), "divider")
                divider.set_size_request(2, px(26))
                steps.add(divider)
            step = Gtk.Box(spacing=px(12))
            badge = style(style(Gtk.Box(), "badge"), icon)
            badge.set_size_request(px(58), px(58))
            step.add(badge)
            step.add(style(Gtk.Label(label=title), "step"))
            steps.add(step)
        controls = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, halign=Gtk.Align.CENTER,
                           margin_top=px(32))
        controls.set_size_request(px(576), -1)
        body.add(controls)
        self.info = style(Gtk.Label(), "info")
        controls.add(self.info)
        self.progress = Gtk.ProgressBar(margin_top=px(13))
        controls.add(self.progress)
        self.update_warning(WARNING)
        if self.mode == "preview":
            self.actions(controls, ("重新预览", "view-refresh-symbolic", "preview"),
                         ("结束预览", "emblem-ok-symbolic", "close"))
        else:
            self.actions(controls, ("推迟 5 分钟", "alarm-symbolic", "snooze"),
                         ("立即锁屏", "system-lock-screen-symbolic", "lock"))

    def blink(self):
        closed = self.eyes.get_opacity() > .5
        self.eyes.set_opacity(0 if closed else 1)
        self.blink_timer = GLib.timeout_add(150 if closed else 3250, self.blink)
        return False

    def end_blinks(self, *_):
        if self.blink_timer:
            GLib.source_remove(self.blink_timer)
            self.blink_timer = 0

    def update_warning(self, remaining):
        seconds = ceil(remaining)
        if self.mode == "preview":
            self.info.set_text(f"预览还剩 {seconds} 秒 · 本次不会锁屏")
        else:
            self.info.set_markup(f'<b><span foreground="#18745b">{seconds}</span></b> 秒后自动锁屏')
            active = self.focus_log and self.focus_log.running
            self.focus_badge.set_visible(bool(active))
            if active:
                self.focus_badge.set_text("本次专注  " + duration(self.focus_log.elapsed))
        self.progress.set_fraction(max(0, min(1, remaining / WARNING)))

    def small_layout(self, title):
        hero = style(self.header(), "hero")
        self.card.add(hero)
        body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, margin_start=28, margin_end=28,
                       margin_top=14)
        self.card.add(body)
        self.headline = style(Gtk.Label(label=title), "title")
        body.add(self.headline)
        self.info = style(Gtk.Label(margin_top=4), "info")
        body.add(self.info)
        if self.mode == "error":
            self.headline.set_text("这次没能锁屏")
            self.info.set_text("请手动锁屏，稍微放松一下眼睛吧。")
            self.actions(body, ("关闭", "window-close-symbolic", "close"),
                         ("重试锁屏", "system-lock-screen-symbolic", "retry"))
        elif self.mode == "history":
            self.history(body)
        elif self.mode == "settings":
            self.settings_panel(body)
        else:
            if self.mode == "paused":
                self.info.set_text(f"恢复提醒后，重新计时 {self.minutes} 分钟")
                left = ("恢复提醒", "media-playback-start-symbolic", "toggle")
            else:
                self.info.set_text(f"每 {self.minutes} 分钟提醒一次，倒计时 {WARNING} 秒后锁屏")
                left = ("暂停提醒", "media-playback-pause-symbolic", "toggle")
            if self.focus_log.running:
                self.info.set_text("我陪你一起专注，慢慢来喵～")
            self.focus_panel(body)
            self.actions(body, left, ("现在休息", "weather-clear-symbolic", "break"))

    def settings_panel(self, body):
        self.headline.set_text("提醒间隔")
        self.info.set_text("选一个常用间隔，或直接输入分钟数")
        editor = style(Gtk.Box(orientation=Gtk.Orientation.VERTICAL, margin_top=18,
                               spacing=12), "panel")
        body.add(editor)
        row = Gtk.Box(spacing=14, halign=Gtk.Align.CENTER)
        editor.add(row)
        self.entry = style(Gtk.Entry(width_chars=4, max_width_chars=4, xalign=.5), "minutes")
        self.entry.set_input_purpose(Gtk.InputPurpose.DIGITS)
        self.entry.get_accessible().set_name("提醒间隔（分钟）")
        self.entry.connect("activate", lambda *_: self.command("save-settings"))
        row.add(style(button("", "list-remove-symbolic", lambda: self.adjust(-1)), "adjust"))
        row.add(self.entry)
        row.add(style(Gtk.Label(label="分钟"), "unit"))
        row.add(style(button("", "list-add-symbolic", lambda: self.adjust(1)), "adjust"))

        presets = Gtk.Box(homogeneous=True, spacing=8)
        editor.add(presets)
        self.presets = {}
        for value in (20, 30, 45, DEFAULT_MINUTES):
            preset = style(Gtk.Button(label=f"{value} 分钟"), "preset")
            preset.connect("clicked", lambda _, n=value: self.entry.set_text(str(n)))
            presets.add(preset)
            self.presets[value] = preset
        self.note = style(Gtk.Label(margin_top=14), "total")
        body.add(self.note)
        self.entry.connect("changed", self.interval_changed)
        self.entry.set_text(str(self.minutes))
        self.actions(body, ("取消", "go-previous-symbolic", "show"),
                     ("保存设置", "emblem-ok-symbolic", "save-settings"))

    def read_minutes(self):
        text = self.entry.get_text().strip()
        if text.isdecimal() and len(text) <= 4 and valid_interval(int(text)):
            return int(text)
        self.settings_error(f"请输入 1 到 {MAX_MINUTES} 之间的整数")
        return None

    def settings_error(self, message):
        style(self.note, "invalid")
        self.note.set_text(message)

    def interval_changed(self, entry):
        value = self.read_minutes()
        for minutes, preset in self.presets.items():
            if minutes == value:
                style(preset, "selected")
            else:
                preset.get_style_context().remove_class("selected")
        if value:
            self.note.get_style_context().remove_class("invalid")
            self.note.set_text("更改间隔后重新计时，专注不受影响")

    def adjust(self, change):
        value = self.read_minutes() or self.minutes
        self.entry.set_text(str(min(MAX_MINUTES, max(1, value + change))))

    def focus_panel(self, body):
        panel = style(Gtk.Box(orientation=Gtk.Orientation.VERTICAL, margin_top=18), "panel")
        body.add(panel)
        top = Gtk.Box(spacing=6)
        panel.add(top)
        self.clock = style(Gtk.Label(), "clock")
        top.pack_start(self.clock, False, False, 0)
        running = self.focus_log.running
        action = "focus-stop" if running else "focus-start"
        control = button("结束专注" if running else "开始专注",
                         "media-playback-stop-symbolic" if running else "media-playback-start-symbolic",
                         lambda: self.command(action))
        top.pack_end(style(control, "finish" if running else "begin"), False, False, 0)
        bottom = Gtk.Box(margin_top=6)
        panel.add(bottom)
        self.today = style(Gtk.Label(), "total")
        bottom.pack_start(self.today, False, False, 0)
        records = button("专注记录", "document-open-recent-symbolic", lambda: self.command("history"), 14)
        bottom.pack_end(style(records, "records"), False, False, 0)
        self.update_focus()

    def update_focus(self):
        if self.mode == "history":
            self.info.set_text(self.focus_log.summary())
        elif self.mode in STATUS:
            self.clock.set_text(duration(self.focus_log.elapsed))
            self.today.set_text("今日专注  " + duration(self.focus_log.today()))

    def history(self, body):
        self.headline.set_text("专注记录")
        self.update_focus()
        entries = self.focus_log.history()
        if entries:
            scroll = Gtk.ScrolledWindow(margin_top=12, min_content_height=174)
            scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
            body.add(scroll)
            rows = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
            scroll.add(rows)
            for stamp, seconds in entries:
                row = style(Gtk.Box(), "session")
                date = datetime.fromtimestamp(stamp).strftime("%Y-%m-%d    %H:%M")
                row.pack_start(Gtk.Label(label=date), False, False, 0)
                row.pack_end(style(Gtk.Label(label=duration(seconds)), "time"), False, False, 0)
                rows.add(row)
        else:
            body.add(style(Gtk.Label(label="结束专注后，记录会出现在这里。", margin_top=30,
                                     margin_bottom=16), "info"))
        back = button("返回", "go-previous-symbolic", lambda: self.command("show"))
        back.set_margin_top(14)
        body.add(back)

    def close_card(self, *_):
        self.command("snooze" if self.mode == "warning" else "close")
        return True

    def key_press(self, widget, event):
        if event.keyval == Gdk.KEY_Escape:
            return self.close_card()
        return False
