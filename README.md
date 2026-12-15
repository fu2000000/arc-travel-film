# Arc Travel Film · 弧顶双语人文旅行短片

给 Codex 或 Claude Code 一个城市名或一组旅行照片，制作一支带中英双语标题和配乐的城市短片。默认 **13 个镜头 · 30 秒 · 16:9 · 1080p**。

![北京示例，天坛、颐和园、京剧珠冠与烤鸭盘沿的弧顶构图](references/style.jpg)

桥洞框住水岸，戏冠上的珍珠接住桥拱的弧线，下一镜再切到青花瓷盘沿。每个主镜头停留时，弧线始终可见，中英文标题居中悬在弧顶上方。少数全屏特写让观众看清人物和街巷细节。

## 快速安装

把下面这段话复制到本机的 **Codex** 或 **Claude Code** 对话框。助手需要能访问 GitHub 和写入本地技能目录。若出现授权提示，请核对操作后再允许。

```text
帮我安装这个 Skill：https://github.com/fu2000000/arc-travel-film
请先检查仓库内容，再将整个仓库安装到当前工具的个人技能目录，文件夹名为 arc-travel-film。
如果已有同名技能，请保留原文件并告诉我。请检查 Python 依赖、FFmpeg、ffprobe 和中英文字体，运行 python scripts/render.py references/shanghai.json --check并告诉我如何调用。
```

安装后，按所用工具选择下方示例。

**Codex**

```text
$arc-travel-film 生成上海的人文旅游宣传片。
```

**Claude Code**

```text
/arc-travel-film 生成上海的人文旅游宣传片。
```

如果技能没有出现，重新打开会话再试。仅提供主题时，补图需要可用的生图工具。没有生图工具时，可以直接提供本地照片。

## 更多用法

下面以 Codex 为例。在 Claude Code 中，把开头的 `$arc-travel-film` 换成 `/arc-travel-film` 即可。

安装后，在对话框输入技能名和主题即可。方括号中的内容可省略。

```text
$arc-travel-film <城市或主题> [指定景点或顺序] [开场与结尾] [时长] [素材与配乐要求]
```

### 只给主题

```text
$arc-travel-film 生成上海的人文旅游宣传片。
```

助手会规划分镜、撰写双语标题，并在有可用生图工具时补齐画面。可查看[上海 13 镜头分镜示例](references/shanghai.json)。示例只包含计划，未附上海图片。

### 上传照片

在同一条消息中附上图片，选中技能即可。需要限制素材时可以这样写。

```text
$arc-travel-film 用这些照片制作旅行短片。每张上下拼图拆成两个镜头，只用原图。
```

### 指定路线和配乐

```text
$arc-travel-film 制作杭州秋日短片，以西湖晨雾开场，经过拱宸桥、龙井茶园和河坊街，
最后停在夕照中的雷峰塔。用我上传的音乐，保持 13 个镜头，时长改为 45 秒。
```

## 手动安装与环境检查

