"""Small, user-local reminder preferences."""
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile


DEFAULT_MINUTES = 60
MAX_MINUTES = 1440


def config_path():
    base = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    return base / "miaobreak" / "settings.json"


def valid_interval(minutes):
    return type(minutes) is int and 1 <= minutes <= MAX_MINUTES


def load_interval():
    try:
        data = json.loads(config_path().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return DEFAULT_MINUTES
    minutes = data.get("interval_minutes") if isinstance(data, dict) else None
    return minutes if valid_interval(minutes) else DEFAULT_MINUTES


def save_interval(minutes):
    if not valid_interval(minutes):
        raise ValueError(f"请输入 1 到 {MAX_MINUTES} 之间的整数")
    write_json(config_path(), {"interval_minutes": minutes})


def write_json(path, data):
    """Replace a user file only after the complete JSON has been written."""
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    file = NamedTemporaryFile(dir=path.parent, mode="w", encoding="utf-8", delete=False)
    tmp = Path(file.name)
    try:
        with file:
            json.dump(data, file)
            file.write("\n")
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)
