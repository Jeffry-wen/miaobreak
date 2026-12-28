# 望远喵的安装与验证

先阅读 README，按用户目标系统选用对应的安装步骤。安装到当前桌面用户，不需要切换到管理员或 root。项目托管在 GitHub，私有仓库需使用有权访问的账号。

## Windows 10 / 11 x64

使用 GitHub Release 中的 `MiaoBreak.exe` 和 `SHA256SUMS`，校验一致后用下载的 EXE 执行 `--install`。例如，用 `gh release download windows-v1.0.0 -R Jeffry-wen/miaobreak -p MiaoBreak.exe -p SHA256SUMS` 下载到一个新目录。PowerShell 中按 README 通过进程对象等待安装程序自身退出并检查退出码。用已安装的 EXE 执行 `--check`，退出码 0 表示后台实例、快捷方式和锁屏接口通过检查。安装后再次验证后台进程仍在。

## Linux

在目标用户已登录的 Linux 图形会话中执行。复用系统依赖，运行 `./install.sh` 完成安装、启动和登录自启动。安装命令退出后运行 `~/.local/bin/miaobreak --check` 和 `~/.local/bin/miaobreak --status`，并检查 `${XDG_CONFIG_HOME:-$HOME/.config}/autostart/io.github.JeffryWen.MiaoBreak.desktop`。

## 两个系统

如需展示界面，使用 `--preview`。正式的“现在休息”会在 20 秒后锁屏。安装验证无需触发真实锁屏或修改用户的专注记录和提醒设置。
