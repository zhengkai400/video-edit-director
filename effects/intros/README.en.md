[← All categories](../../README.en.md#sample-gallery) · [简体中文](README.md) · **English**

# Intros

Reveal one shot with handwriting, fog or torn paper. Use Flash reveal to lead from a photo sequence into live footage. **Peaks to Coast contains rapid cuts.**

Click a preview to play the MP4, or a technique name to jump to its instructions.

<table>
<tr>
<td width="240" align="center" valign="top">
<strong><a href="#doodle-reveal">Doodle reveal</a></strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/departure.mp4"><img src="../../docs/departure.gif" width="240" height="180" alt="Handwritten strokes reveal a road winding toward snowy mountains."></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/departure.mp4">Departure</a> · <a href="../../examples/doodle.json">Config</a>
</td>
<td width="240" align="center" valign="top">
<strong><a href="#fog-wipe">Fog wipe</a></strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/mist.mp4"><img src="../../docs/mist.gif" width="240" height="180" alt="Moving footage shows through the words Daily Vlog. A wipe reveals a dancer in a field of flowers."></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/mist.mp4">Daily Vlog</a> · <a href="../../examples/mist.json">Config</a>
</td>
<td width="240" align="center" valign="top">
<strong><a href="#torn-paper-intro">Torn paper intro</a></strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/paper.mp4"><img src="../../docs/paper.gif" width="240" height="180" alt="Four torn scraps form a country road. The white edges disappear as the camera moves into the trees."></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/paper.mp4">Country Road</a> · <a href="../../examples/paper.json">Config</a>
</td>
</tr>
<tr>
<td width="240" align="center" valign="top">
<strong><a href="#flash-reveal">Flash reveal</a></strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/flash.mp4"><img src="../../docs/flash.gif" width="240" height="180" alt="A travel poster opens onto a photo montage. A rotating card fills the screen with moving waves."></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/flash.mp4">Peaks to Coast</a> · <a href="../../examples/flash.json">Config</a>
</td>
</tr>
</table>

Run the commands from the repository root. For setup, see [Quick start](../../README.en.md#quick-start).

## Doodle reveal

`doodle` · [Settings](../../skills/edit-video/references/timeline.en.md)

Save a landscape clip at least four seconds long as `media/travel.mp4`, then run:

```bash
python3 skills/edit-video/scripts/edit.py preview examples/doodle.json --work work-trip
```

In `work-trip/` you'll find:

- `preview.mp4` — check that the title is legible, the crop keeps the subject in frame and the sound carries through the cuts.
- `overlay.mov` — place the transparent doodle layer above the video in your editor using normal blending. No background, sound or keying needed.
- `review.json` — source dimensions, selected ranges, planned duration, version and file checksums.

## Fog wipe

`mist` · [Settings](../../skills/edit-video/references/timeline.en.md#d02-fog-wipe)

Save your video as `media/meadow.mp4`. Change the title and cut points in [mist.json](../../examples/mist.json). The example uses 12.9–16.9 seconds. For a shorter clip, choose another four-second range, such as 0–4.

```bash
python3 skills/edit-video/scripts/edit.py preview examples/mist.json --work work-mist
```

The footage plays inside the letters from the start. The wipe moves left to right. The glass layer uses the first frame of the selected shot, so align the MOV with that frame. Regenerate it when you change the source, in point or crop.

## Torn paper intro

`paper` · [Settings](../../skills/edit-video/references/timeline.en.md#d03-torn-paper-intro)

Use your own footage as `media/avenue.mp4`. The [example](../../examples/paper.json) takes seconds 1.85–3.85 and adds a two-second paper intro. Adjust the range first. To trace a different scene, run the first command, open the local page, then paste the copied object into `paper.cuts` before previewing.

```bash
python3 skills/edit-video/scripts/edit.py pick examples/paper.json --output paper-cuts.html
python3 skills/edit-video/scripts/edit.py preview examples/paper.json --work work-paper
```

Drag points along the skyline and the left and right edges of the foreground. Change `paper.order` or `paper.beats` to set the sequence and cue times. The page embeds your frame. Keep it private.

## Flash reveal

`flash` · [Settings](../../skills/edit-video/references/timeline.en.md#d04-flash-reveal)

Supply your own cover, 25 photos in playback order and a video. Paths in [flash.json](../../examples/flash.json) are relative to the JSON: put `cover.jpg`, `01.jpg` through `25.jpg`, and `beach.mp4` (at least 4.4 s) in `examples/media/`. The handwritten “旅行 Vlog” title is included. Set `axis` to `x` to open sideways. Change `step` and the photo count together for slower cuts. The sample uses custom sound effects; the example keeps your own video audio when the card fills the screen.

```bash
python3 skills/edit-video/scripts/edit.py preview examples/flash.json --work work-flash
```

[← All categories](../../README.en.md#sample-gallery) · [Media credits](../../examples/CREDITS.en.md)
