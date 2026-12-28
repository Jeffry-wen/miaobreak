"""Compile the shared SVG sources into Win32 PNG and icon resources."""
from pathlib import Path
import sys

import gi
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import GdkPixbuf
from PIL import Image

assets = Path(__file__).resolve().parents[1] / "assets"
out = Path(sys.argv[1])
for name, width in (("miaobreak", 256), ("valley", 864), ("meadow", 2400),
                    ("kitten", 1440), ("eyes", 378), ("paw", 80),
                    ("look", 136), ("stretch", 136), ("water", 136)):
    pix = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(assets / (name + ".svg")), width, -1, True)
    pix.savev(str(out / (name + ".png")), "png", ["compression"], ["9"])
with Image.open(out / "miaobreak.png") as icon:
    icon.save(out / "miaobreak.ico", sizes=[(n,n) for n in (16, 20, 24, 32, 48, 64, 128, 256)])
