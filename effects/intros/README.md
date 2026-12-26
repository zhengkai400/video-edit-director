[← 全部分类](../../README.md#样片预览) · **简体中文** · [English](README.en.md)

# 开场特效

单个镜头可以用涂鸦、水雾或撕纸揭开画面。想把一组照片接到实拍上，选开屏快闪。**《山海》含快速切换画面。**

点动图或片名播放 MP4，点效果名跳到用法。

<table>
<tr>
<td width="240" align="center" valign="top">
<strong><a href="#涂鸦开场">涂鸦开场</a></strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/departure.mp4"><img src="../../docs/departure.gif" width="240" height="180" alt="出发：手写笔画逐步铺开，露出雪山公路"></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/departure.mp4">出发</a> · <a href="../../examples/doodle.json">配置</a>
</td>
<td width="240" align="center" valign="top">
<strong><a href="#水雾擦除开场">水雾擦除开场</a></strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/mist.mp4"><img src="../../docs/mist.gif" width="240" height="180" alt="透过 Daily Vlog 字形看见花田，水雾从左向右擦开，露出正在转身的人物"></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/mist.mp4">Daily Vlog</a> · <a href="../../examples/mist.json">配置</a>
</td>
<td width="240" align="center" valign="top">
<strong><a href="#撕纸开场">撕纸开场</a></strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/paper.mp4"><img src="../../docs/paper.gif" width="240" height="180" alt="公路、左右两侧的树丛和天空依次拼合，白色撕边消失后沿林荫路前行。"></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/paper.mp4">林荫路</a> · <a href="../../examples/paper.json">配置</a>
</td>
</tr>
<tr>
<td width="240" align="center" valign="top">
<strong><a href="#开屏快闪">开屏快闪</a></strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/flash.mp4"><img src="../../docs/flash.gif" width="240" height="180" alt="山海票根从中间打开，25 张旅行照快切，立体相册转到海浪，铺满画面接实拍。"></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/flash.mp4">山海</a> · <a href="../../examples/flash.json">配置</a>
</td>
</tr>
</table>

以下命令都从仓库根目录运行。首次使用请先看[直接试用](../../README.md#直接试用)。

## 涂鸦开场

`doodle` · [参数说明](../../skills/edit-video/references/timeline.md)

把一段不少于四秒的横屏视频放在 `media/travel.mp4`，执行：

```bash
python3 skills/edit-video/scripts/edit.py preview examples/doodle.json --work work-trip
```

- `preview.mp4`：检查字能否看清、画面是否裁到主体、声音是否接得上。
- `overlay.mov`：单独使用时，把它叠在自己的视频轨上，正常混合，不需要抠黑。它不含背景和音效。
- `review.json`：记录源片尺寸、取段、计划时长、版本和文件校验值。

## 水雾擦除开场

`mist` · [参数说明](../../skills/edit-video/references/timeline.md#d02-水雾擦除开场)

把视频放在 `media/meadow.mp4`。编辑 [示例配置](../../examples/mist.json) 中的片名和剪点，示例取 12.9–16.9 秒，若素材不足 16.9 秒，请选取完整的四秒，例如 0–4 秒。然后运行：

```bash
python3 skills/edit-video/scripts/edit.py preview examples/mist.json --work work-mist
```

画面从片名里透出来，水雾从左向右擦净。玻璃层按镜头的第一帧生成，更换视频或剪点后请重新生成。此处的 MOV 和原片起点要对齐。

## 撕纸开场

`paper` · [参数说明](../../skills/edit-video/references/timeline.md#d03-撕纸开场)

将素材放在 `media/avenue.mp4`。先按素材修改[示例](../../examples/paper.json)的取段。示例取 1.85–3.85 秒，另加两秒撕纸开场。想沿新画面描边时，先运行第一行，打开本地页面，拖动天际线和前景左右边界的圆点。把复制的对象填入 `paper.cuts`，再运行第二行。

```bash
python3 skills/edit-video/scripts/edit.py pick examples/paper.json --output paper-cuts.html
python3 skills/edit-video/scripts/edit.py preview examples/paper.json --work work-paper
```

进场顺序和拍点分别用 `paper.order` 和 `paper.beats` 调整。选区页面内含原始画面，请勿分享。

## 开屏快闪

`flash` · [参数说明](../../skills/edit-video/references/timeline.md#d04-开屏快闪)

按[示例配置](../../examples/flash.json)，把自备封面 `cover.jpg`、按顺序命名的 `01.jpg` 至 `25.jpg` 和至少 4.4 秒的 `beach.mp4` 放进 `examples/media/`。内置手绘「旅行 Vlog」字标。把 `axis` 改成 `x` 可向左右展开；想放慢时，减少照片并调大 `step`。样片另配拟音，示例默认在卡片铺满后播放你的视频原声。

```bash
python3 skills/edit-video/scripts/edit.py preview examples/flash.json --work work-flash
```

[← 全部分类](../../README.md#样片预览) · [素材与声音来源](../../examples/CREDITS.md)
