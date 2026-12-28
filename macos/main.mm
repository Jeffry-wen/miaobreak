// MiaoBreak · Jeffry＆Lumos
#import <Cocoa/Cocoa.h>
#import <QuartzCore/QuartzCore.h>
#import "Panels.h"
#import "CatViews.h"
#include <chrono>
#include <csignal>
#include <sys/stat.h>

using namespace miao;
namespace {
Tick now() {
    using namespace std::chrono;
    return duration_cast<milliseconds>(steady_clock::now().time_since_epoch()).count();
}
NSString *version() {
    return [@"v" stringByAppendingString:[NSBundle.mainBundle objectForInfoDictionaryKey:@"CFBundleShortVersionString"] ?: @"?"];
}
NSScreen *currentScreen() {
    NSPoint point=NSEvent.mouseLocation;
    for (NSScreen *screen in NSScreen.screens) if (NSPointInRect(point,screen.frame)) return screen;
    return NSScreen.mainScreen;
}
NSArray *commands() {
    return @[@"show",@"album",@"settings",@"preview",@"history",@"focus-start",@"focus-stop",
             @"pause",@"resume",@"break",@"background",@"status",@"check",@"quit"];
}
CFStringRef portName() { return CFSTR("io.github.JeffryWen.MiaoBreak.control"); }
}

@interface MBApp : NSObject <NSApplicationDelegate, NSMenuDelegate>
@property(nonatomic, copy) NSString *initial;
- (void)command:(NSString *)command;
- (NSString *)status;
- (BOOL)ready;
@end

// The per-login Mach namespace supplies both single-instance arbitration and CLI replies.
static CFDataRef MBCreateReply(CFMessagePortRef, SInt32, CFDataRef bytes, void *info) {
    @autoreleasepool {
        if (!bytes || CFDataGetLength(bytes)>32) return nullptr;
        MBApp *app=(__bridge MBApp *)info;
        NSString *key=[[NSString alloc] initWithData:(__bridge NSData *)bytes encoding:NSUTF8StringEncoding];
        if (!key || ![commands() containsObject:key] || !app.ready) return nullptr;
        NSString *answer=@"OK";
        if ([key isEqual:@"check"]) answer=NSBundle.mainBundle.bundlePath;
        else if ([key isEqual:@"status"]) answer=app.status;
        else dispatch_async(dispatch_get_main_queue(), ^{ [app command:key]; });
        return (__bridge_retained CFDataRef)[answer dataUsingEncoding:NSUTF8StringEncoding];
    }
}

@implementation MBApp {
    State _state;
    MBCatalog *_catalog;
    NSStatusItem *_tray;
    MBPanel *_panel;
    NSString *_page, *_message, *_release;
    NSInteger _albumPage;
    BOOL _seriesBusy, _releaseBusy, _diskError;
    NSTimer *_timer;
    Tick _previewEnd, _checkpoint;
    NSMutableSet<NSString *> *_blocked;
    dispatch_source_t _termination;
}
- (BOOL)ready { return _catalog && _tray.button; }

