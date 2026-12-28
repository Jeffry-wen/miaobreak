"""Desktop integration. A session bus name also enforces one running timer."""
import ctypes
import os

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gio, GLib, Gtk


APP_ID = "io.github.JeffryWen.MiaoBreak"
APP_PATH = "/io/github/JeffryWen/MiaoBreak"
INTERFACE = Gio.DBusNodeInfo.new_for_xml(f"""
<node><interface name="{APP_ID}">
  <method name="Command">
    <arg type="s" direction="in"/><arg type="s" direction="out"/>
  </method>
</interface></node>""").interfaces[0]


def call(bus, name, path, interface, method, args=None, timeout=3500):
    return bus.call_sync(name, path, interface, method, args, None,
                         Gio.DBusCallFlags.NONE, timeout, None).unpack()


def acquire(bus):
    # DBUS_NAME_FLAG_DO_NOT_QUEUE: a second launch must never become another timer.
    result, = call(bus, "org.freedesktop.DBus", "/org/freedesktop/DBus",
                   "org.freedesktop.DBus", "RequestName",
                   GLib.Variant("(su)", (APP_ID, 4)))
    return result == 1


def _x11_idle_for(seconds):
    """Query the X server's idle counter once, without subscribing to events."""
    # XWayland only sees a subset of input, so it cannot establish inactivity.
    if os.environ.get("XDG_SESSION_TYPE") != "x11":
        return None
    try:
        x11 = ctypes.CDLL("libX11.so.6")
        xss = ctypes.CDLL("libXss.so.1")
    except OSError:
        return None

    class Info(ctypes.Structure):
        _fields_ = [("window", ctypes.c_ulong), ("state", ctypes.c_int),
                    ("kind", ctypes.c_int), ("til_or_since", ctypes.c_ulong),
                    ("idle", ctypes.c_ulong), ("event_mask", ctypes.c_ulong)]

    ptr = ctypes.c_void_p
    x11.XOpenDisplay.argtypes, x11.XOpenDisplay.restype = [ctypes.c_char_p], ptr
    x11.XDefaultRootWindow.argtypes, x11.XDefaultRootWindow.restype = [ptr], ctypes.c_ulong
    x11.XCloseDisplay.argtypes = [ptr]
    xss.XScreenSaverQueryInfo.argtypes = [ptr, ctypes.c_ulong, ctypes.POINTER(Info)]
    display = x11.XOpenDisplay(None)
    if not display:
        return None
    try:
        info = Info()
        root = x11.XDefaultRootWindow(display)
        if xss.XScreenSaverQueryInfo(display, root, ctypes.byref(info)):
            return info.idle >= seconds * 1000
        return None
    finally:
        x11.XCloseDisplay(display)


class Screen:
    SERVICES = (
        ("org.gnome.ScreenSaver", "/org/gnome/ScreenSaver"),
        ("org.freedesktop.ScreenSaver", "/org/freedesktop/ScreenSaver"),
        ("org.freedesktop.ScreenSaver", "/ScreenSaver"),
    )

    def __init__(self, bus):
        self.bus = bus
        self.service = None
        self.subscription = None
        self.on_change = None

    def idle_for(self, seconds):
        """Only expose a yes/no decision. None means idle time is unavailable."""
        name = "org.gnome.Mutter.IdleMonitor"
        try:
            idle_ms, = call(self.bus, name, "/org/gnome/Mutter/IdleMonitor/Core",
                            name, "GetIdletime", timeout=500)
        except GLib.Error:
            return _x11_idle_for(seconds)
        return idle_ms >= seconds * 1000

    def active(self):
        for name, path in self.SERVICES:
            try:
                active, = call(self.bus, name, path, name, "GetActive")
            except GLib.Error:
                continue
            if self.service != (name, path):
                if self.subscription:
                    self.bus.signal_unsubscribe(self.subscription)
                self.service = (name, path)
                self.subscription = self.bus.signal_subscribe(
                    name, name, "ActiveChanged", path, None, Gio.DBusSignalFlags.NONE,
                    self._changed)
            return active
        self.service = None
        return False

    def _changed(self, bus, sender, path, interface, signal, params):
        if self.on_change:
            self.on_change(params.unpack()[0])

    def watch_sleep(self, on_sleep, on_resume):
        try:
            self.system = Gio.bus_get_sync(Gio.BusType.SYSTEM, None)
        except GLib.Error:
            return

        def prepare_sleep(bus, sender, path, interface, signal, params):
            callback = on_sleep if params.unpack()[0] else on_resume
            callback()

        self.system.signal_subscribe(
            "org.freedesktop.login1", "org.freedesktop.login1.Manager",
            "PrepareForSleep", "/org/freedesktop/login1", None,
            Gio.DBusSignalFlags.NONE, prepare_sleep)


class Tray:
    """Use the system AppIndicator library, including desktops without its GI file."""
    def __init__(self, icon, command):
        self.menu = Gtk.Menu()

        def item(label, action):
            entry = Gtk.MenuItem.new_with_label(label)
            entry.connect("activate", lambda *_: command(action))
            self.menu.append(entry)
            return entry

        self.heading = item("望远喵", "show")
        self.menu.append(Gtk.SeparatorMenuItem())
        self.focus = item("开始专注", "focus-toggle")
        item("专注记录…", "history")
        self.menu.append(Gtk.SeparatorMenuItem())
        self.start = item("现在休息…", "break")
        self.pause = item("暂停提醒", "toggle")
        item("提醒设置…", "settings")
        item("小猫图鉴…", "album")
        item("预览提醒", "preview")
        self.menu.append(Gtk.SeparatorMenuItem())
        item("退出望远喵", "quit")
        self.menu.show_all()

        for library in ("libayatana-appindicator3.so.1", "libappindicator3.so.1"):
            try:
                self.lib = ctypes.CDLL(library)
                break
            except OSError:
                continue
        else:
            return  # The application launcher and CLI work without an indicator.

        # Ubuntu includes the shared library even without gir1.2-ayatanaappindicator3.
        ptr, string, integer = ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int
        create = self.lib.app_indicator_new
        create.argtypes, create.restype = [string, string, integer], ptr
        self.indicator = create(b"miaobreak", os.fsencode(icon), 0)
        capsule = ctypes.pythonapi.PyCapsule_GetPointer
        capsule.argtypes, capsule.restype = [ctypes.py_object, string], ptr
        menu = self.lib.app_indicator_set_menu
        menu.argtypes, menu.restype = [ptr, ptr], None
        menu(self.indicator, capsule(self.menu.__gpointer__, None))
        status = self.lib.app_indicator_set_status
        status.argtypes, status.restype = [ptr, integer], None
        status(self.indicator, 1)

    def update(self, title, paused, resting):
        self.heading.set_label(title)
        self.pause.set_label("恢复提醒" if paused else "暂停提醒")
        self.start.set_sensitive(not resting)

    def update_focus(self, running, elapsed):
        label = "结束专注" if running else "开始专注"
        if running and elapsed >= 60:
            label += f" · {elapsed // 60} 分钟"
        self.focus.set_label(label)
