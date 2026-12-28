// MiaoBreak · Jeffry＆Lumos
#import "Catalog.h"
#import <CommonCrypto/CommonDigest.h>
#import <CoreGraphics/CoreGraphics.h>
#import <ImageIO/ImageIO.h>
#import <dispatch/dispatch.h>
#include "../windows/model.hpp"
#include <cstring>

static constexpr NSUInteger MaxBytes = 16 * 1024 * 1024;
static NSString *const Source = @"https://raw.githubusercontent.com/Jeffry-wen/miaobreak/main/series/collection.miao";
static NSString *const Fallback = @"https://api.github.com/repos/Jeffry-wen/miaobreak/contents/series/collection.miao?ref=main";
static NSString *const Latest = @"https://github.com/Jeffry-wen/miaobreak/releases/latest";

@implementation MBKitten
- (instancetype)initWithKey:(NSString *)key scene:(NSString *)scene name:(NSString *)name
                   greeting:(NSString *)greeting png:(NSData *)png {
    if ((self = [super init])) {
        _key = [key copy];
        _scene = [scene copy];
        _name = [name copy];
        _greeting = [greeting copy];
        _png = [png copy];
    }
    return self;
}
@end

static BOOL validKey(NSString *key) {
    return [key isKindOfClass:NSString.class] && key.length <= 32 &&
        [key rangeOfString:@"\\A[a-z][a-z0-9_]{0,31}\\z" options:NSRegularExpressionSearch].location == 0;
}

static BOOL validLabel(NSString *label, NSUInteger limit) {
    return [label isKindOfClass:NSString.class] &&
        [label lengthOfBytesUsingEncoding:NSUTF32LittleEndianStringEncoding] <= limit * 4 &&
        [label stringByTrimmingCharactersInSet:NSCharacterSet.whitespaceAndNewlineCharacterSet].length &&
        [label rangeOfCharacterFromSet:NSCharacterSet.controlCharacterSet].location == NSNotFound &&
        [label rangeOfCharacterFromSet:NSCharacterSet.newlineCharacterSet].location == NSNotFound;
}

static NSUInteger number(NSString *field) {
    if (!field.length || field.length > 9 || [field characterAtIndex:0] == '0') return 0;
    NSUInteger n = 0;
    for (NSUInteger i = 0; i < field.length; ++i) {
        unichar c = [field characterAtIndex:i];
        if (c < '0' || c > '9') return 0;
        n = n * 10 + c - '0';
    }
    return n;
}

static BOOL validPortrait(NSData *png, BOOL decode) {
    static const uint8_t header[] = {137,80,78,71,13,10,26,10,0,0,0,13,73,72,68,82,0,0,3,32,0,0,1,204,8,6};
    static const uint8_t end[] = {0,0,0,0,73,69,78,68,174,66,96,130};
    auto bytes = static_cast<const uint8_t *>(png.bytes);
    if (png.length < 45 || memcmp(bytes, header, sizeof(header)) ||
        memcmp(bytes + png.length - sizeof(end), end, sizeof(end))) return NO;
    if (!decode) return YES;
    CGImageSourceRef source = CGImageSourceCreateWithData((__bridge CFDataRef)png, nullptr);
    if (!source) return NO;
    NSDictionary *options = @{(__bridge NSString *)kCGImageSourceShouldCacheImmediately: @YES};
    CGImageRef image = CGImageSourceCreateImageAtIndex(source, 0, (__bridge CFDictionaryRef)options);
    BOOL ok = image && CGImageGetWidth(image) == 800 && CGImageGetHeight(image) == 460 &&
        CGImageSourceGetStatusAtIndex(source, 0) == kCGImageStatusComplete;
    if (image) CGImageRelease(image);
    CFRelease(source);
    return ok;
}

// Each request has an isolated session and a serial delegate queue. Limit the bytes as
// they arrive, even for compressed responses or an absent Content-Length.
typedef void (^MBReply)(NSData *data, NSString *location);

