#!/bin/bash
# MiaoBreak · Jeffry＆Lumos
# Build a native, ad-hoc signed Universal 2 app. No SDK or runtime ships with it.
set -euo pipefail
cd "$(dirname "$0")/.."
root=$PWD
pkg=MiaoBreak-macOS-v1.5
work=$(mktemp -d)
trap 'rm -r "$work"' EXIT
stage=$work/$pkg
app=$stage/MiaoBreak.app
resources=$app/Contents/Resources
exe=$app/Contents/MacOS/MiaoBreak
mkdir -p "$resources" "$app/Contents/MacOS" "$work/art" dist
cp macos/Info.plist "$app/Contents/"
cp macos/install.sh macos/uninstall.sh macos/README.txt "$stage/"
chmod 755 "$stage"/*.sh

if [[ -n ${MIAOBREAK_ART_PATH:-} ]]; then
    cp "$MIAOBREAK_ART_PATH"/*.png "$MIAOBREAK_ART_PATH"/{catalog.json,MiaoBreak.icns} "$resources/"
else
    "${PYTHON:-/usr/bin/python3}" windows/art.py "$work/art"
    "${PYTHON:-/usr/bin/python3}" macos/resources.py "$work/art" "$resources"
fi
for asset in royal-{box,dusk,tide,dawn}.png; do
    [[ -s "$resources/$asset" ]] || { echo "Missing hidden-card artwork: $asset" >&2; exit 1; }
done

common=(-std=c++17 -stdlib=libc++ -fobjc-arc -Os -Wall -Wextra
        macos/main.mm macos/Panels.mm macos/CatViews.mm macos/Catalog.mm
        -framework Cocoa -framework QuartzCore -framework ImageIO -framework CoreGraphics
        -framework Foundation -framework CoreFoundation -Wl,-dead_strip)
if [[ $(uname -s) == Darwin ]]; then
    xcrun clang++ -mmacosx-version-min=12.0 -arch x86_64 -arch arm64 "${common[@]}" -o "$exe"
    codesign --force --sign - "$app"
    codesign --verify --deep --strict "$app"
    xcrun lipo "$exe" -verify_arch arm64 x86_64
    "$exe" --version
else
    : "${SDKROOT:?Set SDKROOT to your macOS SDK directory}"
    for arch in arm64 x86_64; do
        "${CXX:-clang++}" -target "$arch-apple-macos12.0" -isysroot "$SDKROOT" -fuse-ld=lld \
            "${common[@]}" -o "$work/$arch"
    done
    llvm-lipo -create "$work/arm64" "$work/x86_64" -output "$exe"
    rcodesign -C /dev/null sign "$app"
    llvm-lipo "$exe" -verify_arch arm64 x86_64
    python3 macos/verify.py "$app"
fi
(cd "$work" && zip -Xqr "$work/$pkg.zip" "$pkg")
mv "$work/$pkg.zip" "$root/dist/"
cd "$root/dist"
shasum -a 256 "$pkg.zip" > "$pkg.zip.sha256"
shasum -a 256 -c "$pkg.zip.sha256"
