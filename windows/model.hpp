// MiaoBreak · Jeffry＆Lumos
#pragma once
#include <algorithm>
#include <array>
#include <bitset>
#include <optional>
#include <string>
#include <string_view>
#include <cstdint>
#include <ctime>
#include <cstdio>
#include <random>
#include <vector>

namespace miao {
inline constexpr wchar_t AppVersion[] = L"v1.4";
using VersionParts = std::array<unsigned,3>;

inline std::optional<VersionParts> versionParts(std::wstring_view tag) {
    if (!tag.empty() && tag.front()==L'v') tag.remove_prefix(1);
    VersionParts result{};
    for (unsigned i=0;i<result.size();++i) {
        auto n=tag.find(L'.');
        auto digits=tag.substr(0,n);
        if (digits.empty() || digits.size()>6) return std::nullopt;
        for (auto c : digits) {
            if (c<L'0' || c>L'9') return std::nullopt;
            result[i]=result[i]*10+unsigned(c-L'0');
        }
        if (n==tag.npos) {
            if (i==0) return std::nullopt;
            return result;
        }
        tag.remove_prefix(n+1);
    }
    return std::nullopt;
}

inline std::wstring releaseStatus(std::wstring_view location) {
    constexpr std::wstring_view prefix=L"https://github.com/Jeffry-wen/miaobreak/releases/tag/";
    if (location.substr(0,prefix.size())!=prefix) return L"最新版本检查失败";
    auto tag=location.substr(prefix.size());
    auto latest=versionParts(tag), current=versionParts(AppVersion);
    if (!latest || !current) return L"最新版本检查失败";
    if (tag.front()==L'v') tag.remove_prefix(1);
    auto note=*latest>*current ? L"有新版本" : *latest==*current ? L"已是最新" : L"本机版本较新";
    return L"最新正式版 v"+std::wstring(tag)+L" · "+note;
}

using Tick = std::uint64_t;  // monotonic milliseconds
constexpr int DefaultMinutes = 60;
constexpr Tick BreakTime = 30000, Snooze = 300000;
inline bool valid(int minutes) { return minutes >= 1 && minutes <= 1440; }

enum class Phase { Waiting, Snoozed, Resting, Paused, Locked };
enum class Event { None, Remind, Close, Skip };

// Permanent positions. The first five pages are built into the executable.
constexpr unsigned PageSize = 10, PageCount = 5, CatCount = PageSize * PageCount;
constexpr unsigned MaxExtra = 200, MaxCats = CatCount + MaxExtra;
using Mask = std::bitset<MaxCats>;
inline Mask bit(unsigned id) { return Mask().set(id); }
constexpr bool special(unsigned id) { return id % PageSize == PageSize - 1; }
inline Mask pool(unsigned count, bool rare) {
    Mask result;
    for (unsigned i=0; i<count; ++i) if (special(i)==rare) result.set(i);
    return result;
}
inline const Mask RegularMask=pool(CatCount,false), RareMask=pool(CatCount,true);
inline const Mask AlbumMask=RegularMask|RareMask;

struct KittenBox {
    Mask seen, remaining, rareRemaining;
    unsigned last = 0, untilSecret = 0, count = CatCount;
    long long obtained[MaxCats]{};
    std::vector<std::string> savedKeys;

