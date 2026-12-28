# 望远喵的安装与验证

当用户要求安装时，在目标用户已登录的 Linux 图形会话中执行。先读 README 和 install.sh，复用系统依赖。运行 `./install.sh` 即可完成安装、启动和登录自启动，使用当前桌面用户的身份运行。

运行 `~/.local/bin/miaobreak --check` 和 `~/.local/bin/miaobreak --status`，并检查 `${XDG_CONFIG_HOME:-$HOME/.config}/autostart/io.github.JeffryWen.MiaoBreak.desktop`。等安装命令退出后再次查询状态，确认后台进程仍在。重复执行 `--background` 不会创建第二个计时器。

如需展示界面，使用 `--preview`。正式的 `--break` 会在 20 秒后锁屏，安装验证无需执行此操作。遇到缺失的桌面依赖时，按 README 处理并报告尚未完成的检查。
