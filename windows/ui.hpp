#pragma once
#include "series.hpp"
#include "unbox.hpp"
#include <cmath>
#include <memory>

namespace miao {
namespace gd = Gdiplus;
using std::to_wstring;
enum class Page { Hidden, Main, Settings, History, Album, Preview, Reminder, Gallery };
constexpr int Parcel = 109;
constexpr int RoyalDusk=150, RoyalBox=153;
static_assert(110+std::size(SceneNames)<=RoyalDusk && RoyalBox<110+CatCount);
constexpr unsigned Ink=0x173f37, Green=0x18745b, Muted=0x526d63, Cream=0xfffdf7,
                   White=0xffffff, Mint=0xe6f1e9, Light=0xedf5eb, Peach=0xffd892;
constexpr unsigned RoyalInk=0x332356, RoyalEdge=0xedbb62, RoyalGold=0xffe3a4, RoyalDate=0xeee2ff;
inline gd::Color rgb(unsigned c) { return gd::Color(0xff000000u | c); }
inline int roundi(float n) { return static_cast<int>(std::lround(n)); }
inline wstring duration(long long n) {
    wchar_t b[40]{};
    swprintf(b, 40, L"%02d:%02d:%02d", int(n/3600), int(n/60%60), int(n%60));
    return b;
}
inline wstring stamp(std::time_t t, const wchar_t* fmt) {
    wchar_t b[64]{};
    auto tm = std::localtime(&t);
    if (tm) std::wcsftime(b, 64, fmt, tm);
    return b;
}

struct Sprite {
    IStream* stream = nullptr;
    std::unique_ptr<gd::Bitmap> bitmap;
    void release() {
        bitmap.reset();
        if (stream) stream->Release();
        stream = nullptr;
    }
    ~Sprite() { release(); }
    void draw(gd::Graphics& g, int id, float x,float y,float w,float h, float alpha, bool thumbnail, const Series& series) {
        if (!bitmap) {
            if (id>=FirstExtra) {
                const auto& png=series.images.at(id-FirstExtra);
                stream=SHCreateMemStream(reinterpret_cast<const BYTE*>(png.data()),UINT(png.size()));
            } else {
                auto res = FindResourceW(nullptr, MAKEINTRESOURCEW(id), RT_RCDATA);
                if (!res) return;
                const auto bytes = static_cast<const BYTE*>(LockResource(LoadResource(nullptr, res)));
                stream = SHCreateMemStream(bytes, SizeofResource(nullptr, res));
            }
            if (stream) bitmap.reset(gd::Bitmap::FromStream(stream));
            // Retain only compact thumbnails while the album is open.
            if (bitmap && thumbnail && bitmap->GetWidth() > 2*w) {
                auto mini = std::make_unique<gd::Bitmap>(roundi(2*w),roundi(2*h),PixelFormat32bppPARGB);
                gd::Graphics target(mini.get());
                target.SetInterpolationMode(gd::InterpolationModeHighQualityBilinear);
                if (target.DrawImage(bitmap.get(),0,0,roundi(2*w),roundi(2*h))==gd::Ok) {
                    release();
                    bitmap = std::move(mini);
                }
            }
        }
        if (!bitmap) return;
        if (alpha >= 1) {
            g.DrawImage(bitmap.get(), gd::RectF(x,y,w,h));
            return;
        }
        gd::ColorMatrix matrix{};
        for (int i=0;i<5;i++) matrix.m[i][i] = 1;
        matrix.m[3][3] = alpha;
        gd::ImageAttributes style;
        style.SetColorMatrix(&matrix);
        g.DrawImage(bitmap.get(),gd::RectF(x,y,w,h),0,0,float(bitmap->GetWidth()),
                    float(bitmap->GetHeight()),gd::UnitPixel,&style);
    }
};

struct Button {
    Command cmd;
    gd::RectF box;
};
struct View {
    HWND window = nullptr, input = nullptr;
    HFONT inputFont = nullptr;
    Schedule schedule;
    Focus focus;
    KittenBox collection;
    unsigned kitten = 0, albumPage = 0;
    Tick revealStart = 0;
    Page page = Page::Hidden;
    Tick previewEnd = 0;
    bool animations = true, blink = false;
    int width = 432, height = 510, offset = 0;
    float scale = 1;
    int hover = 0, keyboard = 0, pressed = 0;
    wstring message;
    Series series;
    bool syncing=false;
    wstring syncMessage, versionMessage;
    Sprite sprites[FirstExtra + MaxExtra - 101];
    std::vector<Button> controls;
    const wchar_t* typeface = L"Microsoft YaHei UI";

