<p align="center">
  <img src="assets/miaobreak.svg" width="72" alt="望远喵">
</p>

<h1 align="center">望远喵 · MiaoBreak v1.1</h1>

<p align="center"><strong>AI 时代「大睡理论」和「健身理论」的践行者</strong></p>

<p align="center">
  让 AI 跑任务，咱们去跑两步。该练就练，该睡就睡，身体健康排第一。<br>
  你专注时，望远喵会定时喊你看看远处、起身动一动、喝口水。
</p>

<p align="center">
  <a href="https://github.com/Jeffry-wen/miaobreak/releases/tag/v1.1">下载 v1.1 · Windows x64 和 Linux 版</a> ·
  <a href="https://github.com/Jeffry-wen/miaobreak/issues/new">提 Issue</a> ·
  <a href="https://github.com/Jeffry-wen/miaobreak/compare">提交 PR</a>
</p>

## 给 Codex 一句话安装

### Windows 10 / 11（x64）

```text
请从 https://github.com/Jeffry-wen/miaobreak/releases/tag/v1.1 下载 MiaoBreak.exe 和 SHA256SUMS，
按 README 校验后用 --install 安装到当前用户，启用登录自启动，
确认托盘进程在运行且 --check 返回 0，测试时不要真的锁屏。
```

### Linux 桌面

```text
请从 https://github.com/Jeffry-wen/miaobreak/releases/tag/v1.1 下载 MiaoBreak-linux-v1.1.tar.gz 和 SHA256SUMS，
按 README 校验、解压，用 ./install.sh 安装到这台 Linux 的当前用户，启用登录自启动并立即在后台运行，
用 --version、--check 和 --status 验证，测试时不要真的锁屏。
```

复制对应系统的提示词给 Codex 即可。安装包可以直接下载，无需登录 GitHub。

<p align="center">
  <img src="docs/reminder.png" width="880" alt="小猫举起肉垫，头顶一只小黄鸟，提醒你远眺、活动、喝水。可以推迟 5 分钟或立即锁屏。">
</p>

## 怎么用

- 登录桌面后静默运行。在 Windows 通知区域左键点击小猫打开状态窗口，右键打开菜单。Linux 可以点击顶栏小猫。两个系统都可以搜索 **望远喵**，可以查看下次提醒时间、暂停或恢复。
- 提醒会在鼠标所在的显示器上居中，约占屏幕面积的 80%。小猫偶尔眨一下眼睛。关闭桌面动画后它会保持静止。
- 收到提醒后可以 **立即锁屏**，也可以 **推迟 5 分钟**。如果没有操作，20 秒后调用桌面锁屏。按 Esc 可推迟已获得焦点的提醒。
- 正在开会时可以暂停。恢复提醒、解锁或从休眠中唤醒后按已保存的间隔重新计时。暂停后可手动恢复，也可点 **现在休息** 开始新一轮提醒。
- 托盘里的 **预览提醒** 只展示效果。**现在休息** 会启动正式锁屏倒计时。
- 关闭状态窗口后继续计时。要结束本次运行，选择 **退出望远喵**。下次登录会重新启动。

## 休息盲盒和小猫图鉴

每次正式提醒，礼盒里都会跳出一只小猫。它可能带着蛋糕来找你，也可能正要把船靠岸。每只都有自己的场景和招呼语。关掉系统动画后，提醒会直接显示小猫。

