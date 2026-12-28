// MiaoBreak · Jeffry＆Lumos
#pragma once
#import <AppKit/AppKit.h>
#import "Catalog.h"

NSButton *MBButton(NSView *parent, NSRect frame, NSString *title, NSString *command,
                   void (^action)(NSString *), CGFloat size, BOOL primary);

@interface MBAlbumView : NSView
- (instancetype)initWithCatalog:(MBCatalog *)catalog
                       obtained:(NSDictionary<NSString *, NSNumber *> *)obtained
                           page:(NSInteger)page
                         action:(void (^)(NSString *command))action;
- (void)updateMessage:(NSString *)message version:(NSString *)version busy:(BOOL)busy;
@end

@interface MBCatView : NSView
- (instancetype)initWithFrame:(NSRect)frame mode:(NSString *)mode catalog:(MBCatalog *)catalog
                        index:(NSInteger)index obtained:(NSTimeInterval)timestamp
                       action:(void (^)(NSString *command))action;
- (void)updateSeconds:(NSInteger)seconds focus:(NSString *)focus;
- (void)stopAnimation;
@end
