// MiaoBreak · Jeffry＆Lumos
#pragma once
#include <algorithm>
#include <cstdint>
#include <ctime>
#include <cstdio>
#include <random>
#include <vector>

namespace miao {
using Tick = std::uint64_t;  // monotonic milliseconds
constexpr int DefaultMinutes = 60;
constexpr Tick Warning = 20000, Snooze = 300000;
inline bool valid(int minutes) { return minutes >= 1 && minutes <= 1440; }

enum class Phase { Waiting, Snoozed, Warning, Paused, Locked };
enum class Event { None, Remind, Lock };

// Album IDs are permanent and match ALBUM in surprise.py. Every page ends in a rare cat.
using Mask = unsigned long long;
constexpr unsigned PageSize = 10, PageCount = 5, CatCount = PageSize * PageCount;
static_assert(CatCount < 64);
constexpr Mask bit(unsigned id) { return 1ULL << id; }
constexpr bool special(unsigned id) { return id % PageSize == PageSize - 1; }
constexpr Mask AlbumMask = bit(CatCount) - 1;
constexpr Mask secretMask() {
    Mask result = 0;
    for (unsigned i = 0; i < CatCount; ++i)
        if (special(i)) result |= bit(i);
    return result;
}
constexpr Mask RareMask = secretMask(), RegularMask = AlbumMask & ~RareMask;

struct KittenBox {
    Mask seen = 0, remaining = 0, rareRemaining = 0;
    unsigned last = 0, untilSecret = 0;
    // Zero with a set 'seen' bit means the user collected the cat before dates existed.
    long long obtained[CatCount]{};

    bool collected(unsigned id) const { return seen & bit(id); }
    bool validSave() const {
        if (last >= CatCount || !collected(last) || (seen & ~AlbumMask)
                || (remaining & ~RegularMask) || (rareRemaining & ~RareMask)
                || ((remaining | rareRemaining) & bit(last))
                || untilSecret < 1 || untilSecret > 12) return false;
        for (unsigned i=0; i<CatCount; ++i)
            if (obtained[i] < 0 || obtained[i] >= 32503680000LL || (obtained[i] && !collected(i)))
                return false;
        return true;
    }
    bool restore(FILE* f) {
        unsigned version;
        char extra;
        if (std::fscanf(f,"v%u",&version)!=1) return false;
        if (version==1) {
            // The seventh entry in v1.0 was the wizard, now at the end of page one.
            if (std::fscanf(f,"%llu %llu %u %u",&seen,&remaining,&last,&untilSecret)!=4
                    || seen>127 || remaining>63 || last>6) return false;
            if (seen & bit(6)) seen=(seen & 63) | bit(PageSize-1);
            if (last==6) last=PageSize-1;
            remaining |= RegularMask & ~63ULL;
            rareRemaining = RareMask & ~seen;
        } else if (version==2) {
            if (std::fscanf(f,"%llu %llu %llu %u %u",&seen,&remaining,&rareRemaining,
                            &last,&untilSecret)!=5) return false;
            for (auto& stamp : obtained)
                if (std::fscanf(f,"%lld",&stamp)!=1) return false;
        } else return false;
        return std::fscanf(f," %c",&extra)==EOF && validSave();
    }
    void write(FILE* f) const {
        std::fprintf(f,"v2 %llu %llu %llu %u %u\n",seen,remaining,rareRemaining,last,untilSecret);
        for (auto stamp : obtained) std::fprintf(f,"%lld\n",stamp);
    }

    template<class Generator> unsigned draw(Generator& rng, bool preview,
                                            std::time_t wall=std::time(nullptr)) {
        auto choose = [&](unsigned low, unsigned high) {
            return std::uniform_int_distribution<unsigned>(low, high)(rng);
        };
        if (!preview && !untilSecret) untilSecret = choose(1, 12);
        bool rare = !preview && untilSecret==1;
        Mask& bag = rare ? rareRemaining : remaining;
        if (!bag) bag = rare ? RareMask : RegularMask;
        Mask candidates=bag & ~bit(last);
        if (candidates & ~seen) candidates &= ~seen;
        unsigned options[CatCount], count = 0;
        for (unsigned i=0; i<CatCount; ++i)
            if (candidates & bit(i)) options[count++] = i;
        last=options[choose(0,count-1)];
        bag &= ~bit(last);
        if (!preview) {
            untilSecret=rare ? choose(7,12) : untilSecret-1;
            if (!collected(last)) obtained[last]=wall;
            seen |= bit(last);
        }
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