    void chooseFont() {
        for (auto name : {L"Microsoft YaHei UI", L"Microsoft YaHei", L"Noto Sans CJK SC",
                          L"SimHei", L"Arial"}) {
            gd::FontFamily family(name);
            if (family.IsAvailable()) { typeface = name; break; }
        }
    }
    wstring title(Tick time) const {
        if (schedule.paused) return L"已暂停提醒";
        if (schedule.locked) return L"屏幕已锁定";
        if (schedule.phase == Phase::Resting) return L"正在休息";
        auto left = schedule.deadline > time ? schedule.deadline - time : 0;
        return L"下次提醒  " + stamp(std::time(nullptr) + left / 1000, L"%H:%M");
    }
    bool large() const { return page==Page::Reminder || page==Page::Preview || page==Page::Gallery; }
    int hit(int x, int y) const {
        for (auto& b : controls) if (b.box.Contains(x/scale,y/scale)) return b.cmd;
        return 0;
    }
    int minutes() const {
        wchar_t value[8]{};
        GetWindowTextW(input, value, 8);
        wchar_t* end = nullptr;
        long n = std::wcstol(value, &end, 10);
        return *end || !valid(n) ? 0 : int(n);
    }
    void setMinutes(int n) {
        SetWindowTextW(input, to_wstring(std::clamp(n,1,1440)).c_str());
        SendMessageW(input, EM_SETSEL, 0, -1);
    }
    void removeInput() {
        if (input) DestroyWindow(input);
        if (inputFont) DeleteObject(inputFont);
        input = nullptr;
        inputFont = nullptr;
    }
    void layout(Page next) {
        removeInput();
        if (large() || page==Page::Album || next==Page::Hidden)
            for (auto& sprite : sprites) sprite.release();
        controls.clear();
        hover = keyboard = pressed = offset = 0;
        message.clear();
        if (next==Page::Album) {
            unsigned selected=page==Page::Gallery ? kitten : collection.last;
            albumPage=selected<collection.count ? selected/PageSize : 0;
            if (page==Page::Gallery) keyboard=FirstTile+kitten;
        }
        page = next;
        if (page == Page::Hidden) {
            ShowWindow(window, SW_HIDE);
            return;
        }
        POINT cursor{};
        GetCursorPos(&cursor);
        auto monitor = MonitorFromPoint(cursor, MONITOR_DEFAULTTONEAREST);
        MONITORINFO m{};
        m.cbSize = sizeof(m);
        GetMonitorInfoW(monitor, &m);
        const int workW = m.rcWork.right-m.rcWork.left, workH = m.rcWork.bottom-m.rcWork.top;
        if (large()) {
            width = std::min(workW, roundi((m.rcMonitor.right-m.rcMonitor.left)*.8944272f));
            height = std::min(workH, roundi((m.rcMonitor.bottom-m.rcMonitor.top)*.8944272f));
            scale = 1;
        } else {
            UINT dpi = 96, y = 96;
            GetDpiForMonitor(monitor, MDT_EFFECTIVE_DPI, &dpi, &y);
            int baseH = page==Page::Main ? 510 : page==Page::Album ? 579 : 566;
            int baseW = page==Page::Album ? 896 : 432;
            scale = std::min({dpi/96.f, workW/float(baseW), workH/float(baseH)});
            width = roundi(baseW*scale);
            height = roundi(baseH*scale);
        }
        int corner = roundi(44*scale);
        SetWindowRgn(window, CreateRoundRectRgn(0,0,width+1,height+1,corner,corner), FALSE);
        if (page == Page::Settings) {
            input = CreateWindowExW(0, L"EDIT", L"", WS_CHILD|WS_VISIBLE|ES_CENTER|ES_NUMBER|
                    ES_AUTOHSCROLL|WS_TABSTOP, roundi(140*scale),roundi(330*scale),
                    roundi(102*scale),roundi(40*scale), window, nullptr, GetModuleHandleW(nullptr), nullptr);
            inputFont = CreateFontW(-roundi(26*scale),0,0,0,FW_BOLD,0,0,0,DEFAULT_CHARSET,0,0,
                                    CLEARTYPE_QUALITY,0,typeface);
            SendMessageW(input, WM_SETFONT, reinterpret_cast<WPARAM>(inputFont), TRUE);
            SendMessageW(input, EM_SETLIMITTEXT, 6, 0);
            setMinutes(schedule.minutes);
        }
        const bool quiet = page == Page::Reminder;
        SetWindowPos(window, HWND_TOPMOST, m.rcWork.left+(workW-width)/2, m.rcWork.top+(workH-height)/2,
                     width, height, SWP_SHOWWINDOW|(quiet ? SWP_NOACTIVATE : 0));
        if (!quiet) { SetForegroundWindow(window); SetFocus(input ? input : window); }
        InvalidateRect(window, nullptr, FALSE);
        UpdateWindow(window);
    }

