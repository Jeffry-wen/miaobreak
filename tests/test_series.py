"""Exercise the exact public package offline, never the user's real album."""
import hashlib
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from series_sync import cache_path, load_catalog, parse, sync
from surprise import Box, album_path, Catalog


PACK = (Path(__file__).resolve().parents[1] / "series" / "collection.miao").read_bytes()


def revised(revision, transform=lambda data: data):
    magic, _, body = PACK[:-32].split(b"\t", 2)
    body = magic + b"\t" + str(revision).encode() + b"\t" + transform(body)
    return body + hashlib.sha256(body).digest()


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
        for _ in range(100):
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
        with patch("series_sync.download") as fetch:
            box = Box(album_path(), catalog=load_catalog())
            box.draw()
            self.assertEqual(box.catalog.album, Catalog().album)
            fetch.assert_not_called()
