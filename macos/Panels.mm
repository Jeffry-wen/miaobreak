// MiaoBreak · Jeffry＆Lumos
#import "Panels.h"
#import "CatViews.h"
#import <QuartzCore/QuartzCore.h>

NSString *MBDuration(long long seconds) {
    return [NSString stringWithFormat:@"%02lld:%02lld:%02lld",seconds/3600,seconds/60%60,seconds%60];
}
NSString *MBTime(time_t timestamp, NSString *format) {
    NSDateFormatter *df = [NSDateFormatter new];
    df.locale = [NSLocale localeWithLocaleIdentifier:@"en_US_POSIX"];
    df.dateFormat = format;
    return [df stringFromDate:[NSDate dateWithTimeIntervalSince1970:timestamp]];
}

@implementation MBPanel
- (BOOL)canBecomeKeyWindow { return YES; }
- (void)sendEvent:(NSEvent *)event {
    if (event.type == NSEventTypeKeyDown) {
        switch (event.keyCode) {
            case 53: self.handler(@"close"); return;
            case 123: case 116: if (self.album) { self.handler(@"prev"); return; } break;
            case 124: case 121: if (self.album) { self.handler(@"next"); return; } break;
        }
    }
    [super sendEvent:event];
}
@end

namespace {
NSColor *ink() { return [NSColor colorWithSRGBRed:.09 green:.25 blue:.22 alpha:1]; }
NSColor *muted() { return [NSColor colorWithSRGBRed:.31 green:.42 blue:.38 alpha:1]; }
NSTextField *text(NSView *view, NSString *title, NSRect rect, CGFloat size, BOOL strong=NO) {
    NSTextField *label=[NSTextField labelWithString:title];
    label.font=[NSFont systemFontOfSize:size weight:strong ? NSFontWeightSemibold : NSFontWeightRegular];
    label.textColor=strong ? ink() : muted();
    label.alignment=NSTextAlignmentCenter;
    label.frame=rect;
    [view addSubview:label];
    return label;
}
}

@interface MBList : NSView
@end
@implementation MBList
- (BOOL)isFlipped { return YES; }
@end

