[← All categories](../../README.en.md#sample-gallery) · [简体中文](README.md) · **English**

# Visual effects

A pop-out needs a moving matte. For a cast introduction, isolate just the frame where the action pauses.

Click a preview to play the MP4, or a technique name to jump to its instructions.

<table>
<tr>
<td width="240" align="center" valign="top">
<strong><a href="#pop-out-effect">Pop-out effect</a></strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/popout.mp4"><img src="../../docs/popout.gif" width="240" height="180" alt="The dancer reaches over a white brush title and breaks through the top edge."></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/popout.mp4">Wildflower Dance</a> · <a href="../../examples/popout.json">Config</a>
</td>
<td width="240" align="center" valign="top">
<strong><a href="#freeze-frame-profile">Freeze-frame profile</a></strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/freeze.mp4"><img src="../../docs/freeze.gif" width="240" height="180" alt="A florist looks up. Her outlined portrait freezes beside a painted name card."></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/freeze.mp4">Xia Tang</a> · <a href="../../examples/freeze.json">Config</a>
</td>
</tr>
</table>

Run the commands from the repository root. For setup, see [Quick start](../../README.en.md#quick-start).

## Pop-out effect

`popout` · [Settings](../../skills/edit-video/references/timeline.en.md#v01-pop-out-effect)

Start with a shot of a person raising a hand or an object crossing the frame. Use a matching white-on-black matte for the first four seconds of the chosen edit. [Matte guide](../../skills/edit-video/references/timeline.en.md#v01-pop-out-effect) includes an optional local person-mask tool for macOS. Other platforms can supply a matte directly. The [example](../../examples/popout.json) expects `examples/media/flowers.mp4` (12.9–16.9 s) and `examples/media/person.mkv` (120 frames at 30 fps starting at zero). The mask must follow the same crop and timing. Review hair and fingers at full size.

```bash
python3 skills/edit-video/scripts/edit.py preview examples/popout.json --work work-popout
```

## Freeze-frame profile

`freeze` · [Settings](../../skills/edit-video/references/timeline.en.md#v02-freeze-frame-profile)

The [example](../../examples/freeze.json) freezes the last frame of a two-second shot, then holds a two-second cast card. Set the in point and prepare an aligned grayscale PNG using the [step-by-step guide](../../skills/edit-video/references/timeline.en.md#v02-freeze-frame-profile). Replace the fictional name and two lines of copy with your own. The preview ends on the card; a longer edit resumes with the next frame and its original sound.

```bash
python3 skills/edit-video/scripts/edit.py preview examples/freeze.json --work work-freeze
```

[← All categories](../../README.en.md#sample-gallery) · [Media credits](../../examples/CREDITS.en.md)
