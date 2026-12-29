"""Exercise the exact public package offline, never the user's real album."""
import hashlib
from io import BytesIO
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from series_sync import RELEASES, cache_path, latest_release, load_catalog, parse, sync, version_number
from surprise import Box, album_path, Catalog, PAGE_SIZE


PACK = (Path(__file__).resolve().parents[1] / "series" / "collection.miao").read_bytes()


def revised(revision, transform=lambda data: data):
    magic, _, body = PACK[:-32].split(b"\t", 2)
    body = magic + b"\t" + str(revision).encode() + b"\t" + transform(body)
    return body + hashlib.sha256(body).digest()


class ReleaseTests(unittest.TestCase):
    def test_numeric_versions(self):
        self.assertEqual(version_number("v1.4"), version_number("1.4.0"))
        self.assertGreater(version_number("v1.10"), version_number("v1.9.99"))
        self.assertGreater(version_number("1.4.1"), version_number("v1.4"))
        for invalid in ("", "v1", "1.", ".2", "v1.4-beta", "v1.４", "v1.4+build",
                        "1.2.3.4", "vv1.4", "1.1234567", "1.4\n"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                version_number(invalid)

    def lookup(self, location, code=302):
        url = RELEASES + "/latest"
        with patch("series_sync.github_opener") as opener:
            call = opener.return_value.open
            call.side_effect = HTTPError(url, code, "", {"Location": location}, BytesIO())
            latest = latest_release()
            call.assert_called_once()
            request = call.call_args.args[0]
            self.assertEqual((request.full_url, request.get_method()), (url, "HEAD"))
            self.assertIsNone(request.data)
            return latest

    def test_release_tag_from_our_repository_only(self):
        self.assertEqual(self.lookup(RELEASES + "/tag/v1.10"), "v1.10")
        self.assertEqual(self.lookup(RELEASES + "/tag/1.4.0"), "v1.4.0")
        for location in ("", "https://example.org/releases/tag/v1.5",
                         RELEASES + "/tag/v1.5?query", RELEASES + "/tag/v1.5-beta",
                         RELEASES + "/download/v1.5"):
            with self.subTest(location=location), self.assertRaises(ValueError):
                self.lookup(location)
        with self.assertRaises(HTTPError):
            self.lookup(RELEASES + "/tag/v1.5", 503)
        with patch("series_sync.github_opener"), self.assertRaises(ValueError):
            latest_release()


class UpdateTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        env = patch.dict(os.environ, XDG_STATE_HOME=temp.name)
        env.start()
        self.addCleanup(env.stop)
        self.catalog = parse(PACK)
        self.v = self.catalog.revision

    def install(self, data=PACK, keys=()):
        with patch("series_sync.download", return_value=data):
            return sync(load_catalog(), keys)

    def test_first_series_upgrade_keeps_early_collectors_progress(self):
        # Reconstruct the first release without keeping a second binary fixture.
        rows = BytesIO(PACK)
        rows.readline()
        start = rows.tell()
        for _ in range(PAGE_SIZE):
            size = int(rows.readline().rsplit(b"\t", 1)[1])
            rows.seek(size, 1)
        first = b"MIAO1\t1\t10\n" + PACK[start:rows.tell()]
        first += hashlib.sha256(first).digest()
        box = Box(album_path(), clock=lambda: 1700000000, catalog=self.install(first))
        box.rare_remaining = ["night_moon"]
        box.until_secret = 1
        box.draw()
        before = album_path().read_bytes()
        updated = self.install(keys=box.saved_keys)
        self.assertEqual(album_path().read_bytes(), before)
        restored = Box(album_path(), catalog=load_catalog())
        self.assertEqual(restored.catalog.extra_keys, updated.extra_keys)
        self.assertEqual(restored.obtained, {"night_moon": 1700000000})
        self.assertEqual(restored.seen, {"night_moon"})
        self.assertEqual(restored.until_secret, box.until_secret)
        self.assertEqual(restored.last, "night_moon")
        self.assertEqual(restored.catalog.rare[5], "night_moon")

    def test_series_art_and_labels_are_distinct(self):
        album = self.catalog.album
        for field in ("name", "greeting"):
            labels = [getattr(cat, field) for cat in album]
            self.assertEqual(len(set(labels)), len(labels), field)
        portraits = {cat.png for cat in album if cat.png}
        self.assertEqual(len(portraits), len(self.catalog.extra_keys))

    def test_new_series_persists_draws_and_offline_restarts(self):
        old = Box(album_path())
        for _ in range(34):
            old.draw()
        state = album_path().read_bytes()
        prior = old.obtained.copy()
        original = old.remaining.copy()
        count = old.until_secret
        old.set_catalog(self.install())
        self.assertEqual(album_path().read_bytes(), state)
        self.assertEqual(old.until_secret, count)
        self.assertEqual(old.remaining[:len(original)], original)
        self.assertEqual(old.obtained, prior)
        self.assertIsNone(self.install())
        for _ in range(len(old.catalog.album)*2):
            old.draw()
        restored = Box(album_path(), catalog=load_catalog())
        self.assertEqual(restored.seen, self.catalog.cats.keys())
        self.assertEqual(old.obtained, restored.obtained)
        self.assertEqual(old.remaining, restored.remaining)
        for key in prior:
            self.assertEqual(restored.obtained[key], prior[key])
        self.assertEqual(len(restored.catalog.titles)*10, len(restored.catalog.album))

    def test_damaged_cache_preserves_old_and_downloaded_first_dates(self):
        box = Box(album_path(), catalog=self.install())
        for _ in range(len(self.catalog.album)*2):
            box.draw()
        cache_path().write_bytes(b"corrupt")
        offline = Box(album_path(), catalog=load_catalog())
        self.assertEqual(len(offline.catalog.album), 50)
        offline.draw()
        fixed = Box(album_path(), catalog=self.install(keys=offline.saved_keys))
        self.assertEqual(fixed.obtained, box.obtained)

    def test_bad_download_reordered_ids_and_downgrade_keep_cached_version(self):
        self.install(revised(self.v + 1))
        first = self.catalog.extra_keys[0].encode()
        for data in (b"not a series", PACK, PACK[:-20],
                     revised(self.v+2, lambda d: d.replace(first, b"moved", 1)),
                     revised(self.v+2, lambda d: d.replace(first, b"../moved", 1)),
                     revised(self.v+2, lambda d: d.replace(first, b"wizard", 1)),
                     revised(self.v+2, lambda d: d.replace(b"IHDR", b"abcd", 1))):
            with self.assertRaises(ValueError):
                self.install(data)
            self.assertEqual(cache_path().read_bytes(), revised(self.v+1))
        with patch("series_sync.download", side_effect=TimeoutError()), self.assertRaises(TimeoutError):
            sync(self.catalog, ())
        with patch("pathlib.Path.replace", side_effect=PermissionError()), self.assertRaises(PermissionError):
            self.install(revised(self.v+2))
        self.assertEqual(cache_path().read_bytes(), revised(self.v+1))

    def test_update_text_in_place(self):
        self.install()
        name = self.catalog.album[50].name.encode()
        change = lambda data: data.replace(name, "新名字".encode(), 1)
        with self.assertRaises(ValueError):
            self.install(revised(self.v, change))
        self.install(revised(self.v+1, change))
        self.assertEqual(load_catalog().album[50].name, "新名字")
        self.assertEqual(self.catalog.extra_keys, load_catalog().extra_keys)

    def test_no_automatic_download(self):
        with patch("series_sync.github_opener") as fetch:
            box = Box(album_path(), catalog=load_catalog())
            box.draw()
            self.assertEqual(box.catalog.album, Catalog().album)
            fetch.assert_not_called()
