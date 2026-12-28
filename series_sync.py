# MiaoBreak · Jeffry＆Lumos
"""Manual, data-only series updates and GitHub release checks."""
import hashlib
from io import BytesIO
import re
from pathlib import Path
from tempfile import NamedTemporaryFile

from surprise import ALBUM, Catalog, Kitten, PAGE_SIZE, PAGE_TITLES, album_path

SOURCE = "https://raw.githubusercontent.com/Jeffry-wen/miaobreak/main/series/collection.miao"
FALLBACK = "https://api.github.com/repos/Jeffry-wen/miaobreak/contents/series/collection.miao?ref=main"
RELEASES = "https://github.com/Jeffry-wen/miaobreak/releases"
MAX_BYTES = 16 * 1024 * 1024
MAX_EXTRA = 200
SCENES = {cat.scene for cat in ALBUM}
PNG_HEADER = b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR\0\0\x03\x20\0\0\x01\xcc\x08\x06"


def github_opener():
    from urllib.request import build_opener, HTTPRedirectHandler

    class NoRedirect(HTTPRedirectHandler):
        def redirect_request(self, *args):
            return None

    return build_opener(NoRedirect)


def version_number(tag):
    """Compare numeric releases, treating a missing patch component as zero."""
    if not re.fullmatch(r"v?[0-9]{1,6}(?:\.[0-9]{1,6}){1,2}", tag):
        raise ValueError("Invalid release version")
    parts = tuple(map(int, tag.lstrip("v").split(".")))
    return parts if len(parts) == 3 else parts + (0,)


def latest_release():
    """GitHub points /latest at the release tag. Never follow or fetch that page."""
    from urllib.error import HTTPError
    from urllib.request import Request

    request = Request(RELEASES + "/latest", method="HEAD",
                      headers={"User-Agent": "MiaoBreak", "Cache-Control": "no-cache"})
    try:
        with github_opener().open(request, timeout=12):
            raise ValueError("Missing release redirect")
    except HTTPError as exc:
        with exc:
            if exc.code not in (301, 302, 303, 307, 308):
                raise
            location = exc.headers.get("Location", "")
    prefix = RELEASES + "/tag/"
    if not location.startswith(prefix):
        raise ValueError("Unexpected release URL")
    tag = location[len(prefix):]
    version_number(tag)
    return "v" + tag.lstrip("v")


def download():
    from urllib.request import Request

    opener = github_opener()
    headers = {"User-Agent": "MiaoBreak-Series/1", "Cache-Control": "no-cache",
               "Accept": "application/vnd.github.raw+json"}
    for url in (SOURCE, FALLBACK):
        try:
            with opener.open(Request(url, headers=headers), timeout=12) as response:
                if response.status != 200:
                    raise OSError("GitHub unavailable")
                return response.read(MAX_BYTES + 1)
        except OSError:
            if url == FALLBACK:
                raise


def decode_png(png, width=800, height=460):
    import gi
    gi.require_version("GdkPixbuf", "2.0")
    from gi.repository import GdkPixbuf, GLib
    loader = GdkPixbuf.PixbufLoader.new_with_type("png")
    loader.set_size(width, height)
    try:
        loader.write(png)
        loader.close()
    except GLib.Error as exc:
        raise ValueError("Invalid PNG") from exc
    pix = loader.get_pixbuf()
    if not pix or (pix.get_width(), pix.get_height()) != (width, height):
        raise ValueError("Invalid dimensions")
    return pix


def parse(data, check_images=False):
    if len(data) > MAX_BYTES or hashlib.sha256(data[:-32]).digest() != data[-32:]:
        raise ValueError("Invalid series checksum")
    stream = BytesIO(data[:-32])

    def fields():
        line = stream.readline(512)
        if not line.endswith(b"\n"):
            raise ValueError("Invalid row")
        return line[:-1].decode("utf-8").split("\t")

    def number(text):
        if not re.fullmatch("[1-9][0-9]{0,8}", text):
            raise ValueError("Invalid number")
        return int(text)

    magic, version, size = fields()
    revision, count = number(version), number(size)
    if magic != "MIAO1" or count > MAX_EXTRA or count % PAGE_SIZE:
        raise ValueError("Invalid series header")
    titles, cats = list(PAGE_TITLES), list(ALBUM)
    keys = {cat.key for cat in cats}
    for i in range(count):
        title, key, scene, name, greeting, length = fields()
        for label, limit in ((title, 8), (name, 7), (greeting, 22)):
            if not label.strip() or not label.isprintable() or len(label) > limit:
                raise ValueError("Invalid label")
        if i % PAGE_SIZE == 0:
            if title in titles:
                raise ValueError("Duplicate page")
            titles.append(title)
        if (title != titles[-1] or scene not in SCENES or key in keys
                or not re.fullmatch("[a-z][a-z0-9_]{0,31}", key)):
            raise ValueError("Invalid kitten")
        keys.add(key)
        length = number(length)
        if length > 512 * 1024:
            raise ValueError("Oversized portrait")
        png = stream.read(length)
        if (len(png) != length or not png.startswith(PNG_HEADER)
                or not png.endswith(b"\0\0\0\0IEND\xaeB\x60\x82")):
            raise ValueError("Expected 800x460 RGBA PNG")
        if check_images:
            decode_png(png)
        cats.append(Kitten(key, scene, name, greeting, png))
    if stream.read(1):
        raise ValueError("Trailing data")
    return Catalog(tuple(cats), tuple(titles), revision)


def cache_path():
    return album_path().with_name("series.miao")


def load_catalog():
    try:
        with cache_path().open("rb") as file:
            return parse(file.read(MAX_BYTES + 1))
    except (OSError, ValueError):
        return Catalog()


def sync(current, saved_keys):
    data = download()
    updated = parse(data)
    if updated.revision < current.revision:
        raise ValueError("Older revision")
    if updated.revision == current.revision:
        if updated.album != current.album or updated.titles != current.titles:
            raise ValueError("Changed without a new revision")
        return None
    for keys in (current.extra_keys, saved_keys):
        if updated.extra_keys[:len(keys)] != keys:
            raise ValueError("IDs must stay in their original slots")
    for cat in updated.album[len(ALBUM):]:
        decode_png(cat.png)
    path = cache_path()
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    file = NamedTemporaryFile(dir=path.parent, delete=False)
    tmp = Path(file.name)
    try:
        with file:
            file.write(data)
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)
    return updated