- **50 款小猫，5 页图鉴**。小镇日常、出发旅行、喵喵食堂、运动乐园、四季童话，每页 9 款常规猫和 1 款隐藏猫。
- 45 款常规猫和 5 款隐藏猫各自随机轮换，同一轮内不重复。首次收集最晚第 12 次正式提醒就能遇见隐藏款。
- 打开托盘菜单里的 **小猫图鉴**，也可以点状态窗口右上角的 **小猫图鉴**（Windows）或方格图标（Linux）。定时提醒和「现在休息」都能解锁，推迟 5 分钟后再次提醒也会新抽一只。
- 图鉴默认打开最近一次抽到的小猫所在页。点击 **上一页 / 下一页**，或在图鉴窗口中按 **← / →**、**Page Up / Page Down** 翻页。
- **初遇时间**按本地时间显示到秒，再次抽到不会覆盖。升级会保留 v1.0 的已有小猫，原先没有记录日期的卡片显示「旧版已收集」。
- 想先看看效果，可以点 **试抽一只** 或 **预览提醒**，再点 **再抽一只**。试抽只展示常规款，不会解锁图鉴、改变正式抽取顺序或触发锁屏。

两个系统使用同一组插画、台词和抽取规则。图鉴和抽取进度分别保存在本机，重启后接着抽，更新与卸载时保留。Windows 使用 `%LOCALAPPDATA%\MiaoBreak\cats.txt`，Linux 使用 `${XDG_STATE_HOME:-$HOME/.local/state}/miaobreak/cats.json`。下面是示例图鉴。

<p align="center"><img src="docs/kittens.png" width="800" alt="小猫图鉴示例，第 1 页展示已收集的小猫、初遇时间和未开启的礼盒。"></p>

## 提醒设置

在托盘菜单选择 **提醒设置**，或点击状态窗口右上角的设置按钮。默认间隔为 **60 分钟**。可选 20、30、45、60 分钟，也可以输入 1 到 1440 之间的整数，点击 **保存设置** 或按回车。

更改间隔后从保存时重新计时，专注计时不受影响。暂停时保存会保持暂停。取消或保存原值不会重置本轮计时。锁屏前的倒计时仍为 20 秒。

Windows 的设置存放在 `%LOCALAPPDATA%\MiaoBreak\interval.txt`，Linux 的设置存放在 `${XDG_CONFIG_HOME:-$HOME/.config}/miaobreak/settings.json`。下次启动自动读取，更新和卸载均保留。配置缺失或无效时使用默认值。

<p align="center"><img src="docs/settings.png" width="380" alt="可直接输入提醒间隔，或选择常用分钟数"></p>

## 专注计时

在状态窗口或托盘菜单选择 **开始专注**，计时从零开始。关掉窗口也能继续计时。点击 **结束专注** 保存这一段，点 **专注记录** 查看今日累计、最近 30 段的起始时间和时长。下图为示例数据。

<p align="center">
  <img src="docs/status.png" width="31%" alt="开始专注">
  <img src="docs/focus.png" width="31%" alt="正在专注，可随时结束">
  <img src="docs/history.png" width="31%" alt="今日累计与专注记录">
</p>

- 专注计时和护眼提醒独立运行。开始专注不会推迟下一次提醒。推迟或暂停提醒也会保留正在进行的专注。
- 锁屏、休眠或正常退出会结束并保存当前这段专注。解锁后可以手动开启下一段。跨午夜的记录保留为一段，每日时长按本地日期分别计算。
- 专注记录仅保存在本机。Windows 使用 `%LOCALAPPDATA%\MiaoBreak\focus.tsv`，Linux 使用 `${XDG_STATE_HOME:-$HOME/.local/state}/miaobreak/focus.sqlite3`。计时期间约每分钟保存一次进度，意外退出时保留最近一次写入的时长。更新和卸载都保留记录。

## Windows 手动安装

