// MiaoBreak · Jeffry＆Lumos
#import "CatViews.h"
#import <ImageIO/ImageIO.h>
#import <QuartzCore/QuartzCore.h>
#include <algorithm>
#include <cmath>

namespace {
using Action = void (^)(NSString *);
constexpr unsigned Cream=0xfffdf7, Ink=0x173f37, Green=0x18745b, Muted=0x526d63,
                   Mint=0xe6f1e9, White=0xffffff, Indigo=0x332356, Gold=0xedbb62,
                   Starlight=0xffe3a4, Lavender=0xeee2ff;
NSColor *rgb(unsigned c, CGFloat a=1) {
    return [NSColor colorWithSRGBRed:(c>>16)/255. green:((c>>8)&255)/255.
                                blue:(c&255)/255. alpha:a];
}
// Resolve the same sky for both the album thumbnail and the full-size scene.
NSString *backdrop(MBKitten *cat, NSInteger index) {
    if (index%10!=9) return cat.scene;
    NSArray<NSString *> *skies=@[@"royal-dusk",@"royal-tide",@"royal-dawn"];
    return skies[(index/10)%skies.count];
}
NSImage *art(NSString *name, NSData *png=nil, NSInteger thumbnail=0) {
    NSURL *url=png ? nil : [NSBundle.mainBundle URLForResource:name withExtension:@"png"];
    if (!png && !url) return nil;
    if (!thumbnail) return png ? [[NSImage alloc] initWithData:png] :
                                 [[NSImage alloc] initWithContentsOfURL:url];
    CGImageSourceRef src=png ? CGImageSourceCreateWithData((__bridge CFDataRef)png,nullptr)
                             : CGImageSourceCreateWithURL((__bridge CFURLRef)url,nullptr);
    if (!src) return nil;
    NSDictionary *options=@{(__bridge NSString *)kCGImageSourceCreateThumbnailFromImageAlways:@YES,
                            (__bridge NSString *)kCGImageSourceThumbnailMaxPixelSize:@(thumbnail)};
    CGImageRef thumb=CGImageSourceCreateThumbnailAtIndex(src,0,(__bridge CFDictionaryRef)options);
    CFRelease(src);
    if (!thumb) return nil;
    NSImage *image=[[NSImage alloc] initWithCGImage:thumb size:NSZeroSize];
    CGImageRelease(thumb);
    return image;
}
void paint(NSImage *img, NSRect frame, CGFloat alpha=1) {
    [img drawInRect:frame fromRect:NSZeroRect operation:NSCompositingOperationSourceOver
           fraction:alpha respectFlipped:YES hints:nil];
}
NSString *stamp(NSTimeInterval seconds) {
    if (!seconds) return @"旧版已收集";
    NSDateFormatter *df=[[NSDateFormatter alloc] init];
    df.locale=[NSLocale localeWithLocaleIdentifier:@"en_US_POSIX"];
    df.dateFormat=@"yyyy-MM-dd HH:mm:ss";
    return [df stringFromDate:[NSDate dateWithTimeIntervalSince1970:seconds]];
}
NSTextField *label(NSView *parent, NSString *title, NSRect r, CGFloat size,
                   unsigned color=Ink, NSFontWeight weight=NSFontWeightRegular) {
    // Reserve a full CJK line even for a counter filled in after construction.
    NSTextField *field=[NSTextField labelWithString:@"望远喵"];
    field.font=[NSFont systemFontOfSize:size weight:weight];
    field.textColor=rgb(color);
    field.alignment=NSTextAlignmentCenter;
    field.lineBreakMode=NSLineBreakByTruncatingTail;
    CGFloat h=ceil([field.cell cellSize].height);
    field.stringValue=title;
    field.frame=NSMakeRect(r.origin.x,round(NSMidY(r)-h/2),NSWidth(r),h);
    [parent addSubview:field];
    return field;
}
NSView *pill(NSView *parent, NSRect frame, unsigned color) {
    NSView *v=[[NSView alloc] initWithFrame:frame];
    v.wantsLayer=YES;
    v.layer.backgroundColor=rgb(color).CGColor;
    v.layer.cornerRadius=frame.size.height/2;
    [parent addSubview:v];
    return v;
}
void brand(NSView *parent, CGFloat s, BOOL badge) {
    if (badge) pill(parent,NSMakeRect(30*s,22*s,142*s,48*s),Cream);
    CGFloat x=badge ? 45*s : 22, y=badge ? 33*s : 20, h=badge ? 26*s : 18;
    NSImageView *paw=[[NSImageView alloc] initWithFrame:NSMakeRect(x,y,h,h)];
    paw.image=art(@"paw");
    [parent addSubview:paw];
    label(parent,@"望远喵",NSMakeRect(x+h,y,3.4*h,h),h*.88,Ink,NSFontWeightBold);
}
void centered(NSString *text, NSRect r, CGFloat size, unsigned color, NSFontWeight weight) {
    NSDictionary *attrs=@{NSFontAttributeName:[NSFont systemFontOfSize:size weight:weight],
                          NSForegroundColorAttributeName:rgb(color)};
    NSSize sz=[text sizeWithAttributes:attrs];
    [text drawAtPoint:NSMakePoint(NSMidX(r)-sz.width/2,NSMidY(r)-sz.height/2) withAttributes:attrs];
}
} // namespace

