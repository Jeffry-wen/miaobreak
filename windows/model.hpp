#pragma once
#include <algorithm>
#include <cstdint>
#include <ctime>
#include <random>
#include <vector>

namespace miao {
using Tick = std::uint64_t;  // monotonic milliseconds
constexpr int DefaultMinutes = 60;
constexpr Tick Warning = 20000, Snooze = 300000;
inline bool valid(int minutes) { return minutes >= 1 && minutes <= 1440; }

enum class Phase { Waiting, Snoozed, Warning, Paused, Locked };
enum class Event { None, Remind, Lock };

// Bit positions are the permanent album numbers in surprise.py, starting at zero.
constexpr unsigned RegularCount = 6, Secret = RegularCount;
constexpr unsigned RegularMask = (1u << RegularCount) - 1;
constexpr unsigned AlbumMask = RegularMask | (1u << Secret);

struct KittenBox {
    unsigned seen = 0, remaining = 0, last = 0, untilSecret = 0;

    bool collected(unsigned id) const { return seen & (1u << id); }
    bool validSave() const {
        return last <= Secret && collected(last) && !(seen & ~AlbumMask)
            && !(remaining & ~RegularMask) && !(remaining & (1u << last))
            && untilSecret >= 1 && untilSecret <= 12;
    }

    template<class Generator> unsigned draw(Generator& rng, bool preview) {
        auto choose = [&](unsigned low, unsigned high) {
            return std::uniform_int_distribution<unsigned>(low, high)(rng);
        };
        if (!preview && !untilSecret) untilSecret = choose(1, 12);
        if (!preview && untilSecret == 1) {
            last = Secret;
            untilSecret = choose(7, 12);
        } else {
            if (!remaining) remaining = RegularMask;
            unsigned options[RegularCount], count = 0;
            for (unsigned i = 0; i < RegularCount; ++i)
                if ((remaining & (1u << i)) && i != last) options[count++] = i;
            last = options[choose(0, count - 1)];
            remaining &= ~(1u << last);
            if (!preview) --untilSecret;
        }
        if (!preview) seen |= 1u << last;
        return last;
    }
};

struct Schedule {
    int minutes = DefaultMinutes;
    bool paused = false, locked = false;
    Phase phase = Phase::Waiting;
    Tick deadline = 0;

    void restart(Tick now) {
        phase = paused ? Phase::Paused : locked ? Phase::Locked : Phase::Waiting;
        deadline = phase == Phase::Waiting ? now + minutes * 60000ULL : 0;
    }
    void configure(int value, Tick now) {
        if (!valid(value) || minutes == value) return;
        minutes = value;
        if (phase != Phase::Warning) restart(now);
    }
    void pause(bool value, Tick now) {
        if (paused == value) return;
        paused = value;
        restart(now);
    }
    void screen(bool value, Tick now) {
        if (locked == value) return;
        locked = value;
        restart(now);
    }
    void remind(Tick now) {
        if (locked || phase == Phase::Warning) return;
        paused = false;
        phase = Phase::Warning;
        deadline = now + Warning;
    }
    void snooze(Tick now) {
        if (phase != Phase::Warning) return;
        phase = Phase::Snoozed;
        deadline = now + Snooze;
    }
    Event tick(Tick now) {
        if (!deadline || now < deadline) return Event::None;
        if (phase == Phase::Warning) {
            restart(now);
            return Event::Lock;
        }
        remind(now);
        return Event::Remind;
    }
};

struct Session {
    std::time_t start;
    long long seconds;
};

struct Focus {
    std::vector<Session> past;
    bool running = false;
    std::time_t start = 0;
    Tick began = 0;

    void begin(Tick now, std::time_t wall) {
        if (running) return;
        running = true;
        start = wall;
        began = now;
    }
    long long elapsed(Tick now) const {
        return running && now >= began ? static_cast<long long>((now - began) / 1000) : 0;
    }
    void finish(Tick now) {
        auto seconds = elapsed(now);
        if (seconds) past.push_back({start, seconds});
        running = false;
    }
    long long today(Tick now, std::time_t wall) const {
        auto date = *std::localtime(&wall);
        date.tm_hour = date.tm_min = date.tm_sec = 0;
        date.tm_isdst = -1;
        const auto midnight = std::mktime(&date);
        date.tm_mday++;
        date.tm_isdst = -1;
        const auto tomorrow = std::mktime(&date);
        auto overlap = [&](const Session& s) -> long long {
            return std::max(0LL, std::min<long long>(tomorrow, s.start + s.seconds)
                                  - std::max<long long>(midnight, s.start));
        };
        long long total = running ? overlap({start, elapsed(now)}) : 0;
        for (auto& s : past) total += overlap(s);
        return total;
    }
};
} // namespace miao