@interface MBRequest : NSObject <NSURLSessionDataDelegate>
@property(nonatomic, copy) MBReply reply;
@property(nonatomic, strong) NSMutableData *body;
+ (void)fetch:(NSString *)url reply:(MBReply)reply;
@end

@implementation MBRequest
+ (void)fetch:(NSString *)url reply:(MBReply)reply {
    MBRequest *delegate = [MBRequest new];
    delegate.reply = reply;
    delegate.body = [NSMutableData data];
    NSURLSessionConfiguration *config = NSURLSessionConfiguration.ephemeralSessionConfiguration;
    config.HTTPCookieStorage = nil;
    config.URLCredentialStorage = nil;
    config.URLCache = nil;
    config.timeoutIntervalForRequest = 12;
    config.timeoutIntervalForResource = 30;
    NSURLSession *session = [NSURLSession sessionWithConfiguration:config delegate:delegate delegateQueue:nil];
    NSMutableURLRequest *request = [NSMutableURLRequest requestWithURL:[NSURL URLWithString:url]];
    [request setValue:@"MiaoBreak" forHTTPHeaderField:@"User-Agent"];
    [request setValue:@"no-cache" forHTTPHeaderField:@"Cache-Control"];
    if ([url isEqualToString:Latest]) request.HTTPMethod = @"HEAD";
    else [request setValue:@"application/vnd.github.raw+json" forHTTPHeaderField:@"Accept"];
    [[session dataTaskWithRequest:request] resume];
}

- (void)URLSession:(NSURLSession *)session task:(NSURLSessionTask *)task
    willPerformHTTPRedirection:(NSHTTPURLResponse *)response newRequest:(NSURLRequest *)request
             completionHandler:(void (^)(NSURLRequest *))completionHandler {
    completionHandler(nil); // Read the original response only. Never follow Location.
}

- (void)URLSession:(NSURLSession *)session dataTask:(NSURLSessionDataTask *)task
    didReceiveData:(NSData *)data {
    if (data.length > MaxBytes - self.body.length) {
        self.body = nil;
        [task cancel];
        return;
    }
    [self.body appendData:data];
}

- (void)URLSession:(NSURLSession *)session task:(NSURLSessionTask *)task
    didCompleteWithError:(NSError *)error {
    [session finishTasksAndInvalidate];
    NSHTTPURLResponse *response = (NSHTTPURLResponse *)task.response;
    NSInteger status = error ? 0 : response.statusCode;
    BOOL redirect = status == 301 || status == 302 || status == 303 || status == 307 || status == 308;
    self.reply(status == 200 && self.body.length ? self.body : nil,
               redirect ? [response valueForHTTPHeaderField:@"Location"] : nil);
}
@end

// Validate each package into a detached snapshot, never into a live album.
@interface MBContents : NSObject
@property(nonatomic, copy) NSArray<MBKitten *> *cats;
@property(nonatomic, copy) NSArray<NSString *> *titles;
@property(nonatomic, copy) NSArray<NSString *> *extraKeys;
@property(nonatomic) NSInteger revision;
@property(nonatomic, copy) NSData *digest;
@end

@implementation MBContents
+ (instancetype)bundled:(NSURL *)resources {
    NSData *data = [NSData dataWithContentsOfURL:[resources URLByAppendingPathComponent:@"catalog.json"]];
    NSDictionary *json = data ? [NSJSONSerialization JSONObjectWithData:data options:0 error:nil] : nil;
    if (![json isKindOfClass:NSDictionary.class]) return nil;
    NSArray *titles = json[@"titles"], *rows = json[@"cats"];
    if (![titles isKindOfClass:NSArray.class] || titles.count != miao::PageCount ||
        ![rows isKindOfClass:NSArray.class] || rows.count != miao::CatCount) return nil;
    for (NSString *title in titles) if (!validLabel(title, 8)) return nil;
    NSMutableArray *cats = [NSMutableArray array];
    NSMutableSet *keys = [NSMutableSet set];
    for (NSDictionary *row in rows) {
        if (![row isKindOfClass:NSDictionary.class] || !validKey(row[@"key"]) ||
            !validKey(row[@"scene"]) || !validLabel(row[@"name"], 7) ||
            !validLabel(row[@"greeting"], 22) || [keys containsObject:row[@"key"]]) return nil;
        [keys addObject:row[@"key"]];
        [cats addObject:[[MBKitten alloc] initWithKey:row[@"key"] scene:row[@"scene"]
            name:row[@"name"] greeting:row[@"greeting"] png:nil]];
    }
    MBContents *base = [MBContents new];
    base.cats = cats;
    base.titles = titles;
    base.extraKeys = @[];
    return base;
}

