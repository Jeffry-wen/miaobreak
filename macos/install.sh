#!/bin/bash
# MiaoBreak · Jeffry＆Lumos
# Per-user install. Only the application and its LaunchAgent are managed here.
set -eu
export PATH=/usr/bin:/bin:/usr/sbin:/sbin
unset CDPATH
umask 077

fail() { printf '%s\n' "$*" >&2; exit 1; }
exists() { [[ -e "$1" || -L "$1" ]]; }
field() { plutil -extract "$2" raw -o - "$1" 2>/dev/null; }

mode=install
if [[ $# == 1 && ${1:-} == --uninstall ]]; then
    mode=uninstall
elif [[ $# != 0 ]]; then
    fail "用法：./install.sh 或 ./uninstall.sh"
fi
[[ $(uname -s) == Darwin && $EUID != 0 && $UID == "$EUID" ]] ||
    fail "请在 macOS 12 或更高版本的桌面会话中以当前用户运行，无需 sudo。"
[[ ${HOME:-} == /* && $HOME != / && -O $HOME && $(cd -P "$HOME" && pwd -P) == "$HOME" ]] ||
    fail "无法确认当前用户的主目录。"
cd -P "$(dirname "$0")"
id=io.github.JeffryWen.MiaoBreak
domain=gui/$UID
source_app=$PWD/MiaoBreak.app
apps=$HOME/Applications
app=$apps/MiaoBreak.app
binary=Contents/MacOS/MiaoBreak
exe=$app/$binary
agents=$HOME/Library/LaunchAgents
agent=$agents/$id.plist
launchctl print "$domain" >/dev/null 2>&1 || fail "请登录 macOS 图形桌面后重试。"

check_app() {
    local bundle=$1 info=$1/Contents/Info.plist unusual
    [[ -d "$bundle" && ! -L "$bundle" ]] || return 1
    unusual=$(find "$bundle" ! -type d ! -type f -print) || return 1
    [[ -z "$unusual" && -f "$info" && -f "$bundle/$binary" && -x "$bundle/$binary" &&
       $(field "$info" CFBundleIdentifier) == "$id" &&
       $(field "$info" CFBundleExecutable) == MiaoBreak ]]
}
check_agent() {
    [[ -f "$1" && ! -L "$1" && -O "$1" &&
       $(field "$1" Label) == "$id" &&
       $(field "$1" ProgramArguments.0) == "$exe" &&
       $(field "$1" ProgramArguments.1) == --background ]] &&
       ! field "$1" ProgramArguments.2 >/dev/null &&
       ! field "$1" Program >/dev/null
}
loaded() { launchctl print "$domain/$id" >/dev/null 2>&1; }
if [[ $mode == install ]]; then
    check_app "$source_app" &&
        [[ $(field "$source_app/Contents/Info.plist" CFBundleShortVersionString) == 1.5 ]] ||
        fail "请从完整解压的 v1.5 安装包目录运行，检查 MiaoBreak.app 是否齐全。"
fi

# Serialize upgrades and refuse symlinked destinations, including parent folders.
lock=$HOME/.MiaoBreak-install.lock
mkdir "$lock" 2>/dev/null || fail "无法取得安装锁。请确认没有其他安装或卸载任务。"
trap 'rmdir "$lock"' EXIT
for dir in "$apps" "$HOME/Library" "$agents"; do
    if exists "$dir"; then
        [[ -d "$dir" && -O "$dir" && ! -L "$dir" ]] || fail "目录不安全，已停止操作：$dir"
    elif [[ $mode == install ]]; then
        mkdir "$dir"
    fi
done
if exists "$app"; then
    [[ -O "$app" ]] && check_app "$app" || fail "无法确认应用身份，已保留：$app"
fi
if exists "$agent"; then
    check_agent "$agent" || fail "自启动文件属于其他程序或已损坏，已保留：$agent"
fi
was_loaded=0
if service=$(launchctl print "$domain/$id" 2>/dev/null); then
    [[ -f "$agent" && "$service"$'\n' == *"path = $agent"$'\n'* ]] ||
        fail "检测到其他位置加载的同名服务，已停止操作。"
    was_loaded=1
fi
if [[ $mode == uninstall ]] && ! exists "$app" && ! exists "$agent"; then
    echo "望远喵尚未安装。"
    exit 0
fi

stage=$(mktemp -d "$HOME/.MiaoBreak.XXXXXXXX")
changing=0
manual=0
restore() {
    local status=$? keep=0
    trap - EXIT HUP INT TERM
    set +e
    if [[ $status != 0 && $changing == 1 ]]; then
        # A staged item disappears only once its move to the final path succeeds.
        if [[ $mode == install && ! -e "$stage/new.plist" ]]; then
            if loaded; then launchctl bootout "$domain" "$agent" || keep=1; fi
            mv "$agent" "$stage/new.plist" || keep=1
        fi
        if [[ $mode == install && ! -e "$stage/MiaoBreak.app" ]]; then
            mv "$app" "$stage/MiaoBreak.app" || keep=1
        fi
        if exists "$stage/old.app"; then
            ! exists "$app" && mv "$stage/old.app" "$app" || keep=1
        fi
        if exists "$stage/old.plist"; then
            ! exists "$agent" && mv "$stage/old.plist" "$agent" || keep=1
        fi
        if [[ $keep == 0 && $was_loaded == 1 ]] && ! loaded; then
            launchctl bootstrap "$domain" "$agent" || keep=1
        elif [[ $keep == 0 && $manual == 1 ]]; then
            open -g "$app" --args --background || keep=1
        fi
    fi
    if [[ $keep == 0 ]]; then rm -R "$stage" </dev/null || keep=1; fi
    if [[ $keep != 0 ]]; then printf '请检查保留的安装目录 %s\n' "$stage" >&2; fi
    rmdir "$lock"
    exit "$status"
}
trap restore EXIT
trap 'exit 1' HUP INT TERM

if [[ $mode == install ]]; then
    # ditto preserves macOS metadata, including quarantine. plutil quotes paths.
    ditto "$source_app" "$stage/MiaoBreak.app"
    check_app "$stage/MiaoBreak.app" || fail "复制应用失败，原安装未改动。"
    "$stage/MiaoBreak.app/$binary" --version >/dev/null ||
        fail "无法运行此版本。请检查系统版本、处理器架构及 macOS 安全提示。"
    plist=$stage/new.plist
    plutil -create xml1 "$plist"
    plutil -insert Label -string "$id" "$plist"
    plutil -insert ProgramArguments -json '["MiaoBreak","--background"]' "$plist"
    plutil -replace ProgramArguments.0 -string "$exe" "$plist"
    plutil -insert RunAtLoad -bool YES "$plist"
    check_agent "$plist" || fail "无法生成正确的自启动配置。"
    if ! exists "$app" && "$stage/MiaoBreak.app/$binary" --status >/dev/null 2>&1; then
        fail "检测到其他位置运行的望远喵，请先退出该实例。"
    fi
fi

changing=1
if [[ $was_loaded == 1 ]]; then
    launchctl bootout "$domain" "$agent"
fi
if [[ -x "$exe" ]] && "$exe" --status >/dev/null 2>&1; then
    # The registered job might be idle while a manually launched copy runs.
    "$exe" --quit >/dev/null 2>&1 || true
    manual=1
fi
if [[ -x "$exe" ]]; then
    for i in {1..40}; do
        if ! "$exe" --status >/dev/null 2>&1; then break; fi
        sleep 0.2
    done
    if "$exe" --status >/dev/null 2>&1; then fail "旧实例仍在运行，已取消操作。"; fi
fi
if exists "$app"; then mv "$app" "$stage/old.app"; fi
if exists "$agent"; then mv "$agent" "$stage/old.plist"; fi
if [[ $mode == uninstall ]]; then
    echo "已移除望远喵和登录自启动项，保留图鉴、设置和专注记录。"
    exit 0
fi

mv "$stage/MiaoBreak.app" "$app"
mv "$stage/new.plist" "$agent"
launchctl bootstrap "$domain" "$agent" || fail "登录自启动项加载失败，正在恢复原安装。"
for i in {1..40}; do
    if "$exe" --check >/dev/null 2>&1; then
        "$exe" --version
        "$exe" --status
        echo "已安装到 $app，登录桌面时会自动运行。"
        exit 0
    fi
    sleep 0.2
done
fail "后台验证失败，正在恢复原安装。请检查系统安全提示与应用资源。"
