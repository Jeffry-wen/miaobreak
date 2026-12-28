#!/bin/bash
# Build locally, without including any user data or build tools.
set -euo pipefail
cd -- "$(dirname -- "$0")"
package=MiaoBreak-linux-v1.4
all=false
if [[ $# == 1 && $1 == --macos ]]; then
    exec ./macos/build.sh
elif [[ $# == 1 && $1 == --all ]]; then
    all=true
    ./macos/build.sh
    ./windows/build.sh
elif [[ $# == 0 ]]; then
    ./windows/build.sh
elif [[ $# == 1 && $1 == --linux ]]; then
    mkdir -p dist
else
    echo "用法：./release.sh [--linux | --macos | --all]" >&2
    exit 2
fi
assets=(assets/*.svg assets/*.css assets/cats/*.svg)
tar --sort=name --owner=0 --group=0 --numeric-owner --mtime=@0 \
    --transform="s,^,$package/," -czf "dist/$package.tar.gz" \
    install.sh miaobreak.py card.py desktop.py focus.py schedule.py settings.py surprise.py costumes.py series_sync.py opening.py "${assets[@]}"
cd dist
if [[ $# == 0 || $all == true ]]; then
    packages=(MiaoBreak.exe "$package.tar.gz")
    if [[ $all == true ]]; then packages+=(MiaoBreak-macOS-v1.4.zip); fi
    sha256sum "${packages[@]}" > SHA256SUMS
    sha256sum --check SHA256SUMS
else
    sha256sum "$package.tar.gz" > "$package.tar.gz.sha256"
    sha256sum --check "$package.tar.gz.sha256"
fi