- (NSString *)title {
    Schedule &s=_state.schedule;
    if (s.paused) return @"已暂停提醒";
    if (s.locked) return @"屏幕已锁定";
    if (s.phase==Phase::Resting) return @"正在休息";
    Tick t=now();
    time_t end=std::time(nullptr)+(s.deadline>t ? (s.deadline-t+999)/1000 : 0);
    return [@"下次提醒  " stringByAppendingString:MBTime(end,@"HH:mm")];
}
- (NSString *)status {
    NSMutableString *result=[NSMutableString stringWithFormat:@"望远喵 %@ · %@ · 每 %d 分钟提醒",
                             version(),self.title,_state.schedule.minutes];
    if (_state.focus.running) [result appendFormat:@" · 专注中 %@",MBDuration(_state.focus.elapsed(now()))];
    if (_diskError) [result appendString:@" · 保存失败，请检查本地存储空间"];
    return result;
}
- (void)menuNeedsUpdate:(NSMenu *)menu {
    [menu removeAllItems];
    [menu addItemWithTitle:self.status action:nullptr keyEquivalent:@""];
    auto entry=[&](NSString *title, NSString *command) {
        NSMenuItem *item=[menu addItemWithTitle:title action:@selector(selected:) keyEquivalent:@""];
        item.target=self;
        item.representedObject=command;
    };
    [menu addItem:NSMenuItem.separatorItem];
    if (_state.schedule.phase==Phase::Resting) {
        if (_state.focus.running) entry(@"结束专注",@"focus-stop");
        entry(@"推迟 5 分钟",@"snooze");
        entry(@"休息好了",@"close");
    } else {
        entry(@"打开望远喵",@"show");
        entry(@"小猫图鉴",@"album");
        entry(@"提醒设置",@"settings");
        if (_state.focus.running) entry(@"结束专注",@"focus-stop");
        else entry(@"开始专注",@"focus-start");
        entry(@"专注记录",@"history");
        [menu addItem:NSMenuItem.separatorItem];
        if (_state.schedule.paused) entry(@"恢复提醒",@"resume");
        else entry(@"暂停提醒",@"pause");
        entry(@"现在休息",@"break");
    }
    [menu addItem:NSMenuItem.separatorItem];
    entry(@"退出望远喵",@"quit");
}
- (void)selected:(NSMenuItem *)item { [self command:item.representedObject]; }

- (void)extendCatalog {
    std::vector<std::string> keys;
    for (NSString *key in _catalog.extraKeys) keys.emplace_back(key.UTF8String);
    _state.album.extend(keys);
    _state.preview.extend(keys);
}
- (void)displayUpdate {
    if (![_page isEqual:@"album"]) return;
    NSString *line=[@"当前 " stringByAppendingString:version()];
    if (_release.length) line=[line stringByAppendingFormat:@" · %@",_release];
    [(MBAlbumView *)_panel.contentView updateMessage:_message version:line busy:_seriesBusy || _releaseBusy];
}
- (void)update {
    if (_seriesBusy || _releaseBusy || ![_page isEqual:@"album"]) return;
    _seriesBusy=_releaseBusy=YES;
    _message=@"正在从 GitHub 检查新系列…";
    _release=@"正在检查最新版本…";
    [self displayUpdate];
    [MBCatalog checkRelease:^(NSString *text) {
        self->_releaseBusy=NO;
        self->_release=text;
        [self displayUpdate];
    }];
    NSMutableArray *saved=[NSMutableArray array];
    for (auto &key : _state.album.savedKeys) [saved addObject:@(key.c_str())];
    NSInteger original=_catalog.titles.count;
    [_catalog updateWithSavedKeys:saved completion:^(NSString *text, BOOL changed) {
        self->_seriesBusy=NO;
        self->_message=text;
        if (changed) {
            [self extendCatalog];
            if ([self->_page isEqual:@"album"]) {
                if ((NSInteger)self->_catalog.titles.count>original) self->_albumPage=original;
                [self show:@"album" index:0];
            }
        }
        [self displayUpdate];
    }];
}

