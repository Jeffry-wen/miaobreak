"""Kitten draws across pauses, login sessions and local storage failures."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from surprise import Box, CATS, KEYS, SECRET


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
            if cat == SECRET:
                continue
            self.assertNotIn(cat.key, group)
            group.add(cat.key)
            if len(group) == len(KEYS):
                self.assertEqual(group, set(KEYS))
                group.clear()
        self.assertEqual(collected, set(CATS))

    def test_secret_can_be_first_or_twelfth_and_has_a_cooldown(self):
        for first in (1, 12):
            with self.subTest(first=first), patch("surprise.randint", side_effect=[first, 7, 12]):
                box = Box(self.path.with_name(f"{first}.json"))
                draws = [box.draw() for _ in range(first + 7)]
                self.assertEqual([i + 1 for i, cat in enumerate(draws) if cat == SECRET],
                                 [first, first + 7])

    def test_preview_is_separate_and_does_not_spoil_secret(self):
        real = Box(self.path)
        real.draw()
        saved = self.path.read_bytes()
        preview = Box()
        for _ in range(4):
            self.assertEqual({preview.draw().key for _ in KEYS}, set(KEYS))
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
