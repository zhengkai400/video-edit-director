[← 全部分类](../../README.md#样片预览) · **简体中文** · [English](README.en.md)

# 视觉特效

让人物或物体越过画框，需要逐帧跟随的遮罩。做人物介绍卡，只需抠出定格的那一帧。

点动图或片名播放 MP4，点效果名跳到用法。

<table>
<tr>
<td width="240" align="center" valign="top">
<strong><a href="#裸眼-3d-出框">裸眼 3D 出框</a></strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/popout.mp4"><img src="../../docs/popout.gif" width="240" height="180" alt="舞者在花田转身，抬手越过黑边，遮住身后的花舞二字。"></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/popout.mp4">花舞</a> · <a href="../../examples/popout.json">配置</a>
</td>
<td width="240" align="center" valign="top">
<strong><a href="#人物定格出场">人物定格出场</a></strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/freeze.mp4"><img src="../../docs/freeze.gif" width="240" height="180" alt="花艺师从玫瑰前抬眼，人物定格描白边，蓝色笔刷带出姓名和介绍。"></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/freeze.mp4">夏棠</a> · <a href="../../examples/freeze.json">配置</a>
</td>
</tr>
</table>

以下命令都从仓库根目录运行。首次使用请先看[直接试用](../../README.md#直接试用)。

## 裸眼 3D 出框

`popout` · [参数说明](../../skills/edit-video/references/timeline.md#v01-裸眼-3d-出框)

适合抬手、转身或物体越过画框的镜头。在[示例配置](../../examples/popout.json)中替换第一段视频及其四秒黑底白前景遮罩。示例读取 `examples/media/flowers.mp4` 的 12.9–16.9 秒，以及从 0 秒开始、30 fps 共 120 帧的 `examples/media/person.mkv`。遮罩要匹配取景和入点。[遮罩说明](../../skills/edit-video/references/timeline.md#v01-裸眼-3d-出框)提供可选的 macOS 本地人像初抠命令，其他平台可直接使用自备遮罩。请放大检查发丝和指尖。

```bash
python3 skills/edit-video/scripts/edit.py preview examples/popout.json --work work-popout
```

## 人物定格出场

`freeze` · [参数说明](../../skills/edit-video/references/timeline.md#v02-人物定格出场)

[示例](../../examples/freeze.json)取两秒实拍，在人物抬眼时定格，再插入两秒介绍卡。先按[定格与遮罩](../../skills/edit-video/references/timeline.md#v02-人物定格出场)提取对应帧，准备单张灰度 PNG。替换虚构角色名和两行介绍。试片停在卡片上，全片若有后续内容则从下一帧接回原画原声。

```bash
python3 skills/edit-video/scripts/edit.py preview examples/freeze.json --work work-freeze
```

[← 全部分类](../../README.md#样片预览) · [素材与声音来源](../../examples/CREDITS.md)