    bool collected(unsigned id) const { return seen[id]; }
    bool accepts(const std::vector<std::string>& keys) const {
        return keys.size()<=MaxExtra && keys.size()%PageSize==0 && savedKeys.size()<=keys.size()
            && std::equal(savedKeys.begin(),savedKeys.end(),keys.begin());
    }
    void extend(const std::vector<std::string>& keys) {
        if (!accepts(keys)) return;
        count=CatCount+unsigned(keys.size());
        for (unsigned i=CatCount+unsigned(savedKeys.size()); i<count; ++i) {
            Mask& bag=special(i) ? rareRemaining : remaining;
            if (bag.any()) bag.set(i);
        }
        savedKeys=keys;
    }
    bool validSave() const {
        unsigned size=CatCount+unsigned(savedKeys.size());
        if (last>=size || !collected(last) || remaining[last] || rareRemaining[last]
                || untilSecret<1 || untilSecret>12) return false;
        for (unsigned i=0; i<MaxCats; ++i) {
            if (i>=size && (seen[i] || remaining[i] || rareRemaining[i])) return false;
            if (special(i) ? remaining[i] : rareRemaining[i]) return false;
            if (obtained[i]<0 || obtained[i]>=32503680000LL || (obtained[i] && !seen[i])) return false;
        }
        return true;
    }
    bool restore(FILE* f) {
        unsigned version;
        char extra;
        if (std::fscanf(f,"v%u",&version)!=1) return false;
        if (version==1 || version==2) {
            unsigned long long s=0,r=0,h=0;
            if (version==1) {
                if (std::fscanf(f,"%llu %llu %u %u",&s,&r,&last,&untilSecret)!=4
                        || s>127 || r>63 || last>6) return false;
                seen=s&63;
                if (s&64) seen.set(PageSize-1);
                if (last==6) last=PageSize-1;
                remaining=Mask(r) | (RegularMask & ~Mask(63));
                rareRemaining=RareMask & ~seen;
            } else {
                if (std::fscanf(f,"%llu %llu %llu %u %u",&s,&r,&h,&last,&untilSecret)!=5) return false;
                seen=s; remaining=r; rareRemaining=h;
                for (unsigned i=0;i<CatCount;++i)
                    if (std::fscanf(f,"%lld",&obtained[i])!=1) return false;
            }
        } else if (version==3) {
            unsigned n;
            if (std::fscanf(f,"%u %u %u",&n,&last,&untilSecret)!=3 || n>MaxExtra || n%PageSize)
                return false;
            for (unsigned i=0;i<n;++i) {
                char id[33]{};
                if (std::fscanf(f," %32[a-z0-9_]",id)!=1) return false;
                savedKeys.emplace_back(id);
            }
            for (unsigned i=0;i<CatCount+n;++i) {
                unsigned flags;
                if (std::fscanf(f,"%u %lld",&flags,&obtained[i])!=2 || flags>3) return false;
                seen[i]=flags&1;
                if (flags&2) (special(i) ? rareRemaining : remaining).set(i);
            }
        } else return false;
        return std::fscanf(f," %c",&extra)==EOF && validSave();
    }
    void write(FILE* f) const {
        std::fprintf(f,"v3 %u %u %u\n",unsigned(savedKeys.size()),last,untilSecret);
        for (const auto& key : savedKeys) std::fprintf(f,"%s\n",key.c_str());
        for (unsigned i=0; i<CatCount+savedKeys.size(); ++i) {
            unsigned flags=unsigned(seen[i])+2u*unsigned(remaining[i] || rareRemaining[i]);
            std::fprintf(f,"%u %lld\n",flags,obtained[i]);
        }
    }
    template<class Generator> unsigned draw(Generator& rng, bool preview,
                                            std::time_t wall=std::time(nullptr)) {
        auto choose = [&](unsigned low, unsigned high) {
            return std::uniform_int_distribution<unsigned>(low, high)(rng);
        };
        if (!preview && !untilSecret) untilSecret = choose(1,12);
        bool rare = !preview && untilSecret==1;
        Mask& bag = rare ? rareRemaining : remaining;
        Mask active=pool(count,rare);
        if ((bag & active & ~bit(last)).none()) bag |= active;
        Mask candidates=bag & active & ~bit(last);
        if ((candidates & ~seen).any()) candidates &= ~seen;
        unsigned options[MaxCats], n = 0;
        for (unsigned i=0; i<count; ++i) if (candidates[i]) options[n++] = i;
        last=options[choose(0,n-1)];
        bag.reset(last);
        if (!preview) {
            untilSecret=rare ? choose(7,12) : untilSecret-1;
            if (!collected(last)) obtained[last]=wall;
            seen.set(last);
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
        if (phase != Phase::Resting) restart(now);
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
        if (locked || phase == Phase::Resting) return;
        paused = false;
        phase = Phase::Resting;
        deadline = now + BreakTime;
    }
    void snooze(Tick now) {
        if (phase != Phase::Resting) return;
        phase = Phase::Snoozed;
        deadline = now + Snooze;
    }
    Event tick(Tick now, bool idle=false) {
        if (!deadline || now < deadline) return Event::None;
        if (phase == Phase::Resting) {
            restart(now);
            return Event::Close;
        }
        if (idle) {
            restart(now);
            return Event::Skip;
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