- (MBContents *)withPack:(NSData *)data decode:(BOOL)decode {
    if (data.length < CC_SHA256_DIGEST_LENGTH || data.length > MaxBytes) return nil;
    auto bytes = static_cast<const uint8_t *>(data.bytes);
    NSUInteger end = data.length - CC_SHA256_DIGEST_LENGTH, pos = 0;
    uint8_t digest[CC_SHA256_DIGEST_LENGTH];
    CC_SHA256(bytes, (CC_LONG)end, digest);
    if (memcmp(digest, bytes + end, sizeof(digest))) return nil;

    auto row = [&]() -> NSArray<NSString *> * {
        auto stop = static_cast<const uint8_t *>(memchr(bytes + pos, '\n', std::min<NSUInteger>(512, end - pos)));
        if (!stop) return nil;
        NSString *line = [[NSString alloc] initWithBytes:bytes + pos length:stop - (bytes + pos)
                                               encoding:NSUTF8StringEncoding];
        pos = stop - bytes + 1;
        return [line componentsSeparatedByString:@"\t"];
    };
    NSArray<NSString *> *header = row();
    if (header.count != 3 || ![header[0] isEqualToString:@"MIAO1"]) return nil;
    NSUInteger revision = number(header[1]), count = number(header[2]);
    if (!revision || !count || count > miao::MaxExtra || count % miao::PageSize) return nil;
    NSMutableArray *cats = [self.cats mutableCopy], *titles = [self.titles mutableCopy];
    NSMutableSet *ids = [NSMutableSet setWithArray:[cats valueForKey:@"key"]];
    NSSet *scenes = [NSSet setWithArray:[cats valueForKey:@"scene"]];
    NSMutableArray *extra = [NSMutableArray array];
    for (NSUInteger i = 0; i < count; i++) {
        NSArray<NSString *> *fields = row();
        if (fields.count != 6) return nil;
        NSString *page = fields[0], *key = fields[1], *scene = fields[2], *name = fields[3], *greeting = fields[4];
        if (!validLabel(page, 8) || !validLabel(name, 7) || !validLabel(greeting, 22) ||
            !validKey(key) || [ids containsObject:key] || ![scenes containsObject:scene]) return nil;
        if (i % miao::PageSize == 0) {
            if ([titles containsObject:page]) return nil;
            [titles addObject:page];
        }
        if (![page isEqual:titles.lastObject]) return nil;
        NSUInteger size = number(fields[5]);
        if (!size || size > 512 * 1024 || size > end - pos) return nil;
        NSData *png = [data subdataWithRange:NSMakeRange(pos, size)];
        if (!validPortrait(png, decode)) return nil;
        pos += size;
        [ids addObject:key];
        [extra addObject:key];
        [cats addObject:[[MBKitten alloc] initWithKey:key scene:scene name:name greeting:greeting png:png]];
    }
    if (pos != end) return nil;
    MBContents *next = [MBContents new];
    next.cats = cats;
    next.titles = titles;
    next.extraKeys = extra;
    next.revision = revision;
    next.digest = [NSData dataWithBytes:digest length:sizeof(digest)];
    return next;
}
@end