    void image(gd::Graphics& g,int id,float x,float y,float w,float h,float alpha=1) {
        if (alpha>0) sprites[id-101].draw(g,id,x,y,w,h,alpha,page==Page::Album,series);
    }
    void rounded(gd::GraphicsPath& p,float x,float y,float w,float h,float r) {
        float d = std::min({2*r,w,h});
        p.AddArc(x,y,d,d,180,90);
        p.AddArc(x+w-d,y,d,d,270,90);
        p.AddArc(x+w-d,y+h-d,d,d,0,90);
        p.AddArc(x,y+h-d,d,d,90,90);
        p.CloseFigure();
    }
    void box(gd::Graphics& g,float x,float y,float w,float h,float r,unsigned color) {
        if (w <= 0 || h <= 0) return;
        gd::SolidBrush brush(rgb(color));
        gd::GraphicsPath p;
        rounded(p,x,y,w,h,r);
        g.FillPath(&brush,&p);
    }
    void text(gd::Graphics& g,const wstring& t,float x,float y,float w,float h,float px,
              unsigned color=Ink,bool bold=false,gd::StringAlignment align=gd::StringAlignmentCenter) {
        gd::Font font(typeface, px, bold ? gd::FontStyleBold : gd::FontStyleRegular, gd::UnitPixel);
        gd::SolidBrush brush(rgb(color));
        gd::StringFormat fmt;
        fmt.SetAlignment(align);
        fmt.SetLineAlignment(gd::StringAlignmentCenter);
        fmt.SetFormatFlags(gd::StringFormatFlagsNoWrap);
        g.DrawString(t.c_str(),-1,&font,gd::RectF(x,y,w,h),&fmt,&brush);
    }
    void button(gd::Graphics& g, Command cmd, const wstring& label, float x,float y,float w,float h,
                unsigned bg=Mint, unsigned fg=Green,float px=15) {
        controls.push_back({cmd,gd::RectF(x,y,w,h)});
        const float r=h*.32f;
        if (keyboard==cmd) box(g,x-3,y-3,w+6,h+6,r+3,0xf2b25f);
        if (hover==cmd || pressed==cmd) bg=bg==Green ? 0x105e4b : bg==Peach ? 0xffc267 : 0xcde7d9;
        box(g,x,y,w,h,r,bg);
        text(g,label,x,y,w,h,px,fg,true);
    }