// NSButton retains native keyboard navigation, accessibility and target/action handling.
@interface MBActionButton : NSButton
@property(nonatomic, copy) Action handler;
@property(nonatomic, copy) NSString *command;
@property(nonatomic) BOOL primary;
@property(nonatomic) CGFloat pointSize;
@end

@implementation MBActionButton
- (BOOL)isFlipped { return YES; }
- (BOOL)acceptsFirstMouse:(NSEvent *)event { return YES; }
- (NSRect)focusRingMaskBounds { return self.bounds; }
- (void)drawFocusRingMask {
    CGFloat r=MIN(16,NSHeight(self.bounds)*.35);
    [[NSBezierPath bezierPathWithRoundedRect:self.bounds xRadius:r yRadius:r] fill];
}
- (void)resetCursorRects {
    if (self.enabled) [self addCursorRect:self.bounds cursor:NSCursor.pointingHandCursor];
}
- (void)runCommand:(id)sender {
    if (self.handler) self.handler(self.command);
}
- (void)drawRect:(NSRect)dirty {
    BOOL down=[self.cell isHighlighted];
    unsigned fill=self.primary ? (down ? 0x10533f : Green) : (down ? 0xc4dfce : Mint);
    [rgb(fill) setFill];
    CGFloat radius=NSHeight(self.bounds)*.35;
    [[NSBezierPath bezierPathWithRoundedRect:self.bounds xRadius:radius yRadius:radius] fill];
    centered(self.title,self.bounds,self.pointSize,self.primary ? White : Green,NSFontWeightSemibold);
}
@end

static MBActionButton *button(NSView *parent, NSRect frame, NSString *title, NSString *command,
                              Action action, CGFloat size, BOOL primary=NO) {
    MBActionButton *b=[[MBActionButton alloc] initWithFrame:frame];
    b.bordered=NO; b.title=title; b.primary=primary; b.pointSize=size;
    b.handler=action; b.command=command; b.target=b; b.action=@selector(runCommand:);
    b.focusRingType=NSFocusRingTypeExterior;
    if ([title isEqualToString:@"×"]) b.accessibilityLabel=@"关闭窗口";
    [parent addSubview:b];
    return b;
}

NSButton *MBButton(NSView *parent, NSRect frame, NSString *title, NSString *command,
                   Action action, CGFloat size, BOOL primary) {
    return button(parent,frame,title,command,action,size,primary);
}

@interface MBTile : MBActionButton
@property(nonatomic, strong) NSImage *scene, *portrait, *eyes;
@property(nonatomic, copy) NSString *date;
@property(nonatomic) BOOL rare;
@end

