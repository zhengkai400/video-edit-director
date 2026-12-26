![Video Edit Director · 先看四秒，再剪全片](docs/cover.svg)

# Video Edit Director · 剪辑导演

把本地视频交给 AI，先看 **4 秒试剪**，满意后再剪全片。可作为 Codex 技能使用，也可直接在终端运行。素材在本机处理，渲染脚本不需要 API 密钥。

**[样片预览](#样片预览) · [直接试用](#直接试用) · [安装技能](#安装技能) · [添加新剪法](docs/add-technique.md)**

## 样片预览

点击动图打开 4 秒有声 MP4。下方配置可用于自己的项目。[素材与声音来源](examples/CREDITS.md)

<table width="100%">
<tr>
<td width="33%" align="center" valign="top">
<strong>D01 · 涂鸦开场</strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/departure.mp4"><img src="docs/departure.gif" width="100%" alt="出发：手写笔画逐步铺开，露出雪山公路"></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/departure.mp4">出发</a> · <a href="examples/doodle.json">配置</a>
</td>
<td width="33%" align="center" valign="top">
<strong>G01 · 正片叠底</strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/golden-wake.mp4"><img src="docs/golden-wake.gif" width="100%" alt="金色航迹：左边原片、右边金色调，湖面行船同步对比"></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/golden-wake.mp4">金色航迹</a> · <a href="examples/multiply.json">配置</a>
</td>
<td width="33%" align="center" valign="top">
<strong>C01 · 原声直剪</strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/straight-cut.mp4"><img src="docs/straight-cut.gif" width="100%" alt="从山到湖：时间线到达 1.4 秒时从雪山公路直切至湖面行船"></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/straight-cut.mp4">从山到湖</a> · <a href="examples/straight-cut.json">配置</a>
</td>
</tr>
</table>

## 已实现的剪法

| 编号 | 适合什么素材 | 预览产物 |
| --- | --- | --- |
| **D01** `doodle` | 手写「出发」，笔画露出镜头，再铺满画面、升起片名 | 有声轨 MP4 + 透明 ProRes 4444 MOV |
| **G01** `multiply` | 自然叠底或金色冷暖调色，适合偏灰的外景。左为原片，右为调色后 | 纯调色 MP4 + 左右对比 MP4 · [调色说明](skills/edit-video/references/timeline.md#g01-正片叠底) |
| **C01** `clean` | 日常、口播、故事：按给定时间点取段、拼接，保留原声或逐段静音 | MP4 和剪辑记录 · [双镜头配置](examples/clean.json) |

横屏 1920×1080、竖屏 1080×1920，默认居中裁切，30 fps。支持指定本地开场音效。当前不做自动找高光、主体跟踪或语音识别。小窗动图为裁切预览，C01 的时间线只在动图中显示。完整画幅及声音请看 MP4。

## 直接试用

需要 Python 3.9+、FFmpeg 和 ffprobe。FFmpeg 要有 libx264、aac、prores_ks。终端进入项目目录后运行：

```bash
python3 -m pip install -r skills/edit-video/requirements.txt
python3 skills/edit-video/scripts/edit.py doctor
python3 skills/edit-video/scripts/edit.py styles
python3 skills/edit-video/scripts/edit.py preview examples/straight-cut.json --work work-demo
```

打开 **work-demo/preview.mp4**。这就是 C01《从山到湖》：先取《出发》最后 1.4 秒，再接《金色航迹》最后 2.6 秒，保留两段原声。输入均来自仓库，无需另找素材。

**换成你的视频：** 把一段不少于四秒的横屏视频放在 `media/travel.mp4`，执行：

```bash
python3 skills/edit-video/scripts/edit.py preview examples/doodle.json --work work-trip
```

- `preview.mp4`：检查字能否看清、画面是否裁到主体、声音是否接得上。
- `overlay.mov`：单独使用时，把它叠在自己的视频轨上，正常混合，不需要抠黑。它不含背景和音效。
- `review.json`：记录源片尺寸、取段、计划时长、版本和文件校验值。

**给自己的视频调色：** 换用一段至少 4 秒的 SDR BT.709 视频。下面的命令从片头开始，用默认强度 0.75。默认使用 `natural`，保留旧版效果。需要样片的金色调时，在 JSON 顶层添加 `"look": "golden"` 和 `"strength": 0.95`。

```bash
python3 skills/edit-video/scripts/edit.py init look.json media/travel.mp4 --style multiply
python3 skills/edit-video/scripts/edit.py preview look.json --work work-look
```

打开 `work-look/comparison.mp4` 看区别，再看 `work-look/preview.mp4` 检查整幅画面。已经偏暗的镜头先降低强度；导出时只保留调色画面，不带并排布局或角标。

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

> 用 $edit-video 剪这两条旅行视频。第一条取 2 到 7 秒，第二条取 0 到 3 秒。横屏，D01，片名改为 On the Road。保留现场声，先给我看四秒。

> 用 $edit-video 做 C01 竖屏直剪。保留采访第一段的原声，第二段静音，先告诉我裁切会不会挡住人脸。

> 用 $edit-video 给湖面视频试 G01 的 golden 金色调，强度 0.95，保留原声，先看同一帧的颜色变化和四秒对比。

## 一起加新技巧

有新的剪辑参考？描述你想保留的节奏、转场起止和最重要的画面，附上你有权分享的短片。每个新技巧沿用独立编号，附示例配置、测试片和验收要点。参见 [新增剪法指南](docs/add-technique.md)。

项目组织方式参考 [Stickman Video Director](https://github.com/doorlessai/stickman-video-director)。本项目面向已有视频的剪辑，不是该项目的官方版本，也不依赖其动画引擎。

[MIT 代码许可](LICENSE) · [样片另行注明来源，不含在 MIT 许可中](examples/CREDITS.md)
