// Native model tests use simulated timestamps. No Windows APIs or screen locks.
#include "../windows/model.hpp"
#include <cassert>
#include <cstdio>

using namespace miao;

void testKittens() {
    std::minstd_rand rng(75);
    KittenBox preview;
    unsigned group=0;
    for (unsigned i=1; i<=60; ++i) {
        unsigned before=preview.last;
        auto cat=preview.draw(rng,true);
        assert(cat<Secret && cat!=before && !preview.seen && !preview.untilSecret);
        assert(!(group & (1u<<cat)));
        group|=1u<<cat;
        if (i%RegularCount==0) {
            assert(group==RegularMask);
            group=0;
        }
    }
    for (unsigned first : {0u,1u,12u}) {
        KittenBox box;
        box.untilSecret=first;
        unsigned priorSecret=0, regular=0;
        group=0;
        for (unsigned i=1; i<=240; ++i) {
            auto before=box.last, beforeRemaining=box.remaining;
            unsigned id=box.draw(rng,false);
            assert(id!=before && box.validSave() && box.collected(id));
            if (id==Secret) {
                assert(box.remaining==beforeRemaining);
                if (!priorSecret && first) assert(i==first);
                if (priorSecret) assert(i-priorSecret>=7);
                assert(i-priorSecret<=12);
                priorSecret=i;
            } else {
                assert(!(group & (1u<<id)));
                group|=1u<<id;
                if (++regular%RegularCount==0) {
                    assert(group==RegularMask);
                    group=0;
                }
            }
        }
        assert(box.seen==AlbumMask && priorSecret>=228);
    }
    KittenBox corrupt;
    assert(!corrupt.validSave());
    corrupt.seen=1; corrupt.untilSecret=1; corrupt.remaining=1;
    assert(!corrupt.validSave());
    corrupt.remaining=0; corrupt.last=300;
    assert(!corrupt.validSave());
}

int main() {
    testKittens();
    Schedule s;
    s.restart(0);
    assert(s.deadline == 3600000 && s.tick(3599999)==Event::None);
    assert(s.tick(3600000)==Event::Remind);
    s.remind(3601000);
    assert(s.deadline==3620000);
    assert(s.tick(3619999)==Event::None && s.tick(3620000)==Event::Lock);
    assert(s.tick(3620000)==Event::None && s.deadline==7220000);
    assert(s.tick(7450000)==Event::Remind && s.deadline==7470000);
    s.snooze(7459000);
    assert(s.deadline==7759000 && s.tick(7759000)==Event::Remind);
    s.screen(true,7761000);
    assert(s.deadline==0 && s.tick(9900000)==Event::None);
    s.screen(false,9900000);
    assert(s.deadline==13500000);
    s.pause(true,9901000);
    s.configure(37,9902000);
    s.screen(true,9903000);
    s.screen(false,9904000);
    assert(s.paused && !s.deadline && s.tick(11904000)==Event::None);
    s.pause(false,12000000);
    s.configure(37,12000001);
    assert(s.deadline==14220000);
    s.configure(1441,12000002);
    s.configure(0,12000003);
    assert(s.minutes==37 && valid(1) && valid(1440));
    s.configure(1,12000004);
    assert(s.deadline==12060004);

    Focus f;
    std::tm midnight{};
    midnight.tm_year=126; midnight.tm_mon=11; midnight.tm_mday=28; midnight.tm_isdst=-1;
    auto day=std::mktime(&midnight);
    f.begin(1000,day-60);
    f.begin(2000,day-59);
    assert(f.elapsed(56000)==55 && f.today(56000,day-5)==55);
    assert(f.today(74000,day+13)==13);
    f.finish(74000);
    f.finish(90000);
    assert(f.past.size()==1 && f.past[0].seconds==73 && f.today(99000,day+38)==13);
    f.begin(100000,day+39);
    f.finish(102999);
    assert(f.today(103000,day+42)==15);
    f.begin(110000,day+49);
    f.finish(110000);
    assert(f.past.size()==2);
    std::puts("Windows kitten, reminder and focus model tests passed");
}
