<p align="center">
  <img src="assets/miaobreak.svg" width="72" alt="望远喵">
</p>

<h1 align="center">望远喵 · MiaoBreak</h1>

<p align="center">每隔一小时，一只小猫提醒你看看远处。20 秒后，电脑自动锁屏。</p>

<p align="center">
  <img src="docs/reminder.png" width="440" alt="小猫在远山和湖水前探出头，提醒你看看远处。可以推迟 5 分钟或立即锁屏。">
</p>

## 给 Codex 一句话

> 请从 https://github.com/Jeffry-wen/miaobreak 获取望远喵，按 README 安装到这台 Linux 的当前用户，启用登录自启动并立即在后台运行，验证运行状态和锁屏接口，测试时不要真的锁屏。

需要当前机器有权访问此仓库。如果已经下载了源码，在仓库目录里运行 `./install.sh` 即可。

## 怎么用

- 登录桌面后静默运行。在顶栏点击猫咪图标，或在应用菜单搜索 **望远喵**，可以查看下次提醒时间、暂停或恢复。
- 收到提醒后可以 **立即锁屏**，也可以 **推迟 5 分钟**。如果没有操作，20 秒后调用桌面锁屏。按 Esc 可推迟已获得焦点的提醒。
- 正在开会时可以暂停。恢复提醒、解锁或从休眠中唤醒后重新计时一小时。暂停状态会保留到手动恢复或下次登录。
- 托盘里的 **预览提醒** 只展示效果。**现在休息** 会启动正式锁屏倒计时。
- 关闭状态窗口后继续计时。要结束本次运行，选择 **退出望远喵**。下次登录会重新启动。

<details>
<summary>查看状态窗口</summary>
<img src="docs/status.png" width="440" alt="显示下次提醒时间，可暂停提醒或现在休息">
</details>

## 手动安装

在已登录的 Linux 图形桌面打开终端，使用当前用户执行。

```bash
git clone https://github.com/Jeffry-wen/miaobreak.git
cd miaobreak
./install.sh
```

已在 Ubuntu 22.04 GNOME（X11）验证。程序使用系统 Python 3、GTK 3、PyGObject 和 SVG 加载器。锁屏需要会话 D-Bus 提供 `org.gnome.ScreenSaver` 或兼容的 `org.freedesktop.ScreenSaver`，包括 `GetActive`、`Lock` 和 `ActiveChanged`。未在其他桌面实测。

Ubuntu / Debian 若缺少依赖，可按需安装。

```bash
sudo apt install python3-gi gir1.2-gtk-3.0 librsvg2-common
```

托盘可选，需要桌面支持 AppIndicator 以及 `libayatana-appindicator3-1` 或兼容库。即使桌面没有托盘，也可以使用应用菜单和命令行。锁屏由系统处理，解锁方式、密码要求和屏幕显示行为依桌面设置而定。

程序离线运行，不收集键盘、鼠标或屏幕内容。空闲时通过 GLib 等待计时或系统事件。安装脚本复制运行文件，不依赖源码目录长期保留。再次运行脚本即可更新并重新开始计时。

## 验证与管理

```bash
~/.local/bin/miaobreak --check       # 检查桌面和锁屏服务，不发出锁屏请求
~/.local/bin/miaobreak --status      # 查询下一次提醒
~/.local/bin/miaobreak --preview     # 预览卡片
~/.local/bin/miaobreak --pause       # 暂停
~/.local/bin/miaobreak --resume      # 恢复
~/.local/bin/miaobreak --quit        # 退出本次运行
~/.local/bin/miaobreak --background  # 后台模式，重复启动不会增加计时器
```

安装位置默认为 `~/.local/share/miaobreak/`，应用入口在 `~/.local/share/applications/`，登录自启动项在 `~/.config/autostart/`。支持 `XDG_DATA_HOME` 和 `XDG_CONFIG_HOME`。卸载时在源码目录执行 `./install.sh --uninstall`。

## 开发与测试

定时参数集中在 [schedule.py](schedule.py)。以下测试使用模拟时钟或模拟桌面服务，不会触发真实锁屏。界面测试需要额外的 `xvfb`、`xauth` 和 `dbus-run-session`。

```bash
python3 -m unittest discover -s tests -v
PYTHONPATH=. xvfb-run -a dbus-run-session -- python3 tests/check_desktop.py -v
```
