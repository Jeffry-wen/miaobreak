// MiaoBreak · Jeffry＆Lumos
#pragma once
#include "../windows/model.hpp"
#include <unistd.h>
#include <cstdlib>

namespace miao {
// The user directory survives replacement or removal of the application bundle.
struct State {
    std::string root;
    Schedule schedule;
    Focus focus;
    KittenBox album, preview;
    std::minstd_rand random{std::random_device{}()};
    std::minstd_rand previewRandom{std::random_device{}()};

    std::string file(const char *name) const { return root + "/" + name; }

    template<class Writer> bool replace(const char *name, Writer writer) const {
        auto tmp = file(".save.XXXXXX");
        int fd = mkstemp(tmp.data());
        if (fd < 0) return false;
        bool ok = false;
        if (auto f = fdopen(fd, "w")) {
            writer(f);
            bool written = !std::ferror(f);
            ok = std::fclose(f) == 0 && written && std::rename(tmp.c_str(), file(name).c_str()) == 0;
        } else close(fd);
        if (!ok) unlink(tmp.c_str());
        return ok;
    }
    void load(const char *directory) {
        root = directory;
        if (auto f = std::fopen(file("interval.txt").c_str(), "r")) {
            int n;
            char tail;
            if (std::fscanf(f, "%d %c", &n, &tail) == 1 && valid(n)) schedule.minutes = n;
            std::fclose(f);
        }
        if (auto f = std::fopen(file("cats.txt").c_str(), "r")) {
            KittenBox saved;
            if (saved.restore(f)) album = saved;
            std::fclose(f);
        }
        if (auto f = std::fopen(file("focus.tsv").c_str(), "r")) {
            long long start, seconds;
            while (std::fscanf(f, "%lld%lld", &start, &seconds) == 2)
                if (start > 0 && start < 32503680000LL && seconds > 0 && seconds < 315360000)
                    focus.past.push_back({std::time_t(start), seconds});
            std::fclose(f);
        }
    }
    bool configure(int n, Tick now) {
        if (!valid(n) || !replace("interval.txt", [=](FILE *f){ std::fprintf(f, "%d\n", n); })) return false;
        schedule.configure(n, now);
        return true;
    }
    bool saveAlbum() const {
        return replace("cats.txt", [&](FILE *f){ album.write(f); });
    }
    bool saveFocus(Tick now) const {
        return replace("focus.tsv", [&](FILE *f) {
            for (auto &s : focus.past) std::fprintf(f, "%lld\t%lld\n", (long long)s.start, s.seconds);
            if (focus.elapsed(now))
                std::fprintf(f, "%lld\t%lld\n", (long long)focus.start, focus.elapsed(now));
        });
    }
};
} // namespace miao
