import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from settings import config_path, load_interval, save_interval


class SettingsTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        env = patch.dict(os.environ, {"XDG_CONFIG_HOME": tmp.name})
        env.start()
        self.addCleanup(env.stop)

    def test_missing_file_and_last_saved_value(self):
        self.assertEqual(load_interval(), 60)
        self.assertFalse(config_path().exists())
        save_interval(45)
        save_interval(37)
        self.assertEqual(load_interval(), 37)
        self.assertEqual(list(config_path().parent.iterdir()), [config_path()])

    def test_invalid_saved_data_falls_back_to_default(self):
        config_path().parent.mkdir()
        for data in ("", "[]", "null", '{"interval_minutes":0}',
                     '{"interval_minutes":true}', '{"interval_minutes":"30"}'):
            config_path().write_text(data)
            self.assertEqual(load_interval(), 60)

    def test_limits_and_failed_writes_preserve_old_file(self):
        for value in (1, 1440):
            save_interval(value)
            self.assertEqual(load_interval(), value)
        for invalid in (-1, 0, 1441, True, "30", 10.5):
            with self.assertRaises(ValueError):
                save_interval(invalid)
        with patch.object(Path, "replace", side_effect=PermissionError()):
            with self.assertRaises(PermissionError):
                save_interval(10)
        self.assertEqual(load_interval(), 1440)
        self.assertEqual(list(config_path().parent.iterdir()), [config_path()])
