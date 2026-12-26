[← All categories](../../README.en.md#sample-gallery) · [简体中文](README.md) · **English**

# Transitions

Use Shatter title to end a single shot inside the lettering. Use Text fly-through to move between two shots.

Click a preview to play the MP4, or a technique name to jump to its instructions.

<table>
<tr>
<td width="240" align="center" valign="top">
<strong><a href="#shatter-title">Shatter title</a></strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/shatter.mp4"><img src="../../docs/shatter.gif" width="240" height="180" alt="The image breaks apart from left to right. Waves keep moving inside the letters of WILD TIDE."></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/shatter.mp4">WILD TIDE</a> · <a href="../../examples/shatter.json">Config</a>
</td>
<td width="240" align="center" valign="top">
<strong><a href="#text-fly-through">Text fly-through</a></strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/portal.mp4"><img src="../../docs/portal.gif" width="240" height="180" alt="A sunset moves inside TRAVEL VLOG over a blue bay. The letters grow until the sunset fills the screen."></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/portal.mp4">TRAVEL VLOG</a> · <a href="../../examples/portal.json">Config</a>
</td>
</tr>
</table>

Run the commands from the repository root. For setup, see [Quick start](../../README.en.md#quick-start).

## Shatter title

`shatter` · [Settings](../../skills/edit-video/references/timeline.en.md#t01-shatter-title)

Save a landscape clip at least seven seconds long as `media/surf.mp4`. Edit `title`, `in` and `out` in [shatter.json](../../examples/shatter.json).

```bash
python3 skills/edit-video/scripts/edit.py preview examples/shatter.json --work work-shatter
```

Choose a bright, moving subject behind the letters. The MOV contains only a black mask with transparency, so you can reuse it over other footage. The effect starts at the beginning of the timeline. To use it as an outro, process the last four seconds separately.

## Text fly-through

`portal` · [Settings](../../skills/edit-video/references/timeline.en.md#t02-text-fly-through)

Choose two clips with contrasting colors. Put them at `media/bay.mp4` and `media/sunset.mp4`. In [portal.json](../../examples/portal.json), set a short title and select exactly four seconds of the first clip (the example uses 7–11 seconds) and at least four seconds of the second clip. Both start together.

```bash
python3 skills/edit-video/scripts/edit.py preview examples/portal.json --work work-portal
```

Check that the second shot moves inside the title from the first frame. The export lasts as long as the selected part of shot two, not the sum of both clips. The MOV contains the first shot, with a transparent opening for the second.

[← All categories](../../README.en.md#sample-gallery) · [Media credits](../../examples/CREDITS.en.md)
