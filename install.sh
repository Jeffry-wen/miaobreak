#!/bin/bash
# Install for the current desktop user. No daemons or files in system directories.
set -euo pipefail
cd -- "$(dirname -- "$0")"
id=io.github.JeffryWen.MiaoBreak
data=${XDG_DATA_HOME:-"$HOME/.local/share"}
config=${XDG_CONFIG_HOME:-"$HOME/.config"}
app="$data/miaobreak"
bin="$HOME/.local/bin/miaobreak"
desktop="$data/applications/$id.desktop"
autostart="$config/autostart/$id.desktop"
files=(miaobreak.py card.py desktop.py schedule.py settings.py focus.py surprise.py costumes.py)
cats=(assets/cats/*.svg)
assets=(assets/{style.css,paw.svg,valley.svg,miaobreak.svg,meadow.svg,kitten.svg,eyes.svg,look.svg,stretch.svg,water.svg})

if [[ -e "$app" && ! -f "$app/.installed" ]]; then
    echo "目录 $app 不属于望远喵安装程序，已保留原文件。" >&2
    exit 1
fi
stop_app() {
    if [[ -x "$app/miaobreak.py" ]]; then
        "$app/miaobreak.py" --quit >/dev/null
        for _ in {1..20}; do
            if ! "$app/miaobreak.py" --status >/dev/null; then return; fi
            sleep 0.1
        done
        echo "已安装的望远喵仍在运行，请稍后重试。" >&2
        exit 1
    fi
}

if [[ ${1:-} == --uninstall ]]; then
    [[ -f "$app/.installed" ]] || { echo "望远喵尚未安装。"; exit 0; }
    stop_app
    if [[ $(readlink "$bin" || true) == "$app/miaobreak.py" ]]; then rm -f -- "$bin"; fi
    rm -f -- "$desktop" "$autostart"
    for file in "${files[@]}" "${assets[@]}" "${cats[@]}" .installed; do rm -f -- "$app/$file"; done
    rm -f -- "$app"/__pycache__/{card,desktop,schedule,settings,miaobreak,focus,surprise,costumes}.cpython-*.pyc
    rmdir -- "$app/__pycache__" "$app/assets/cats" "$app/assets" "$app" 2>/dev/null || true
    echo "已移除望远喵及登录自启动项，保留提醒设置、小猫图鉴和本地专注记录。"
    exit 0
elif [[ $# != 0 ]]; then
    echo "用法：./install.sh [--uninstall]" >&2
    exit 2
fi

if [[ -e "$bin" || -L "$bin" ]] && [[ $(readlink "$bin" || true) != "$app/miaobreak.py" ]]; then
    echo "已存在其他程序 $bin，未覆盖。" >&2
    exit 1
fi
if ! /usr/bin/python3 -c 'import gi; gi.require_version("Gtk", "3.0")' 2>/dev/null; then
    echo "请安装 Python 3、PyGObject 和 GTK 3。Ubuntu / Debian 可运行" >&2
    echo "sudo apt install python3-gi gir1.2-gtk-3.0 librsvg2-common" >&2
    exit 1
fi
/usr/bin/python3 miaobreak.py --check
# Carry over the current focus and the displayed reminder minute during an upgrade.
export MIAOBREAK_CONTINUE_FOCUS=0
export MIAOBREAK_NEXT=""
if [[ -x "$app/miaobreak.py" ]]; then
    status=$("$app/miaobreak.py" --status || true)
    if [[ $status == *专注中* ]]; then MIAOBREAK_CONTINUE_FOCUS=1; fi
    if [[ $status =~ 下次提醒[[:space:]]+([0-9]{2}:[0-9]{2}) ]]; then
        # Older versions report no seconds. Use the end of that minute, never earlier.
        when=${BASH_REMATCH[1]}:59
        MIAOBREAK_NEXT=$(date -d "$when" +%s || true)
        if [[ -n "$MIAOBREAK_NEXT" && "$MIAOBREAK_NEXT" -lt $(date +%s) ]]; then
            MIAOBREAK_NEXT=$(date -d "tomorrow $when" +%s || true)
        fi
    fi
fi
stop_app
install -d "$app/assets/cats" "$(dirname "$bin")" "$(dirname "$desktop")" "$(dirname "$autostart")"
touch "$app/.installed"
install -m 644 "${files[@]}" "$app/"
install -m 644 "${assets[@]}" "$app/assets/"
install -m 644 "${cats[@]}" "$app/assets/cats/"
chmod 755 "$app/miaobreak.py"
ln -sfn -- "$app/miaobreak.py" "$bin"
# Desktop entries use their own quoting, not shell expansion.
exe=$(printf '%s' "$bin" | sed -e 's/[%]/%%/g' -e 's/[\\"$`]/\\\\&/g')
cat > "$desktop" <<EOF
[Desktop Entry]
Type=Application
Name=望远喵
GenericName=护眼提醒
Comment=专注计时，定时提醒远眺、活动和喝水
Exec="$exe" --show
Icon=$app/assets/miaobreak.svg
Terminal=false
StartupNotify=false
StartupWMClass=miaobreak
Categories=Utility;
Keywords=护眼;提醒;休息;专注;MiaoBreak;Eyes;Focus;
Actions=Focus;History;Settings;Preview;Pause;Resume;Quit;

[Desktop Action Focus]
Name=开始专注
Exec="$exe" --focus-start

[Desktop Action History]
Name=专注记录
Exec="$exe" --history

[Desktop Action Settings]
Name=提醒设置
Exec="$exe" --settings

[Desktop Action Preview]
Name=预览提醒（不锁屏）
Exec="$exe" --preview

[Desktop Action Pause]
Name=暂停提醒
Exec="$exe" --pause

[Desktop Action Resume]
Name=恢复提醒
Exec="$exe" --resume

[Desktop Action Quit]
Name=退出望远喵
Exec="$exe" --quit
EOF
cat > "$autostart" <<EOF
[Desktop Entry]
Type=Application
Name=望远喵
Exec="$exe" --background
Icon=$app/assets/miaobreak.svg
Terminal=false
StartupNotify=false
X-GNOME-Autostart-enabled=true
EOF

# Detach from short-lived installer terminals. Future logins use XDG autostart.
if command -v systemd-run >/dev/null && systemctl --user is-active --quiet graphical-session.target &&
    systemctl --user show-environment | grep -Fx "DBUS_SESSION_BUS_ADDRESS=${DBUS_SESSION_BUS_ADDRESS:-}" >/dev/null &&
    systemd-run --user --collect --quiet --unit=miaobreak --property=PartOf=graphical-session.target \
        --setenv="MIAOBREAK_CONTINUE_FOCUS=$MIAOBREAK_CONTINUE_FOCUS" --setenv="MIAOBREAK_NEXT=$MIAOBREAK_NEXT" \
        --description=望远喵 "$bin" --background; then
    :
elif ! gio launch "$autostart" </dev/null >/dev/null 2>&1; then
    nohup "$bin" --background </dev/null >/dev/null 2>&1 &
fi
for _ in {1..25}; do
    sleep 0.2
    if "$bin" --status 2>/dev/null | grep '望远喵 ·'; then
        echo "已安装到 $app，登录桌面时会自动运行。"
        exit 0
    fi
done
echo "已写入文件，但后台启动失败，请运行 $bin --background 查看错误。" >&2
exit 1