- (void)hide {
    if ([_panel.contentView isKindOfClass:MBCatView.class]) [(MBCatView *)_panel.contentView stopAnimation];
    [_panel orderOut:nil];
    [_panel close];
    _panel=nil;
    _page=nil;
    _previewEnd=0;
}
- (void)show:(NSString *)page index:(unsigned)index {
    NSScreen *screen=currentScreen();
    if (!screen || NSIsEmptyRect(screen.visibleFrame)) return;
    [self hide];
    _page=page;
    NSRect area=screen.visibleFrame;
    BOOL rest=[page isEqual:@"resting"];
    BOOL preview=[page isEqual:@"preview"];
    BOOL album=[page isEqual:@"album"];
    __weak MBApp *weakSelf=self;
    void (^action)(NSString *)=^(NSString *key){ [weakSelf command:key]; };
    NSView *view;
    if (rest || preview || [page isEqual:@"gallery"]) {
        NSRect bounds=NSMakeRect(0,0,MIN(round(NSWidth(screen.frame)*sqrt(.8)),NSWidth(area)),
                                    MIN(round(NSHeight(screen.frame)*sqrt(.8)),NSHeight(area)));
        view=[[MBCatView alloc] initWithFrame:bounds mode:page catalog:_catalog index:index
                                     obtained:_state.album.obtained[index] action:action];
    } else if (album) {
        NSMutableDictionary *dates=[NSMutableDictionary dictionary];
        for (unsigned i=0;i<_state.album.count;++i)
            if (_state.album.collected(i)) dates[_catalog.cats[i].key]=@(_state.album.obtained[i]);
        view=[[MBAlbumView alloc] initWithCatalog:_catalog obtained:dates page:_albumPage action:action];
    } else view=[[MBControls alloc] initWithPage:page state:_state action:action];
    NSSize size=view.frame.size;
    CGFloat scale=std::min({1.,NSWidth(area)/size.width,NSHeight(area)/size.height});
    NSRect frame=NSMakeRect(round(NSMidX(area)-size.width*scale/2),round(NSMidY(area)-size.height*scale/2),
                            size.width*scale,size.height*scale);
    _panel=[[MBPanel alloc] initWithContentRect:frame
            styleMask:rest ? NSWindowStyleMaskNonactivatingPanel : NSWindowStyleMaskBorderless
            backing:NSBackingStoreBuffered defer:NO];
    _panel.handler=action;
    _panel.album=album;
    _panel.title=@"望远喵";
    _panel.releasedWhenClosed=NO;
    _panel.opaque=NO;
    _panel.backgroundColor=NSColor.clearColor;
    _panel.hasShadow=YES;
    _panel.hidesOnDeactivate=NO;
    _panel.level=NSFloatingWindowLevel;
    _panel.movableByWindowBackground=!(rest || preview);
    _panel.collectionBehavior=NSWindowCollectionBehaviorCanJoinAllSpaces|NSWindowCollectionBehaviorFullScreenAuxiliary;
    _panel.contentView=view;
    view.bounds=NSMakeRect(0,0,size.width,size.height);
    view.wantsLayer=YES;
    view.layer.backgroundColor=[NSColor colorWithSRGBRed:1 green:.992 blue:.969 alpha:1].CGColor;
    view.layer.cornerRadius=22;
    view.layer.masksToBounds=YES;
    if (album) [self displayUpdate];
    if (rest) [_panel orderFrontRegardless];
    else {
        [NSApp activateIgnoringOtherApps:YES];
        [_panel makeKeyAndOrderFront:nil];
    }
    if (rest) _state.schedule.deadline=now()+BreakTime;
    if (preview) _previewEnd=now()+BreakTime;
    [self refresh];
}
- (void)rest {
    NSScreen *screen=currentScreen();
    if (!screen || NSIsEmptyRect(screen.visibleFrame)) {
        _state.schedule.restart(now());
        [self refresh];
        return;
    }
    _state.schedule.remind(now());
    unsigned cat=_state.album.draw(_state.random,false);
    _diskError=!_state.saveAlbum();
    [self show:@"resting" index:cat];
}
- (void)finishFocus {
    if (!_state.focus.running) return;
    Tick t=now();
    _state.focus.finish(t);
    _diskError=!_state.saveFocus(t);
    _checkpoint=0;
}