    void small(gd::Graphics& g, Tick time) {
        image(g,101,0,0,432,220);
        image(g,105,20,19,18,18);
        text(g,AppName,42,12,64,31,16,Ink,true);
        if (page==Page::Main) {
            button(g,Album,L"小猫图鉴",219,13,86,32,Cream,Green,14);
            button(g,Settings,L"设置",315,13,57,32,Cream,Green,14);
        }
        button(g,Hide,L"×",383,13,32,32,Cream,Green,21);
        auto heading = page == Page::Main ? title(time) : page == Page::Settings ? L"提醒间隔" :
                       L"专注记录";
        text(g,heading,8,231,416,39,26,Ink,true);
        const auto today = L"今日专注  " + duration(focus.today(time,std::time(nullptr)));
        if (page == Page::Main) {
            wstring info = focus.running ? L"我陪你一起专注，慢慢来喵～" : schedule.paused
                ? L"恢复后重新计时 " + to_wstring(schedule.minutes) + L" 分钟"
                : L"每 " + to_wstring(schedule.minutes) + L" 分钟休息 30 秒，整段空闲就跳过";
            text(g,message.empty()?info:message,10,272,412,26,15,Muted);
            box(g,28,313,376,104,19,Light);
            text(g,duration(focus.elapsed(time)),42,324,167,45,30,Green,true,gd::StringAlignmentNear);
            if (focus.running) button(g,StopFocus,L"■  结束专注",266,326,120,40,0xffded0,0x924425);
            else button(g,StartFocus,L"▶  开始专注",266,326,120,40,Peach,0x69411b);
            text(g,today,45,373,205,32,14,Muted,false,gd::StringAlignmentNear);
            button(g,History,L"专注记录  ›",277,373,110,32,Light,Green,14);
            button(g,schedule.paused ? Resume : Pause, schedule.paused ? L"恢复提醒" : L"暂停提醒",28,437,182,46);
            button(g,Rest,L"现在休息",222,437,182,46,Green,White);
        } else if (page == Page::Settings) {
            text(g,L"选一个常用间隔，或直接输入分钟数",10,272,412,26,15,Muted);
            box(g,28,313,376,122,19,Light);
            box(g,135,325,112,50,12,White);
            text(g,L"分钟",250,325,54,50,16,Ink,true);
            button(g,Minus,L"−",75,328,44,44,0xd4e9da,Green,22);
            button(g,Plus,L"+",315,328,44,44,0xd4e9da,Green,22);
            int i=0;
            for (int n : {20,30,45,60}) {
                bool selected = n==minutes();
                button(g,Command(100+n),to_wstring(n)+L" 分钟",44+88*i++,386,80,35,
                       selected ? Peach : Cream, selected ? 0x69411b : Green,14);
            }
            auto note = !message.empty() ? message : minutes() ? L"整个提醒间隔没有键鼠操作就跳过"
                                                               : L"请输入 1 到 1440 之间的整数";
            text(g,note,10,444,412,30,14,message.empty() && minutes() ? Muted : 0xac3724);
            button(g,Back,L"取消",28,492,182,46);
            button(g,Save,L"保存设置",222,492,182,46,Green,White);
        } else if (page == Page::History) {
            text(g,today,10,272,412,26,15,Muted);
            int total = std::min(30,int(focus.past.size()));
            if (!total) text(g,L"结束专注后，记录会出现在这里。",10,365,412,40,15,Muted);
            for (int i=0;i<5 && i+offset<total;++i) {
                const auto& row = focus.past[focus.past.size()-1-offset-i];
                text(g,stamp(row.start,L"%Y-%m-%d   %H:%M"),40,306+i*35,210,35,15,Muted,false,gd::StringAlignmentNear);
                text(g,duration(row.seconds),250,306+i*35,135,35,15,Green,true,gd::StringAlignmentFar);
            }
            if (offset>0) button(g,Previous,L"上一页",28,495,104,43);
            button(g,Back,L"返回",149,495,134,43,Green,White);
            if (offset+5<total) button(g,Next,L"下一页",300,495,104,43);
        }
    }

