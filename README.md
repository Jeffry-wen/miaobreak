<p align="center">
  <img src="assets/miaobreak.svg" width="72" alt="望远喵">
</p>

<h1 align="center">望远喵 · MiaoBreak</h1>

<p align="center"><strong>AI 时代「大睡理论」和「健身理论」的践行者</strong></p>

<p align="center">
  让 AI 跑任务，咱们去跑两步。该练就练，该睡就睡，身体健康排第一。<br>
  你专注时，望远喵会定时喊你看看远处、起身动一动、喝口水。
</p>

<p align="center">
  <strong>部署成本</strong>　1 句 Prompt ＋ 程序文件不到 9 MiB
</p>

<p align="center">
  <a href="https://github.com/Jeffry-wen/miaobreak/releases/tag/v1.5">下载 v1.5 · Windows、macOS 和 Linux</a> ·
  <a href="#给-codex-一句话安装或升级">一句话安装</a> ·
  <a href="#更新日志">更新日志</a>
</p>

<p align="center">
  <img src="docs/series.png" width="47%" alt="小猫图鉴第六页「星夜好眠」，收集进度为示例">
  <img src="docs/replay.png" width="51%" alt="点开已收集的枕头云朵，查看初遇时间并重播开盒动效">
</p>

<details>
<summary>查看 v1.5 各系统的存储占用</summary>

| 系统 | 安装后程序文件 |
| --- | ---: |
| Windows x64 | 约 8.1 MiB |
| macOS（Apple 芯片和 Intel） | 约 8.4 MiB |
| Linux x64 | 约 0.3 MiB |

存储按安装后的文件大小合计，不含系统依赖、额外下载的盲盒和个人记录。

</details>

## 给 Codex 一句话安装或升级

### Windows 10 / 11（x64）

```text
请从 https://github.com/Jeffry-wen/miaobreak/releases/tag/v1.5 下载 MiaoBreak.exe 和 SHA256SUMS，
按 README 校验后用 --install 安装到当前用户，启用登录自启动，
确认托盘进程在运行且 --check 返回 0，保留已有图鉴、提醒设置和专注记录。
```

### macOS 12 及以上（Apple 芯片和 Intel）

```text
请从 https://github.com/Jeffry-wen/miaobreak/releases/tag/v1.5 下载 MiaoBreak-macOS-v1.5.zip 和 SHA256SUMS，
按 README 校验、解压，在已登录的 Mac 桌面运行包内 ./install.sh，
安装到当前用户，启用登录自启动，验证 --version、--check 和 --status，保留已有图鉴、设置和专注记录。
遇到 macOS 安全提示时请交给我确认，不要更改系统安全设置。
```

### Linux 桌面

```text
请从 https://github.com/Jeffry-wen/miaobreak/releases/tag/v1.5 下载 MiaoBreak-linux-v1.5.tar.gz 和 SHA256SUMS，
按 README 校验、解压，检查 GTK 3 和 python3-gi-cairo 等依赖，
用 ./install.sh 安装到当前用户，启用登录自启动并立即在后台运行，
用 --version、--check 和 --status 验证，保留已有图鉴、提醒设置和专注记录。
```

