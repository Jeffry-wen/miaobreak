"""The only window, shared by status, countdown and the harmless preview."""
from math import ceil
from pathlib import Path

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gdk, Gtk

from schedule import WARNING

ASSETS = Path(__file__).resolve().parent / "assets"
ICON = ASSETS / "miaobreak.svg"


def style(widget, name):
    widget.get_style_context().add_class(name)
    return widget


def button(text, icon, callback):
    widget = Gtk.Button()
    row = Gtk.Box(spacing=7, halign=Gtk.Align.CENTER)
    image = Gtk.Image.new_from_icon_name(icon, Gtk.IconSize.BUTTON)
    image.set_pixel_size(16)
    row.add(image)
    if text:
        row.add(Gtk.Label(label=text))
    widget.add(row)
    widget.connect("clicked", lambda *_: callback())
    return widget


class Card(Gtk.Window):
    def __init__(self, mode, title, command):
        super().__init__(title="望远喵", name="miaobreak", decorated=False, resizable=False)
        self.mode = mode
        self.command = command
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
        if screen.is_composited() and screen.get_rgba_visual():
            self.set_visual(screen.get_rgba_visual())
            self.set_border_width(32)
            style(self.card, "rounded")
        self.add(self.card)
        hero = style(Gtk.Box(valign=Gtk.Align.START), "hero")
        self.card.add(hero)
        brand = style(Gtk.Label(label="望远喵", valign=Gtk.Align.START), "brand")
        brand.set_margin_start(21)
        brand.set_margin_top(18)
        hero.pack_start(brand, False, False, 0)
        if mode != "warning":
            close = style(button("", "window-close-symbolic", self.close_card), "close")
            close.set_tooltip_text("关闭窗口")
            close.set_valign(Gtk.Align.START)
            close.set_margin_end(15)
            close.set_margin_top(14)
            hero.pack_end(close, False, False, 0)

        body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, margin_start=28, margin_end=28)
        self.card.add(body)
        body.set_margin_top(16)
        self.headline = style(Gtk.Label(label=title), "title")
        body.add(self.headline)
        self.info = style(Gtk.Label(margin_top=5), "info")
        body.add(self.info)
        self.progress = Gtk.ProgressBar(margin_top=18)
        body.add(self.progress)

        row = Gtk.Box(spacing=12, homogeneous=True, margin_top=22)
        body.add(row)
        if mode in ("warning", "preview"):
            self.headline.set_text("喵，看看远处吧！")
            self.update_warning(WARNING)
            if mode == "preview":
                left = ("重新预览", "view-refresh-symbolic", "preview")
                right = ("结束预览", "emblem-ok-symbolic", "close")
            else:
                left = ("推迟 5 分钟", "alarm-symbolic", "snooze")
                right = ("立即锁屏", "system-lock-screen-symbolic", "lock")
        elif mode == "error":
            self.headline.set_text("这次没能锁屏")
            self.info.set_text("请手动锁屏，稍微放松一下眼睛吧。")
            self.progress.set_no_show_all(True)
            left = ("关闭", "window-close-symbolic", "close")
            right = ("重试锁屏", "system-lock-screen-symbolic", "retry")
        else:
            if mode == "paused":
                self.info.set_text("恢复提醒后，会重新计时一小时")
                left = ("恢复提醒", "media-playback-start-symbolic", "toggle")
            else:
                self.info.set_text(f"每小时提醒一次，倒计时 {WARNING} 秒后锁屏")
                left = ("暂停提醒", "media-playback-pause-symbolic", "toggle")
            self.progress.set_no_show_all(True)
            right = ("现在休息", "weather-clear-symbolic", "break")
        row.add(button(*left[:2], lambda: command(left[2])))
        row.add(style(button(*right[:2], lambda: command(right[2])), "primary"))
        self.set_focus(None)

    def update_warning(self, remaining):
        if self.mode == "preview":
            self.info.set_text(f"预览模式 · 剩余 {ceil(remaining)} 秒，本次不会锁屏")
        else:
            self.info.set_markup(
                f'给眼睛放个小假，<b><span foreground="#18745b">{ceil(remaining)}</span></b> 秒后自动锁屏')
        self.progress.set_fraction(max(0, min(1, remaining / WARNING)))

    def close_card(self, *_):
        self.command("snooze" if self.mode == "warning" else "close")
        return True

    def key_press(self, widget, event):
        if event.keyval == Gdk.KEY_Escape:
            return self.close_card()
        return False
