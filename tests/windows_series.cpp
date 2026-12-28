// Run in Windows or Wine with the repository root as working directory.
#include "../windows/series.hpp"
#include <cassert>
#include <fstream>
#include <iterator>

int main() {
    using namespace miao;
    Gdiplus::GdiplusStartupInput input;
    ULONG_PTR token;
    assert(Gdiplus::GdiplusStartup(&token,&input,nullptr)==Gdiplus::Ok);
    std::ifstream stream("series/collection.miao",std::ios::binary);
    std::string raw(std::istreambuf_iterator<char>{stream},{});
    Series data;
    assert(!raw.empty() && data.parse(raw,true));
    assert(data.titles.size()==data.keys.size()/10);
    assert(!data.images.empty() && data.cat(50).art==FirstExtra);
    KittenBox box;
    box.extend(data.keys);
    assert(box.count==CatCount+data.keys.size());
    std::minstd_rand rng(852);
    for (int i=0;i<500;++i) {
        auto id=box.draw(rng,false);
        assert(!data.cat(id).name.empty());
    }
    assert(box.seen.count()==box.count);
    raw[9]^=1;
    assert(!Series().parse(raw,false));
    assert(!Series().parse(raw.substr(0,150),false));
    Gdiplus::GdiplusShutdown(token);
    std::puts("Series decoding, draws, checksum and truncation checks passed");
}