    void portrait(gd::Graphics& g, int id, float center, float y, float unit,
                  float alpha=1, bool eyes=true) {
        image(g,id,center-400*unit,y,800*unit,460*unit,alpha);
        if (id!=Parcel && eyes)
            image(g,104,center-105*unit,y+216*unit,210*unit,64*unit,alpha);
    }
    int sceneFor(unsigned id) const {
        return special(id) ? RoyalDusk+int((id/PageSize)%3) : series.cat(id).scene;
    }
    void album(gd::Graphics& g) {
        image(g,105,22,20,18,18);
        text(g,AppName,44,13,64,31,16,Ink,true);
        button(g,Hide,L"×",846,13,32,32,Mint,Green,21);
        text(g,L"小猫图鉴",0,30,896,40,27,Ink,true);
        unsigned discovered=0;
        for (unsigned i=0; i<collection.count; ++i) discovered+=collection.collected(i);
        text(g,L"已遇见 "+to_wstring(discovered)+L" / "+to_wstring(collection.count)
             +L" 只  ·  "+(syncMessage.empty() ? L"点击已遇见的小猫，重温初遇" : syncMessage),0,71,896,26,15,Muted);
        wstring version=wstring(L"当前 ")+AppVersion;
        if (!versionMessage.empty()) version+=L" · "+versionMessage;
        text(g,version,0,98,896,24,14,Green);
        text(g,series.title(albumPage)+L"   ·   "+to_wstring(albumPage+1)+L" / "
             +to_wstring(collection.count/PageSize),308,137,280,35,18,Green,true);
        if (albumPage>0) button(g,Previous,L"上一页",211,137,97,35,Mint,Green,14);
        else text(g,L"上一页",211,137,97,35,14,0xa3b8af,true);
        if (albumPage+1<collection.count/PageSize) button(g,Next,L"下一页",588,137,97,35,Mint,Green,14);
        else text(g,L"下一页",588,137,97,35,14,0xa3b8af,true);
        for (unsigned slot=0; slot<PageSize; ++slot) {
            unsigned i=albumPage*PageSize+slot;
            const auto& cat=series.cat(i);
            bool rare=special(i), known=collection.collected(i);
            const float x=24+172*(slot%5), y=190+154*(slot/5), w=160;
            if (known) {
                Command cmd=Command(FirstTile+i);
                controls.push_back({cmd,gd::RectF(x,y,w,142)});
                if (keyboard==cmd || hover==cmd || pressed==cmd) {
                    box(g,x-4,y-4,w+8,150,20,keyboard==cmd ? 0xf2b25f : Green);
                    box(g,x-1,y-1,w+2,144,17,pressed==cmd ? Mint : Light);
                }
            }
            gd::GraphicsPath tile;
            if (rare) {
                box(g,x,y,w,142,16,RoyalEdge);
                box(g,x+2,y+2,w-4,138,14,RoyalInk);
                rounded(tile,x+2,y+2,w-4,90,14);
            } else rounded(tile,x,y,w,92,16);
            auto state=g.Save();
            g.SetClip(&tile);
            if (known) {
                image(g,sceneFor(i),x,y,w,92);
                portrait(g,cat.art,x+w/2,y,.2f);
            } else if (rare) image(g,RoyalBox,x,y,w,92);
            else {
                box(g,x,y,w,92,16,Mint);
                portrait(g,Parcel,x+w/2,y,.2f);
            }
            g.Restore(state);
            auto first=collection.obtained[i];
            wstring date=first ? stamp(first,L"%Y-%m-%d %H:%M:%S") : L"旧版已收集";
            if (rare) {
                wstring caption=known ? cat.name : L"隐藏款";
                text(g,L"★ "+caption+L" ★",x,y+92,w,26,14,RoyalGold,true);
                text(g,known ? date : L"等待相遇",x,y+116,w,20,12,RoyalDate);
            } else {
                wstring prefix=(i<9 ? L"0" : L"")+to_wstring(i+1);
                text(g,prefix+L"  "+(known ? cat.name : L"未遇见"),x,y+94,w,28,15,known ? Ink : Muted,known);
                if (known) text(g,date,x,y+120,w,22,12,Muted);
            }
        }
        button(g,Back,L"返回",176,507,172,46);
        button(g,Preview,L"试抽一只",362,507,172,46);
        if (syncing) text(g,L"正在更新…",548,507,172,46,15,Muted,true);
        else button(g,SyncSeries,L"更新盲盒",548,507,172,46,Green,White);
    }
    void largeCard(gd::Graphics& g, Tick time) {
        const bool gallery = page == Page::Gallery;
        const bool preview = page == Page::Preview;
        const float s=std::min(width/1060.f,height/900.f), center=width/2.f;
        const float scene=gallery ? std::min(height*.68f,width*.535f) : std::min(height*.52f,width*.52f);
        const float unit=scene/460.f;
        const auto& cat=series.cat(kitten);
        const Tick elapsed=animations ? time-revealStart : unbox::Duration;
        const bool opening=elapsed<unbox::CaptionAt;
        image(g,sceneFor(kitten),0,0,width,scene);
        if (elapsed<unbox::Duration) {
            auto state=g.Save();
            g.SetClip(gd::RectF(0,0,float(width),scene));
            g.TranslateTransform(center-400*unit,0);
            g.ScaleTransform(unit,unit);
            unbox::paint(g,float(elapsed),
                [&](int id,float alpha) { image(g,id,0,0,800,460,alpha); },
                [&](float y,float size,float alpha) { portrait(g,cat.art,400,y,size,alpha,!blink); });
            g.Restore(state);
        } else portrait(g,cat.art,center,0,unit,1,!blink);
        box(g,30*s,22*s,142*s,48*s,24*s,Cream);
        image(g,105,45*s,33*s,26*s,26*s);
        text(g,AppName,74*s,24*s,86*s,43*s,23*s,Ink,true);
        if (preview || gallery) button(g,Hide,L"×",width-62*s,20*s,42*s,42*s,Cream,Green,24*s);
        else if (focus.running) {
            box(g,width-248*s,24*s,220*s,44*s,22*s,Cream);
            text(g,L"本次专注  "+duration(focus.elapsed(time)),width-248*s,24*s,220*s,44*s,18*s,Green,true);
        }
        const float y = scene + (height-scene-(gallery ? 236 : 352)*s)/2 + 30*s;
        bool rare=special(kitten);
        wstring tag=opening ? L"休息盲盒" : rare ? wstring(L"★ 隐藏款  ·  ")+cat.name
                         : (kitten<9 ? L"No. 0" : L"No. ")+to_wstring(kitten+1)+L"   ·   "+cat.name;
        float tagWidth=(opening ? 118 : rare ? 248 : 234)*s;
        if (rare) box(g,center-tagWidth/2-2*s,y-32*s,tagWidth+4*s,38*s,19*s,RoyalEdge);
        box(g,center-tagWidth/2,y-30*s,tagWidth,34*s,17*s,rare ? RoyalInk : Mint);
        text(g,tag,center-tagWidth/2,y-30*s,tagWidth,34*s,17*s,rare ? RoyalGold : Green,true);
        text(g,opening ? L"猜猜谁来啦？" : cat.greeting,0,y+8*s,width,65*s,43*s,Ink,true);
        if (gallery) {
            auto first=collection.obtained[kitten];
            wstring date=first ? L"初遇  "+stamp(first,L"%Y-%m-%d %H:%M:%S") : L"旧版已收集";
            text(g,series.title(kitten/PageSize)+L"   ·   "+date,0,y+74*s,width,36*s,20*s,Muted);
            button(g,Album,L"返回图鉴",center-(animations ? 265 : 128)*s,y+136*s,256*s,60*s,Mint,Green,22*s);
            if (animations) button(g,Replay,L"重播动效",center+9*s,y+136*s,256*s,60*s,Green,White,22*s);
            return;
        }
        const wchar_t* prompts[] = {L"看看远处",L"起身动一动",L"喝杯水"};
        const float positions[] = {-322, -86, 176};
        for (int i=0;i<3;i++) {
            float x=center+positions[i]*s;
            image(g,106+i,x,y+88*s,58*s,58*s);
            text(g,prompts[i],x+68*s,y+88*s,150*s,58*s,26*s,Ink,true,gd::StringAlignmentNear);
            if (i) box(g,x-31*s,y+104*s,2*s,26*s,s,0xd7e7dc);
        }
        const auto end = preview ? previewEnd : schedule.deadline;
        const auto left = end>time ? end-time : 0;
        auto sec=to_wstring((left+999)/1000);
        text(g,(preview ? L"试抽预览 · " : L"休息中 · ")+sec+L" 秒后自动关闭",
             0,y+170*s,width,40*s,21*s,Muted,true);
        box(g,center-288*s,y+221*s,576*s,8*s,4*s,Mint);
        box(g,center-288*s,y+221*s,576*s*std::min(1.f,float(left)/BreakTime),8*s,4*s,0x58aa8a);
        button(g,preview ? Preview : SnoozeNow,preview ? L"再抽一只" : L"推迟 5 分钟",
               center-288*s,y+256*s,279*s,64*s,Mint,Green,22*s);
        button(g,Hide,preview ? L"结束预览" : L"休息好了",
               center+9*s,y+256*s,279*s,64*s,Green,White,22*s);
    }
    void paint(HDC dc) {
        if (page==Page::Hidden) return;
        HDC buffer=CreateCompatibleDC(dc);
        HBITMAP bitmap=CreateCompatibleBitmap(dc,width,height);
        auto old=SelectObject(buffer,bitmap);
        {
            gd::Graphics g(buffer);
            g.SetSmoothingMode(gd::SmoothingModeAntiAlias);
            g.SetInterpolationMode(gd::InterpolationModeBilinear);
            g.SetTextRenderingHint(gd::TextRenderingHintAntiAliasGridFit);
            g.Clear(rgb(Cream));
            g.ScaleTransform(scale,scale);
            controls.clear();
            if (large()) largeCard(g,now());
            else if (page==Page::Album) album(g);
            else small(g,now());
        }
        BitBlt(dc,0,0,width,height,buffer,0,0,SRCCOPY);
        SelectObject(buffer,old);
        DeleteObject(bitmap);
        DeleteDC(buffer);
    }
};
} // namespace miao
