// MiaoBreak · Jeffry＆Lumos
#include "ui.hpp"

namespace miao {
constexpr UINT FinishQuit = WM_APP + 12;
struct App : View {
    Store data;
    KittenBox previewBox;
    std::minstd_rand rng{unsigned(now()) ^ GetCurrentProcessId() ^ unsigned(std::time(nullptr))};
    NOTIFYICONDATAW tray{};
    UINT taskbar = RegisterWindowMessageW(L"TaskbarCreated");
    Tick checkpoint=0;
    bool subscribed=false;
    enum { Wake=1, Blink, SyncPoll, Subscribe };

    void notify(const wchar_t* note) {
        tray.uFlags = NIF_INFO;
        lstrcpynW(tray.szInfoTitle,AppName,64);
        lstrcpynW(tray.szInfo,note,256);
        tray.dwInfoFlags = NIIF_WARNING;
        Shell_NotifyIconW(NIM_MODIFY,&tray);
    }
    void updateTray(bool add=false) {
        tray.cbSize=sizeof(tray);
        tray.hWnd=window;
        tray.uID=1;
        tray.uCallbackMessage=TrayEvent;
        tray.hIcon=LoadIconW(GetModuleHandleW(nullptr),MAKEINTRESOURCEW(1));
        tray.uFlags=NIF_ICON | NIF_MESSAGE | NIF_TIP;
        wstring tip=wstring(AppName)+L" "+AppVersion+L" · "+title(now());
        if (focus.running) tip+=L" · 专注中";
        lstrcpynW(tray.szTip,tip.c_str(),128);
        Shell_NotifyIconW(add ? NIM_ADD : NIM_MODIFY,&tray);
    }
    void subscribe() {
        subscribed = WTSRegisterSessionNotification(window,NOTIFY_FOR_THIS_SESSION) != FALSE;
        if (subscribed) KillTimer(window,Subscribe);
        else SetTimer(window,Subscribe,30000,nullptr);
    }
    void start(bool resume) {
        chooseFont();
        data.load(schedule,focus);
        data.loadAlbum(collection);
        Series cached;
        if (cached.parse(Series::cached(data),false) && collection.accepts(cached.keys)) {
            series=std::move(cached);
            collection.extend(series.keys);
            previewBox.extend(series.keys);
        }
        schedule.restart(now());
        if (resume && !focus.past.empty()) {
            const auto last=focus.past.back();
            auto elapsed=std::time(nullptr)-last.start;
            if (elapsed>=last.seconds && elapsed<=last.seconds+15 && Tick(elapsed)*1000<now()) {
                focus.past.pop_back();
                focus.begin(now()-elapsed*1000,last.start);
                checkpoint=now()+60000;
            }
        }
        subscribe();
        updateTray(true);
        arm();
    }
    void saveFocus(bool finish) {
        if (!focus.running) return;
        Tick time=now();
        if (finish) focus.finish(time);
        if (!data.save(focus,time)) notify(L"专注记录无法保存，请检查本地存储空间。");
        checkpoint=finish ? 0 : time+60000;
    }
    void playReveal() {
        BOOL enabled=TRUE;
        SystemParametersInfoW(SPI_GETCLIENTAREAANIMATION,0,&enabled,0);
        animations=enabled;
        blink=false;
        revealStart=now();
        if (animations) SetTimer(window,Blink,2600,nullptr);
        else KillTimer(window,Blink);
    }
    void show(Page target) {
        KillTimer(window,Blink);
        if (target==Page::Preview || target==Page::Reminder) {
            const bool preview=target==Page::Preview;
            kitten=(preview ? previewBox : collection).draw(rng,preview);
            if (!preview && !data.saveAlbum(collection))
                notify(L"小猫图鉴暂时无法保存，请检查本地存储空间。");
        }
        if (target==Page::Preview || target==Page::Reminder || target==Page::Gallery)
            playReveal();
        layout(target);
        if (target==Page::Reminder) schedule.deadline=now()+BreakTime;
    }
    // No polling in the background. Only wake for a scheduled event or a visible clock.
    void arm() {
        KillTimer(window,Wake);
        Tick time=now(), next=0;
        auto wakeAt=[&](Tick when){ if (when && (!next || when<next)) next=when; };
        wakeAt(schedule.deadline);
        wakeAt(checkpoint);
        if (focus.running && (page==Page::Main || page==Page::History)) wakeAt(time+1000);
        if (large()) {
            if (animations && time < revealStart+unbox::Duration)
                wakeAt(std::min(time+20,revealStart+unbox::Duration));
            // Gallery replays have no countdown, including when reminders are paused.
            if (page!=Page::Gallery) {
                Tick end=page==Page::Preview ? previewEnd : schedule.deadline;
                if (end>time) wakeAt(time+1+(end-time-1)%1000);
                else wakeAt(time+1);
            }
        }
        if (next) SetTimer(window,Wake,UINT(next>time ? next-time : 1),nullptr);
    }
    Download<std::string,fetchSeries> seriesTask;
    Download<wstring,fetchRelease> releaseTask;

