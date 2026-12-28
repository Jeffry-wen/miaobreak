// MiaoBreak · Jeffry＆Lumos
#pragma once
#import <AppKit/AppKit.h>
#include "State.hpp"

NSString *MBDuration(long long seconds);
NSString *MBTime(time_t timestamp, NSString *format);
@interface MBPanel : NSPanel
@property(nonatomic, copy) void (^handler)(NSString *);
@property(nonatomic) BOOL album;
@end

@interface MBControls : NSView
- (instancetype)initWithPage:(NSString *)page state:(const miao::State &)state
                      action:(void (^)(NSString *))action;
- (void)updateTitle:(NSString *)title elapsed:(long long)elapsed today:(long long)today;
- (void)showError:(NSString *)message;
@end
