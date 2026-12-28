# MiaoBreak · Jeffry＆Lumos
"""Shared album order and local draws. Each page ends with a hidden kitten."""
import json
import os
from pathlib import Path
from random import choice, randint
import sys
import time
from typing import NamedTuple

from settings import write_json


class Kitten(NamedTuple):
    key: str
    scene: str
    name: str
    greeting: str
    png: bytes = b""


PAGE_TITLES = ("小镇日常", "出发旅行", "喵喵食堂", "运动乐园", "四季童话")
PAGE_SIZE = 10
# The Windows save format uses these stable positions. Append new pages at the end.
ALBUM = (
    Kitten("kitten", "meadow", "晴天橘", "喵～该休息一下啦！"),
    Kitten("captain", "harbor", "饭团船长", "靠岸啦，歇一会儿喵！"),
    Kitten("baker", "blossoms", "莓莓甜点师", "蛋糕出炉，休息时间到！"),
    Kitten("gardener", "fields", "豆苗园丁", "一起看看远处的花吧！"),
    Kitten("spa", "snow", "温泉团子", "肩膀松一松，伸个懒腰～"),
    Kitten("postman", "village", "月亮邮差", "叮咚！你的休息邀请函～"),
    Kitten("coffee", "cafe", "拿铁店长", "今天的拉花，像不像你？"),
    Kitten("painter", "fields", "橘子画家", "去窗边挑一种天的颜色吧！"),
    Kitten("melody", "village", "耳机小调", "这一小节，留给休止符～"),
    Kitten("wizard", "aurora", "星愿魔法喵", "时间暂停，许个愿再出发！"),

    Kitten("pilot", "harbor", "云朵机长", "飞机平飞啦，看看云朵吧！"),
    Kitten("explorer", "meadow", "森林向导", "发现一条散步小路，跟我来！"),
    Kitten("rail", "fields", "车长小麦", "下一站，休息站～"),
    Kitten("diver", "reef", "潜水泡泡", "浮出水面，缓缓吸口气～"),
    Kitten("cowboy", "sunset", "落日牛仔", "把帽檐抬高，看一看远山！"),
    Kitten("hiker", "meadow", "远足阿松", "到山腰啦，喝口水再走！"),
    Kitten("polar", "snow", "北极探险家", "搓搓爪子，暖和一下～"),
    Kitten("camera", "blossoms", "快门咔嚓", "让眼睛对焦到远处吧！"),
    Kitten("camp", "village", "露营灯灯", "小灯亮了，出去透透气吧！"),
    Kitten("orbit", "aurora", "太空漫游者", "地球来电，请起身漂浮～"),

    Kitten("ramen", "cafe", "拉面师傅", "等面熟的工夫，伸个懒腰！"),
    Kitten("sushi", "harbor", "三文鱼卷", "小饭团，别一直蜷着啦！"),
    Kitten("boba", "cafe", "珍珠奶茶", "碰个杯！你喝水，我喝奶茶～"),
    Kitten("melon", "fields", "西瓜冰冰", "切一片清凉，歇一会儿～"),
    Kitten("pizza", "sunset", "芝士披萨", "芝士拉长，胳膊也伸长！"),
    Kitten("pancake", "cafe", "蜂蜜松饼", "给自己留一点甜甜的空闲。"),
    Kitten("peach", "blossoms", "白桃果冻", "桃子熟啦，去窗边看看吧！"),
    Kitten("corn", "fields", "玉米粒粒", "站起来，像玉米一样挺拔！"),
    Kitten("matcha", "meadow", "抹茶团团", "茶香飘过来，慢慢呼吸～"),
    Kitten("pudding", "aurora", "布丁国王", "本王宣布，全员休息！"),

    Kitten("baseball", "stadium", "棒球阿布", "换场啦，甩甩手腕吧！"),
    Kitten("tennis", "meadow", "网球青柠", "这一球，发到窗外的远方！"),
    Kitten("basket", "stadium", "篮球跳跳", "中场休息，起来走几步！"),
    Kitten("swim", "reef", "泳池水花", "到岸啦，放松一下肩膀～"),
    Kitten("weights", "stadium", "铁喵大力", "放下鼠标，举起水杯！"),
    Kitten("boxing", "sunset", "拳击红豆", "回合结束，松开小拳头～"),
    Kitten("run", "fields", "晨跑闪电", "来一圈？从桌边到窗边！"),
    Kitten("soccer", "stadium", "足球斑点", "球门在远处，抬头看看！"),
    Kitten("skate", "harbor", "滑板薄荷", "离开椅子，轻松滑两步～"),
    Kitten("champion", "sunset", "金牌冠军", "今天的休息奖，颁给你！"),

    Kitten("sprout", "meadow", "新芽小满", "跟小芽一起，向上伸伸腰！"),
    Kitten("moth", "blossoms", "花间蝶蝶", "有只蝴蝶飞过，抬头看看～"),
    Kitten("rain", "harbor", "雨靴滴答", "雨停啦，去找一找彩虹！"),
    Kitten("lotus", "meadow", "池塘荷叶", "听，池塘边的蛙声开场了。"),
    Kitten("luna", "village", "月饼桂花", "分你半个月亮，歇会儿吧！"),
    Kitten("pumpkin", "village", "南瓜小巫", "不给糖也要休息喵！"),
    Kitten("maple", "sunset", "枫叶栗子", "落叶在跳舞，咱们也动动！"),
    Kitten("santa", "snow", "铃铛圣诞", "送你一份不用盯屏幕的时光！"),
    Kitten("frost", "snow", "雪人糯糯", "小雪人来陪你放空一会儿～"),
    Kitten("dragon", "aurora", "福气小龙", "神龙摆尾，你也扭扭腰！"),
)
CATS = {cat.key: cat for cat in ALBUM}
SECRETS = ALBUM[PAGE_SIZE-1::PAGE_SIZE]
REGULAR = tuple(cat for cat in ALBUM if cat not in SECRETS)
KEYS = tuple(cat.key for cat in REGULAR)
RARE_KEYS = tuple(cat.key for cat in SECRETS)
LEGACY_KEYS = KEYS[:6] + ("wizard",)


