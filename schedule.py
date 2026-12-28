"""One timer. All deadlines use a monotonic clock, never the wall clock."""
import math
import time

from settings import DEFAULT_MINUTES

BREAK_SECONDS = 30
SNOOZE = 5 * 60


class Schedule:
    def __init__(self, clock=time.monotonic, minutes=DEFAULT_MINUTES):
        self.clock = clock
        self.minutes = minutes
        self.locked = False
        self.paused = False
        self.restart()

    def _set(self, phase, delay):
        self.phase = phase
        self.deadline = self.clock() + delay if delay else None

    def restart(self):
        if self.paused:
            self._set("paused", 0)
        elif self.locked:
            self._set("locked", 0)
        else:
            self._set("waiting", self.minutes * 60)

    def change_interval(self, minutes):
        if self.minutes != minutes:
            self.minutes = minutes
            if self.phase != "resting":
                self.restart()

    def screen_changed(self, locked):
        if self.locked != locked:
            self.locked = locked
            self.restart()

    def pause(self, paused):
        self.paused = paused
        self.restart()

    def remind(self):
        if not self.locked and self.phase != "resting":
            self.paused = False
            self._set("resting", BREAK_SECONDS)

    def snooze(self):
        if self.phase == "resting":
            self._set("snoozed", SNOOZE)

    @property
    def remaining(self):
        if self.deadline is None:
            return 0
        return max(0, self.deadline - self.clock())

    def tick(self, idle_for=None):
        """Return True once when a visible break has finished."""
        if self.deadline is None or self.remaining > 0:
            return False
        if self.phase == "resting":
            self.restart()
            return True
        # Ask once at the deadline. A missing idle source preserves reminders.
        if idle_for and idle_for(self.minutes * 60):
            self.restart()
        else:
            self.remind()
        return False

    def next_tick_ms(self):
        if self.deadline is None:
            return None
        left = self.remaining
        # Only refresh every second while the countdown is visible.
        if self.phase == "resting":
            left -= max(0, math.ceil(left) - 1)
        return max(1, math.ceil(left * 1000))
