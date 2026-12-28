// Native model tests use simulated timestamps. No Windows APIs or screen locks.
#include "../windows/model.hpp"
#include <cassert>
#include <cstdio>

using namespace miao;

void testVersions() {
    assert(versionParts(L"v1.4")==versionParts(L"1.4.0"));
    assert(versionParts(L"1.10")>versionParts(L"v1.9.999999"));
    assert(versionParts(L"v1.4.1")>versionParts(L"1.4"));
    assert(versionParts(L"000002.000000")>versionParts(L"1.999999.999999"));
    for (auto bad : {L"",L"v",L"1",L"v.4",L"v1.",L"1..0",L"v1.4.",L"1.2.3.4",
                     L"1.4-rc1",L"v1.4+foo",L"1.-4",L"1.1234567",L"V1.4",L"v1.４",L"1.4\n"})
        assert(!versionParts(bad));
    std::wstring base=L"https://github.com/Jeffry-wen/miaobreak/releases/tag/";
    assert(releaseStatus(base+AppVersion)==L"最新正式版 "+std::wstring(AppVersion)+L" · 已是最新");
    assert(releaseStatus(base+L"0.1")==L"最新正式版 v0.1 · 本机版本较新");
    assert(releaseStatus(base+L"v999999.0")==L"最新正式版 v999999.0 · 有新版本");
    for (auto bad : {L"http://github.com/Jeffry-wen/miaobreak/releases/tag/v1.5",
                     L"https://github.com/other/miaobreak/releases/tag/v1.5",
                     L"https://github.com/Jeffry-wen/miaobreak/releases/tag/v1.5?test",
                     L"/Jeffry-wen/miaobreak/releases/tag/v1.5",L""})
        assert(releaseStatus(bad)==L"最新版本检查失败");
}

void testKittens() {
    static_assert(CatCount==50 && PageCount==5 && PageSize==10);
    std::minstd_rand rng(75);
    KittenBox preview;
    Mask group=0;
    for (unsigned i=1; i<=135; ++i) {
        unsigned before=preview.last;
        auto cat=preview.draw(rng,true);
        assert(!special(cat) && cat!=before && preview.seen.none() && !preview.untilSecret);
        assert(!group[cat]);
        group|=bit(cat);
        if (i%45==0) {
            assert(group==RegularMask);
            group=0;
        }
    }
    for (unsigned first : {0u,1u,12u}) {
        KittenBox box;
        box.untilSecret=first;
        unsigned priorSecret=0;
        Mask normal=0, rare=0;
        for (unsigned i=1; i<=240; ++i) {
            auto before=box.last;
            auto old=box;
            auto id=box.draw(rng,false,1700000000+i);
            assert(id!=before && box.validSave() && box.collected(id));
            assert(box.obtained[id]==(old.collected(id) ? old.obtained[id] : 1700000000+i));
            if (special(id)) {
                assert(box.remaining==old.remaining);
                if (!priorSecret && first) assert(i==first);
                if (priorSecret) assert(i-priorSecret>=7);
                assert(i-priorSecret<=12);
                priorSecret=i;
                assert(!rare[id]);
                rare|=bit(id);
                if (rare==RareMask) rare=0;
            } else {
                assert(!normal[id]);
                normal|=bit(id);
                if (normal==RegularMask) normal=0;
            }
            if (i==60) assert(box.seen==AlbumMask);
        }
        assert(box.seen==AlbumMask && priorSecret>=228);
        FILE* f=std::tmpfile();
        assert(f);
        box.write(f);
        std::rewind(f);
        KittenBox restored;
        assert(restored.restore(f));
        std::fclose(f);
        assert(restored.last==box.last && restored.seen==box.seen);
        assert(restored.remaining==box.remaining && restored.rareRemaining==box.rareRemaining);
        for (unsigned i=0; i<CatCount; ++i) assert(restored.obtained[i]==box.obtained[i]);
    }
    auto read=[](const char* raw,KittenBox& box) {
        FILE* f=std::tmpfile();
        assert(f);
        std::fputs(raw,f);
        std::rewind(f);
        bool ok=box.restore(f);
        std::fclose(f);
        return ok;
    };
    KittenBox expanded;
    std::string old="v2 1 2 0 0 6\n1700000000";
    for (unsigned i=1;i<50;i++) old+=" 0";
    assert(read(old.c_str(),expanded));
    std::vector<std::string> keys;
    for (unsigned i=0;i<30;i++) keys.push_back("night_"+std::to_string(i));
    expanded.extend(keys);
    assert(expanded.count==80 && expanded.remaining[78]);
    for (int i=0;i<140;++i) expanded.draw(rng,false);
    assert(expanded.obtained[0]==1700000000 && expanded.seen.count()==80);
    FILE* out=std::tmpfile();
    expanded.write(out);
    std::rewind(out);
    KittenBox loaded;
    assert(loaded.restore(out));
    std::fclose(out);
    loaded.extend(keys);
    assert(loaded.count==80 && loaded.seen==expanded.seen);
    assert(loaded.obtained[79]==expanded.obtained[79]);
    std::swap(keys[1],keys[2]);
    assert(!loaded.accepts(keys));

    KittenBox migrated;
    assert(read("v1 127 0 6 1\n",migrated));
    assert(migrated.last==9 && migrated.seen==(Mask(63)|bit(9)) && !migrated.collected(6));
    assert(migrated.draw(rng,false)!=9);
    for (int i=0;i<120;i++) migrated.draw(rng,false);
    assert(migrated.seen==AlbumMask && !migrated.obtained[9] && !migrated.obtained[0]);
    for (auto invalid : {"v1 1 1 0 5","v1 127 0 7 1","v2 7 8 1 0 3","v1 1 0 0 12 junk"}) {
        KittenBox corrupt;
        assert(!read(invalid,corrupt));
    }
}

int main() {
    testVersions();
    testKittens();
    Schedule s;
    s.restart(0);
    assert(s.deadline == 3600000 && s.tick(3599999)==Event::None);
    assert(s.tick(3600000)==Event::Remind);
    s.remind(3601000);
    assert(s.deadline==3630000);
    assert(s.tick(3629999)==Event::None && s.tick(3630000)==Event::Close);
    assert(s.tick(3630000)==Event::None && s.deadline==7230000);
    assert(s.tick(7450000)==Event::Remind && s.deadline==7480000);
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

    s.restart(0);
    assert(s.tick(60000,true)==Event::Skip && s.deadline==120000);
    assert(s.tick(120000)==Event::Remind && s.tick(150000,true)==Event::Close);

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
    std::puts("Windows version, kitten, reminder and focus model tests passed");
}
