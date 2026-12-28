#!/bin/bash
# MiaoBreak · Jeffry＆Lumos
set -eu
export PATH=/usr/bin:/bin:/usr/sbin:/sbin
unset CDPATH
cd -P "$(dirname "$0")"
if [[ $# != 0 || ! -f install.sh || -L install.sh ]]; then
    echo "请在完整解压的望远喵安装包目录中运行 ./uninstall.sh。" >&2
    exit 1
fi
exec /bin/bash ./install.sh --uninstall
