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
from surprise import ALBUM, PAGE_TITLES
from costumes import OUTFITS, render_kitten

assets = root / "assets"
out = Path(sys.argv[1])


def render(name, width):
    source = assets / (name + ".svg")
    if not source.exists():
        source = assets / "cats" / (name + ".svg")
    if name in OUTFITS:
        pix = render_kitten(name, width, round(width * 460/800))
    else:
        pix = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(source), width, -1, True)
    pix.savev(str(out / (name + ".png")), "png", ["compression"], ["9"])


for name, width in (("miaobreak", 256), ("valley", 864), ("eyes", 378), ("paw", 80),
                    ("look", 136), ("stretch", 136), ("water", 136), ("parcel", 1200),
                    ("parcel-base", 1200), ("parcel-lid", 1200),
                    ("royal-dusk", 1760), ("royal-tide", 1760), ("royal-dawn", 1760),
                    ("royal-box", 480)):
    render(name, width)

with Image.open(out / "miaobreak.png") as icon:
    icon.save(out / "miaobreak.ico", sizes=[(n, n) for n in (16, 20, 24, 32, 48, 64, 128, 256)])

# Keep one source of truth for both platforms, including the order of the album.
resources = ['109 RCDATA "parcel.png"']
catalog = ['const KittenInfo Kittens[] = {']
scenes = {}
for index, cat in enumerate(ALBUM):
    # Royal art is selected locally by slot, never through the series scene table.
    if cat.scene.startswith("royal-"):
        raise ValueError("Reserved hidden-card scene")
    if cat.scene not in scenes:
        scenes[cat.scene] = 110 + len(scenes)
        render(cat.scene, 2080)
        resources.append(f'{scenes[cat.scene]} RCDATA "{cat.scene}.png"')
    art_id = 110 + len(ALBUM) + index
    render(cat.key, 1040)
    resources.append(f'{art_id} RCDATA "{cat.key}.png"')
    name, greeting = (json.dumps(s, ensure_ascii=False) for s in (cat.name, cat.greeting))
    catalog.append(f'    {{L{name}, L{greeting}, {scenes[cat.scene]}, {art_id}}},')
catalog.append('};')
catalog.append('constexpr const wchar_t* PageTitles[] = {')
catalog.extend('    L' + json.dumps(title, ensure_ascii=False) + ',' for title in PAGE_TITLES)
catalog.append('};')
catalog.append('constexpr const char* BuiltInKeys[] = {')
catalog.extend(f'    "{cat.key}",' for cat in ALBUM)
catalog.append('};')
catalog.append('constexpr const char* SceneNames[] = {')
catalog.extend(f'    "{scene}",' for scene in scenes)
catalog.append('};')
(out / "kittens.rc").write_text("\n".join(resources) + "\n", encoding="ascii")
(out / "kittens.hpp").write_text("\n".join(catalog) + "\n", encoding="utf-8")
