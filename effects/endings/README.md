[← 全部分类](../../README.md#样片预览) · **简体中文** · [English](README.en.md)

# 片尾特效

上下黑幕合拢后，原片仍在字里播放。预览和音效都对齐最后四秒，不改动前面的镜头。

点动图或片名播放 MP4，点效果名跳到用法。

<table>
<tr>
<td width="240" align="center" valign="top">
<strong><a href="#电影感闭幕">电影感闭幕</a></strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/curtain.mp4"><img src="../../docs/curtain.gif" width="240" height="180" alt="上下黑幕合拢，海浪仍在「后会有期」和英文副标题的笔画里流动。"></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/curtain.mp4">后会有期</a> · <a href="../../examples/curtain.json">配置</a>
</td>
</tr>
</table>

以下命令都从仓库根目录运行。首次使用请先看[直接试用](../../README.md#直接试用)。

## 电影感闭幕

`curtain` · [参数说明](../../skills/edit-video/references/timeline.md#e01-电影感闭幕)

末镜头至少四秒。[示例配置](../../examples/curtain.json)读取 `examples/media/shore.mp4` 的 0–4 秒。换成自己的视频时，将出点设在希望结束的位置。**只预览时间线最后四秒**，全片导出时黑幕和可选音效也只落在末尾。[调整片名、副标题和合幕时间](../../skills/edit-video/references/timeline.md#e01-电影感闭幕)。

```bash
python3 skills/edit-video/scripts/edit.py preview examples/curtain.json --work work-curtain
```

[← 全部分类](../../README.md#样片预览) · [素材与声音来源](../../examples/CREDITS.md)