@implementation MBTile
- (void)drawRect:(NSRect)dirty {
    BOOL active=self.enabled && ([self.cell isHighlighted] || self.window.firstResponder==self);
    if (self.rare || active) {
        [rgb(self.rare ? Indigo : Mint) setFill];
        [[NSBezierPath bezierPathWithRoundedRect:self.bounds xRadius:16 yRadius:16] fill];
    }
    NSRect frame=NSMakeRect(0,0,160,92);
    [NSGraphicsContext saveGraphicsState];
    NSBezierPath *mask=[NSBezierPath bezierPathWithRoundedRect:frame xRadius:16 yRadius:16];
    [mask addClip];
    [rgb(self.rare ? Indigo : Mint) setFill];
    [mask fill];
    paint(self.scene,frame);
    paint(self.portrait,frame);
    if (self.enabled) paint(self.eyes,NSMakeRect(59,43.2,42,12.8));
    [NSGraphicsContext restoreGraphicsState];
    if (self.rare) {
        NSBezierPath *edge=[NSBezierPath bezierPathWithRoundedRect:NSInsetRect(self.bounds,1,1)
                                                          xRadius:15 yRadius:15];
        edge.lineWidth=2;
        [rgb(active ? Starlight : Gold) setStroke];
        [edge stroke];
        centered(self.title,NSMakeRect(0,93,160,26),15,Starlight,NSFontWeightSemibold);
        centered(self.date ?: @"等待相遇",NSMakeRect(0,117,160,20),12,Lavender,NSFontWeightRegular);
    } else {
        centered(self.title,NSMakeRect(0,94,160,28),15,self.enabled ? Ink : Muted,NSFontWeightSemibold);
        if (self.date) centered(self.date,NSMakeRect(0,120,160,22),12,Muted,NSFontWeightRegular);
    }
}
@end

@implementation MBAlbumView {
    NSTextField *_summary, *_version;
    MBActionButton *_update;
    NSString *_count;
}
- (BOOL)isFlipped { return YES; }
- (instancetype)initWithCatalog:(MBCatalog *)catalog obtained:(NSDictionary<NSString *,NSNumber *> *)obtained
                           page:(NSInteger)page action:(Action)action {
    if (!(self=[super initWithFrame:NSMakeRect(0,0,896,579)])) return nil;
    self.wantsLayer=YES;
    self.layer.backgroundColor=rgb(Cream).CGColor;
    brand(self,1,NO);
    button(self,NSMakeRect(846,13,32,32),@"×",@"close",action,21);
    label(self,@"小猫图鉴",NSMakeRect(0,30,896,40),27,Ink,NSFontWeightBold);
    NSInteger count=0, pages=(NSInteger)catalog.titles.count;
    for (MBKitten *cat in catalog.cats) if (obtained[cat.key]) ++count;
    _count=[NSString stringWithFormat:@"已遇见 %ld / %lu 只", (long)count, (unsigned long)catalog.cats.count];
    _summary=label(self,@"",NSMakeRect(0,71,896,26),15,Muted);
    _version=label(self,@"",NSMakeRect(0,98,896,24),14,Green);
    page=std::clamp<NSInteger>(page,0,pages-1);
    NSString *title=[NSString stringWithFormat:@"%@   ·   %ld / %ld",catalog.titles[page],(long)page+1,(long)pages];
    label(self,title,NSMakeRect(308,137,280,35),18,Green,NSFontWeightSemibold);
    MBActionButton *prev=button(self,NSMakeRect(211,137,97,35),@"上一页",@"prev",action,14);
    MBActionButton *next=button(self,NSMakeRect(588,137,97,35),@"下一页",@"next",action,14);
    prev.enabled=page>0; next.enabled=page+1<pages;
    if (!prev.enabled) prev.alphaValue=.4;
    if (!next.enabled) next.alphaValue=.4;
    NSImage *parcel=art(@"parcel",nil,320), *eyes=art(@"eyes",nil,84);
    for (NSInteger n=0;n<10;++n) {
        NSInteger i=page*10+n;
        MBKitten *cat=catalog.cats[i];
        NSNumber *first=obtained[cat.key];
        MBTile *tile=[[MBTile alloc] initWithFrame:NSMakeRect(24+172*(n%5),190+154*(n/5),160,142)];
        tile.bordered=NO;
        tile.enabled=first!=nil;
        tile.rare=n==9;
        NSString *name=first ? cat.name : tile.rare ? @"隐藏款" : @"未遇见";
        tile.title=tile.rare ? [NSString stringWithFormat:@"✦ %@ ✦",name] :
                               [NSString stringWithFormat:@"%02ld  %@",(long)i+1,name];
        if (first) {
            tile.scene=art(backdrop(cat,i),nil,480);
            tile.portrait=art(cat.key,cat.png,320);
            tile.eyes=eyes;
            tile.date=stamp(first.doubleValue);
            tile.command=[@"gallery:" stringByAppendingString:cat.key];
            tile.handler=action; tile.target=tile; tile.action=@selector(runCommand:);
            tile.toolTip=[@"重温初遇 · " stringByAppendingString:cat.name];
            tile.accessibilityLabel=[NSString stringWithFormat:@"%@，%@",tile.toolTip,tile.date];
        } else if (tile.rare) {
            tile.portrait=art(@"royal-box",nil,320);
            tile.accessibilityLabel=@"隐藏款，等待相遇";
        } else tile.portrait=parcel;
        [self addSubview:tile];
    }
    button(self,NSMakeRect(176,507,172,46),@"返回",@"show",action,15);
    button(self,NSMakeRect(362,507,172,46),@"试抽一只",@"preview",action,15);
    _update=button(self,NSMakeRect(548,507,172,46),@"更新盲盒",@"update",action,15,YES);
    _update.toolTip=@"更新盲盒系列，同时检查望远喵的最新正式版";
    return self;
}
- (void)updateMessage:(NSString *)message version:(NSString *)version busy:(BOOL)busy {
    _summary.stringValue=[NSString stringWithFormat:@"%@  ·  %@",_count,
                          message.length ? message : @"点击已遇见的小猫，重温初遇动效"];
    _version.stringValue=version ?: @"";
    _update.enabled=!busy;
    _update.alphaValue=busy ? .65 : 1;
    _update.title=busy ? @"正在更新…" : @"更新盲盒";
}
@end