// The timer sleeps until an actual deadline, visible countdown or focus checkpoint.
- (void)refresh {
    [_timer invalidate];
    _timer=nil;
    Tick t=now(), next=_state.schedule.deadline;
    auto earlier=[&](Tick date){ if (date && (!next || date<next)) next=date; };
    auto &focus=_state.focus;
    earlier(_checkpoint);
    if ([_page isEqual:@"resting"] || [_page isEqual:@"preview"]) {
        Tick end=_previewEnd ?: _state.schedule.deadline;
        NSInteger left=end>t ? (end-t+999)/1000 : 0;
        [(MBCatView *)_panel.contentView updateSeconds:left focus:focus.running ? MBDuration(focus.elapsed(t)) : nil];
        earlier(end);
        earlier(t+1000);
    } else if ([_panel.contentView isKindOfClass:MBControls.class]) {
        MBControls *view=(MBControls *)_panel.contentView;
        [view updateTitle:self.title elapsed:focus.elapsed(t) today:focus.today(t,std::time(nullptr))];
        if (_diskError) [view showError:@"无法保存记录，请检查本地存储空间"];
        if (focus.running && ![_page isEqual:@"settings"]) earlier(t+1000);
    }
    _tray.button.toolTip=self.status;
    if (!next) return;
    _timer=[NSTimer timerWithTimeInterval:next>t ? (next-t)/1000. : .001 target:self
                  selector:@selector(tick:) userInfo:nil repeats:NO];
    [NSRunLoop.mainRunLoop addTimer:_timer forMode:NSRunLoopCommonModes];
}
- (void)tick:(NSTimer *)sender {
    Tick t=now();
    if (_checkpoint && t>=_checkpoint) {
        _diskError=!_state.saveFocus(t);
        _checkpoint=t+60000;
    }
    auto &s=_state.schedule;
    bool idle=false;
    if (s.deadline && t>=s.deadline && s.phase!=Phase::Resting) {
        // Query only the system's aggregate idle duration. No event taps or input log.
        double seconds=CGEventSourceSecondsSinceLastEventType(kCGEventSourceStateCombinedSessionState,
                                                             kCGAnyInputEventType);
        idle=std::isfinite(seconds) && seconds>=s.minutes*60 && seconds<1.e12;
    }
    auto event=s.tick(t,idle);
    if (event==Event::Remind) { [self rest]; return; }
    if (event==Event::Close || (_previewEnd && t>=_previewEnd)) [self hide];
    [self refresh];
}

- (void)command:(NSString *)key {
    Schedule &s=_state.schedule;
    if ([key isEqual:@"quit"]) { [NSApp terminate:nil]; return; }
    if ([key isEqual:@"background"] || s.locked) return;
    if ([key isEqual:@"focus-stop"]) {
        [self finishFocus];
        if ([_page isEqual:@"show"] || [_page isEqual:@"history"]) [self show:_page index:0];
    } else if (s.phase==Phase::Resting) {
        if ([key isEqual:@"snooze"] || [key isEqual:@"close"]) {
            [self hide];
            if ([key isEqual:@"snooze"]) s.snooze(now());
            else s.restart(now());
        } else [_panel orderFrontRegardless];
    } else if ([key isEqual:@"break"]) {
        [self rest];
    } else if ([key isEqual:@"close"]) {
        if ([_page isEqual:@"gallery"]) [self show:@"album" index:0];
        else [self hide];
    } else if ([key isEqual:@"pause"] || [key isEqual:@"resume"]) {
        s.pause([key isEqual:@"pause"],now());
        if ([_page isEqual:@"show"]) [self show:@"show" index:0];
    } else if ([key isEqual:@"focus-start"]) {
        if (!_state.focus.running) {
            _state.focus.begin(now(),std::time(nullptr));
            _checkpoint=now()+60000;
        }
        if ([_page isEqual:@"show"]) [self show:@"show" index:0];
    } else if ([key hasPrefix:@"save:"] && [_page isEqual:@"settings"]) {
        if (!_state.configure([key substringFromIndex:5].intValue,now())) {
            [(MBControls *)_panel.contentView showError:@"保存失败，请检查本地存储空间"];
            return;
        }
        [self show:@"show" index:0];
    } else if ([key isEqual:@"album"]) {
        _albumPage=_state.album.last<_state.album.count ? _state.album.last/PageSize : 0;
        [self show:@"album" index:0];
    } else if ([_page isEqual:@"album"] && ([key isEqual:@"next"] || [key isEqual:@"prev"])) {
        NSInteger target=_albumPage+([key isEqual:@"next"] ? 1 : -1);
        if (target>=0 && target<(NSInteger)_catalog.titles.count) {
            _albumPage=target;
            [self show:@"album" index:0];
        }
    } else if ([key hasPrefix:@"gallery:"] && [_page isEqual:@"album"]) {
        NSString *match=[key substringFromIndex:8];
        for (unsigned i=0;i<_state.album.count;++i) {
            if (_state.album.collected(i) && [_catalog.cats[i].key isEqual:match]) {
                [self show:@"gallery" index:i];
                break;
            }
        }
    } else if ([key isEqual:@"update"]) [self update];
    else if ([key isEqual:@"preview"]) [self show:key index:_state.preview.draw(_state.previewRandom,true)];
    else if ([@[@"show",@"history",@"settings"] containsObject:key]) [self show:key index:0];
    [self refresh];
}