@implementation MBControls {
    void (^_action)(NSString *);
    NSTextField *_headline, *_hint, *_elapsed, *_today, *_minutes;
}
- (BOOL)isFlipped { return YES; }
- (instancetype)initWithPage:(NSString *)page state:(const miao::State &)s
                      action:(void (^)(NSString *))action {
    if (!(self=[super initWithFrame:NSMakeRect(0,0,432,536)])) return nil;
    _action=[action copy];
    NSImageView *scene=[[NSImageView alloc] initWithFrame:NSMakeRect(0,0,432,220)];
    scene.image=[[NSImage alloc] initWithContentsOfURL:
                 [NSBundle.mainBundle URLForResource:@"valley" withExtension:@"png"]];
    scene.imageScaling=NSImageScaleAxesIndependently;
    [self addSubview:scene];
    text(self,@"望远喵",NSMakeRect(17,20,65,24),16,YES);
    MBButton(self,NSMakeRect(380,13,36,34),@"×",@"close",action,20,NO);
    _headline=text(self,@"",NSMakeRect(8,235,416,36),25,YES);
    _hint=text(self,@"",NSMakeRect(8,274,416,26),14);
    if ([page isEqual:@"settings"]) {
        [self settings:s.schedule.minutes];
    } else if ([page isEqual:@"history"]) {
        [self history:s.focus];
    } else {
        MBButton(self,NSMakeRect(226,13,70,34),@"小猫图鉴",@"album",action,13,NO);
        MBButton(self,NSMakeRect(305,13,66,34),@"设置",@"settings",action,13,NO);
        _hint.stringValue=[NSString stringWithFormat:@"每 %d 分钟休息 30 秒，整段空闲就跳过",s.schedule.minutes];
        BOOL active=s.focus.running;
        _elapsed=text(self,@"",NSMakeRect(30,309,372,42),30,YES);
        _elapsed.font=[NSFont monospacedDigitSystemFontOfSize:30 weight:NSFontWeightSemibold];
        _today=text(self,@"",NSMakeRect(8,351,416,25),14);
        MBButton(self,NSMakeRect(32,388,178,44),active ? @"结束专注" : @"开始专注",
                 active ? @"focus-stop" : @"focus-start",action,15,NO);
        MBButton(self,NSMakeRect(222,388,178,44),@"专注记录",@"history",action,15,NO);
        MBButton(self,NSMakeRect(32,460,178,48),s.schedule.paused ? @"恢复提醒" : @"暂停提醒",
                 s.schedule.paused ? @"resume" : @"pause",action,15,NO);
        MBButton(self,NSMakeRect(222,460,178,48),@"现在休息",@"break",action,15,YES);
    }
    return self;
}
- (void)updateTitle:(NSString *)title elapsed:(long long)elapsed today:(long long)today {
    if (_elapsed) {
        _headline.stringValue=title;
        _elapsed.stringValue=MBDuration(elapsed);
    }
    _today.stringValue=[@"今日专注  " stringByAppendingString:MBDuration(today)];
}
- (void)showError:(NSString *)message {
    _hint.textColor=NSColor.systemRedColor;
    _hint.stringValue=message;
}
- (void)settings:(int)value {
    _headline.stringValue=@"提醒间隔";
    _hint.stringValue=@"选一个常用间隔，或直接输入 1 到 1440 分钟";
    _minutes=[[NSTextField alloc] initWithFrame:NSMakeRect(145,313,142,42)];
    _minutes.font=[NSFont monospacedDigitSystemFontOfSize:24 weight:NSFontWeightMedium];
    _minutes.alignment=NSTextAlignmentCenter;
    _minutes.bezelStyle=NSTextFieldRoundedBezel;
    _minutes.integerValue=value;
    _minutes.accessibilityLabel=@"提醒间隔（分钟）";
    _minutes.target=self;
    _minutes.action=@selector(save:);
    [(NSActionCell *)_minutes.cell setSendsActionOnEndEditing:NO];
    [self addSubview:_minutes];
    __weak MBControls *weakSelf=self;
    void (^edit)(NSString *)=^(NSString *key) { [weakSelf adjust:key]; };
    MBButton(self,NSMakeRect(88,313,44,42),@"−",@"minus",edit,20,NO);
    MBButton(self,NSMakeRect(300,313,44,42),@"+",@"plus",edit,20,NO);
    int presets[]={20,30,45,60};
    for (int i=0;i<4;++i) {
        NSString *v=[@(presets[i]) stringValue];
        MBButton(self,NSMakeRect(32+94*i,380,86,36),[v stringByAppendingString:@" 分钟"],v,edit,14,NO);
    }
    MBButton(self,NSMakeRect(32,460,178,48),@"取消",@"show",_action,15,NO);
    MBButton(self,NSMakeRect(222,460,178,48),@"保存设置",@"save",edit,15,YES);
}
- (void)adjust:(NSString *)key {
    if ([key isEqual:@"save"]) { [self save:nil]; return; }
    NSInteger n=_minutes.integerValue;
    if ([key isEqual:@"minus"]) n=MAX(1,MIN(1440,n)-1);
    else if ([key isEqual:@"plus"]) n=MIN(1440,MAX(0,n)+1);
    else n=key.integerValue;
    _minutes.integerValue=n;
    _hint.textColor=muted();
    _hint.stringValue=[NSString stringWithFormat:@"保存后每 %ld 分钟提醒一次",(long)n];
}
- (void)save:(id)sender {
    NSString *n=[_minutes.stringValue stringByTrimmingCharactersInSet:NSCharacterSet.whitespaceAndNewlineCharacterSet];
    if (!n.length || n.length>4 || [n rangeOfString:@"[^0-9]" options:NSRegularExpressionSearch].length ||
        !miao::valid(n.intValue)) {
        [self showError:@"请输入 1 到 1440 之间的整数"];
        return;
    }
    _action([@"save:" stringByAppendingString:n]);
}
- (void)history:(const miao::Focus &)focus {
    _headline.stringValue=@"专注记录";
    _today=_hint;
    NSUInteger count=std::min<size_t>(30,focus.past.size());
    if (!count) text(self,@"结束一段专注后，就会在这里看到记录。",NSMakeRect(16,355,400,36),15);
    else {
        NSScrollView *scroller=[[NSScrollView alloc] initWithFrame:NSMakeRect(26,308,380,135)];
        scroller.hasVerticalScroller=YES;
        scroller.drawsBackground=NO;
        MBList *list=[[MBList alloc] initWithFrame:NSMakeRect(0,0,360,count*34)];
        for (NSUInteger i=0;i<count;++i) {
            auto row=focus.past[focus.past.size()-1-i];
            text(list,MBTime(row.start,@"yyyy-MM-dd HH:mm"),NSMakeRect(0,6+34*i,200,24),14);
            text(list,MBDuration(row.seconds),NSMakeRect(210,6+34*i,146,24),15,YES);
        }
        scroller.documentView=list;
        [self addSubview:scroller];
    }
    MBButton(self,NSMakeRect(105,460,222,48),@"返回",@"show",_action,15,YES);
}
@end
