"""Compact desktop controls and a monitor-sized reminder, using native GTK widgets."""
from datetime import datetime
from math import ceil, sqrt
from pathlib import Path

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import Gdk, GdkPixbuf, GLib, Gtk

from focus import duration
from schedule import BREAK_SECONDS
from settings import DEFAULT_MINUTES, MAX_MINUTES, valid_interval
from surprise import ALBUM, PAGE_SIZE, Catalog

ASSETS = Path(__file__).resolve().parent / "assets"
ICON = ASSETS / "miaobreak.svg"
LARGE = ("resting", "preview", "gallery")
STATUS = ("waiting", "paused", "snoozed")
ROYAL_SCENES = ("royal-dusk", "royal-tide", "royal-dawn")


def scene_name(catalog, kitten):
    # Use the same backdrop in the album, reminder and replay, including extra pages.
    if kitten.key in catalog.rare:
        page = catalog.rare.index(kitten.key)
        return ROYAL_SCENES[page % len(ROYAL_SCENES)]
    return kitten.scene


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


def card_monitor(display):
    if display.get_n_monitors() == 1:
        return display.get_monitor(0)
    # On multiple screens GTK needs a point to choose the target monitor.
    # Used only for placement, never for idle detection or storage.
    _, x, y = display.get_default_seat().get_pointer().get_position()
    return display.get_monitor_at_point(x, y)


def reminder_size(monitor):
    # Scale area to four fifths, preserving the screen's aspect ratio.
    rect = monitor.get_geometry()
    area = monitor.get_workarea()
    return (min(round(rect.width * sqrt(.8)), area.width),
            min(round(rect.height * sqrt(.8)), area.height))


def artwork(kitten, height):
    from costumes import OUTFITS, render_kitten
    width = round(800 * height / 460)
    if kitten.png:
        from series_sync import decode_png
        return decode_png(kitten.png, width, height)
    if kitten.key in OUTFITS:
        return render_kitten(kitten.key, width, height)
    path = ASSETS if kitten.key == "kitten" else ASSETS / "cats"
    return GdkPixbuf.Pixbuf.new_from_file_at_scale(str(path / (kitten.key + ".svg")), width, height, True)


def portrait(kitten, height, pix=None):
    """Full-size cats and album miniatures share the same 800 × 460 canvas."""
    unit = height / 460
    if kitten is None:
        parcel = style(Gtk.Box(halign=Gtk.Align.CENTER, valign=Gtk.Align.CENTER), "parcel")
        parcel.set_size_request(round(800 * unit), height)
        return parcel, None
    frame = Gtk.Overlay(halign=Gtk.Align.CENTER, valign=Gtk.Align.CENTER)
    frame.add(Gtk.Image.new_from_pixbuf(pix or artwork(kitten, height)))
    eyes = style(Gtk.Box(halign=Gtk.Align.CENTER, valign=Gtk.Align.START,
                         margin_top=round(216 * unit)), "eyes")
    eyes.set_size_request(round(210 * unit), round(64 * unit))
    frame.add_overlay(eyes)
    return frame, eyes