// A display can sleep while the session is locked. Wait for all reasons to clear.
- (void)screenOff:(NSNotification *)note {
    [_blocked addObject:note.name];
    [self hide];
    [self finishFocus];
    _state.schedule.screen(true,now());
    [self refresh];
}
- (void)screenOn:(NSNotification *)note {
    NSDictionary *pair=@{NSWorkspaceDidWakeNotification:NSWorkspaceWillSleepNotification,
                         NSWorkspaceScreensDidWakeNotification:NSWorkspaceScreensDidSleepNotification,
                         NSWorkspaceSessionDidBecomeActiveNotification:NSWorkspaceSessionDidResignActiveNotification,
                         @"com.apple.screenIsUnlocked":@"com.apple.screenIsLocked"};
    [_blocked removeObject:pair[note.name]];
    _state.schedule.screen(_blocked.count!=0,now());
    [self refresh];
}
- (void)observe:(NSNotificationCenter *)center off:(NSString *)off on:(NSString *)on {
    [center addObserver:self selector:@selector(screenOff:) name:off object:nil];
    [center addObserver:self selector:@selector(screenOn:) name:on object:nil];
}
- (void)applicationDidFinishLaunching:(NSNotification *)note {
    NSFileManager *fm=NSFileManager.defaultManager;
    NSURL *support=[fm URLForDirectory:NSApplicationSupportDirectory inDomain:NSUserDomainMask
                     appropriateForURL:nil create:YES error:nil];
    NSURL *dir=[support URLByAppendingPathComponent:@"MiaoBreak" isDirectory:YES];
    if (!dir || ![fm createDirectoryAtURL:dir withIntermediateDirectories:YES
                       attributes:@{NSFilePosixPermissions:@0700} error:nil]) {
        std::fputs("无法创建望远喵数据目录。\n",stderr);
        [NSApp terminate:nil];
        return;
    }
    _state.load(dir.fileSystemRepresentation);
    _catalog=[[MBCatalog alloc] initWithResources:NSBundle.mainBundle.resourceURL dataDirectory:dir];
    if (!_catalog) {
        std::fputs("无法读取内置小猫图鉴。\n",stderr);
        [NSApp terminate:nil];
        return;
    }
    [self extendCatalog];
    _blocked=[NSMutableSet set];
    NSNotificationCenter *nc=NSWorkspace.sharedWorkspace.notificationCenter;
    [self observe:nc off:NSWorkspaceWillSleepNotification on:NSWorkspaceDidWakeNotification];
    [self observe:nc off:NSWorkspaceScreensDidSleepNotification on:NSWorkspaceScreensDidWakeNotification];
    [self observe:nc off:NSWorkspaceSessionDidResignActiveNotification on:NSWorkspaceSessionDidBecomeActiveNotification];
    [self observe:NSDistributedNotificationCenter.defaultCenter off:@"com.apple.screenIsLocked"
               on:@"com.apple.screenIsUnlocked"];
    _tray=[NSStatusBar.systemStatusBar statusItemWithLength:NSSquareStatusItemLength];
    NSImage *icon=[[NSImage alloc] initWithContentsOfURL:[NSBundle.mainBundle URLForResource:@"miaobreak"
                                                                          withExtension:@"png"]];
    icon.size=NSMakeSize(18,18);
    _tray.button.image=icon;
    _tray.button.accessibilityLabel=@"望远喵";
    NSMenu *menu=[[NSMenu alloc] initWithTitle:@"望远喵"];
    menu.delegate=self;
    [self menuNeedsUpdate:menu];
    _tray.menu=menu;
    signal(SIGTERM,SIG_IGN);
    _termination=dispatch_source_create(DISPATCH_SOURCE_TYPE_SIGNAL,SIGTERM,0,dispatch_get_main_queue());
    dispatch_source_set_event_handler(_termination, ^{ [NSApp terminate:nil]; });
    dispatch_resume(_termination);
    _state.schedule.restart(now());
    [self refresh];
    [self command:_initial];
}
- (BOOL)applicationShouldHandleReopen:(NSApplication *)sender hasVisibleWindows:(BOOL)visible {
    if (_tray) [self command:@"show"];
    return YES;
}
- (void)applicationWillTerminate:(NSNotification *)note {
    [NSDistributedNotificationCenter.defaultCenter removeObserver:self];
    [NSWorkspace.sharedWorkspace.notificationCenter removeObserver:self];
    [self finishFocus];
    [self hide];
    [_timer invalidate];
    if (_tray) [NSStatusBar.systemStatusBar removeStatusItem:_tray];
}
@end

