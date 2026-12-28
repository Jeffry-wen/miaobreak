// MiaoBreak · Jeffry＆Lumos
#pragma once
#import <Foundation/Foundation.h>

NS_ASSUME_NONNULL_BEGIN

@interface MBKitten : NSObject
@property(nonatomic, readonly, copy) NSString *key;
@property(nonatomic, readonly, copy) NSString *scene;
@property(nonatomic, readonly, copy) NSString *name;
@property(nonatomic, readonly, copy) NSString *greeting;
@property(nonatomic, readonly, copy, nullable) NSData *png; // nil for bundled art
@end

@interface MBCatalog : NSObject
@property(nonatomic, readonly, copy) NSArray<MBKitten *> *cats;
@property(nonatomic, readonly, copy) NSArray<NSString *> *titles;
@property(nonatomic, readonly, copy) NSArray<NSString *> *extraKeys;
@property(nonatomic, readonly) NSInteger revision;

- (nullable instancetype)initWithResources:(NSURL *)resources dataDirectory:(NSURL *)dataDir;
// Only call on a manual update. Both completions run on the main queue.
- (void)updateWithSavedKeys:(NSArray<NSString *> *)keys
                 completion:(void (^)(NSString *message, BOOL changed))completion;
+ (void)checkRelease:(void (^)(NSString *message))completion;
@end

NS_ASSUME_NONNULL_END