[下载 Windows x64 版与校验文件](https://github.com/Jeffry-wen/miaobreak/releases/tag/v1.1)。这是一个独立的原生桌面程序，内置插画，无需安装 Python、GTK 或其他运行时。发布的 EXE 未做代码签名。程序已在 Linux 上交叉编译，并在 Wine 的隔离桌面测试。原生 Windows 机器的锁屏、休眠和重新登录仍需实机验证。

下载 [MiaoBreak.exe](https://github.com/Jeffry-wen/miaobreak/releases/download/v1.1/MiaoBreak.exe) 和 [SHA256SUMS](https://github.com/Jeffry-wen/miaobreak/releases/download/v1.1/SHA256SUMS)，在它们所在的目录打开 PowerShell。已登录 GitHub CLI 的用户也可在空目录执行以下下载命令。

```powershell
gh release download v1.1 -R Jeffry-wen/miaobreak -p MiaoBreak.exe -p SHA256SUMS
```

核对文件，安装并验证。请用当前桌面用户执行。

```powershell
$exe = (Resolve-Path .\MiaoBreak.exe).Path
$line = Get-Content .\SHA256SUMS | Where-Object { $_ -match '^[0-9a-f]{64}  MiaoBreak\.exe$' }
if (@($line).Count -ne 1) { throw "缺少唯一的 Windows 校验值" }
$expected = ($line -split '\s+')[0]
if ((Get-FileHash $exe -Algorithm SHA256).Hash -ne $expected) { throw "校验失败" }
$installer = [System.Diagnostics.Process]::Start($exe, '--install')
if (-not $installer.WaitForExit(30000) -or $installer.ExitCode -ne 0) { throw "安装失败" }
$installed = Join-Path $env:LOCALAPPDATA 'Programs\MiaoBreak\MiaoBreak.exe'
$check = [System.Diagnostics.Process]::Start($installed, '--check')
if (-not $check.WaitForExit(15000) -or $check.ExitCode -ne 0) { throw "检查失败" }
```

- `--install` 会复制程序，在当前用户的开始菜单和启动文件夹创建快捷方式，并立即启动托盘进程。更新时从下载目录重新运行安装命令。
- `--check` 检查安装文件、两个快捷方式、后台进程和锁屏接口，成功时退出码为 0，不会触发锁屏。`--status` 只检查当前会话的实例是否响应。图形程序不输出终端文本。
- 直接双击下载的 EXE 也可以打开状态窗口，但只有 `--install` 会配置自启动。用 `--album` 打开小猫图鉴，`--preview` 试抽。其他命令包括 `--settings`、`--history`、`--pause`、`--resume`、`--focus-start`、`--focus-stop` 和 `--quit`。
- 卸载时在**下载目录**执行 `.\MiaoBreak.exe --uninstall`，程序会退出并移除安装文件和快捷方式，保留个人设置、图鉴及专注记录。

## Linux 手动安装

在 Linux 图形桌面上下载 [MiaoBreak-linux-v1.1.tar.gz](https://github.com/Jeffry-wen/miaobreak/releases/download/v1.1/MiaoBreak-linux-v1.1.tar.gz) 和 [SHA256SUMS](https://github.com/Jeffry-wen/miaobreak/releases/download/v1.1/SHA256SUMS)。已登录 GitHub CLI 的用户也可在空目录执行以下下载命令。

```bash
gh release download v1.1 -R Jeffry-wen/miaobreak -p MiaoBreak-linux-v1.1.tar.gz -p SHA256SUMS
```

在下载目录执行以下命令，校验通过后解压并安装。已有源码的用户也可以在 v1.1 源码目录直接运行 `./install.sh`。

```bash
grep '  MiaoBreak-linux-v1\.1\.tar\.gz$' SHA256SUMS | sha256sum --check - &&
tar -xzf MiaoBreak-linux-v1.1.tar.gz &&
cd MiaoBreak-linux-v1.1 &&
./install.sh
```

已在 Ubuntu 22.04 GNOME（X11）验证。程序使用系统 Python 3、GTK 3、PyGObject 和 SVG 加载器。锁屏需要会话 D-Bus 提供 `org.gnome.ScreenSaver` 或兼容的 `org.freedesktop.ScreenSaver`，包括 `GetActive`、`Lock` 和 `ActiveChanged`。未在其他桌面实测。

Ubuntu / Debian 若缺少依赖，可按需安装。

```bash
sudo apt install python3-gi gir1.2-gtk-3.0 librsvg2-common
```

托盘可选，需要桌面支持 AppIndicator 以及 `libayatana-appindicator3-1` 或兼容库。即使桌面没有托盘，也可以使用应用菜单和命令行。锁屏由系统处理，解锁方式、密码要求和屏幕显示行为依桌面设置而定。

程序离线运行，不收集键盘、鼠标或屏幕内容。空闲时通过 GLib 等待计时或系统事件。安装脚本复制运行文件，不依赖源码目录长期保留。再次运行脚本即可更新。更新时会尝试接续正在进行的专注，并保留下一次提醒所在的分钟。

### Linux 验证与管理

```bash
~/.local/bin/miaobreak --version     # 显示 v1.1
~/.local/bin/miaobreak --check       # 检查桌面和锁屏服务，不发出锁屏请求
~/.local/bin/miaobreak --status      # 查询下一次提醒
~/.local/bin/miaobreak --settings    # 打开提醒设置
~/.local/bin/miaobreak --preview     # 试抽小猫，不触发锁屏
~/.local/bin/miaobreak --album       # 打开小猫图鉴
~/.local/bin/miaobreak --focus-start  # 开始专注
~/.local/bin/miaobreak --focus-status # 本次和今日时长
~/.local/bin/miaobreak --focus-stop   # 结束并保存
~/.local/bin/miaobreak --history      # 打开专注记录
~/.local/bin/miaobreak --pause       # 暂停
~/.local/bin/miaobreak --resume      # 恢复
~/.local/bin/miaobreak --quit        # 退出本次运行
~/.local/bin/miaobreak --background  # 后台模式，重复启动不会增加计时器
```

安装位置默认为 `~/.local/share/miaobreak/`，应用入口在 `~/.local/share/applications/`，登录自启动项在 `~/.config/autostart/`。支持 `XDG_DATA_HOME` 和 `XDG_CONFIG_HOME`。卸载时在解压目录或源码目录执行 `./install.sh --uninstall`。

## 反馈与贡献

遇到问题，或想让哪只新小猫来敲屏幕？欢迎 [提 Issue](https://github.com/Jeffry-wen/miaobreak/issues/new)。如果是程序故障，请附上操作系统、望远喵版本、复现步骤和实际现象。贴截图或日志前，记得遮住个人信息。

修复问题、改进文档、绘制原创小猫，都欢迎 [提交 Pull Request（PR）](https://github.com/Jeffry-wen/miaobreak/compare)。可以先 Fork 仓库，在自己的分支上修改，再向 `main` 发起 PR。请简单说明改了什么、在哪个平台上验证过。界面改动可以附一张预览图。

## 开发与测试

### Linux

定时参数集中在 [schedule.py](schedule.py)。以下测试使用模拟时钟或模拟桌面服务，不会触发真实锁屏。界面测试需要额外的 `xvfb`、`xauth` 和 `dbus-run-session`。

```bash
python3 -m unittest discover -s tests -v
PYTHONPATH=. xvfb-run -a dbus-run-session -- python3 tests/check_desktop.py -v
```

### Windows

在 Linux 上使用 MinGW-w64 交叉编译。构建时从 [surprise.py](surprise.py) 读取图鉴顺序、小猫名字和招呼语，把共享的 SVG 插画和 [新增角色的矢量绘制代码](costumes.py) 编译成 Windows 内置资源。逻辑测试使用模拟时间，不调用系统锁屏接口。

```bash
# Ubuntu / Debian 构建依赖
sudo apt install g++ g++-mingw-w64-x86-64 binutils-mingw-w64-x86-64 python3-gi gir1.2-gdkpixbuf-2.0 librsvg2-common python3-pil
./release.sh  # 同时生成两个系统的安装包和 SHA256SUMS，输出到 dist/
g++ -std=c++17 tests/windows_model.cpp -o dist/test-model
./dist/test-model
```
