"""Kitten draws across pauses, login sessions and local storage failures."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from surprise import ALBUM, Box, CATS, KEYS, LEGACY_KEYS, PAGE_SIZE, PAGE_TITLES, SECRETS


class BoxTests(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.path = Path(root.name) / "cats.json"

    def test_restarts_keep_the_bag_and_collection(self):
        previous, group, collected = None, set(), set()
        for _ in range(72):
            box = Box(self.path)
            self.assertEqual(box.seen, collected)
            cat = box.draw()
            self.assertNotEqual(previous, cat)
            previous = cat
            collected.add(cat.key)
            if cat in SECRETS:
                continue
            self.assertNotIn(cat.key, group)
            group.add(cat.key)
            if len(group) == len(KEYS):
                self.assertEqual(group, set(KEYS))
                group.clear()
        self.assertEqual(collected, set(CATS))

    def test_catalog_and_rare_rotation(self):
        self.assertEqual(len(ALBUM), len(CATS))
        self.assertEqual(len(CATS), 50)
        self.assertEqual(len(PAGE_TITLES)*PAGE_SIZE, 50)
        self.assertEqual(len({cat.name for cat in ALBUM}), 50)
        self.assertEqual(len({cat.greeting for cat in ALBUM}), 50)
        self.assertEqual(len(KEYS), 45)
        self.assertEqual(len(SECRETS), 5)
        rare_group = set()
        first_times = {}
        for i in range(155):
            stamp = 1700000000+i*60
            box = Box(self.path, clock=lambda: stamp)
            cat = box.draw()
            first_times.setdefault(cat.key, stamp)
            self.assertEqual(box.obtained, first_times)
            if cat in SECRETS:
                self.assertNotIn(cat, rare_group)
                rare_group.add(cat)
                if len(rare_group) == len(SECRETS):
                    rare_group.clear()
            if i == 59:
                self.assertEqual(box.seen, set(CATS))
        self.assertEqual(Box(self.path).obtained, first_times)

    def test_old_album_keeps_wizard_and_unknown_dates(self):
        self.path.write_text(json.dumps({"seen": LEGACY_KEYS, "remaining": [],
                                        "last": "wizard", "until_secret": 1}))
        box = Box(self.path, clock=lambda: 1700000100)
        self.assertEqual(box.seen, set(LEGACY_KEYS))
        first = box.draw()
        self.assertIn(first, SECRETS)
        self.assertNotEqual(first.key, "wizard")
        for _ in range(115):
            box.draw()
        restored = Box(self.path)
        self.assertEqual(restored.seen, set(CATS))
        self.assertEqual(restored.obtained[first.key], 1700000100)
        for key in LEGACY_KEYS:
            self.assertEqual(restored.obtained[key], 0)

    def test_secret_can_be_first_or_twelfth_and_has_a_cooldown(self):
        for first in (1, 12):
            with self.subTest(first=first), patch("surprise.randint", side_effect=[first, 7, 12]):
                box = Box(self.path.with_name(f"{first}.json"))
                draws = [box.draw() for _ in range(first + 7)]
                self.assertEqual([i + 1 for i, cat in enumerate(draws) if cat in SECRETS],
                                 [first, first + 7])

    def test_preview_is_separate_and_does_not_spoil_secret(self):
        real = Box(self.path)
        real.draw()
        saved = self.path.read_bytes()
        preview = Box()
        for _ in range(4):
            self.assertEqual({preview.draw().key for _ in KEYS}, set(KEYS))
        self.assertFalse(preview.obtained)
        self.assertEqual(saved, self.path.read_bytes())

    def test_bad_data_and_unwritable_album_do_not_stop_draws(self):
        for data in ('{', 'null', '[1,2]', '{"seen":[]}',
                     '{"seen":["old"],"last":"old","remaining":[],"until_secret":1}',
                     '{"seen":["spa"],"last":"spa","remaining":["spa"],"until_secret":1}'):
            self.path.write_text(data)
            box = Box(self.path)
            self.assertEqual(box.seen, set())
            self.assertIn(box.draw().key, CATS)
        with patch("surprise.write_json", side_effect=PermissionError()), patch("sys.stderr"):
            box = Box(self.path)
            self.assertNotEqual(box.draw(), box.draw())


if __name__ == "__main__":
    unittest.main()
