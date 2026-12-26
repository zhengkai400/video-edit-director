[← All categories](../../README.en.md#sample-gallery) · [简体中文](README.md) · **English**

# Endings

The picture keeps moving inside the letters after the curtain closes. The preview and optional cue use only the final four seconds.

Click a preview to play the MP4, or a technique name to jump to its instructions.

<table>
<tr>
<td width="240" align="center" valign="top">
<strong><a href="#cinematic-curtain">Cinematic curtain</a></strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/curtain.mp4"><img src="../../docs/curtain.gif" width="240" height="180" alt="Black panels meet in the middle. The surf keeps moving inside the farewell lettering."></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/curtain.mp4">Until We Meet Again</a> · <a href="../../examples/curtain.json">Config</a>
</td>
</tr>
</table>

Run the commands from the repository root. For setup, see [Quick start](../../README.en.md#quick-start).

## Cinematic curtain

`curtain` · [Settings](../../skills/edit-video/references/timeline.en.md#e01-cinematic-curtain)

Use a final shot of at least four seconds. The [example](../../examples/curtain.json) reads `examples/media/shore.mp4` from 0 to 4 s. Set the out point to the end of your chosen shot. E01 previews **only the final four seconds**, not the opening. The curtain and optional audio cue end with your film. [Adjust the title, subtitle and timing](../../skills/edit-video/references/timeline.en.md#e01-cinematic-curtain).

```bash
python3 skills/edit-video/scripts/edit.py preview examples/curtain.json --work work-curtain
```

[← All categories](../../README.en.md#sample-gallery) · [Media credits](../../examples/CREDITS.en.md)
