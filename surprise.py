"""Local, no-repeat kitten draws. A preview gets its own unsaved box."""
import json
import os
from pathlib import Path
from random import choice, randint
import sys
from typing import NamedTuple

from settings import write_json


class Kitten(NamedTuple):
    key: str
    scene: str
    name: str
    greeting: str


REGULAR = (
    Kitten("kitten", "meadow", "晴天橘", "喵～该休息一下啦！"),
    Kitten("captain", "harbor", "饭团船长", "靠岸啦，歇一会儿喵！"),
    Kitten("baker", "blossoms", "莓莓甜点师", "蛋糕出炉，休息时间到！"),
    Kitten("gardener", "fields", "豆苗园丁", "一起看看远处的花吧！"),
    Kitten("spa", "snow", "温泉团子", "肩膀松一松，伸个懒腰～"),
    Kitten("postman", "village", "月亮邮差", "叮咚！你的休息邀请函～"),
)
SECRET = Kitten("wizard", "aurora", "星愿魔法喵", "时间暂停，许个愿再出发！")
CATS = {cat.key: cat for cat in (*REGULAR, SECRET)}
KEYS = tuple(cat.key for cat in REGULAR)


def album_path():
    base = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state")
    return base / "miaobreak" / "cats.json"


class Box:
    def __init__(self, path=None):
        self.path = path
        self.seen = set()
        self.remaining = []
        # The classic orange kitten was the only visitor before this update.
        self.last = REGULAR[0].key
        self.until_secret = None
        if path is None:
            return
        try:
            state = json.loads(path.read_text(encoding="utf-8"))
            seen, remaining = set(state["seen"]), state["remaining"]
            last, count = state["last"], state["until_secret"]
            if (seen <= CATS.keys() and last in seen and isinstance(remaining, list)
                    and set(remaining) <= set(KEYS) and len(remaining) == len(set(remaining))
                    and last not in remaining and type(count) is int and 1 <= count <= 12):
                self.seen, self.remaining = seen, remaining
                self.last, self.until_secret = last, count
        except (OSError, ValueError, TypeError, KeyError):
            pass  # An unreadable album must never prevent a reminder.

    def draw(self):
        if self.path is not None and self.until_secret is None:
            self.until_secret = randint(1, 12)
        if self.until_secret == 1:
            key = SECRET.key
            self.until_secret = randint(7, 12)
        else:
            if not self.remaining:
                self.remaining = list(KEYS)
            key = choice([k for k in self.remaining if k != self.last])
            self.remaining.remove(key)
            if self.until_secret:
                self.until_secret -= 1
        self.last = key
        self.seen.add(key)
        if self.path is not None:
            try:
                write_json(self.path, {"seen": sorted(self.seen), "remaining": self.remaining,
                                       "last": key, "until_secret": self.until_secret})
            except OSError as exc:
                print(f"小猫图鉴暂时无法保存：{exc}", file=sys.stderr)
        return CATS[key]
