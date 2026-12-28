// MiaoBreak · Jeffry＆Lumos
#include "../macos/State.hpp"
#include <cassert>

int main() {
    using namespace miao;
    char tmp[]="/tmp/miaobreak-state.XXXXXX";
    assert(mkdtemp(tmp));
    State s;
    s.load(tmp);
    assert(s.schedule.minutes==60 && !s.configure(0, 0) && !s.configure(1441, 0));
    assert(s.configure(20, 500));
    assert(s.schedule.tick(1200500, true)==Event::Skip);
    assert(s.schedule.tick(2400500, false)==Event::Remind);
    assert(s.schedule.tick(2430500)==Event::Close);
    std::vector<std::string> keys;
    for (int n=0; n<10; ++n) keys.push_back("extra"+std::to_string(n));
    s.album.extend(keys);
    for (int n=0; n<100; ++n) s.preview.draw(s.previewRandom, true);
    assert(!s.album.seen.any() && access(s.file("cats.txt").c_str(), F_OK)!=0);
    for (int n=0; n<100; ++n) s.album.draw(s.random, false, 1700000000+n);
    assert(s.saveAlbum());
    s.focus.begin(0, 1700000000);
    assert(s.saveFocus(34000));
    State restored;
    restored.load(tmp);
    assert(restored.schedule.minutes==20 && restored.focus.past.size()==1);
    assert(restored.focus.past.front().seconds==34 && !restored.focus.running);
    restored.album.extend(keys);
    assert(restored.album.count==60 && restored.album.seen==s.album.seen);
    for (unsigned i=0; i<60; ++i) assert(restored.album.obtained[i]==s.album.obtained[i]);
    s.focus.finish(60000);
    assert(s.saveFocus(60000));
    State done;
    done.load(tmp);
    assert(done.focus.past.size()==1 && done.focus.past[0].seconds==60);
    for (auto filename : {"cats.txt","interval.txt","focus.tsv"}) unlink(s.file(filename).c_str());
    assert(rmdir(tmp)==0);
    std::puts("macOS state and timer tests passed");
}
