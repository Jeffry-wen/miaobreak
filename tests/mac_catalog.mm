// MiaoBreak · Jeffry＆Lumos
// Run from the repository root with MiaoBreak.app/Contents/Resources as argv[1].
#import "../macos/Catalog.h"
#import <CommonCrypto/CommonDigest.h>
#include <cassert>
#include <cstdio>

// Make a valid checksum over a malformed package so metadata checks are exercised too.
static NSData *replace(NSData *pack, NSString *old, NSString *replacement) {
    NSMutableData *data = [pack mutableCopy];
    data.length -= CC_SHA256_DIGEST_LENGTH;
    NSRange range = [data rangeOfData:[old dataUsingEncoding:NSUTF8StringEncoding]
        options:0 range:NSMakeRange(0, data.length)];
    assert(range.location != NSNotFound);
    NSData *value = [replacement dataUsingEncoding:NSUTF8StringEncoding];
    [data replaceBytesInRange:range withBytes:value.bytes length:value.length];
    uint8_t digest[CC_SHA256_DIGEST_LENGTH];
    CC_SHA256(data.bytes, (CC_LONG)data.length, digest);
    [data appendBytes:digest length:sizeof(digest)];
    return data;
}

int main(int argc, char **argv) {
    @autoreleasepool {
        assert(argc == 2);
        NSFileManager *files = NSFileManager.defaultManager;
        NSURL *resources = [NSURL fileURLWithPath:[NSString stringWithUTF8String:argv[1]]];
        NSURL *directory = [files.temporaryDirectory URLByAppendingPathComponent:NSUUID.UUID.UUIDString];
        assert([files createDirectoryAtURL:directory withIntermediateDirectories:NO attributes:nil error:nil]);
        NSURL *cache = [directory URLByAppendingPathComponent:@"series.miao"];
        auto load = [&]() { return [[MBCatalog alloc] initWithResources:resources dataDirectory:directory]; };
        MBCatalog *builtIn = load();
        assert(builtIn && builtIn.cats.count == 50 && builtIn.titles.count == 5);
        assert(!builtIn.revision && !builtIn.extraKeys.count && !builtIn.cats[0].png);
        assert(![files fileExistsAtPath:cache.path]);
        NSData *pack = [NSData dataWithContentsOfFile:@"series/collection.miao"];
        assert(pack.length && [pack writeToURL:cache atomically:YES]);
        MBCatalog *updated = load();
        assert(updated.revision > 0 && updated.extraKeys.count >= 10);
        assert(updated.titles.count * 10 == updated.cats.count);
        assert(updated.cats.count == 50 + updated.extraKeys.count);
        assert([updated.cats[50].key isEqual:updated.extraKeys[0]] && updated.cats[50].png.length);
        assert([updated.cats[0].key isEqual:builtIn.cats[0].key]);
        for (NSData *bad in @[
            [pack subdataWithRange:NSMakeRange(0, pack.length - 1)],
            replace(pack, @"MIAO1", @"MIAO2"),
            replace(pack, updated.extraKeys[0], @"../other"),
            replace(pack, updated.extraKeys[0], updated.extraKeys[1]),
            replace(pack, updated.extraKeys[0], builtIn.cats[0].key),
            replace(pack, @"IHDR", @"ABCD")
        ]) {
            assert([bad writeToURL:cache atomically:YES]);
            MBCatalog *fallback = load();
            assert(fallback && fallback.cats.count == 50 && !fallback.revision);
            assert([[NSData dataWithContentsOfURL:cache] isEqualToData:bad]);
        }
        assert([files removeItemAtURL:directory error:nil]);
        std::puts("macOS offline album and series validation passed");
    }
}
