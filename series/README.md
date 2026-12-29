# 发布或更新盲盒系列

Windows 和 Linux 从 v1.3 起、macOS 从 v1.4 起共用 `main` 分支的 [collection.miao](collection.miao)。合并更新到这里后，用户在 **小猫图鉴 → 更新盲盒** 就能获取新内容。无需重新构建程序或发布 GitHub Release。只发布 Release 附件不会更改更新源。v1.4 起，点击同一个按钮还会检查最新正式版。系列版本号和程序版本号相互独立。

v1.5 起，每页第 10 只隐藏猫的图鉴、休息弹窗和回放会自动使用专属星空。清单中的场景仍须选择下方的常规场景名，供旧版客户端使用。

## 系列版本 2

完整系列包约 12 MiB，包括第一期「星夜好眠」和第二期的 14 个系列，共 150 只扩展猫。加上内置的 50 只，图鉴共 20 页。每页最后一只都是隐藏款。

| 图鉴页码 | 系列（按页码排序） | 插画源码 |
| --- | --- | --- |
| 6 | 星夜好眠 | [night.py](night.py) |
| 7–10 | 蘑菇森林、海底邻居、云朵气象站、花园来信 | [grove.py](grove.py) |
| 11–14 | 面包街角、果味冰铺、巷口夜市、玩具阁楼 | [town.py](town.py) |
| 15–18 | 屋顶乐队、巧手工坊、纸上文具店、光影剧场 | [studio.py](studio.py) |
| 19–20 | 星际补给站、山海奇遇 | [voyage.py](voyage.py) |

第二期各页共用 [visitors.py](visitors.py) 绘制小猫、系列徽章和隐藏款的金边翅膀。[查看第二期预览图](../docs/series-2.png)

## 给 Codex 的提示词

> 在 Jeffry-wen/miaobreak 仓库中，按 series/README.md 为望远喵新增一页「系列名称」，设计 9 只常规猫和 1 只隐藏猫。保留所有旧 ID 和顺序，递增系列版本，生成系列包，验证旧图鉴升级和初遇时间。只发布系列相关文件到 GitHub 的 main 分支，并验证公开下载与本地一致。

## 手动发布

1. 修改 [catalog.json](catalog.json)，把 `revision` 加一。可以修改已发布角色的名字、台词、场景或插画。保留原有 ID、顺序和所在页，新系列追加到末尾，每页恰好 10 只，最后一只为隐藏款。
2. 每行填入 `["唯一英文ID", "场景", "名字", "招呼语"]`。ID 以小写英文字母开头，仅用小写英文字母、数字、下划线，最多 32 字符。系列名最多 8 字，名字最多 7 字，台词最多 22 字。可用场景有 `meadow`、`harbor`、`blossoms`、`fields`、`snow`、`village`、`cafe`、`aurora`、`reef`、`sunset`、`stadium`。
3. 将新角色的透明插画放到 `series/art/<ID>.png`，用 800 × 460、8 位 RGBA PNG，每张最多 512 KiB。画闭眼表情，程序会在左上角 (295, 216)、大小 210 × 64 的区域叠加睁眼图层。也可以参考 [night.py](night.py) 在发布端绘制新插画。客户端只读取生成的图片。v1.3 至 v1.5 支持最多 200 只扩展猫，整个系列包上限 16 MiB。
4. 使用仓库根目录下的命令生成并验证。这里使用 Ubuntu 的系统 Python、PyGObject 和 SVG 加载器。测试使用临时目录，不修改真实图鉴。

```bash
/usr/bin/python3 series/build.py
/usr/bin/python3 -m unittest discover -s tests
PYTHONPATH=. xvfb-run -a dbus-run-session -- /usr/bin/python3 tests/check_desktop.py
git diff --stat -- series
```

5. 检查改动后，把清单、插画或绘制源码、生成的 `collection.miao` 一起提交到 GitHub 上的 `main`。GitHub 缓存可能短暂保留前一个版本。可以在仓库根目录检查公开文件是否已经更新。

```bash
/usr/bin/python3 -c 'from pathlib import Path; from series_sync import download; assert download() == Path("series/collection.miao").read_bytes()'
```

更新包保存全部扩展页，用户可以跨多个版本直接升级。要撤回有误的台词或插画，保留 ID 并用更高版本重新发布修正版。客户端会拒绝降级、删除或调换旧 ID 的包。
