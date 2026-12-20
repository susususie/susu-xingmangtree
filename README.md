# 苏苏星芒树 · susu-xingmangtree

一条命令，把「拾光圣诞」3D 手势粒子圣诞树部署到你自己的电脑上：照片变照片球挂在树上、首页标题可改、四套配色、桌面双击即开、摄像头手势切形态。

> 这是一个可直接被 AI 助手（豆包 / Claude / ChatGPT 等）读取并执行的 **Skill 仓库**：根目录的 `SKILL.md` 就是技能说明，仓库自带底层网页与部署器，`git clone` 完就能跑。

![苏苏星芒树预览](docs/preview.png)

---

## 效果一览

| 能力 | 说明 |
| :--- | :--- |
| 照片上树 | 指一个照片文件夹，自动挑图（最多 21 张）转成照片球，每颗球一个编号标题 |
| 3D 粒子树 | 4800 颗星芒粒子，树 / 星光云 / 花环 / 爱心四种形态 |
| 手势交互 | 摄像头识别：右手 1/2/3/4 指切形态，左手捏合逐张放大照片，双掌拉开或合十收放树 |
| 无摄像头可用 | 鼠标拖拽旋转、滚轮缩放、点照片球看大图 |
| 四套配色 | 金色（默认，松绿暖金）/ 鎏金星夜 / 樱花粉 / 冰雪蓝 |
| 一键入口 | 桌面 `.lnk` 快捷方式 + 目录内 `点我打开圣诞树.bat`，双击自动起本地服务并打开浏览器 |
| 纯本地 | 照片只在本机复制到部署目录，不上传、不进 Git 仓库；HTTP 服务只监听 `127.0.0.1` |

## 环境要求

- **Python 3.8+**（Windows 装时勾选 Add to PATH）
- Windows 10/11；macOS / Linux 也能跑（快捷方式是 `.command`）
- 首次运行需联网下载手势模型（约 8 MB，缓存在 `~/.shiguang-christmas-cache/`），失败不影响树和照片浏览

## 三步开始

### 1. 拿到技能

```powershell
$dst = "$env:USERPROFILE\AppData\Local\Doubao\User Data\Default\.doubao\agent_mode\workspace\.user_skills\susu-xingmangtree"
git clone https://github.com/susususie/susu-xingmangtree "$dst"
```

不想放技能目录、只想当普通工具用，克隆到任意位置也行：

```powershell
git clone https://github.com/susususie/susu-xingmangtree D:\tools\susu-xingmangtree
```

### 2. 跑一条命令

```powershell
python "D:\tools\susu-xingmangtree\scripts\susu_tree.py" `
  --photos-dir "D:\我的照片" `
  --headline "送给你的圣诞礼物"
```

装到技能目录后，路径换成技能目录即可。macOS / Linux 用 `python3`。

### 3. 打开

命令结束会打印 `URL=`（默认 `http://127.0.0.1:5173/`）并自动打开浏览器；之后双击桌面 **拾光圣诞树** 图标即可再次进入。

## 常用命令

```powershell
# 只换配色，照片与标题都不动
python .\scripts\susu_tree.py --refresh --theme rose

# 只改首页大标题
python .\scripts\susu_tree.py --refresh --headline "2026，我的圣诞"

# 换一批照片
python .\scripts\susu_tree.py --photos-dir "D:\新的照片" --headline "我的圣诞 2026"

# 指定单张照片，不建快捷方式、不弹浏览器
python .\scripts\susu_tree.py --photo "D:\a.jpg" --no-shortcut --no-open
```

## 参数速查