int main(int argc, const char **argv) {
    @autoreleasepool {
        NSString *option=argc>1 ? @(argv[1]) : @"--show";
        if ([option hasPrefix:@"-psn_"]) option=@"--show";
        if ([option isEqual:@"--version"]) {
            printf("望远喵 · MiaoBreak %s\n",version().UTF8String);
            return 0;
        }
        if (![option hasPrefix:@"--"] || ![commands() containsObject:[option substringFromIndex:2]]) return 2;
        NSString *key=[option substringFromIndex:2];
        if (CFMessagePortRef remote=CFMessagePortCreateRemote(nullptr,portName())) {
            CFDataRef reply=nullptr;
            auto code=CFMessagePortSendRequest(remote,1,(__bridge CFDataRef)[key dataUsingEncoding:NSUTF8StringEncoding],
                                               2,2,kCFRunLoopDefaultMode,&reply);
            CFRelease(remote);
            NSData *bytes=CFBridgingRelease(reply);
            if (code!=kCFMessagePortSuccess || !bytes.length) return 1;
            NSString *result=[[NSString alloc] initWithData:bytes encoding:NSUTF8StringEncoding];
            if ([key isEqual:@"check"]) {
                if (![result isEqual:NSBundle.mainBundle.bundlePath]) return 1;
                for (NSString *resource in @[@"catalog.json",@"miaobreak.png",@"parcel-lid.png",@"kitten.png",
                                             @"royal-box.png",@"royal-dusk.png",@"royal-tide.png",@"royal-dawn.png"])
                    if (![NSBundle.mainBundle URLForResource:resource withExtension:nil]) return 1;
                puts("望远喵 · 后台进程和应用资源检查通过");
            } else if ([key isEqual:@"status"]) puts(result.UTF8String);
            return 0;
        }
        if ([key isEqual:@"quit"]) return 0;
        if ([key isEqual:@"check"] || [key isEqual:@"status"]) return 1;
        umask(0077);
        [NSApplication sharedApplication];
        __attribute__((objc_precise_lifetime)) MBApp *app=[MBApp new];
        app.initial=key;
        CFMessagePortContext ctx={0,(__bridge void *)app,nullptr,nullptr,nullptr};
        CFMessagePortRef port=CFMessagePortCreateLocal(nullptr,portName(),MBCreateReply,&ctx,nullptr);
        if (!port) return 1;
        CFMessagePortSetDispatchQueue(port,dispatch_get_main_queue());
        NSApp.delegate=app;
        [NSApp setActivationPolicy:NSApplicationActivationPolicyAccessory];
        [NSApp run];
        CFMessagePortInvalidate(port);
        CFRelease(port);
    }
    return 0;
}