复制对应系统的提示词给 Codex 即可，无需登录 GitHub。也可以按 [Windows](#windows-手动安装)、[macOS](#macos-手动安装) 或 [Linux](#linux-手动安装) 的步骤手动安装。已有用户直接覆盖安装即可，图鉴、初遇时间、设置和专注记录都会保留。

## 更新日志

### 盲盒第二期 · 14 个新系列

2026 年 12 月 29 日 · Windows、macOS 和 Linux

这次来了 **140 只新猫，含 14 只隐藏款**。去蘑菇森林找红伞点点，跟屋顶乐队打个拍子，或者带上小葫芦仙去山海间走走。

打开 **小猫图鉴 → 更新盲盒** 即可下载，无需重装。新系列在第 7 至 20 页，每页的隐藏款都有一对金边小翅膀。已有收藏、初遇时间和抽取进度都会保留。

<details>
<summary>看一眼 14 个新系列，每页选一只，隐藏款保密</summary>

![第二期盲盒预览，从蘑菇森林到山海奇遇，每个新系列各展示一只常规猫](docs/series-2.png)

</details>

### [v1.5](https://github.com/Jeffry-wen/miaobreak/releases/tag/v1.5) · 隐藏款的星空

2026 年 12 月 28 日 · Windows x64、macOS 和 Linux

- **找找每页右下角的皇冠礼盒**。未解锁的隐藏款以紫金礼盒展示，名字和样貌依然保密。解锁后，深靛色卡片会显示小猫的名字和初遇时间，四周镶着金边。
- **三种专属星空**。紫色弯月、蓝绿环星和玫红爪印太阳按图鉴页轮换。每只隐藏款在图鉴、正式休息和回放中都有相同的背景和金色标记。扩展系列也适用。
- **原有收藏直接生效**。安装 v1.5 即可看到新外观，不必重新抽取。抽取规则、初遇时间、提醒设置和专注记录不变。旧版的「更新盲盒」只更新系列，无法安装新界面。

<details>
<summary>提前看看一只隐藏款的图鉴和回放（含剧透）</summary>

<p align="center">
  <img src="docs/royal-album.png" width="47%" alt="图鉴里的金边隐藏卡，收集进度为示例">
  <img src="docs/royal-replay.png" width="51%" alt="隐藏款的紫色弯月星空和金色名牌">
</p>

</details>

<details>
<summary>查看历史版本更新日志</summary>

| 版本 | 主要变化 |
| --- | --- |
| [v1.4](https://github.com/Jeffry-wen/miaobreak/releases/tag/v1.4) | 新增 Mac 版。点击已收集的小猫可查看初遇场景，重播约 1.5 秒的开盒动画。「更新盲盒」同时检查最新正式版，两项结果独立显示。 |
| [v1.3](https://github.com/Jeffry-wen/miaobreak/releases/tag/v1.3) | 双端支持一键更新盲盒，首期「星夜好眠」新增 10 只小猫。Windows 同步了空闲跳过和 30 秒休息，试抽入口移到图鉴。 |
| [v1.2](https://github.com/Jeffry-wen/miaobreak/commit/ca53e85d953440f6e366f24664301559471f38f2) | Linux 本地版，未单独发布。整个提醒间隔没有键鼠活动时跳过本轮。弹窗显示 30 秒后自动关闭，取消强制锁屏。 |
| [v1.1](https://github.com/Jeffry-wen/miaobreak/releases/tag/v1.1) | 内置小猫从 7 只增加到 50 只，分为 5 页。图鉴开始记录每只小猫的初遇时间，并保留旧版收集进度。 |
| [v1.0](https://github.com/Jeffry-wen/miaobreak/releases/tag/v1.0) | Windows 和 Linux 首次统一版本。加入 6 只常规猫、1 只隐藏猫和本地图鉴。试抽不影响收集进度。 |
| [Windows 1.0.0](https://github.com/Jeffry-wen/miaobreak/releases/tag/windows-v1.0.0) | 首个 Windows x64 独立安装包，支持托盘常驻、登录自启动、自定义提醒间隔和专注记录。 |

</details>

## 怎么休息

<p align="center">
  <img src="docs/reminder-linux-v1.2.png" width="644" alt="休息弹窗会在 30 秒后自动关闭，可以推迟 5 分钟或提前结束休息。">
</p>

- **弹窗出现就开始休息，30 秒后自动关闭，望远喵不再锁屏**。点「休息好了」或在窗口获得焦点后按 Esc 可以提前结束，也可以推迟 5 分钟。休息结束后按原间隔重新计时。
- **整段空闲就跳过**。判断窗口和提醒间隔相同。例如每 20 分钟提醒一次，过去 20 分钟完全没有输入就跳过本轮，20 分钟后再检查。跳过时不弹窗、不抽猫，专注计时不受影响。无法读取系统空闲计数时照常提醒。
- 空闲检测只在定时提醒到点时查询系统提供的空闲信息，不监听全局键鼠事件，不保存输入内容、鼠标轨迹或空闲时长。多显示器下，打开窗口时根据当时的指针位置选择屏幕。
- 登录桌面后静默运行。在 Windows 通知区域左键点击小猫打开状态窗口，右键打开菜单。在 Mac 菜单栏或 Linux 顶栏点击小猫，可以查看下次提醒时间、暂停或恢复。
- 提醒会在鼠标所在的显示器上居中，约占屏幕面积的 80%。小猫偶尔眨一下眼睛。关闭桌面动画后它会保持静止。
- 正在开会时可以暂停。恢复提醒、解锁或从休眠中唤醒后按已保存的间隔重新计时。暂停后可手动恢复，也可点 **现在休息** 开始新一轮提醒。
- **现在休息** 会立即触发一次正式提醒。只想看看效果，可以在图鉴里点 **试抽一只**。
- 关闭状态窗口后继续计时。要结束本次运行，选择 **退出望远喵**。下次登录会重新启动。

## 休息盲盒和小猫图鉴

每次正式提醒，礼盒里都会跳出一只小猫。它可能带着蛋糕来找你，也可能正要把船靠岸。每只都有自己的场景和招呼语。关掉系统动画后，提醒会直接显示小猫。

- **内置 50 款小猫，5 页图鉴**。小镇日常、出发旅行、喵喵食堂、运动乐园、四季童话，每页 9 款常规猫和 1 款隐藏猫。
- 常规猫和隐藏猫各自随机轮换，同一轮内不重复。首次收集最晚第 12 次正式提醒就能遇见隐藏款。
- 在托盘或菜单栏打开 **小猫图鉴**，也可以点状态窗口右上角的 **小猫图鉴**（Windows 和 macOS）或方格图标（Linux）。定时提醒和「现在休息」都能解锁，推迟 5 分钟后再次提醒也会新抽一只。
- 图鉴默认打开最近一次抽到的小猫所在页。点击 **上一页 / 下一页**，或在图鉴窗口中按 **← / →**、**Page Up / Page Down** 翻页。
- **初遇时间**按本地时间显示到秒，再次抽到不会覆盖。升级会保留 v1.0 的已有小猫，原先没有记录日期的卡片显示「旧版已收集」。
- 想先看看效果，可以在图鉴点 **试抽一只**，再点 **再抽一只**。试抽只展示常规款，不会解锁图鉴、改变正式抽取顺序。
- **图鉴回放**没有倒计时，不会抽取新猫、改动图鉴或重置提醒和专注计时。回放使用当前本地插画，不保存录像。如果系列作者日后替换插画，回放会使用新版插画。

从图鉴打开已收集的小猫即可放大查看场景与问候语，点 **重播动效** 可以再看一次开盒。按 Esc 或 **返回图鉴** 回到原来的一页。开盒动画约 1.5 秒，计入原有的 30 秒休息时间。

在图鉴点击 **更新盲盒**，即可下载完整系列包（约 12 MiB），包含第一期「星夜好眠」和第二期的 14 个系列。更新后图鉴共 **20 页、200 只小猫，其中 20 只为隐藏款**。图鉴会翻到新增的第一页，新猫仍需通过正式休息来解锁。想发布自己的系列，请看[系列发布指南](series/README.md)。

三个系统使用同一组插画、台词和抽取规则。图鉴和抽取进度分别保存在本机，重启后接着抽，更新与卸载时保留。Windows 使用 `%LOCALAPPDATA%\MiaoBreak\cats.txt`，macOS 使用 `~/Library/Application Support/MiaoBreak/cats.txt`，Linux 使用 `${XDG_STATE_HOME:-$HOME/.local/state}/miaobreak/cats.json`。

### 更新与隐私

- 提醒、专注、抽取和翻图鉴都可离线使用。只有点击 **更新盲盒** 时，才会通过 HTTPS 从本项目的 GitHub 仓库读取[系列包](series/collection.miao)。图鉴显示当前程序版本。点击按钮时还会查询最新正式版并在本机比较。版本检查和盲盒更新互不影响，程序不会自动升级。请求不包含当前程序版本、图鉴、专注记录、提醒设置或输入信息。GitHub 会收到普通下载请求所需的网络信息。
- 更新包只包含系列信息、文字和 PNG 插画。程序校验大小、SHA-256、版本、角色 ID 和图片格式，成功后一次替换本地系列包。断网、校验或保存失败仍可使用原来的系列。重复点击不会重复添加小猫。
- 下载的系列保存在图鉴文件旁的 `series.miao`。重启自动从本地读取，不需要账号或订阅。卸载保留图鉴、系列包、专注记录和设置。

## 提醒设置

在托盘菜单选择 **提醒设置**，或点击状态窗口右上角的设置按钮。默认间隔为 **60 分钟**。可选 20、30、45、60 分钟，也可以输入 1 到 1440 之间的整数，点击 **保存设置** 或按回车。

更改间隔后从保存时重新计时，专注计时不受影响。暂停时保存会保持暂停。取消或保存原值不会重置本轮计时。

Windows 的设置存放在 `%LOCALAPPDATA%\MiaoBreak\interval.txt`，macOS 的设置存放在 `~/Library/Application Support/MiaoBreak/interval.txt`，Linux 的设置存放在 `${XDG_CONFIG_HOME:-$HOME/.config}/miaobreak/settings.json`。下次启动自动读取，更新和卸载均保留。配置缺失或无效时使用默认值。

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
- 专注记录仅保存在本机。Windows 使用 `%LOCALAPPDATA%\MiaoBreak\focus.tsv`，macOS 使用 `~/Library/Application Support/MiaoBreak/focus.tsv`，Linux 使用 `${XDG_STATE_HOME:-$HOME/.local/state}/miaobreak/focus.sqlite3`。计时期间约每分钟保存一次进度，意外退出时保留最近一次写入的时长。更新和卸载都保留记录。

## Windows 手动安装

[下载 Windows x64 版与校验文件](https://github.com/Jeffry-wen/miaobreak/releases/tag/v1.5)。这是一个独立的原生桌面程序，内置插画，无需安装 Python、GTK 或其他运行时。发布的 EXE 未做代码签名。程序已在 Linux 上交叉编译，并在 Wine 的隔离桌面测试。安装、开盒回放、更新盲盒、版本检查和重启读取已在 Wine 验证，原生 Windows 的空闲检测、休眠和登录自启动仍需实机验证。

下载 [MiaoBreak.exe](https://github.com/Jeffry-wen/miaobreak/releases/download/v1.5/MiaoBreak.exe) 和 [SHA256SUMS](https://github.com/Jeffry-wen/miaobreak/releases/download/v1.5/SHA256SUMS)，在它们所在的目录打开 PowerShell。已登录 GitHub CLI 的用户也可在空目录执行以下下载命令。

```powershell
gh release download v1.5 -R Jeffry-wen/miaobreak -p MiaoBreak.exe -p SHA256SUMS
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
- `--check` 检查安装文件、两个快捷方式、后台进程和系统空闲检测接口，成功时退出码为 0。`--status` 只检查当前会话的实例是否响应。图形程序不输出终端文本。
- 直接双击下载的 EXE 也可以打开状态窗口，但只有 `--install` 会配置自启动。用 `--album` 打开小猫图鉴，`--preview` 试抽。其他命令包括 `--settings`、`--history`、`--pause`、`--resume`、`--focus-start`、`--focus-stop` 和 `--quit`。
- 卸载时在**下载目录**执行 `.\MiaoBreak.exe --uninstall`，程序会退出并移除安装文件和快捷方式，保留个人设置、图鉴及专注记录。

## macOS 手动安装

适用于 **macOS 12 及以上版本**，Apple 芯片与 Intel Mac 共用一个通用安装包（约 8 MiB）。程序使用原生 AppKit，无需另装 Python 或其他运行时。

下载 [MiaoBreak-macOS-v1.5.zip](https://github.com/Jeffry-wen/miaobreak/releases/download/v1.5/MiaoBreak-macOS-v1.5.zip) 和 [SHA256SUMS](https://github.com/Jeffry-wen/miaobreak/releases/download/v1.5/SHA256SUMS)。请保留原始 ZIP 文件。在这两个文件所在的目录打开终端，执行以下命令。

```bash
grep '  MiaoBreak-macOS-v1\.5\.zip$' SHA256SUMS | shasum -a 256 -c - &&
ditto -x -k MiaoBreak-macOS-v1.5.zip . &&
cd MiaoBreak-macOS-v1.5 &&
./install.sh
```

> **首次打开前请留意**。这个版本在 Linux 上交叉编译，使用临时签名，未经 Apple Developer ID 签名或公证。已检查两个架构的程序和资源完整性，并模拟测试了安装流程。尚未在 Mac 实机验证界面、空闲检测、睡眠唤醒和登录自启动。如果系统拦截，请先核对来源和校验值，并参阅 [Apple 的安全说明](https://support.apple.com/zh-cn/102445)。无需关闭系统安全保护。

- 安装脚本把应用放在 `~/Applications/MiaoBreak.app`，在 `~/Library/LaunchAgents/` 创建登录自启动项，随后启动菜单栏小猫。无需 sudo。只双击应用可以体验功能，不会设置自启动。
- 点击菜单栏的小猫即可打开状态、图鉴、专注记录和提醒设置。要在终端验证，请使用下方命令。`--check` 检查对应安装路径的后台进程和必要资源。
- 更新时重新运行新版安装脚本。要卸载，请在解压后的目录运行 `./uninstall.sh`。图鉴、扩展包、设置和专注记录保留在 `~/Library/Application Support/MiaoBreak/`。

```bash
app="$HOME/Applications/MiaoBreak.app/Contents/MacOS/MiaoBreak"
"$app" --version
"$app" --check
"$app" --status
launchctl print "gui/$(id -u)/io.github.JeffryWen.MiaoBreak"
```

## Linux 手动安装

在已登录的 Linux 桌面下载 [MiaoBreak-linux-v1.5.tar.gz](https://github.com/Jeffry-wen/miaobreak/releases/download/v1.5/MiaoBreak-linux-v1.5.tar.gz) 和 [SHA256SUMS](https://github.com/Jeffry-wen/miaobreak/releases/download/v1.5/SHA256SUMS)。已登录 GitHub CLI 的用户也可在空目录执行以下下载命令。

```bash
gh release download v1.5 -R Jeffry-wen/miaobreak -p MiaoBreak-linux-v1.5.tar.gz -p SHA256SUMS
```

在下载目录执行以下命令，校验通过后解压并安装。已有源码的用户也可以在 v1.5 源码目录直接运行 `./install.sh`。

```bash
grep '  MiaoBreak-linux-v1\.5\.tar\.gz$' SHA256SUMS | sha256sum --check - &&
tar -xzf MiaoBreak-linux-v1.5.tar.gz &&
cd MiaoBreak-linux-v1.5 &&
./install.sh
```

已在 Ubuntu 22.04 GNOME（X11）验证。程序使用系统 Python 3、GTK 3、PyGObject 和 SVG 加载器。优先读取 GNOME Mutter 的空闲计数器，X11 会话也可使用 `libXss.so.1`。无法读取时仍按时提醒。系统自行锁屏时，兼容的 ScreenSaver 服务可通知望远喵暂停提醒并保存专注记录。

Ubuntu / Debian 若缺少依赖，可按需安装。完整开盒动画需要 `python3-gi-cairo`，缺少它时会使用简化的淡入效果。

```bash
sudo apt install python3-gi python3-gi-cairo gir1.2-gtk-3.0 librsvg2-common
```

托盘可选，需要桌面支持 AppIndicator 以及 `libayatana-appindicator3-1` 或兼容库。即使桌面没有托盘，也可以使用应用菜单和命令行。

空闲时通过 GLib 等待计时或系统事件。安装脚本复制运行文件，不依赖源码目录长期保留。再次运行脚本即可更新。更新时会尝试接续正在进行的专注，并保留下一次提醒所在的分钟。

### Linux 验证与管理

```bash
~/.local/bin/miaobreak --version     # 显示已安装的版本
~/.local/bin/miaobreak --check       # 检查桌面和空闲检测是否可用
~/.local/bin/miaobreak --status      # 查询下一次提醒
~/.local/bin/miaobreak --settings    # 打开提醒设置
~/.local/bin/miaobreak --preview     # 试抽小猫，不写入图鉴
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

### [Contributors](https://github.com/Jeffry-wen/miaobreak/graphs/contributors)

[Jeffry-wen](https://github.com/Jeffry-wen) 发起并维护望远喵，[Codex](https://github.com/codex) 作为 AI 编程助手参与功能开发、测试和打包。

## 开发与测试

### Linux

定时参数集中在 [schedule.py](schedule.py)。以下测试使用模拟时钟或模拟桌面服务，不会触发真实锁屏。界面测试需要额外的 `xvfb`、`xauth` 和 `dbus-run-session`。

```bash
python3 -m unittest discover -s tests -v
PYTHONPATH=. xvfb-run -a dbus-run-session -- python3 tests/check_desktop.py -v
./release.sh --linux  # 仅在 dist/ 生成 Linux 安装包及其 .sha256 文件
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

### macOS

[Mac 源码](macos/)与 Windows 版共用计时、抽取和专注逻辑，并使用同一份插画和图鉴数据。

在 Mac 上用 Xcode 命令行工具构建时，可复用已校验的 v1.5 安装包内的资源目录。下面假设已把安装包解压到下载目录，命令在仓库根目录运行。

```bash
export MIAOBREAK_ART_PATH="$HOME/Downloads/MiaoBreak-macOS-v1.5/MiaoBreak.app/Contents/Resources"
./release.sh --macos
xcrun clang++ -std=c++17 -fobjc-arc tests/mac_catalog.mm macos/Catalog.mm \
  -framework Foundation -framework ImageIO -framework CoreGraphics -o dist/test-catalog
./dist/test-catalog "$MIAOBREAK_ART_PATH"
c++ -std=c++17 tests/mac_state.cpp -o dist/test-state && ./dist/test-state
```

在 Linux 上交叉编译需要可用的 macOS SDK（设置 `SDKROOT`）、Clang、LLD、`llvm-lipo`、`rcodesign`、`zip` 和 `shasum`。未指定 `MIAOBREAK_ART_PATH` 时，脚本会用 Python、PyGObject、GdkPixbuf、SVG 加载器和 Pillow 生成资源。准备好全部平台的构建环境后，执行 `./release.sh --all` 生成三个安装包和统一的 `SHA256SUMS`。
