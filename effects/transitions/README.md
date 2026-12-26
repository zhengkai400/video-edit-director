[← 全部分类](../../README.md#样片预览) · **简体中文** · [English](README.en.md)

# 转场特效

把一段画面收进片名，选画面破碎。要从字里穿到另一个镜头，选文字穿梭。

点动图或片名播放 MP4，点效果名跳到用法。

<table>
<tr>
<td width="240" align="center" valign="top">
<strong><a href="#画面破碎">画面破碎</a></strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/shatter.mp4"><img src="../../docs/shatter.gif" width="240" height="180" alt="海浪画面从左向右碎开，浪花继续在 WILD TIDE 字形中流动"></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/shatter.mp4">WILD TIDE</a> · <a href="../../examples/shatter.json">配置</a>
</td>
<td width="240" align="center" valign="top">
<strong><a href="#文字穿梭转场">文字穿梭转场</a></strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/portal.mp4"><img src="../../docs/portal.gif" width="240" height="180" alt="青蓝海湾上，海上落日透过 TRAVEL VLOG 的笔画播放，穿过字母 L 后落日铺满画面。"></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/portal.mp4">TRAVEL VLOG</a> · <a href="../../examples/portal.json">配置</a>
</td>
</tr>
</table>

以下命令都从仓库根目录运行。首次使用请先看[直接试用](../../README.md#直接试用)。

## 画面破碎

`shatter` · [参数说明](../../skills/edit-video/references/timeline.md#t01-画面破碎)

把一段至少七秒的横屏视频放在 `media/surf.mp4`。编辑 [示例配置](../../examples/shatter.json) 中的 `title`、`in`、`out`，再运行：

```bash
python3 skills/edit-video/scripts/edit.py preview examples/shatter.json --work work-shatter
```

预览目录中的 `overlay.mov` 只有黑色遮罩和透明通道，可叠到其他镜头上。用亮度较高、细节仍在移动的画面填字，避免字形落在暗处。效果从时间线开头生效。只想处理结尾时，请单独截取片尾四秒。

## 文字穿梭转场

`portal` · [参数说明](../../skills/edit-video/references/timeline.md#t02-文字穿梭转场)

选冷暖或明暗反差明显的两段视频，分别放在 `media/bay.mp4` 和 `media/sunset.mp4`。在 [示例配置](../../examples/portal.json) 中填写短片名，第一段取整整四秒（示例取 7–11 秒），第二段至少四秒。两段同时起播。

```bash
python3 skills/edit-video/scripts/edit.py preview examples/portal.json --work work-portal
```

检查字内的第二段画面是否从头就在动。导出总长等于第二段所取时长，不是两段相加。透明 MOV 含第一段画面，字形位置可透出下方的第二段。

[← 全部分类](../../README.md#样片预览) · [素材与声音来源](../../examples/CREDITS.md)
