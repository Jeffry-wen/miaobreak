"""Bundle the shared assets and canonical catalog without the Win32 resource tables."""
import json
from pathlib import Path
import shutil
import sys

import gi
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import GdkPixbuf
from PIL import Image

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from surprise import ALBUM, PAGE_TITLES

art, dest = map(Path, sys.argv[1:])
for png in art.glob("*.png"):
    shutil.copyfile(png, dest / png.name)
icon = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(root / "assets/miaobreak.svg"), 1024, 1024, True)
icon.savev(str(art / "icon.png"), "png", [], [])
with Image.open(art / "icon.png") as image:
    image.save(dest / "MiaoBreak.icns")
cats = [dict(key=c.key, scene=c.scene, name=c.name, greeting=c.greeting) for c in ALBUM]
catalog = dict(titles=PAGE_TITLES, cats=cats)
(dest / "catalog.json").write_text(json.dumps(catalog, ensure_ascii=False), encoding="utf-8")