namespace {
constexpr double OpeningDuration=1500, Reveal=760;
double phase(double t, double start, double end) {
    return std::clamp((t-start)/(end-start),0.,1.);
}
double ease(double t, double start, double end) {
    auto p=phase(t,start,end);
    return p*p*(3-2*p);
}
void twinkle(CGContextRef ctx, double x, double y, double size, double alpha) {
    CGContextSaveGState(ctx);
    CGContextTranslateCTM(ctx,x,y);
    CGContextScaleCTM(ctx,size,size);
    CGContextBeginPath(ctx);
    CGContextMoveToPoint(ctx,0,-1);
    for (int i=0;i<4;++i) {
        CGContextAddCurveToPoint(ctx,.08,-.25,.25,-.08,1,0);
        CGContextRotateCTM(ctx,M_PI_2);
    }
    CGContextClosePath(ctx);
    CGContextSetLineWidth(ctx,.15);
    [rgb(0xffda61,alpha) setFill];
    [rgb(Cream,alpha) setStroke];
    CGContextDrawPath(ctx,kCGPathFillStroke);
    CGContextRestoreGState(ctx);
}
void confetti(CGContextRef ctx, double t) {
    // Fixed trajectories keep replays identical without touching the album draw order.
    constexpr unsigned colors[]={0xff786d,0xffc24a,0x74e7c4,0xac99ff,0xff92b6};
    for (int i=0;i<20;++i) {
        double p=phase(t,490+i*47%170,OpeningDuration-i*37%170);
        if (p==0 || p==1) continue;
        double side=i%2 ? -1 : 1;
        double x=400+side*(75+(182+i*53%141)*p*(2-p)), y=205-(242+i*91%277)*p+362*p*p;
        double alpha=ease(p,0,.15)*(1-ease(p,.60,1));
        if (i%3==0) twinkle(ctx,x,y,(10+i%5*3)*(.5+alpha*.5),alpha);
        else {
            double angle=i*2.4+side*7*p, dx=cos(angle)*7, dy=sin(angle)*7;
            [rgb(colors[i%5],alpha) setStroke];
            CGContextSetLineWidth(ctx,6);
            CGContextSetLineCap(ctx,kCGLineCapRound);
            CGContextMoveToPoint(ctx,x-dx,y-dy);
            CGContextAddLineToPoint(ctx,x+dx,y+dy);
            CGContextStrokePath(ctx);
        }
    }
}
} // namespace

