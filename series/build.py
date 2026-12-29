#!/usr/bin/python3
"""Build the single public catalog from artwork and metadata, never local user state."""
import hashlib
import json
from pathlib import Path
import sys

import gi
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import GdkPixbuf

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent))
from series import night, visitors
from series_sync import parse
from surprise import PAGE_SIZE


def image(key, rare=False):
    if key in night.outfits:
        svg = night.portrait(key)
    elif key in visitors.artists:
        svg = visitors.portrait(key, rare)
    else:
        return (here / "art" / (key + ".png")).read_bytes()
    loader = GdkPixbuf.PixbufLoader.new_with_type("svg")
    loader.write(svg)
    loader.close()
    return loader.get_pixbuf().save_to_bufferv("png", ["compression"], ["9"])[1]


def build():
    source = json.loads((here / "catalog.json").read_text(encoding="utf-8"))
    pages = source["pages"]
    data = bytearray(f"MIAO1\t{source['revision']}\t{len(pages)*PAGE_SIZE}\n".encode())
    for page in pages:
        if len(page["cats"]) != PAGE_SIZE:
            raise ValueError("每页需提供 10 只小猫，最后一只是隐藏款")
        for slot, (key, scene, name, greeting) in enumerate(page["cats"]):
            if not key.isidentifier() or not key.isascii():
                raise ValueError("Invalid key")
            png = image(key, slot == PAGE_SIZE - 1)
            data.extend(f"{page['title']}\t{key}\t{scene}\t{name}\t{greeting}\t{len(png)}\n".encode())
            data.extend(png)
    data.extend(hashlib.sha256(data).digest())
    new = parse(bytes(data), check_images=True)
    dest = here / "collection.miao"
    if dest.exists() and dest.read_bytes() != data:
        old = parse(dest.read_bytes())
        if new.revision <= old.revision or new.extra_keys[:len(old.extra_keys)] != old.extra_keys:
            raise ValueError("请递增 revision，旧 ID 的顺序不能变化")
    dest.write_bytes(data)
    print(f"系列版本 {new.revision} · 扩展 {len(new.extra_keys)} 只 · {len(data)} 字节")


if __name__ == "__main__":
    build()