static BOOL keepsKeys(NSArray *updated, NSArray *prior) {
    return updated.count >= prior.count &&
        [[updated subarrayWithRange:NSMakeRange(0, prior.count)] isEqualToArray:prior];
}

@implementation MBCatalog {
    NSURL *_cache;
    MBContents *_builtIn, *_current;
    BOOL _updating;
}

- (instancetype)initWithResources:(NSURL *)resources dataDirectory:(NSURL *)dataDir {
    if (!(self = [super init])) return nil;
    _builtIn = [MBContents bundled:resources];
    if (!_builtIn) return nil;
    _cache = [dataDir URLByAppendingPathComponent:@"series.miao"];
    NSFileHandle *file = [NSFileHandle fileHandleForReadingFromURL:_cache error:nil];
    NSData *pack = [file readDataUpToLength:MaxBytes + 1 error:nil];
    [file closeAndReturnError:nil];
    _current = [_builtIn withPack:pack decode:NO] ?: _builtIn;
    return self;
}

- (NSArray<MBKitten *> *)cats { return _current.cats; }
- (NSArray<NSString *> *)titles { return _current.titles; }
- (NSArray<NSString *> *)extraKeys { return _current.extraKeys; }
- (NSInteger)revision { return _current.revision; }

- (void)updateWithSavedKeys:(NSArray<NSString *> *)keys
                 completion:(void (^)(NSString *, BOOL))completion {
    if (_updating) {
        completion(@"正在从 GitHub 检查新系列…", NO);
        return;
    }
    _updating = YES;
    NSArray *saved = [keys copy];
    MBContents *current = _current;
    MBReply received = ^(NSData *pack, NSString *) {
        NSString *message = @"更新包校验失败，已保留原有盲盒";
        MBContents *next = [self->_builtIn withPack:pack decode:YES];
        BOOL changed = NO;
        if (!pack) {
            message = @"更新失败，请检查网络后重试";
        } else if (next && next.revision >= current.revision &&
                   keepsKeys(next.extraKeys, current.extraKeys) && keepsKeys(next.extraKeys, saved)) {
            if (next.revision == current.revision) {
                if ([next.digest isEqual:current.digest]) message = @"已是最新系列";
            } else if ([NSFileManager.defaultManager createDirectoryAtURL:self->_cache.URLByDeletingLastPathComponent
                                             withIntermediateDirectories:YES attributes:nil error:nil] &&
                       [pack writeToURL:self->_cache options:NSDataWritingAtomic error:nil]) {
                changed = YES;
                NSUInteger added = next.cats.count - current.cats.count;
                message = added ? [NSString stringWithFormat:@"新来了 %lu 只小猫，休息时来相遇吧！",
                                              (unsigned long)added] : @"盲盒内容已更新";
            } else message = @"保存失败，请检查存储空间后重试";
        }
        dispatch_async(dispatch_get_main_queue(), ^{
            if (changed) self->_current = next;
            self->_updating = NO;
            completion(message, changed);
        });
    };
    [MBRequest fetch:Source reply:^(NSData *data, NSString *) {
        if (data) received(data, nil);
        else [MBRequest fetch:Fallback reply:received];
    }];
}

+ (void)checkRelease:(void (^)(NSString *))completion {
    [MBRequest fetch:Latest reply:^(NSData *, NSString *location) {
        NSString *message = @"最新版本检查失败";
        if (location.length && location.length < 192 && [location canBeConvertedToEncoding:NSASCIIStringEncoding]) {
            const char *bytes = location.UTF8String;
            auto status = miao::releaseStatus(std::wstring(bytes, bytes + location.length));
            static_assert(sizeof(wchar_t) == 4);
            message = [[NSString alloc] initWithBytes:status.data() length:status.size() * sizeof(wchar_t)
                                             encoding:NSUTF32LittleEndianStringEncoding];
        }
        dispatch_async(dispatch_get_main_queue(), ^{ completion(message); });
    }];
}
@end
