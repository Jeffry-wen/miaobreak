"""Local focus sessions. Clock changes never change an elapsed duration."""
from datetime import datetime, timedelta
import os
from pathlib import Path
import sqlite3
import time


def duration(seconds):
    hours, rest = divmod(int(seconds), 3600)
    minutes, seconds = divmod(rest, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02}"


class Focus:
    def __init__(self, path=None, clock=time.monotonic, wall=time.time):
        state = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state")
        self.path = path or state / "miaobreak" / "focus.sqlite3"
        self.clock, self.wall = clock, wall
        self.db = None
        self.row = None
        self.day = None

    def _open(self):
        if self.db is None:
            self.path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            db = sqlite3.connect(self.path, timeout=1)
            db.execute("CREATE TABLE IF NOT EXISTS sessions "
                       "(id INTEGER PRIMARY KEY, started INTEGER NOT NULL, seconds INTEGER NOT NULL)")
            self.db = db
        return self.db

    @property
    def running(self):
        return self.row is not None

    @property
    def elapsed(self):
        return int(self.clock() - self.begin) if self.running else 0

    def start(self):
        if self.running:
            return
        self.started = int(self.wall())
        self.begin = self.clock()
        with self._open() as db:
            row = db.execute("INSERT INTO sessions(started, seconds) VALUES (?, 0)",
                             (self.started,)).lastrowid
        self.row = row
        self.day = None

    def continue_after_update(self):
        """Reuse the row just saved by the outgoing process, never an older session."""
        if not self.path.exists() or self.running:
            return
        last = self._open().execute(
            "SELECT id, started, seconds FROM sessions ORDER BY id DESC LIMIT 1").fetchone()
        if last:
            row, started, seconds = last
            elapsed = self.wall() - started
            if seconds <= elapsed <= seconds + 15:
                self.row, self.started = row, started
                self.begin = self.clock() - elapsed
                self.day = None

    def save(self, finish=False):
        if not self.running:
            return
        seconds = self.elapsed
        try:
            with self.db as db:
                if finish and not seconds:
                    db.execute("DELETE FROM sessions WHERE id = ?", (self.row,))
                else:
                    db.execute("UPDATE sessions SET seconds = ? WHERE id = ?", (seconds, self.row))
        finally:
            # Do not count time away from the screen even if the last write fails.
            if finish:
                self.row = self.day = None

    def today(self):
        """Split midnight-crossing sessions at local midnight, without splitting history."""
        start = datetime.fromtimestamp(self.wall()).replace(hour=0, minute=0, second=0, microsecond=0)
        midnight = int(start.timestamp())
        if self.day != midnight:
            self.base = 0
            self.tomorrow = int((start + timedelta(days=1)).timestamp())
            if self.path.exists():
                self.base, = self._open().execute(
                    "SELECT COALESCE(SUM(MIN(started+seconds, ?) - MAX(started, ?)), 0) "
                    "FROM sessions WHERE started < ? AND started+seconds > ? AND id != ?",
                    (self.tomorrow, midnight, self.tomorrow, midnight, self.row or 0)).fetchone()
            self.day = midnight
        if not self.running:
            return self.base
        overlap = min(self.started + self.elapsed, self.tomorrow) - max(self.started, midnight)
        return self.base + max(0, overlap)

    def history(self, limit=30):
        if not self.path.exists():
            return []
        return self._open().execute(
            "SELECT started, seconds FROM sessions WHERE seconds > 0 AND id != ? "
            "ORDER BY id DESC LIMIT ?", (self.row or 0, limit)).fetchall()

    def summary(self):
        current = f"专注中 {duration(self.elapsed)} · " if self.running else ""
        return current + "今日专注 " + duration(self.today())