1. 下载仓库 ZIP 并解压，将直接包含 [SKILL.md](SKILL.md) 的文件夹改名为 `arc-travel-film`，保留所有子目录。按使用的工具选择一个个人技能目录。
   - [Codex](https://developers.openai.com/codex/skills/) 个人目录为 `~/.agents/skills/arc-travel-film/`。如果 Codex 已将技能安装到 `~/.codex/skills/` 并能调用，无需重复安装。
   - [Claude Code](https://code.claude.com/docs/en/skills) 个人目录为 `~/.claude/skills/arc-travel-film/`。
   - `~` 表示用户主目录，Windows 下对应 `%USERPROFILE%`。
2. 准备 Python 3 和 FFmpeg，确保终端能运行 ffmpeg 和 ffprobe。在技能根目录运行以下命令安装 Python 依赖并检查分镜。

```sh
python -m pip install -r requirements.txt
ffmpeg -version
ffprobe -version
python scripts/render.py references/shanghai.json --check
```

**字体** 默认读取 Windows 的 STSONG.TTF 和 timesbd.ttf。字体文件未随仓库分发。若缺少字体，先复制示例计划，在 JSON 顶层加入 cnfont 和 enfont 字段，填入本机可用的中文和英文字体路径，再对副本运行检查。

**素材** 主题创作依赖 Codex 环境中的生图工具或已有可用图片。渲染脚本只处理本地文件，支持照片局部动画、视频混剪、前景合成和镜头推拉。默认使用内置配乐，支持替换，不含旁白。

## 动态镜头

更新旧版时，请同时更新 SKILL.md、scripts/render.py 和 scripts/motion.py。旧分镜可以继续使用。

```text
$arc-travel-film 制作上海人文旅游宣传片，30 秒，16:9。外滩上空有飞鸟，
给小笼包加上升腾的热气，陆家嘴夜景使用我上传的游船视频。保留弧顶双语标题。
```

Claude Code 用户请将开头换成 `/arc-travel-film`。照片可以添加水波、蒸汽、飞鸟、落雪和落叶。人物走动、游船航行等主体动作需要视频素材、单独分层制作或外部图生视频工具。渲染器不附带图生视频模型。

下面是混剪示例。准备一张自带拱形构图的 river.jpg 和一段至少 5 秒的 cruise.mp4，放在 plan.json 旁边。

```json
{
  "seconds": 6,
  "shots": [
    {"file":"river.jpg","cn":"苏州河","en":"Suzhou Creek","mode":"natural",
     "effects":[{"type":"water","box":[0.12,0.86,0.92,1],"strength":1.4}]},
    {"file":"cruise.mp4","cn":"陆家嘴","en":"Lujiazui","mode":"wide","in":2,"speed":1}
  ]
}
```

- 每镜可叠加多个 effects。type 可选 water、steam、birds、snow 和 leaves。box 按裁切后的左、上、右、下比例划定区域，请按实际画面调整。飞鸟、落雪和落叶可用 count 控制数量。
- 支持 MP4、MOV、WebM、MKV、AVI、M4V，推荐恒定帧率。in 指素材起始秒数，speed 指播放倍速。视频镜头默认不额外推拉，保留画面并统一使用项目配乐，原声不会混入成片。

## 进阶用法 · 渲染本地图片与视频

将 [shanghai.json](references/shanghai.json) 复制到新项目目录，改名为 plan.json。按计划提供 01.png 到 13.png，或把 file 改为实际文件名。计划中的相对路径以 plan.json 所在目录为基准。下列命令从技能根目录运行，将 project 替换为你的项目路径。

```sh
python scripts/render.py project/plan.json --check
python scripts/render.py project/plan.json --preview
python scripts/render.py project/plan.json
```

- --check 只检查计划与字体，图片和音频可以尚未准备好。
- --preview 输出 preview.jpg。先检查弧顶留白、文字对比度和人物裁切。
- 完整渲染输出 film.mp4 和 timeline.json。默认编码为 H.264、AAC，分辨率固定 1920×1080，帧率 30 fps。已有同名视频时，请另存旧版或换新项目目录。

### 镜头格式

下面是一个可独立运行的两镜头示例。将一张上下拼图保存为 pair.jpg，放在计划旁边。第一镜把上半张放入石桥，第二镜全屏展示下半张细节。

```json
{
  "seconds": 6,
  "shots": [
    {"file": "pair.jpg", "cn": "苏州河", "en": "Suzhou Creek", "mode": "stone", "crop": [0, 0, 1, 0.497]},
    {"file": "pair.jpg", "cn": "水波", "en": "Ripples", "mode": "detail", "crop": [0, 0.503, 1, 1]}
  ]
}
```

| mode | 画面处理 |
| --- | --- |
| natural | 原图已有弧线，保留构图并加双语标题 |
| red / stone / brick | 分别使用朱墙、石桥、砖门前景，图片在拱内缓慢推拉 |
| wide | 带双语标题的全屏镜头，适合开场或收尾 |
| detail | 无字全屏特写 |

每镜填写 file、cn、en 和 mode。至少安排一个带弧线的镜头。脚本按 shots 数组的实际长度渲染，默认创作计划为 13 镜头。

| 可选字段 | 作用 |
| --- | --- |
| seconds / weights | 顶层总时长和每镜相对时长数组，权重数量与镜头数相同 |
| music | 顶层音频文件路径，默认使用 assets/journey.m4a |
| dark / y | 每镜设 dark 为 true 使用深色字，y 为中文中心距顶部的比例，默认 0.16 |
| crop / anchor | 裁切框按左、上、右、下排列，锚点按水平、垂直排列，均使用 0 到 1 的比例 |
| zoom / fade | 起止缩放倍率均至少为 1，fade 控制是否叠入 |

公开发布前，请核对生成画面中的地标、译名及所用图片和音乐的分享权限。

## 开源许可证

本项目采用 [MIT License](LICENSE)。