// Only the 800 × 460 foreground needs redraws. The backdrop is an independent image view.
@interface MBStage : NSView
@property(nonatomic, strong) NSImage *portrait, *eyes, *base, *lid;
@property(nonatomic) double elapsed;
@property(nonatomic) BOOL blink;
@end

@implementation MBStage
- (BOOL)isFlipped { return YES; }
- (void)drawRect:(NSRect)dirty {
    CGContextRef ctx=NSGraphicsContext.currentContext.CGContext;
    CGContextSaveGState(ctx);
    CGContextClipToRect(ctx,self.bounds);
    CGContextScaleCTM(ctx,NSWidth(self.bounds)/800,NSHeight(self.bounds)/460);
    NSRect rect=NSMakeRect(0,0,800,460);
    double t=self.elapsed, light=ease(t,355,575)*(1-ease(t,655,1170));
    if (light>0) {
        NSGradient *glow=[[NSGradient alloc] initWithStartingColor:rgb(0xfffbb6,light)
                                                       endingColor:rgb(0xffde65,0)];
        [glow drawFromCenter:NSMakePoint(400,213) radius:0 toCenter:NSMakePoint(400,213)
                      radius:158+153*ease(t,390,850) options:0];
    }
    if (t<1110) {
        double alpha=1-ease(t,770,1110);
        [rgb(Cream,alpha) setFill];
        CGContextMoveToPoint(ctx,0,460);
        CGContextAddCurveToPoint(ctx,106,363,694,363,800,460);
        CGContextFillPath(ctx);
        [rgb(0xd7e6cb,alpha) setFill];
        CGContextFillEllipseInRect(ctx,NSMakeRect(211,400,378,32));
    }
    double fall=phase(t,680,1120), drop=285*fall*fall;
    if (t>=565) {
        // Keep paws behind the front edge until the parcel slips out of frame.
        double left=1-phase(t,565,1250), offset=left*left*(2.65*left-1.65);
        double scale=1-.44*offset;
        CGContextSaveGState(ctx);
        CGContextClipToRect(ctx,NSMakeRect(0,0,800,405+drop));
        CGContextTranslateCTM(ctx,400,230+150*offset);
        CGContextScaleCTM(ctx,scale,scale);
        CGContextTranslateCTM(ctx,-400,-230);
        paint(self.portrait,rect,ease(t,565,680));
        if (!self.blink) paint(self.eyes,NSMakeRect(295,216,210,64),ease(t,736,830));
        CGContextRestoreGState(ctx);
    }
    if (t<1120) {
        double swing=phase(t,30,500), squash=ease(t,355,485)-ease(t,485,602);
        CGContextSaveGState(ctx);
        CGContextTranslateCTM(ctx,400,405);
        CGContextRotateCTM(ctx,.081*sin(4*M_PI*swing)*sin(M_PI*swing));
        CGContextScaleCTM(ctx,1+.035*squash,1-.08*squash);
        CGContextTranslateCTM(ctx,-400,-405);
        paint(self.base,NSOffsetRect(rect,0,drop),1-ease(t,870,1120));
        if (t<960) {
            double fly=phase(t,500,960);
            CGContextTranslateCTM(ctx,400+275*fly,185-600*fly+310*fly*fly);
            CGContextRotateCTM(ctx,68*M_PI/180*fly);
            CGContextTranslateCTM(ctx,-400,-185);
            paint(self.lid,rect,1-ease(t,685,960));
        }
        CGContextRestoreGState(ctx);
    }
    if (t<645) {
        double alpha=1-ease(t,440,645), pulse=sin(t*.015)*6;
        twinkle(ctx,156,224,28+pulse,alpha);
        twinkle(ctx,635,129,25-pulse,alpha);
        twinkle(ctx,675,91,13+pulse*.5,alpha);
    }
    if (t<OpeningDuration) confetti(ctx,t);
    CGContextRestoreGState(ctx);
}
@end