class Catalog:
    def __init__(self, album=ALBUM, titles=PAGE_TITLES, revision=0):
        self.album, self.titles, self.revision = album, titles, revision
        self.cats = {cat.key: cat for cat in album}
        self.extra_keys = tuple(cat.key for cat in album[len(ALBUM):])
        self.rare = tuple(cat.key for cat in album[PAGE_SIZE-1::PAGE_SIZE])
        self.regular = tuple(key for key in self.cats if key not in self.rare)


def album_path():
    base = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state")
    return base / "miaobreak" / "cats.json"


class Box:
    def __init__(self, path=None, clock=time.time, catalog=None):
        self.path, self.clock = path, clock
        self.catalog = Catalog()
        self.saved_keys = ()
        self.obtained = {}
        self.remaining = []
        self.rare_remaining = []
        self.last = KEYS[0]
        self.until_secret = None
        if path is not None:
            try:
                self.restore(json.loads(path.read_text(encoding="utf-8")))
            except (OSError, ValueError, TypeError, KeyError):
                pass  # A damaged album must not prevent reminders.
        self.set_catalog(catalog or self.catalog)

    def set_catalog(self, catalog):
        self.catalog = catalog
        # Extend unfinished bags without resetting the current rare countdown.
        for key in catalog.extra_keys[len(self.saved_keys):]:
            bag = self.rare_remaining if key in catalog.rare else self.remaining
            if bag:
                bag.append(key)
        if len(catalog.extra_keys) >= len(self.saved_keys):
            self.saved_keys = catalog.extra_keys
        # A missing cache must never erase dates of previously downloaded cats.
        self.remaining = [k for k in self.remaining if k in catalog.regular]
        self.rare_remaining = [k for k in self.rare_remaining if k in catalog.rare]
        if self.last not in catalog.cats:
            self.last = KEYS[0]

    @property
    def seen(self):
        return self.obtained.keys() & self.catalog.cats.keys()

    def restore(self, state):
        remaining = state["remaining"]
        last, count = state["last"], state["until_secret"]
        if not isinstance(remaining, list) or len(remaining) != len(set(remaining)) or last in remaining:
            return
        extra = ()
        if state.get("version", 1) == 1:
            seen = set(state["seen"])
            if not seen.issubset(LEGACY_KEYS) or not set(remaining).issubset(KEYS[:6]):
                return
            # v1.0 never recorded dates. Keep these explicitly unknown across future draws.
            obtained = dict.fromkeys(seen, 0)
            remaining = remaining + list(KEYS[6:])
            rare = [k for k in RARE_KEYS if k not in seen]
        elif state["version"] == 2:
            extra = tuple(state.get("series", ()))
            if (len(extra) % PAGE_SIZE or not all(isinstance(k, str) for k in extra)
                    or len(set(extra)) != len(extra) or set(extra) & CATS.keys()):
                return
            rare_keys = set(RARE_KEYS + extra[PAGE_SIZE-1::PAGE_SIZE])
            all_keys = CATS.keys() | set(extra)
            obtained, rare = state["obtained"], state["rare_remaining"]
            if (not isinstance(obtained, dict) or not obtained.keys() <= all_keys
                    or any(type(t) is not int or not 0 <= t < 32503680000 for t in obtained.values())
                    or not isinstance(rare, list) or len(rare) != len(set(rare))
                    or not set(remaining) <= all_keys - rare_keys or not set(rare) <= rare_keys):
                return
        else:
            return
        if last not in obtained or last in rare or type(count) is not int or not 1 <= count <= 12:
            return
        self.obtained, self.remaining, self.rare_remaining = obtained, remaining, rare
        self.saved_keys = extra
        self.last, self.until_secret = last, count

    def draw(self):
        if self.path is not None and self.until_secret is None:
            self.until_secret = randint(1, 12)
        special = self.until_secret == 1
        bag = self.rare_remaining if special else self.remaining
        if not bag or bag == [self.last]:
            bag[:] = self.catalog.rare if special else self.catalog.regular
        options = [k for k in bag if k != self.last]
        # After an upgrade, give uncollected newcomers priority over old favorites.
        key = choice([k for k in options if k not in self.obtained] or options)
        bag.remove(key)
        self.last = key
        if self.path is not None:
            self.until_secret = randint(7, 12) if special else self.until_secret - 1
            if key not in self.obtained:
                self.obtained[key] = int(self.clock())
            try:
                write_json(self.path, {"version": 2, "obtained": self.obtained, "series": self.saved_keys,
                                       "remaining": self.remaining, "rare_remaining": self.rare_remaining,
                                       "last": key, "until_secret": self.until_secret})
            except OSError as exc:
                print(f"小猫图鉴暂时无法保存：{exc}", file=sys.stderr)
        return self.catalog.cats[key]
