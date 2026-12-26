**简体中文** · [English](README.en.md)

![Video Edit Director · 先看样片，再剪全片](docs/cover.svg)

# Video Edit Director · 剪辑导演

先看 **4 秒试剪**（D04 取开头 5 秒，E01 取片尾 4 秒），满意后再导出全片。用 Codex 技能或命令行剪辑本地视频，渲染无需 API 密钥。

Preview the first **four seconds** (the first five for D04 or the last four for E01) before exporting your edit. Runs locally in Codex or from the command line. [Read the English guide →](README.en.md)

**[样片预览](#样片预览) · [直接试用](#直接试用) · [安装技能](#安装技能) · [添加新剪法](docs/add-technique.md)**

## 样片预览

点击动图查看 MP4。**D04 含快速切换画面**，点击「配置」查看参数。《水壶盖跟踪》为静音实拍，其余样片有声。[素材与声音来源](examples/CREDITS.md)

<table>
<tr>
<td width="240" align="center" valign="top">
<strong>D01 · 涂鸦开场</strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/departure.mp4"><img src="docs/departure.gif" width="240" height="180" alt="出发：手写笔画逐步铺开，露出雪山公路"></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/departure.mp4">出发</a> · <a href="examples/doodle.json">配置</a>
</td>
<td width="240" align="center" valign="top">
<strong>G01 · 正片叠底</strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/golden-wake.mp4"><img src="docs/golden-wake.gif" width="240" height="180" alt="金色航迹：左边原片、右边金色调，湖面行船同步对比"></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/golden-wake.mp4">金色航迹</a> · <a href="examples/multiply.json">配置</a>
</td>
<td width="240" align="center" valign="top">
<strong>M01 · 移动马赛克</strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/mosaic.mp4"><img src="docs/mosaic.gif" width="240" height="180" alt="移动马赛克：从左到右移动水壶时，马赛克跟随壶盖"></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/mosaic.mp4">水壶盖跟踪</a> · <a href="examples/mosaic.json">配置</a>
</td>
</tr>
<tr>
<td width="240" align="center" valign="top">
<strong>T01 · 画面破碎</strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/shatter.mp4"><img src="docs/shatter.gif" width="240" height="180" alt="海浪画面从左向右碎开，浪花继续在 WILD TIDE 字形中流动"></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/shatter.mp4">WILD TIDE</a> · <a href="examples/shatter.json">配置</a>
</td>
<td width="240" align="center" valign="top">
<strong>D02 · 水雾擦除开场</strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/mist.mp4"><img src="docs/mist.gif" width="240" height="180" alt="透过 Daily Vlog 字形看见花田，水雾从左向右擦开，露出正在转身的人物"></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/mist.mp4">Daily Vlog</a> · <a href="examples/mist.json">配置</a>
</td>
<td width="240" align="center" valign="top">
<strong>T02 · 文字穿梭转场</strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/portal.mp4"><img src="docs/portal.gif" width="240" height="180" alt="青蓝海湾上，海上落日透过 TRAVEL VLOG 的笔画播放，穿过字母 L 后落日铺满画面。"></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/portal.mp4">TRAVEL VLOG</a> · <a href="examples/portal.json">配置</a>
</td>
</tr>
<tr>
<td width="240" align="center" valign="top">
<strong>D03 · 撕纸开场</strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/paper.mp4"><img src="docs/paper.gif" width="240" height="180" alt="公路、左右两侧的树丛和天空依次拼合，白色撕边消失后沿林荫路前行。"></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/paper.mp4">林荫路</a> · <a href="examples/paper.json">配置</a>
</td>
<td width="240" align="center" valign="top">
<strong>D04 · 开屏快闪</strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/flash.mp4"><img src="docs/flash.gif" width="240" height="180" alt="山海票根从中间打开，25 张旅行照快切，立体相册转到海浪，铺满画面接实拍。"></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/flash.mp4">山海</a> · <a href="examples/flash.json">配置</a>
</td>
<td width="240" align="center" valign="top">
<strong>V01 · 裸眼 3D 出框</strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/popout.mp4"><img src="docs/popout.gif" width="240" height="180" alt="舞者在花田转身，抬手越过黑边，遮住身后的花舞二字。"></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/popout.mp4">花舞</a> · <a href="examples/popout.json">配置</a>
</td>
</tr>
<tr>
<td width="240" align="center" valign="top">
<strong>V02 · 人物定格出场</strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/freeze.mp4"><img src="docs/freeze.gif" width="240" height="180" alt="花艺师从玫瑰前抬眼，人物定格描白边，蓝色笔刷带出姓名和介绍。"></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/freeze.mp4">夏棠</a> · <a href="examples/freeze.json">配置</a>
</td>
<td width="240" align="center" valign="top">
<strong>E01 · 电影感闭幕</strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/curtain.mp4"><img src="docs/curtain.gif" width="240" height="180" alt="上下黑幕合拢，海浪仍在「后会有期」和英文副标题的笔画里流动。"></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/curtain.mp4">后会有期</a> · <a href="examples/curtain.json">配置</a>
</td>
</tr>
</table>

## 剪辑技巧

| 编号 | 适合什么素材 | 预览产物 |
| --- | --- | --- |
| **D01** `doodle` | 手写「出发」，笔画露出镜头，再铺满画面、升起片名 | 有声轨 MP4 + 透明 ProRes 4444 MOV |
| **G01** `multiply` | 自然叠底或金色冷暖调色，适合偏灰的外景。左为原片，右为调色后 | 纯调色 MP4 + 左右对比 MP4 · [调色说明](skills/edit-video/references/timeline.md#g01-正片叠底) |
| **M01** `mosaic` | 在画面上框选物体或局部，跟随位置和大小打码；目标不限类别 | MP4 + 每帧遮罩坐标 CSV · [框选与纠偏](skills/edit-video/references/timeline.md#m01-移动马赛克) |
| **T01** `shatter` | 画面由左向右碎开，最后让视频在黑底片名字形中继续播放 | MP4 + 透明 MOV · [示例配置](examples/shatter.json) · [画面破碎](skills/edit-video/references/timeline.md#t01-画面破碎) |
| **D02** `mist` | 起雾的玻璃上，先透出动态片名，再擦开整幅画面 | MP4 + 对应镜头的透明 MOV · [示例配置](examples/mist.json) · [用法](skills/edit-video/references/timeline.md#d02-水雾擦除开场) |
| **T02** `portal` | 第二个镜头先在片名内播放，再穿过一笔进入新场景 | MP4 + 第一镜头镂空 MOV · [示例配置](examples/portal.json) · [时间规则](skills/edit-video/references/timeline.md#t02-文字穿梭转场) |
| **D03** `paper` | 将首帧分成四块，按拍点拼好后从原入点开始播放 | MP4 + 透明 MOV · [示例配置](examples/paper.json) · [描边和拍点](skills/edit-video/references/timeline.md#d03-撕纸开场) |
| **D04** `flash` | 封面从中间打开，照片快切后进入立体相册，正面卡片放大接实拍 | 5 秒 MP4 + MOV · [配置](examples/flash.json) · [开屏参数](skills/edit-video/references/timeline.md#d04-开屏快闪) |
| **V01** `popout` | 人物或物体越过画框，遮住身后的片名 | MP4 + 透明 MOV · [配置](examples/popout.json) · [遮罩与出框](skills/edit-video/references/timeline.md#v01-裸眼-3d-出框) |
| **V02** `freeze` | 人物定格描边，笔刷带出姓名和介绍，再接回实拍 | MP4 + MOV · [配置](examples/freeze.json) · [定格与遮罩](skills/edit-video/references/timeline.md#v02-人物定格出场) |
| **E01** `curtain` | 上下黑幕合拢，收在仍有画面流动的镂空片名上 | MP4 + 透明 MOV · [配置](examples/curtain.json) · [片尾时间](skills/edit-video/references/timeline.md#e01-电影感闭幕) |

横屏 1920×1080、竖屏 1080×1920，默认居中裁切，30 fps。支持指定本地开场音效。M01 跟随用户框选的区域，不自动识别物体类别、不自动找高光或识别语音。小窗为裁切预览。完整画幅及声音请看 MP4。

## 直接试用

需要 Python 3.9+、FFmpeg 和 ffprobe。FFmpeg 要有 libx264、aac、prores_ks。终端进入项目目录后运行：

```bash
python3 -m pip install -r skills/edit-video/requirements.txt
python3 skills/edit-video/scripts/edit.py doctor
python3 skills/edit-video/scripts/edit.py styles
python3 skills/edit-video/scripts/edit.py preview examples/first-run.json --work work-demo
```

打开 **work-demo/preview.mp4**。自检示例使用仓库已有的《出发》样片，按原顺序拼回两段画面，检查剪点和声音，无需另找素材。

**换成你的视频：** 把一段不少于四秒的横屏视频放在 `media/travel.mp4`，执行：

```bash
python3 skills/edit-video/scripts/edit.py preview examples/doodle.json --work work-trip
```

- `preview.mp4`：检查字能否看清、画面是否裁到主体、声音是否接得上。
- `overlay.mov`：单独使用时，把它叠在自己的视频轨上，正常混合，不需要抠黑。它不含背景和音效。
- `review.json`：记录源片尺寸、取段、计划时长、版本和文件校验值。

**制作水雾开场：** 把视频放在 `media/meadow.mp4`。编辑 [示例配置](examples/mist.json) 中的片名和剪点，示例取 12.9–16.9 秒，若素材不足 16.9 秒，请选取完整的四秒，例如 0–4 秒。然后运行：

```bash
python3 skills/edit-video/scripts/edit.py preview examples/mist.json --work work-mist
```

画面从片名里透出来，水雾从左向右擦净。玻璃层按镜头的第一帧生成，更换视频或剪点后请重新生成。此处的 MOV 和原片起点要对齐。

**制作破碎片名：** 把一段至少七秒的横屏视频放在 `media/surf.mp4`。编辑 [示例配置](examples/shatter.json) 中的 `title`、`in`、`out`，再运行：

```bash
python3 skills/edit-video/scripts/edit.py preview examples/shatter.json --work work-shatter
```

预览目录中的 `overlay.mov` 只有黑色遮罩和透明通道，可叠到其他镜头上。用亮度较高、细节仍在移动的画面填字，避免字形落在暗处。

**制作文字穿梭转场：** 选冷暖或明暗反差明显的两段视频，分别放在 `media/bay.mp4` 和 `media/sunset.mp4`。在 [示例配置](examples/portal.json) 中填写短片名，第一段取整整四秒（示例取 7–11 秒），第二段至少四秒。两段同时起播。

```bash
python3 skills/edit-video/scripts/edit.py preview examples/portal.json --work work-portal
```

检查字内的第二段画面是否从头就在动。导出总长等于第二段所取时长，不是两段相加。透明 MOV 含第一段画面，字形位置可透出下方的第二段。

**制作撕纸开场：** 将素材放在 `media/avenue.mp4`。先按素材修改[示例](examples/paper.json)的取段。示例取 1.85–3.85 秒，另加两秒撕纸开场。想沿新画面描边时，先运行第一行，打开本地页面，拖动天际线和前景左右边界的圆点。把复制的对象填入 `paper.cuts`，再运行第二行。

```bash
python3 skills/edit-video/scripts/edit.py pick examples/paper.json --output paper-cuts.html
python3 skills/edit-video/scripts/edit.py preview examples/paper.json --work work-paper
```

进场顺序和拍点分别用 `paper.order` 和 `paper.beats` 调整。选区页面内含原始画面，请勿分享。

**开屏快闪：** 按[示例配置](examples/flash.json)，把自备封面 `cover.jpg`、按顺序命名的 `01.jpg` 至 `25.jpg` 和至少 4.4 秒的 `beach.mp4` 放进 `examples/media/`。内置手绘「旅行 Vlog」字标。把 `axis` 改成 `x` 可向左右展开；想放慢时，减少照片并调大 `step`。样片另配拟音，示例默认在卡片铺满后播放你的视频原声。

```bash
python3 skills/edit-video/scripts/edit.py preview examples/flash.json --work work-flash
```

**裸眼 3D 出框：** 适合抬手、转身或物体越过画框的镜头。在[示例配置](examples/popout.json)中替换第一段视频及其四秒黑底白前景遮罩。示例读取 `examples/media/flowers.mp4` 的 12.9–16.9 秒，以及从 0 秒开始、30 fps 共 120 帧的 `examples/media/person.mkv`。遮罩要匹配取景和入点。[遮罩说明](skills/edit-video/references/timeline.md#v01-裸眼-3d-出框)提供可选的 macOS 本地人像初抠命令，其他平台可直接使用自备遮罩。请放大检查发丝和指尖。

```bash
python3 skills/edit-video/scripts/edit.py preview examples/popout.json --work work-popout
```

**人物定格出场：** [示例](examples/freeze.json)取两秒实拍，在人物抬眼时定格，再插入两秒介绍卡。先按[定格与遮罩](skills/edit-video/references/timeline.md#v02-人物定格出场)提取对应帧，准备单张灰度 PNG。替换虚构角色名和两行介绍。试片停在卡片上，全片若有后续内容则从下一帧接回原画原声。

```bash
python3 skills/edit-video/scripts/edit.py preview examples/freeze.json --work work-freeze
```

**电影感闭幕：** 末镜头至少四秒。[示例配置](examples/curtain.json)读取 `examples/media/shore.mp4` 的 0–4 秒。换成自己的视频时，将出点设在希望结束的位置。E01 **只预览时间线最后四秒**，全片导出时黑幕和可选音效也只落在末尾。[调整片名、副标题和合幕时间](skills/edit-video/references/timeline.md#e01-电影感闭幕)。

```bash
python3 skills/edit-video/scripts/edit.py preview examples/curtain.json --work work-curtain
```

**给自己的视频调色：** 换用一段至少 4 秒的 SDR BT.709 视频。下面的命令从片头开始，用默认强度 0.75。默认使用 `natural`，保留旧版效果。需要样片的金色调时，在 JSON 顶层添加 `"look": "golden"` 和 `"strength": 0.95`。

```bash
python3 skills/edit-video/scripts/edit.py init look.json media/travel.mp4 --style multiply
python3 skills/edit-video/scripts/edit.py preview look.json --work work-look
```

打开 `work-look/comparison.mp4` 看区别，再看 `work-look/preview.mp4` 检查整幅画面。已经偏暗的镜头先降低强度；导出时只保留调色画面，不带并排布局或角标。

**给移动物体打码：** 先运行下列命令，按需调整 JSON 取段和构图后，再运行最后一行。用浏览器打开本地 `pick.html`，在画面上拖框，复制生成的数组，填入第一段的 `targets`。页面含未打码画面，请勿分享。

```bash
python3 -m pip install -r skills/edit-video/requirements-mosaic.txt
python3 skills/edit-video/scripts/edit.py init mask.json media/travel.mp4 --style mosaic
python3 skills/edit-video/scripts/edit.py pick mask.json --shot 1 --output pick.html
```

运行 `python3 skills/edit-video/scripts/edit.py preview mask.json --work work-mask`。逐帧检查，必要时[在指定帧重新框选](skills/edit-video/references/timeline.md#m01-移动马赛克)。[示例配置](examples/mosaic.json)中的水壶盖只是一个例子，换素材要重新选框。

**剪多段素材：** 下面的例子创建项目，再按需要修改 JSON 中每段视频的 `in` 和 `out`（秒）。[完整字段](skills/edit-video/references/timeline.md)

```bash
python3 skills/edit-video/scripts/edit.py init trip.json media/road.mp4 media/lake.mp4 --ratio 9:16 --style doodle
python3 skills/edit-video/scripts/edit.py preview trip.json --work work-v1
```

检查预览并决定采用这一版后，才执行：

```bash
python3 skills/edit-video/scripts/edit.py export trip.json --work work-v1 --approved
```

输出 `work-v1/final.mp4`。更改方案、输入、模板或渲染代码后，换一个新目录重新预览。脚本不覆盖原件，也不会自行发布视频。

## 安装技能

下载或克隆本仓库，将 [skills/edit-video](skills/edit-video) 整个文件夹复制到 Codex 的技能目录（通常是 `~/.codex/skills/`），完成上面的依赖检查。也可把这段话交给能安装本地技能的 AI：

> 请从 https://github.com/zhengkai400/video-edit-director 安装 skills/edit-video，检查 Python、FFmpeg 和 ffprobe，列出可用的剪法。不要上传我的素材。

试试这样说：

> 用 $edit-video 给花田视频做 D02 水雾擦除开场，片名用 Daily Vlog。保留原声，先给我看四秒。

> 用 $edit-video 给移动的水壶盖打马赛克，不要遮住整把壶。先看四秒，如果跟丢了就停下来告诉我在哪一帧。

> 用 $edit-video 剪这两条旅行视频。第一条取 2 到 7 秒，第二条取 0 到 3 秒。横屏，D01，片名改为 On the Road。保留现场声，先给我看四秒。

> 用 $edit-video 把这两段采访竖屏拼接，第一段保留原声，第二段静音。先告诉我裁切会不会挡住人脸。

> 用 $edit-video 给湖面视频试 G01 的 golden 金色调，强度 0.95，保留原声，先看同一帧的颜色变化和四秒对比。

## 一起加新技巧

有新的剪辑参考？描述你想保留的节奏、转场起止和最重要的画面，附上你有权分享的短片。每个新技巧沿用独立编号，附示例配置、测试片和验收要点。参见 [新增剪法指南](docs/add-technique.md)。

项目组织方式参考 [Stickman Video Director](https://github.com/doorlessai/stickman-video-director)。本项目面向已有视频的剪辑，不是该项目的官方版本，也不依赖其动画引擎。

[MIT 代码许可](LICENSE) · [样片另行注明来源，不含在 MIT 许可中](examples/CREDITS.md)
