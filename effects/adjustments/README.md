[← 全部分类](../../README.md#样片预览) · **简体中文** · [English](README.en.md)

# 画面处理

调色作用于整个画面，马赛克只跟随你框选的区域。可以框人脸、物体或局部细节，不限于车牌。**《水壶盖跟踪》为静音实拍。**

点动图或片名播放 MP4，点效果名跳到用法。

<table>
<tr>
<td width="240" align="center" valign="top">
<strong><a href="#正片叠底调色">正片叠底调色</a></strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/golden-wake.mp4"><img src="../../docs/golden-wake.gif" width="240" height="180" alt="金色航迹：左边原片、右边金色调，湖面行船同步对比"></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/golden-wake.mp4">金色航迹</a> · <a href="../../examples/multiply.json">配置</a>
</td>
<td width="240" align="center" valign="top">
<strong><a href="#移动马赛克">移动马赛克</a></strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/mosaic.mp4"><img src="../../docs/mosaic.gif" width="240" height="180" alt="移动马赛克：从左到右移动水壶时，马赛克跟随壶盖"></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/mosaic.mp4">水壶盖跟踪</a> · <a href="../../examples/mosaic.json">配置</a>
</td>
</tr>
</table>

以下命令都从仓库根目录运行。首次使用请先看[直接试用](../../README.md#直接试用)。

## 正片叠底调色

`multiply` · [参数说明](../../skills/edit-video/references/timeline.md#g01-正片叠底)

准备一段至少 4 秒的 SDR BT.709 视频。先创建项目，再预览。默认使用 `natural`，强度为 0.75。想要《金色航迹》的效果，运行第一行后，把 `look.json` 的顶层参数设为 `"look": "golden"` 和 `"strength": 0.95`，再运行第二行。

```bash
python3 skills/edit-video/scripts/edit.py init look.json media/travel.mp4 --style multiply
python3 skills/edit-video/scripts/edit.py preview look.json --work work-look
```

打开 `work-look/comparison.mp4` 看同帧对比（左边原片，右边调色后），再看 `work-look/preview.mp4` 检查整幅画面。已经偏暗的镜头先降低强度；导出时只保留调色画面，不带并排布局或角标。

## 移动马赛克

`mosaic` · [参数说明](../../skills/edit-video/references/timeline.md#m01-移动马赛克)

先运行前两行，在 `mask.json` 中调整取段和构图，再运行第三行。用浏览器打开本地 `pick.html`，在画面上拖框，复制生成的数组，填入第一段的 `targets`。页面含未打码画面，请勿分享。

```bash
python3 -m pip install -r skills/edit-video/requirements-mosaic.txt
python3 skills/edit-video/scripts/edit.py init mask.json media/travel.mp4 --style mosaic
python3 skills/edit-video/scripts/edit.py pick mask.json --shot 1 --output pick.html
```

运行 `python3 skills/edit-video/scripts/edit.py preview mask.json --work work-mask`。逐帧检查，必要时[在指定帧重新框选](../../skills/edit-video/references/timeline.md#m01-移动马赛克)。[示例配置](../../examples/mosaic.json)中的水壶盖只是一个例子，换素材要重新选框。导出的 CSV 记录了每帧的遮罩坐标。分享前请逐帧确认没有漏遮。

[← 全部分类](../../README.md#样片预览) · [素材与声音来源](../../examples/CREDITS.md)