    void startSync() {
        if (syncing || page!=Page::Album) return;
        syncMessage=L"无法开始更新，请稍后重试";
        versionMessage=L"最新版本检查失败";
        if (!SetTimer(window,SyncPoll,180,nullptr)) return;
        if (seriesTask.start()) syncMessage=L"正在从 GitHub 检查新系列…";
        if (releaseTask.start()) versionMessage=L"正在检查最新版本…";
        syncing=seriesTask.pending() || releaseTask.pending();
        if (!syncing) KillTimer(window,SyncPoll);
    }
    void applySeries(const std::string& bytes) {
        Series next;
        syncMessage=L"更新包校验失败，已保留原有盲盒";
        if (!next.parse(bytes,true) || !collection.accepts(next.keys) || next.revision<series.revision)
            return;
        if (next.revision==series.revision) {
            if (next.digest==series.digest) syncMessage=L"已是最新系列";
            return;
        }
        if (!data.replace(L"series.miao",[&](FILE* f) {
            std::fwrite(bytes.data(),1,bytes.size(),f);
        })) {
            syncMessage=L"保存失败，请检查存储空间后重试";
            return;
        }
        unsigned oldCount=collection.count;
        collection.extend(next.keys);
        previewBox.extend(next.keys);
        series=std::move(next);
        for (auto& sprite : sprites) sprite.release();
        if (collection.count>oldCount) {
            if (page==Page::Album) albumPage=oldCount/PageSize;
            syncMessage=L"新来了 "+to_wstring(collection.count-oldCount)+L" 只小猫，休息时来相遇吧！";
        } else syncMessage=L"盲盒内容已更新";
    }
    void finishSync() {
        bool packDone=seriesTask.poll([&](const std::string* bytes) {
            if (bytes) applySeries(*bytes);
            else syncMessage=L"更新失败，请检查网络后重试";
        });
        bool checkDone=releaseTask.poll([&](const wstring* location) {
            versionMessage=location ? releaseStatus(*location) : L"最新版本检查失败";
        });
        syncing=seriesTask.pending() || releaseTask.pending();
        if (!syncing) KillTimer(window,SyncPoll);
        if ((packDone && large()) || ((packDone || checkDone) && page==Page::Album))
            InvalidateRect(window,nullptr,FALSE);
    }
    void timer(UINT id) {
        if (id==Subscribe) { subscribe(); return; }
        if (id==Blink) {
            if (!large() || !animations) return;
            blink=!blink;
            SetTimer(window,Blink,blink ? 150 : 3250,nullptr);
            InvalidateRect(window,nullptr,FALSE);
            return;
        }
        if (id==SyncPoll) { finishSync(); return; }
        Tick time=now();
        if (focus.running && time>=checkpoint) saveFocus(false);
        if (page==Page::Preview && time>=previewEnd) show(Page::Hidden);
        bool idle=false;
        if (schedule.deadline && time>=schedule.deadline && schedule.phase!=Phase::Resting) {
            LASTINPUTINFO last{sizeof(last),0};
            if (GetLastInputInfo(&last)) idle=DWORD(GetTickCount()-last.dwTime)>=schedule.minutes*60000u;
        }
        Event event=schedule.tick(time,idle);
        if (event==Event::Remind) show(Page::Reminder);
        if (event==Event::Close) show(Page::Hidden);
        if (event!=Event::None) updateTray();
        if (page!=Page::Hidden) InvalidateRect(window,nullptr,FALSE);
        arm();
    }
    void session(bool locked, bool waking=false) {
        show(Page::Hidden);
        if (locked || waking) saveFocus(true);
        if (waking) schedule.restart(now());
        else schedule.screen(locked,now());
        updateTray();
        arm();
    }
    void closePage() {
        if (page==Page::Reminder) schedule.restart(now());
        show(page==Page::Gallery ? Page::Album : Page::Hidden);
    }
    LRESULT command(Command c) {
        if (c==Ping) return 1;
        if (c==Quit) {
            // Acknowledge the request before Windows tears down controls and the tray icon.
            PostMessageW(window,FinishQuit,0,0);
            return focus.running ? 2 : 1;
        }
        if (schedule.locked && c!=Pause && c!=Resume) return 0;
        if (page==Page::Reminder && c!=Pause && c!=StopFocus && c!=SnoozeNow && c!=Hide)
            return 0;
        switch (c) {
        case Show: case Back: show(Page::Main); break;
        case Settings: show(Page::Settings); break;
        case History: show(Page::History); break;
        case Album: show(Page::Album); break;
        case Replay:
            if (page!=Page::Gallery) return 0;
            playReveal();
            break;
        case Preview: previewEnd=now()+BreakTime; show(Page::Preview); break;
        case Pause: case Resume:
            schedule.pause(c==Pause,now());
            if (page==Page::Reminder) show(Page::Hidden);
            if (page==Page::Main) message.clear();
            break;
        case StartFocus:
            if (!focus.running) {
                focus.begin(now(),std::time(nullptr));
                checkpoint=now()+60000;
                message.clear();
            }
            break;
        case StopFocus:
            if (focus.running) {
                wstring saved=duration(focus.elapsed(now()));
                saveFocus(true);
                if (page==Page::Main) message=L"辛苦啦！这次专注了 "+saved;
            }
            break;
        case Rest: schedule.remind(now()); show(Page::Reminder); break;
        case SyncSeries: startSync(); break;
        case SnoozeNow: schedule.snooze(now()); show(Page::Hidden); break;
        case Hide: closePage(); break;
        case Previous: case Next:
            if (page==Page::Album) {
                if ((c==Previous && albumPage==0) || (c==Next && albumPage+1>=collection.count/PageSize)) break;
                if (c==Previous) --albumPage; else ++albumPage;
                // Don't accumulate decoded thumbnails while browsing the album.
                for (auto& sprite : sprites) sprite.release();
                hover=keyboard=0;
            } else if (page==Page::History) {
                offset=std::clamp(offset+(c==Previous ? -5 : 5),0,25);
            }
            break;
        case Save: {
            int value=minutes();
            if (!valid(value)) { SetFocus(input); break; }
            if (!data.settings(value)) { message=L"保存失败，请检查配置目录的写入权限"; break; }
            schedule.configure(value,now());
            show(Page::Main);
            message=L"已保存，每 "+to_wstring(value)+L" 分钟提醒一次";
            break;
        }
        case Minus: case Plus: setMinutes(minutes()+(c==Plus ? 1 : -1)); break;
        case Preset20: case Preset30: case Preset45: case Preset60: setMinutes(c-100); break;
        default: {
            if (page!=Page::Album || c<FirstTile || c>LastTile) return 0;
            unsigned id=c-FirstTile;
            if (id>=collection.count || id/PageSize!=albumPage || !collection.collected(id)) return 0;
            kitten=id;
            show(Page::Gallery);
            break;
        }
        }
        if (page!=Page::Hidden) InvalidateRect(window,nullptr,FALSE);
        arm();
        updateTray();
        return 1;
    }
    void menu() {
        HMENU popup=CreatePopupMenu();
        auto item=[&](Command cmd, const wstring& label, bool enabled=true) {
            AppendMenuW(popup, MF_STRING | (enabled?0:MF_GRAYED),cmd,label.c_str());
        };
        bool normal=page!=Page::Reminder;
        item(Show,title(now()),normal);
        AppendMenuW(popup,MF_SEPARATOR,0,nullptr);
        if (focus.running) item(StopFocus,L"结束专注  "+duration(focus.elapsed(now())));
        else item(StartFocus,L"开始专注",normal);
        item(History,L"专注记录…",normal);
        AppendMenuW(popup,MF_SEPARATOR,0,nullptr);
        item(Rest,L"现在休息…",normal);
        item(schedule.paused ? Resume : Pause,schedule.paused ? L"恢复提醒" : L"暂停提醒");
        item(Settings,L"提醒设置…",normal);
        item(Album,L"小猫图鉴…",normal);
        AppendMenuW(popup,MF_SEPARATOR,0,nullptr);
        item(Quit,L"退出望远喵");
        POINT p{};
        GetCursorPos(&p);
        SetForegroundWindow(window);
        int chosen=TrackPopupMenu(popup,TPM_RETURNCMD|TPM_RIGHTBUTTON,p.x,p.y,0,window,nullptr);
        DestroyMenu(popup);
        PostMessageW(window,WM_NULL,0,0);
        if (chosen) command(Command(chosen));
    }
    bool key(WPARAM vk) {
        if (vk==VK_ESCAPE) { command(Hide); return true; }
        if (page==Page::Album) {
            if (vk==VK_LEFT || vk==VK_PRIOR) { command(Previous); return true; }
            if (vk==VK_RIGHT || vk==VK_NEXT) { command(Next); return true; }
        }
        if (vk==VK_TAB && !controls.empty()) {
            int count=int(controls.size()), i=0;
            while (i<count && controls[i].cmd!=keyboard) i++;
            bool back=GetKeyState(VK_SHIFT)<0;
            i=i==count ? (back ? count-1 : 0) : (i+(back ? count-1 : 1))%count;
            keyboard=controls[i].cmd;
            SetFocus(window);
            InvalidateRect(window,nullptr,FALSE);
            return true;
        }
        if (vk==VK_RETURN && GetFocus()==input && input) { command(Save); return true; }
        if ((vk==VK_RETURN || vk==VK_SPACE) && keyboard) { command(Command(keyboard)); return true; }
        return false;
    }
    LRESULT handle(UINT msg, WPARAM w, LPARAM l) {
        if (msg==taskbar && taskbar) { updateTray(true); return 0; }
        switch (msg) {
        case Control:
            if (w>=Ping && w<=Album) return command(Command(w));
            return 0;
        case TrayEvent:
            if (l==WM_RBUTTONUP) menu();
            else if (l==WM_LBUTTONUP) command(Show);
            return 0;
        case WM_WTSSESSION_CHANGE:
            if (w==WTS_SESSION_LOCK || w==WTS_SESSION_UNLOCK) session(w==WTS_SESSION_LOCK);
            return 0;
        case WM_POWERBROADCAST:
            if (w==PBT_APMSUSPEND || w==PBT_APMRESUMEAUTOMATIC || w==PBT_APMRESUMESUSPEND)
                session(false,true);
            return TRUE;
        case WM_TIMER: timer(UINT(w)); return 0;
        case WM_PAINT: {
            PAINTSTRUCT ps{};
            HDC dc=BeginPaint(window,&ps);
            paint(dc);
            EndPaint(window,&ps);
            return 0;
        }
        case WM_ERASEBKGND: return 1;
        case WM_COMMAND:
            if (HIWORD(w)==EN_CHANGE && input) {
                message.clear();
                InvalidateRect(window,nullptr,FALSE);
            }
            break;
        case WM_CTLCOLOREDIT:
            SetTextColor(reinterpret_cast<HDC>(w), RGB(24,94,77));
            return reinterpret_cast<LRESULT>(GetStockObject(WHITE_BRUSH));
        case WM_MOUSEMOVE: {
            int cmd=hit(GET_X_LPARAM(l),GET_Y_LPARAM(l));
            if (cmd!=hover) {
                hover=cmd;
                TRACKMOUSEEVENT t{sizeof(t),TME_LEAVE,window,0};
                TrackMouseEvent(&t);
                InvalidateRect(window,nullptr,FALSE);
            }
            SetCursor(LoadCursorW(nullptr,cmd?IDC_HAND:IDC_ARROW));
            return 0;
        }
        case WM_MOUSELEAVE: hover=0; InvalidateRect(window,nullptr,FALSE); return 0;
        case WM_LBUTTONDOWN:
            pressed=hit(GET_X_LPARAM(l),GET_Y_LPARAM(l));
            keyboard=0;
            if (pressed) SetCapture(window);
            else if (!large()) SendMessageW(window,WM_NCLBUTTONDOWN,HTCAPTION,0);
            return 0;
        case WM_LBUTTONUP: {
            int cmd=pressed;
            pressed=0;
            ReleaseCapture();
            if (cmd && hit(GET_X_LPARAM(l),GET_Y_LPARAM(l))==cmd) command(Command(cmd));
            return 0;
        }
        case WM_CLOSE: command(Hide); return 0;
        case FinishQuit: DestroyWindow(window); return 0;
        case WM_QUERYENDSESSION: return TRUE;
        case WM_ENDSESSION: if (w) saveFocus(true); return 0;
        case WM_DESTROY:
            saveFocus(true);
            removeInput();
            if (subscribed) WTSUnRegisterSessionNotification(window);
            Shell_NotifyIconW(NIM_DELETE,&tray);
            PostQuitMessage(0);
            return 0;
        }
        return DefWindowProcW(window,msg,w,l);
    }
};

LRESULT CALLBACK dispatch(HWND window,UINT msg,WPARAM w,LPARAM l) {
    App* app=reinterpret_cast<App*>(GetWindowLongPtrW(window,GWLP_USERDATA));
    if (msg==WM_NCCREATE) {
        app=static_cast<App*>(reinterpret_cast<CREATESTRUCTW*>(l)->lpCreateParams);
        app->window=window;
        SetWindowLongPtrW(window,GWLP_USERDATA,reinterpret_cast<LONG_PTR>(app));
    }
    return app ? app->handle(msg,w,l) : DefWindowProcW(window,msg,w,l);
}

int run(HINSTANCE module,const wstring& arg) {
    if (arg==L"--install" || arg==L"--uninstall") return Install().run(arg==L"--uninstall");
    if (arg==L"--check") return Install().check() ? 0 : 1;
    Command cmd=arg.empty() ? Show : Command(0);
    const struct {const wchar_t* arg; Command cmd;} options[] = {
        {L"--show",Show},{L"--background",Ping},{L"--continue-focus",Ping},{L"--status",Ping},
        {L"--settings",Settings},{L"--history",History},{L"--preview",Preview},{L"--quit",Quit},
        {L"--album",Album},
        {L"--pause",Pause},{L"--resume",Resume},{L"--focus-start",StartFocus},{L"--focus-stop",StopFocus}
    };
    for (auto& opt:options) if (arg==opt.arg) cmd=opt.cmd;
    if (!cmd) return 2;
    if (auto old=instance()) return send(old,cmd) ? 0 : 1;
    if (arg==L"--status" || cmd==Pause || cmd==Resume || cmd==StopFocus || cmd==Quit)
        return cmd==Quit ? 0 : 1;
    auto mutex=CreateMutexW(nullptr,FALSE,L"Local\\MiaoBreak.Desktop.1");
    if (!mutex) return 1;
    if (GetLastError()==ERROR_ALREADY_EXISTS) {
        for (int i=0;i<40 && !instance();i++) Sleep(50);
        CloseHandle(mutex);
        return send(instance(),cmd) ? 0 : 1;
    }
    App app;
    WNDCLASSW wc{};
    wc.hInstance=module;
    wc.lpfnWndProc=dispatch;
    wc.lpszClassName=ClassName;
    wc.hIcon=LoadIconW(module,MAKEINTRESOURCEW(1));
    wc.hCursor=LoadCursorW(nullptr,IDC_ARROW);
    if (!RegisterClassW(&wc) || !CreateWindowExW(WS_EX_TOOLWINDOW|WS_EX_TOPMOST,ClassName,AppName,
        WS_POPUP|WS_CLIPCHILDREN,0,0,432,510,nullptr,nullptr,module,&app)) return 1;
    app.start(arg==L"--continue-focus");
    if (cmd!=Ping) app.command(cmd);
    MSG msg{};
    while (GetMessageW(&msg,nullptr,0,0)>0) {
        if (msg.message==WM_KEYDOWN && app.key(msg.wParam)) continue;
        TranslateMessage(&msg);
        DispatchMessageW(&msg);
    }
    CloseHandle(mutex);
    return 0;
}
} // namespace miao

int WINAPI wWinMain(HINSTANCE module,HINSTANCE,LPWSTR args,int) {
    if (FAILED(CoInitializeEx(nullptr,COINIT_APARTMENTTHREADED))) return 1;
    Gdiplus::GdiplusStartupInput input;
    ULONG_PTR token;
    if (Gdiplus::GdiplusStartup(&token,&input,nullptr)!=Gdiplus::Ok) return 1;
    int result=miao::run(module,args);
    Gdiplus::GdiplusShutdown(token);
    CoUninitialize();
    return result;
}