| 参数 | 说明 |
| :--- | :--- |
| `--photos-dir <目录>` | 照片文件夹，递归收 jpg/png/webp/tif/bmp/gif，超 21 张按分辨率×体积取前 21 |
| `--photo <文件>` | 单张照片，可重复 |
| `--headline <文本>` | 首页大标题，`\n` 换行，默认「送给你的圣诞礼物」 |
| `--subtitle <文本>` | 首页副标题 |
| `--title-prefix <文本>` | 照片球标题前缀，默认不重写（用原文件名）；传「某某」即变成「某某 · 01」 |
| `--theme <配色>` | `classic`/`gold` 金色（默认）、`champagne` 鎏金星夜、`rose` 樱花粉、`ice` 冰雪蓝 |
| `--shape <形态>` | 初始形态 `tree`/`cloud`/`ring`/`heart` |
| `--bell` / `--no-bell` | 轻铃音 |
| `--tree-brightness` `--cloud-brightness` `--glow` `--twinkle` | 光效百分比 |
| `--dest <目录>` | 部署目录，默认桌面 `拾光圣诞` |
| `--shortcut-name <名称>` | 桌面快捷方式名，默认「拾光圣诞树」 |
| `--port <端口>` | 首选端口，默认 5173，被占用自动顺延 |
| `--refresh` | 保留已有照片与标题，只按新参数重新部署 |
| `--no-shortcut` / `--no-open` | 不建快捷方式 / 不自动开浏览器 |

## 给 AI 助手的一句话指令

把下面这段连同照片文件夹路径发给豆包（或其他能执行命令的 AI 助手），它会自己去 GitHub 拿仓库、装技能、部署这棵树：

```
帮我从 GitHub 安装技能 susu-xingmangtree 并部署圣诞树：
1. git clone https://github.com/susususie/susu-xingmangtree 到本机豆包技能目录 .doubao\agent_mode\workspace\.user_skills\susu-xingmangtree（已存在就 git pull）；
2. 读该目录的 SKILL.md，按里面说明执行：python scripts\susu_tree.py --photos-dir "我的照片文件夹路径" --headline "我的标题"；
3. 把输出的 URL、DEST、SHORTCUT 以及上树张数、配色回报给我，并把打开的页面截图给我看。
```

## 目录结构

```
susu-xingmangtree/
├─ SKILL.md                      # 技能说明（AI 读取执行）
├─ README.md
├─ install.ps1                   # 一键装进本机豆包技能目录
├─ docs/preview.png              # 预览图
├─ scripts/susu_tree.py          # 编排脚本：挑图 → 部署 → 改标题 → 建快捷方式 → 校验 → 开浏览器
├─ references/prompts.md         # 可复制的自然语言提示词
└─ vendor/shiguang-christmas-tree/
   ├─ scripts/deploy_tree.py     # 底层部署器（写配置、拉手势模型、起服务）
   ├─ scripts/start_server.py    # 本地 HTTP 服务
   └─ assets/app/                # 网页本体：three.js 场景、粒子树、MediaPipe 手势
```

## 常见问题

**Q：双击 HTML 不能用手势？**
摄像头只在 `http://127.0.0.1` 这类安全上下文可用。必须用脚本起的本地服务打开，别双击 html。

**Q：`GESTURE_READY=false`？**
首跑没拉到手势模型（约 8 MB）。联网后重跑同一条命令即可补齐；期间鼠标浏览不受影响。

**Q：换了配色页面没变？**
浏览器 `Ctrl + F5` 强刷，或确认部署目录下 `custom-config.json` 的 `theme` 已更新。

**Q：照片没上树？**
看命令输出末尾的 `DROPPED=`（超出 21 张被舍弃）和 `UNSUPPORTED=`（格式不认）。

**Q：端口 5173 被占用？**
自动顺延到下一个空闲端口，以输出里的 `URL=` 为准。

## 来源与署名

页面本体（`vendor/shiguang-christmas-tree/assets/app`）来自抖音博主「**汽修二班瞳**」免费分享的版本，页脚署名原样保留。原作者明确 **免费分享、禁止倒卖**：本仓库只做本地部署编排与个性化，同样免费开放，请勿用于售卖或付费分发。

## 第三方组件

- [three.js](https://threejs.org/)（MIT）——3D 渲染，随 `vendor/shiguang-christmas-tree/assets/app/vendor/three` 分发
- [MediaPipe Tasks Vision](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker)（Apache-2.0）——手部关键点识别，首次运行时由 `deploy_tree.py` 从 npm 镜像下载
- hand_landmarker 模型（Apache-2.0），首次运行从 HuggingFace 镜像 / Google Storage 下载

## 许可

本仓库自有代码（`scripts/`、`SKILL.md`、`install.ps1` 等）采用 MIT 协议，详见 `LICENSE`。