static void icon(NSView *parent, NSString *name, NSRect frame) {
    NSImageView *v=[[NSImageView alloc] initWithFrame:frame];
    v.image=art(name);
    v.imageScaling=NSImageScaleAxesIndependently;
    [parent addSubview:v];
}

@implementation MBCatView {
    MBStage *_stage;
    NSTimer *_timer;
    NSString *_name, *_greeting;
    BOOL _rare, _preview, _animated;
    NSTextField *_tag, *_headline, *_countdown, *_focus;
    NSView *_tagPill, *_focusPill, *_bar;
    NSRect _track;
}
- (BOOL)isFlipped { return YES; }
- (instancetype)initWithFrame:(NSRect)frame mode:(NSString *)mode catalog:(MBCatalog *)catalog
                        index:(NSInteger)index obtained:(NSTimeInterval)timestamp action:(Action)action {
    if (!(self=[super initWithFrame:frame])) return nil;
    self.wantsLayer=YES;
    self.layer.backgroundColor=rgb(Cream).CGColor;
    BOOL gallery=[mode isEqualToString:@"gallery"];
    _preview=[mode isEqualToString:@"preview"];
    _animated=!NSWorkspace.sharedWorkspace.accessibilityDisplayShouldReduceMotion;
    MBKitten *cat=catalog.cats[index];
    _greeting=cat.greeting;
    _rare=index%10==9;
    _name=_rare ? [@"★ 隐藏款  ·  " stringByAppendingString:cat.name] :
                  [NSString stringWithFormat:@"No. %02ld   ·   %@",(long)index+1,cat.name];
    CGFloat w=NSWidth(frame), h=NSHeight(frame), center=w/2, s=std::min(w/1060,h/900);
    CGFloat scene=gallery ? std::min(h*.68,w*.535) : std::min(h,w)*.52;
    icon(self,backdrop(cat,index),NSMakeRect(0,0,w,scene));
    CGFloat width=scene*800/460;
    _stage=[[MBStage alloc] initWithFrame:NSMakeRect(center-width/2,0,width,scene)];
    _stage.wantsLayer=YES;
    _stage.portrait=art(cat.key,cat.png);
    _stage.eyes=art(@"eyes");
    [self addSubview:_stage];
    brand(self,s,YES);
    if (_preview || gallery) button(self,NSMakeRect(w-62*s,20*s,42*s,42*s),@"×",@"close",action,24*s);
    else {
        NSRect badge=NSMakeRect(w-248*s,24*s,220*s,44*s);
        _focusPill=pill(self,badge,Cream);
        _focus=label(self,@"",badge,18*s,Green,NSFontWeightSemibold);
    }
    CGFloat y=scene+(h-scene-(gallery ? 236 : 352)*s)/2+30*s;
    NSRect tag=NSMakeRect(center-137*s,y-30*s,274*s,34*s);
    _tagPill=pill(self,tag,Mint);
    _tag=label(self,@"休息盲盒",tag,17*s,Green,NSFontWeightSemibold);
    _headline=label(self,@"猜猜谁来啦？",NSMakeRect(0,y+8*s,w,65*s),43*s,Ink,NSFontWeightBold);
    if (gallery) {
        NSString *date=[NSString stringWithFormat:@"%@   ·   %@%@",catalog.titles[index/10],
                        timestamp ? @"初遇于 " : @"",stamp(timestamp)];
        label(self,date,NSMakeRect(0,y+74*s,w,36*s),20*s,Muted);
        button(self,NSMakeRect(center-(_animated ? 265 : 128)*s,y+136*s,256*s,60*s),
               @"返回图鉴",@"close",action,22*s);
        if (_animated) {
            __weak MBCatView *weak=self;
            button(self,NSMakeRect(center+9*s,y+136*s,256*s,60*s),@"重播动效",@"replay",
                   ^(NSString *){ [weak play]; },22*s,YES);
        }
    } else {
        NSArray *names=@[@"look",@"stretch",@"water"], *prompts=@[@"看看远处",@"起身动一动",@"喝杯水"];
        constexpr CGFloat positions[]={-322,-86,176};
        for (int i=0;i<3;++i) {
            CGFloat x=center+positions[i]*s;
            icon(self,names[i],NSMakeRect(x,y+88*s,58*s,58*s));
            NSTextField *prompt=label(self,prompts[i],NSMakeRect(x+68*s,y+88*s,150*s,58*s),26*s,Ink,NSFontWeightSemibold);
            prompt.alignment=NSTextAlignmentLeft;
            if (i) pill(self,NSMakeRect(x-31*s,y+104*s,2*s,26*s),0xd7e7dc);
        }
        _countdown=label(self,@"",NSMakeRect(0,y+170*s,w,40*s),21*s,Muted,NSFontWeightSemibold);
        _track=NSMakeRect(center-288*s,y+221*s,576*s,8*s);
        pill(self,_track,Mint);
        _bar=pill(self,_track,0x58aa8a);
        button(self,NSMakeRect(center-288*s,y+256*s,279*s,64*s),_preview ? @"再抽一只" : @"推迟 5 分钟",
               _preview ? @"preview" : @"snooze",action,22*s);
        button(self,NSMakeRect(center+9*s,y+256*s,279*s,64*s),_preview ? @"结束预览" : @"休息好了",
               @"close",action,22*s,YES);
        [self updateSeconds:30 focus:nil];
    }
    return self;
}
- (void)updateSeconds:(NSInteger)seconds focus:(NSString *)focus {
    _countdown.stringValue=[NSString stringWithFormat:@"%@ · %ld 秒后自动关闭",
                            _preview ? @"试抽预览" : @"休息中",(long)seconds];
    NSRect fill=_track;
    fill.size.width*=std::clamp(seconds/30.,0.,1.);
    _bar.frame=fill;
    _focus.hidden=_focusPill.hidden=!focus.length;
    if (focus.length) _focus.stringValue=[@"本次专注  " stringByAppendingString:focus];
}
- (void)reveal:(BOOL)shown {
    _tagPill.layer.backgroundColor=rgb(_rare ? Indigo : Mint).CGColor;
    _tagPill.layer.borderColor=rgb(Gold).CGColor;
    _tagPill.layer.borderWidth=_rare ? 1.5 : 0;
    _tag.textColor=rgb(_rare ? Starlight : Green);
    _tag.stringValue=shown ? _name : @"休息盲盒";
    _headline.stringValue=shown ? _greeting : @"猜猜谁来啦？";
}
- (void)stopAnimation {
    [_timer invalidate];
    _timer=nil;
    _stage.base=nil;
    _stage.lid=nil;
}
- (void)blinkAfter:(NSTimeInterval)delay {
    __weak MBCatView *weak=self;
    _timer=[NSTimer scheduledTimerWithTimeInterval:delay repeats:NO block:^(NSTimer *) {
        MBCatView *view=weak;
        if (!view.window) return;
        view->_stage.blink=!view->_stage.blink;
        view->_stage.needsDisplay=YES;
        [view blinkAfter:view->_stage.blink ? .15 : 3.25];
    }];
}
- (void)advance:(NSTimeInterval)elapsed {
    if (_stage.elapsed<Reveal && elapsed>=Reveal) [self reveal:YES];
    _stage.elapsed=elapsed;
    _stage.needsDisplay=YES;
    if (elapsed>=OpeningDuration) {
        [self stopAnimation];
        [self blinkAfter:1.1];
    }
}
- (void)play {
    [self stopAnimation];
    _stage.blink=NO;
    _stage.elapsed=_animated ? 0 : OpeningDuration;
    _stage.needsDisplay=YES;
    [self reveal:!_animated];
    if (!_animated) return;
    _stage.base=art(@"parcel-base");
    _stage.lid=art(@"parcel-lid");
    __weak MBCatView *weak=self;
    NSTimeInterval start=NSProcessInfo.processInfo.systemUptime;
    _timer=[NSTimer scheduledTimerWithTimeInterval:1./30 repeats:YES block:^(NSTimer *timer) {
        MBCatView *view=weak;
        if (view.window) [view advance:(NSProcessInfo.processInfo.systemUptime-start)*1000];
        else [timer invalidate];
    }];
}
- (void)viewDidMoveToWindow {
    [super viewDidMoveToWindow];
    if (self.window) [self play];
    else [self stopAnimation];
}
@end
