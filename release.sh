#!/bin/bash
# Produce both v1.1 installers from the same checkout. No user data or build tools.
set -euo pipefail
cd -- "$(dirname -- "$0")"
./windows/build.sh
package=MiaoBreak-linux-v1.1
assets=(assets/*.svg assets/*.css assets/cats/*.svg)
tar --sort=name --owner=0 --group=0 --numeric-owner --mtime=@0 \
    --transform="s,^,$package/," -czf "dist/$package.tar.gz" \
    install.sh miaobreak.py card.py desktop.py focus.py schedule.py settings.py surprise.py costumes.py "${assets[@]}"
cd dist
sha256sum MiaoBreak.exe "$package.tar.gz" > SHA256SUMS
sha256sum --check SHA256SUMS
