# MiaoBreak · Jeffry＆Lumos
"""A short, frame-clock driven opening, in the same 800 × 460 space as the portraits."""
from math import cos, pi, sin
from pathlib import Path

import gi
gi.require_foreign("cairo")
import cairo
from gi.repository import Gdk, GdkPixbuf, Gtk

ASSETS = Path(__file__).resolve().parent / "assets"
DURATION = 1500
REVEAL = 760


def progress(t, start, end):
    return min(1., max(0., (t - start) / (end - start)))


def ease(t, start, end):
    u = progress(t, start, end)
    return u * u * (3 - 2*u)


def surface(pix):
    return Gdk.cairo_surface_create_from_pixbuf(pix, 1, None)


def image(cr, art, alpha=1., width=800, height=460):
    cr.save()
    cr.scale(width / art.get_width(), height / art.get_height())
    cr.set_source_surface(art)
    cr.paint_with_alpha(alpha)
    cr.restore()


def glint(cr, x, y, size, angle, alpha):
    cr.save()
    cr.translate(x, y)
    cr.rotate(angle)
    cr.scale(size, size)
    cr.move_to(0, -1)
    for _ in range(4):
        cr.curve_to(.08, -.25, .25, -.08, 1, 0)
        cr.rotate(pi/2)
    cr.close_path()
    cr.set_source_rgba(1, .85, .38, alpha)
    cr.fill_preserve()
    cr.set_source_rgba(1, 1, .91, alpha)
    cr.set_line_width(.15)
    cr.stroke()
    cr.restore()


def sparks(cr, t):
    # Fixed, staggered paths leave the face clear as the kitten rises.
    colors = ((1, .63, .47), (.48, .91, .79), (1, .86, .34), (1, .99, .83))
    for i in range(18):
        side = 1 if i % 2 else -1
        u = progress(t, 475 + i*9, 1190 + (i % 5)*76)
        if not 0 < u < 1:
            continue
        alpha = ease(u, 0, .12) * (1 - ease(u, .57, 1))
        distance = 1 - (1-u)**2
        x = 400 + side * (65 + distance * (136 + i*47 % 172))
        y = 223 - (218 + i*71 % 352)*u + 376*u*u
        if i % 3 == 0:
            glint(cr, x, y, (13 + i%7) * (.48 + .52*alpha), side*(u-.3), alpha)
        else:
            cr.save()
            cr.translate(x, y)
            cr.rotate(i + side*5.7*u)
            cr.set_source_rgba(*colors[i%4], alpha)
            cr.set_line_cap(cairo.LINE_CAP_ROUND)
            cr.set_line_width(7)
            cr.move_to(0, -6)
            cr.line_to(0, 6)
            cr.stroke()
            cr.restore()


class Opening(Gtk.DrawingArea):
    """Draw just the moving foreground. Stop requesting frames once it settles."""
    def __init__(self, portrait, height):
        super().__init__(halign=Gtk.Align.CENTER, valign=Gtk.Align.CENTER)
        self.set_size_request(portrait.get_width(), height)
        self.portrait = portrait
        self.height = height
        self.frame = 0
        self.elapsed = 0
        self.layers = None
        self.connect("draw", self.paint)

    def start(self):
        self.stop()

        def layer(name, h):
            return surface(GdkPixbuf.Pixbuf.new_from_file_at_scale(
                str(ASSETS / (name + ".svg")), -1, h, True))
        self.layers = (surface(self.portrait), layer("cats/parcel-base", self.height),
                       layer("cats/parcel-lid", self.height),
                       layer("eyes", round(self.height * 64 / 460)))
        self.elapsed = 0
        self.first_frame = None
        self.frame = self.add_tick_callback(self.advance)
        self.queue_draw()

    def stop(self):
        if self.frame:
            self.remove_tick_callback(self.frame)
            self.frame = 0
        self.layers = None

    def advance(self, widget, clock):
        now = clock.get_frame_time()
        if self.first_frame is None:
            self.first_frame = now
        self.elapsed = (now - self.first_frame) / 1000
        if self.elapsed >= DURATION:
            self.frame = 0
            self.get_parent().set_visible_child_name("cat")
            self.layers = None
            return False
        self.queue_draw()
        return True

    def paint(self, widget, cr):
        if not self.layers:
            return False
        cat, base, lid, eyes = self.layers
        t = self.elapsed
        cr.scale(self.get_allocated_width()/800, self.get_allocated_height()/460)
        glow = ease(t, 340, 605) * (1 - ease(t, 605, 1150))
        if glow:
            light = cairo.RadialGradient(400, 200, 12, 400, 200, 334)
            light.add_color_stop_rgba(0, 1, 1, .85, glow)
            light.add_color_stop_rgba(.48, 1, .89, .54, glow*.86)
            light.add_color_stop_rgba(1, 1, .86, .51, 0)
            cr.set_source(light)
            cr.paint()

        # Fixed ground and contact shadow, independent of the rocking parcel.
        floor = 1 - ease(t, 770, 1110)
        if floor:
            cr.move_to(0, 460)
            cr.curve_to(106, 363, 694, 363, 800, 460)
            cr.close_path()
            cr.set_source_rgba(1, .992, .969, floor)
            cr.fill()
            cr.save()
            cr.translate(400, 416)
            cr.scale(189, 16)
            cr.arc(0, 0, 1, 0, 2*pi)
            cr.set_source_rgba(.86, .92, .84, floor)
            cr.fill()
            cr.restore()

        # Keep the lower paws and props behind the dropping front of the box.
        drop = 285 * progress(t, 680, 1120)**2
        if t > 565:
            left = 1 - progress(t, 565, 1250)
            offset = left**2 * (2.65*left - 1.65)
            zoom = 1 - .44*offset
            cr.save()
            cr.rectangle(0, 0, 800, 405 + drop)
            cr.clip()
            cr.translate(400, 230 + 150*offset)
            cr.scale(zoom, zoom)
            cr.translate(-400, -230)
            image(cr, cat, ease(t, 565, 680))
            cr.translate(295, 216)
            image(cr, eyes, ease(t, 736, 830), 210, 64)
            cr.restore()

        if t < 1120:
            cr.save()
            swing = progress(t, 30, 500)
            tilt = .081*sin(4*pi*swing)*sin(pi*swing)
            press = ease(t, 355, 485) - ease(t, 485, 602)
            cr.translate(400, 405)
            cr.rotate(tilt)
            cr.scale(1 + .035*press, 1 - .09*press)
            cr.translate(-400, -405)
            cr.save()
            cr.translate(0, drop)
            image(cr, base, 1 - ease(t, 884, 1110))
            cr.restore()
            if t < 960:
                lift = progress(t, 500, 960)
                cr.translate(400 + 275*lift, 185 - 600*lift + 310*lift*lift)
                cr.rotate(1.18*lift)
                cr.translate(-400, -185)
                image(cr, lid, 1 - ease(t, 694, 960))
            cr.restore()
        if t < 480:
            for x,y,r in ((165,185,22), (634,112,27), (672,77,13)):
                glint(cr,x,y,r*(.85+.15*cos(t/61+x)),0,1-ease(t,355,480))
        sparks(cr,t)
        return False