class Card(Gtk.Window):
    def __init__(self, mode, title, command, focus=None, minutes=DEFAULT_MINUTES,
                 kitten=None, collection=None):
        super().__init__(title="望远喵", name="miaobreak", decorated=False, resizable=False)
        self.mode = mode
        self.command = command
        self.focus_log = focus
        self.minutes = minutes
        self.blink_timer = self.reveal_timer = 0
        self.kitten = kitten or ALBUM[0]
        self.collection = collection
        self.catalog = collection.catalog if collection else Catalog()
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_keep_above(True)
        self.set_focus_on_map(mode != "resting")
        self.set_skip_taskbar_hint(mode == "resting")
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
            monitor = card_monitor(self.get_display())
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
        elif mode == "album":
            self.album(kitten.key if kitten else collection.last)
        else:
            self.small_layout(title)
        if composed:
            self.set_visual(screen.get_rgba_visual())
            self.set_border_width(shadow)
            style(self.card, "rounded")
        self.set_focus(None)
        if mode == "album" and kitten:
            slot = self.catalog.album.index(self.catalog.cats[kitten.key]) % PAGE_SIZE
            self.grid.get_child_at(slot % 5, slot // 5).grab_focus()

    def px(self, size):
        return round(size * self.scale)

    def header(self):
        bar = Gtk.Box(valign=Gtk.Align.START)
        brand = style(Gtk.Label(label="望远喵", valign=Gtk.Align.START), "brand")
        brand.set_margin_start(self.px(32) if self.mode in LARGE else 21)
        brand.set_margin_top(self.px(25) if self.mode in LARGE else 18)
        bar.pack_start(brand, False, False, 0)
        if self.mode == "resting":
            self.focus_badge = style(Gtk.Label(valign=Gtk.Align.START), "focus-badge")
            self.focus_badge.set_no_show_all(True)
            self.focus_badge.set_margin_end(self.px(30))
            self.focus_badge.set_margin_top(self.px(22))
            bar.pack_end(self.focus_badge, False, False, 0)
        if self.mode != "resting":
            close = style(button("", "window-close-symbolic", self.close_card), "close")
            close.set_tooltip_text("返回图鉴" if self.mode == "gallery" else "关闭窗口")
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
            album = style(button("", "view-grid-symbolic", lambda: self.command("album")), "close")
            album.set_tooltip_text("小猫图鉴")
            album.get_accessible().set_name("小猫图鉴")
            album.set_valign(Gtk.Align.START)
            album.set_margin_end(8)
            album.set_margin_top(14)
            bar.pack_end(album, False, False, 0)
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
        #miaobreak .large .brand {{ font-size:{px(23)}px; padding-left:{px(48)}px;
          background-size:{px(26)}px {px(26)}px; }}
        #miaobreak .large .title {{ font-size:{px(43)}px; }}
        #miaobreak .large .name-tag {{ font-size:{px(17)}px; padding:{px(4)}px {px(17)}px; }}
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
        style(scene, scene_name(self.catalog, self.kitten))
        scene_h = (min(round(height * .68), round(width * .535)) if self.mode == "gallery"
                   else round(min(width, height) * .52))
        scene.set_size_request(width, scene_h)
        self.card.add(hero)
        hero.add(scene)
        self.stage = Gtk.Stack(halign=Gtk.Align.CENTER)
        pix = artwork(self.kitten, scene_h)
        self.opening = None
        self.animate = self.get_settings().get_property("gtk-enable-animations")
        if self.animate:
            try:
                from opening import Opening, REVEAL
                self.opening = Opening(pix, scene_h)
                self.caption_delay = REVEAL
                self.stage.add_named(self.opening, "parcel")
            except ImportError:
                # Older installations without PyGObject's Cairo bridge.
                self.caption_delay = 440
                self.stage.set_transition_type(Gtk.StackTransitionType.CROSSFADE)
                self.stage.set_transition_duration(260)
                self.stage.add_named(portrait(None, scene_h)[0], "parcel")
        kitten, self.eyes = portrait(self.kitten, scene_h, pix)
        self.stage.add_named(kitten, "cat")
        scene.add(self.stage)
        hero.add_overlay(self.header())

        body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, halign=Gtk.Align.CENTER,
                       valign=Gtk.Align.CENTER)
        self.card.pack_start(body, True, True, 0)
        self.tag = style(Gtk.Label(label="休息盲盒", halign=Gtk.Align.CENTER), "name-tag")
        if self.kitten.key in self.catalog.rare:
            style(self.tag, "secret")
        body.add(self.tag)
        self.headline = style(Gtk.Label(label="猜猜谁来啦？", margin_top=px(3)), "title")
        body.add(self.headline)
        self.connect("destroy", self.stop_animation)
        self.play_animation()
        if self.mode == "gallery":
            self.gallery_footer(body)
            return
        steps = Gtk.Box(spacing=px(30), halign=Gtk.Align.CENTER, margin_top=px(14))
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
                           margin_top=px(22))
        controls.set_size_request(px(576), -1)
        body.add(controls)
        self.info = style(Gtk.Label(), "info")
        controls.add(self.info)
        self.progress = Gtk.ProgressBar(margin_top=px(13))
        controls.add(self.progress)
        self.update_break(BREAK_SECONDS)
        if self.mode == "preview":
            self.actions(controls, ("再抽一只", "view-refresh-symbolic", "preview"),
                         ("结束预览", "emblem-ok-symbolic", "close"))
        else:
            self.actions(controls, ("推迟 5 分钟", "alarm-symbolic", "snooze"),
                         ("休息好了", "emblem-ok-symbolic", "close"))

    def gallery_footer(self, body):
        stamp = self.collection.obtained[self.kitten.key]
        first = datetime.fromtimestamp(stamp).strftime("初遇于 %Y-%m-%d %H:%M:%S") if stamp else "旧版已收集"
        series = self.catalog.titles[self.catalog.album.index(self.kitten) // PAGE_SIZE]
        self.info = style(Gtk.Label(label=f"{series}   ·   {first}", margin_top=self.px(5)), "info")
        body.add(self.info)
        controls = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, halign=Gtk.Align.CENTER)
        body.add(controls)
        if self.animate:
            controls.set_size_request(self.px(540), -1)
            self.actions(controls, ("返回图鉴", "go-previous-symbolic", "close"),
                         ("重播动效", "view-refresh-symbolic", "replay"))
        else:
            back = button("返回图鉴", "go-previous-symbolic", self.close_card, self.px(24))
            back.set_size_request(self.px(260), -1)
            back.set_margin_top(self.px(24))
            controls.add(style(back, "primary"))

    def play_animation(self):
        self.stop_animation()
        if not self.animate:
            self.reveal()
            return
        self.tag.set_text("休息盲盒")
        self.headline.set_text("猜猜谁来啦？")
        self.eyes.set_opacity(1)
        self.stage.set_visible_child_name("parcel")
        if self.opening:
            self.opening.start()
        self.reveal_timer = GLib.timeout_add(self.caption_delay, self.reveal)
        self.blink_timer = GLib.timeout_add(2600, self.blink)

    def reveal(self):
        self.reveal_timer = 0
        if not self.opening:
            self.stage.set_visible_child_name("cat")
        if self.kitten.key in self.catalog.rare:
            prefix = "✦ 隐藏款"
        else:
            prefix = f"No. {self.catalog.album.index(self.kitten) + 1:02}"
        self.tag.set_text(f"{prefix}   ·   {self.kitten.name}")
        self.headline.set_text(self.kitten.greeting)
        return False

    def blink(self):
        closed = self.eyes.get_opacity() > .5
        self.eyes.set_opacity(0 if closed else 1)
        self.blink_timer = GLib.timeout_add(150 if closed else 3250, self.blink)
        return False

    def stop_animation(self, *_):
        if self.opening:
            self.opening.stop()
        if self.reveal_timer:
            GLib.source_remove(self.reveal_timer)
            self.reveal_timer = 0
        if self.blink_timer:
            GLib.source_remove(self.blink_timer)
            self.blink_timer = 0

    def update_break(self, remaining):
        seconds = ceil(remaining)
        if self.mode == "preview":
            self.info.set_text(f"试抽预览 · {seconds} 秒后自动关闭")
        else:
            self.info.set_markup(
                f'休息中 · <b><span foreground="#18745b">{seconds}</span></b> 秒后自动关闭')
            active = self.focus_log and self.focus_log.running
            self.focus_badge.set_visible(bool(active))
            if active:
                self.focus_badge.set_text("本次专注  " + duration(self.focus_log.elapsed))
        self.progress.set_fraction(max(0, min(1, remaining / BREAK_SECONDS)))

    def album(self, selected):
        header = self.header()
        header.set_center_widget(style(Gtk.Label(label="小猫图鉴", margin_top=30), "title"))
        self.card.add(header)
        body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, margin_start=24, margin_end=24)
        self.card.add(body)
        self.album_info = style(Gtk.Label(margin_top=3), "info")
        body.add(self.album_info)
        self.version_info = style(Gtk.Label(margin_top=3), "version")
        body.add(self.version_info)
        row = Gtk.Box(halign=Gtk.Align.CENTER, spacing=18, margin_top=18)
        self.previous = style(Gtk.Button(label="上一页"), "pager")
        self.next_page = style(Gtk.Button(label="下一页"), "pager")
        self.previous.connect("clicked", lambda *_: self.turn_page(self.page - 1))
        self.next_page.connect("clicked", lambda *_: self.turn_page(self.page + 1))
        self.page_label = style(Gtk.Label(width_chars=20), "page-title")
        for widget in (self.previous, self.page_label, self.next_page):
            row.add(widget)
        body.add(row)
        self.grid = Gtk.Grid(column_spacing=12, row_spacing=15, margin_top=22,
                             column_homogeneous=True, row_homogeneous=True)
        body.add(self.grid)
        area = card_monitor(self.get_display()).get_workarea()
        self.thumb_h = max(60, min(92, int((area.width-160)/5*460/800), (area.height-465)//2))
        self.turn_page(next(i for i,c in enumerate(self.catalog.album) if c.key == selected) // PAGE_SIZE)
        controls = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, halign=Gtk.Align.CENTER)
        row = Gtk.Box(homogeneous=True, spacing=12, margin_top=20)
        row.set_size_request(522, -1)
        body.add(controls)
        controls.add(row)
        row.add(button("返回", "go-previous-symbolic", lambda: self.command("show")))
        row.add(button("试抽一只", "face-smile-symbolic", lambda: self.command("preview")))
        self.sync_button = button("更新盲盒", "view-refresh-symbolic",
                                  lambda: self.command("update-series"))
        self.sync_button.set_tooltip_text("更新盲盒系列，同时检查望远喵的最新正式版")
        row.add(style(self.sync_button, "primary"))
        self.sync_status(False, "", "")

    def sync_status(self, busy, message, version):
        self.sync_button.set_sensitive(not busy)
        self.version_info.set_text(version)
        subtitle = message or "点击已遇见的小猫，重温初遇动效"
        self.album_info.set_text(
            f"已遇见 {len(self.collection.seen)} / {len(self.catalog.album)} 只  ·  {subtitle}")

    def turn_page(self, page):
        if not 0 <= page < len(self.catalog.titles):
            return
        self.page = page
        self.page_label.set_text(f"{self.catalog.titles[page]}   ·   {page+1} / {len(self.catalog.titles)}")
        self.previous.set_sensitive(page > 0)
        self.next_page.set_sensitive(page+1 < len(self.catalog.titles))
        for tile in self.grid.get_children():
            tile.destroy()
        start = page * PAGE_SIZE
        for i, cat in enumerate(self.catalog.album[start:start+PAGE_SIZE]):
            known = cat.key in self.collection.seen
            special = cat.key in self.catalog.rare
            tile = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
            scene = style(Gtk.Box(orientation=Gtk.Orientation.VERTICAL), "scene")
            if special:
                style(tile, "royal-tile")
            if special and not known:
                style(scene, "royal-box")
                scene.set_size_request(round(800 * self.thumb_h / 460), self.thumb_h)
            else:
                style(scene, scene_name(self.catalog, cat) if known else "unseen")
                scene.add(portrait(cat if known else None, self.thumb_h)[0])
            tile.add(scene)
            name = cat.name if known else "隐藏款" if special else "未遇见"
            caption = f"✦  {name}  ✦" if special else f"{start+i+1:02}  {name}"
            tile.add(style(Gtk.Label(label=caption), "collected" if known else "info"))
            stamp = self.collection.obtained.get(cat.key)
            date = "旧版已收集" if known else "等待相遇" if special else ""
            if stamp:
                date = datetime.fromtimestamp(stamp).strftime("%Y-%m-%d %H:%M:%S")
            tile.add(style(Gtk.Label(label=date), "first-met"))
            if known:
                open_card = style(Gtk.Button(), "album-tile")
                open_card.add(tile)
                open_card.get_accessible().set_name(f"重温{cat.name}，{date}")
                open_card.set_tooltip_text(f"查看{cat.name}的壁纸和动效")
                open_card.connect("clicked", lambda _, key=cat.key: self.command("gallery", key))
                tile = open_card
            self.grid.attach(tile, i % 5, i // 5, 1, 1)
        self.grid.show_all()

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
        if self.mode == "history":
            self.history(body)
        elif self.mode == "settings":
            self.settings_panel(body)
        else:
            if self.mode == "paused":
                self.info.set_text(f"恢复提醒后，重新计时 {self.minutes} 分钟")
                left = ("恢复提醒", "media-playback-start-symbolic", "toggle")
            else:
                self.info.set_text(f"每 {self.minutes} 分钟休息 {BREAK_SECONDS} 秒，整段空闲就跳过")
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
            self.note.set_text(f"过去 {value} 分钟没有键鼠操作，就跳过本次提醒")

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
        self.command("close")
        return True

    def key_press(self, widget, event):
        if self.mode == "album":
            if event.keyval in (Gdk.KEY_Return, Gdk.KEY_KP_Enter) and isinstance(self.get_focus(), Gtk.Button):
                self.get_focus().clicked()
                return True
            if event.keyval in (Gdk.KEY_Left, Gdk.KEY_Page_Up):
                self.turn_page(self.page - 1)
                return True
            if event.keyval in (Gdk.KEY_Right, Gdk.KEY_Page_Down):
                self.turn_page(self.page + 1)
                return True
        if event.keyval == Gdk.KEY_Escape:
            return self.close_card()
        return False
