# 望远喵的安装与验证

先阅读 README，按用户目标系统选用对应的安装步骤。Linux 本地源码为 v1.2，GitHub 已发布的 Windows 和 Linux 安装包均为 v1.1。安装到当前桌面用户，不需要切换到管理员或 root。从 README 的公开下载链接获取已发布的安装包和校验文件即可，无需登录 GitHub。下文的下载命令适用于已登录 GitHub CLI 的用户。

## Windows 10 / 11 x64

用 `gh release download v1.1 -R Jeffry-wen/miaobreak -p MiaoBreak.exe -p SHA256SUMS` 下载到一个新目录。按 README 对照文件名校验 SHA256 后，用下载的 EXE 执行 `--install`。PowerShell 中通过进程对象等待安装程序自身退出并检查退出码。用已安装的 EXE 执行 `--check`，退出码 0 表示后台实例、快捷方式和锁屏接口通过检查。安装后再次验证后台进程仍在。

## Linux

在目标用户已登录的 Linux 图形会话中执行。本地 v1.2 直接使用源码目录。如需已发布的 v1.1，用 `gh release download v1.1 -R Jeffry-wen/miaobreak -p MiaoBreak-linux-v1.1.tar.gz -p SHA256SUMS` 下载并按 README 校验、解压。复用系统依赖，运行 `./install.sh` 完成安装、启动和登录自启动。安装命令退出后运行 `~/.local/bin/miaobreak --version`、`~/.local/bin/miaobreak --check` 和 `~/.local/bin/miaobreak --status`，并检查 `${XDG_CONFIG_HOME:-$HOME/.config}/autostart/io.github.JeffryWen.MiaoBreak.desktop`。v1.2 的 `--check` 会说明空闲检测是否可用。

## 两个系统

如需展示界面，使用 `--preview`。v1.1 的“现在休息”会在 20 秒后锁屏。Linux v1.2 的休息弹窗会在 30 秒后自动关闭。安装验证无需触发真实锁屏或修改用户的专注记录和提醒设置。
