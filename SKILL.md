---
name: susu-xingmangtree
description: 把「拾光圣诞」3D 手势粒子圣诞树部署到本机桌面，批量装入某个照片文件夹里的照片（每张一颗照片球，上限 21 张）、设置首页大标题、切换配色（默认原版金色/松绿暖金）、生成桌面双击启动快捷方式，并在本地服务启动后自动用浏览器打开。当用户要求做/部署/重做圣诞树网页、把自己的或某个文件夹的照片挂上圣诞树、改圣诞树标题或配色、换主题后刷新查看、或要一个双击启动的圣诞树快捷方式时使用。
---

# 苏苏星芒树

把「拾光圣诞」3D 手势粒子树一键落到本机桌面：照片上树、标题定制、配色切换、桌面快捷方式、本地服务与浏览器打开，一条命令完成。

仓库自带底层页面与部署器（`vendor/shiguang-christmas-tree/`），**除 Python 3 外无其它依赖**。

## 安装（GitHub）

技能目录 = 本仓库根目录，克隆即可用：

```powershell
$dst = "$env:USERPROFILE\AppData\Local\Doubao\User Data\Default\.doubao\agent_mode\workspace\.user_skills\susu-xingmangtree"
git clone https://github.com/susususie/susu-xingmangtree "$dst"
```

已存在同名目录时用 `git -C "$dst" pull` 更新；也可以跑 `.\install.ps1`（Windows，支持 `-Dest` 自定义目录）把本仓库拷到本机技能目录。

## 硬性前提

1. **不要重写网页**。底层固定调用仓库自带的 `vendor/shiguang-christmas-tree/scripts/deploy_tree.py`，本技能只做参数编排与收尾。
2. **必须用本地 HTTP 服务打开**。`file://` 下浏览器禁止调用摄像头，手势会失效；不要改成双击 HTML。
3. **默认配色是金色**（`classic` 松绿暖金：绿树身 + 暖金灯光，即初始外观）。只有用户明确要别的颜色才传 `--theme`。

## 执行

脚本目录即本文件所在目录，执行：

```powershell
python "<skill_dir>\scripts\susu_tree.py" --photos-dir "<照片文件夹>" --headline "送给你的圣诞礼物"
```

macOS / Linux 用 `python3 "<skill_dir>/scripts/susu_tree.py" ...`。

脚本会：收集并挑选照片 → 调 deployer 部署 → 重写照片球标题 → 建桌面 `.lnk`（非 Windows 建 `.command`）→ 校验 HTTP → 打开浏览器，最后打印结构化结果。

### 结果行

`DEST=` 部署目录 · `URL=` 访问地址 · `THEME=` 实际配色 · `PHOTOS=` 上树张数 · `GESTURE_READY=` 手势模型 · `SHORTCUT=` 快捷方式 · `TITLE=` 标题 · `HTTP=` 服务状态 · `OPENED=` 是否已打开 · `DROPPED=` 因超限被舍弃的文件。

至少核对 `PHOTOS` 与 `THEME`，并把 `URL`、`DEST`、`SHORTCUT` 回报用户。

## 常用场景

| 需求 | 命令要点 |
| :--- | :--- |
| 首次部署（默认金色） | `--photos-dir "<照片夹>" --headline "<标题>"` |
| 只换配色，照片标题都不动 | 加 `--refresh --theme rose`（不传 `--photos-dir`，已有照片与标题自动保留） |
| 只改大标题 | 加 `--refresh --headline "<新标题>"` |
| 指定若干张照片 | 用多个 `--photo "<绝对路径>"` 代替 `--photos-dir` |
| 临时不弹浏览器 | `--no-open`；不建快捷方式用 `--no-shortcut` |

## 参数

- `--photos-dir` 照片文件夹，递归收集 jpg/png/webp/tif/bmp/gif；超过 21 张时按「像素面积 → 文件体积」降序取前 21，其余在 `DROPPED` 中列出。
- `--photo` 单张照片，可重复；与 `--photos-dir` 合计仍以 21 张为上限。
- `--headline` 首页大标题，`\n` 换行；默认「送给你的圣诞礼物」。
- `--subtitle` 副标题；`--title-prefix` 照片球标题前缀，默认空（沿用原文件名），传「某某」产出「某某 · 01」这种编号。
- `--theme` `classic`/`gold` 金色（默认）、`champagne` 鎏金星夜、`rose` 樱花粉、`ice` 冰雪蓝。
- `--shape` 初始形态 `tree`/`cloud`/`ring`/`heart`；`--bell`/`--no-bell` 轻铃音。
- `--tree-brightness` `--cloud-brightness` `--glow` `--twinkle` 光效百分比。
- `--dest` 部署目录，默认桌面 `拾光圣诞`；`--shortcut-name` 桌面快捷方式名，默认 `拾光圣诞树`。
- `--port` 首选端口（默认 5173，被占用自动顺延）；`--deployer` 手动指定 deployer 路径。

## 收尾与排错

- 刷新后仍是旧配色：让用户 `Ctrl + F5` 强刷，或确认 `custom-config.json` 的 `theme` 已变。
- `GESTURE_READY=false`：多为首次拉取手势模型失败（镜像地址写在 `deploy_tree.py`，国内可直连），联网后重跑同一命令即可补齐；鼠标浏览不受影响。
- 照片没上树：检查 `PHOTOS` 与 `DROPPED`，确认扩展名在支持列表内、文件夹可读。
- 部署到非默认目录时，deployer 会顺带把桌面 `打开拾光圣诞树.bat` 指向该目录；正常使用保持默认 `--dest` 即可。
- 不要删除用户已有的部署目录；改主题/标题一律原地更新，避免重建丢照片。

## 交付话术

1. 打开的地址与桌面部署位置；
2. 双击启动入口：桌面 `<shortcut-name>.lnk` 或目录内 `打开拾光圣诞树.bat`；
3. 本次定制摘要：上树张数、配色、标题；
4. 手势速览：右手 1/2/3/4 指切换树/星云/花环/爱心，左手捏合逐张放大照片，双掌拉开或合十收放树；不开口摄像头也能鼠标拖动、滚轮缩放、点照片球。

用户可直接复制的提示词见 `references/prompts.md`。

> 页面本体来自抖音「汽修二班瞳」免费分享版，页脚署名需保留，免费分享、禁止倒卖；不要改成收费或去署名版本。
