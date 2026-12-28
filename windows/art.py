"""Compile the shared kitten catalog, SVG sources and icon into Win32 resources."""
import json
from pathlib import Path
import sys

import gi
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import GdkPixbuf
from PIL import Image

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from surprise import REGULAR, SECRET

assets = root / "assets"
out = Path(sys.argv[1])


def render(name, width):
    source = assets / (name + ".svg")
    if not source.exists():
        source = assets / "cats" / (name + ".svg")
    pix = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(source), width, -1, True)
    pix.savev(str(out / (name + ".png")), "png", ["compression"], ["9"])


for name, width in (("miaobreak", 256), ("valley", 864), ("eyes", 378), ("paw", 80),
                    ("look", 136), ("stretch", 136), ("water", 136), ("parcel", 1200)):
    render(name, width)

with Image.open(out / "miaobreak.png") as icon:
    icon.save(out / "miaobreak.ico", sizes=[(n, n) for n in (16, 20, 24, 32, 48, 64, 128, 256)])

# Keep one source of truth for both platforms, including the order of the album.
resources = ['109 RCDATA "parcel.png"']
catalog = ['constexpr KittenInfo Kittens[] = {']
for index, cat in enumerate((*REGULAR, SECRET)):
    scene_id = 110 + 2 * index
    render(cat.scene, 2080)
    render(cat.key, 1200)
    resources += [f'{scene_id} RCDATA "{cat.scene}.png"', f'{scene_id + 1} RCDATA "{cat.key}.png"']
    name, greeting = (json.dumps(s, ensure_ascii=False) for s in (cat.name, cat.greeting))
    catalog.append(f'    {{L{name}, L{greeting}, {scene_id}, {scene_id + 1}}},')
catalog.append('};')
(out / "kittens.rc").write_text("\n".join(resources) + "\n", encoding="ascii")
(out / "kittens.hpp").write_text("\n".join(catalog) + "\n", encoding="utf-8")
