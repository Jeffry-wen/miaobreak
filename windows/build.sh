#!/bin/bash
# Cross-compile the single-file Windows x64 app on Linux.
set -euo pipefail
cd -- "$(dirname -- "$0")"
mkdir -p ../dist
work=$(mktemp -d)
trap 'rm -r -- "$work"' EXIT
/usr/bin/python3 art.py "$work"
x86_64-w64-mingw32-windres -I "$work" app.rc -O coff -o "$work/art.o"
x86_64-w64-mingw32-g++ -I "$work" -std=c++17 -Wall -Wextra -Os -ffunction-sections -fdata-sections \
    -DUNICODE -D_UNICODE -DNOMINMAX -D_WIN32_WINNT=0x0A00 -municode -mwindows -static \
    -Wl,--gc-sections,--no-insert-timestamp -s main.cpp "$work/art.o" -o ../dist/MiaoBreak.exe \
    -lgdiplus -lshlwapi -lole32 -luuid -lshell32 -lwtsapi32 -lgdi32 -luser32 -lshcore -lwinhttp -lcrypt32
cd ../dist
sha256sum MiaoBreak.exe > SHA256SUMS
cat SHA256SUMS
