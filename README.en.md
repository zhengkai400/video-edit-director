[简体中文](README.md) · **English**

![Video Edit Director — preview the edit before exporting the full video](docs/cover.svg)

# Video Edit Director

Cut your own footage, preview the **first four seconds** (the first five for D04 or the last four for E01), then decide whether to export the full video. Use it as a Codex skill or run the Python commands directly. Rendering stays on your machine and needs no API key.

**[Sample gallery](#sample-gallery) · [Quick start](#quick-start) · [Install the skill](#install-the-skill) · [Add a technique](docs/add-technique.en.md)**

## Sample gallery

Click a preview or title to watch the MP4. **D04 contains rapid photo cuts.** **Config** opens its JSON settings. The kettle clip is silent. All other MP4s include sound. [Footage and sound credits](examples/CREDITS.en.md)

<table>
<tr>
<td width="240" align="center" valign="top">
<strong>D01 · Doodle reveal</strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/departure.mp4"><img src="docs/departure.gif" width="240" height="180" alt="Handwritten strokes reveal a road winding toward snowy mountains."></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/departure.mp4">Departure</a> · <a href="examples/doodle.json">Config</a>
</td>
<td width="240" align="center" valign="top">
<strong>G01 · Multiply grading</strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/golden-wake.mp4"><img src="docs/golden-wake.gif" width="240" height="180" alt="The same boat on a lake, with the original on the left and the golden grade on the right."></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/golden-wake.mp4">Golden Wake</a> · <a href="examples/multiply.json">Config</a>
</td>
<td width="240" align="center" valign="top">
<strong>M01 · Tracking mosaic</strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/mosaic.mp4"><img src="docs/mosaic.gif" width="240" height="180" alt="Pixelation follows the kettle lid as the kettle moves across the shot."></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/mosaic.mp4">Kettle Lid</a> · <a href="examples/mosaic.json">Config</a>
</td>
</tr>
<tr>
<td width="240" align="center" valign="top">
<strong>T01 · Shatter title</strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/shatter.mp4"><img src="docs/shatter.gif" width="240" height="180" alt="The image breaks apart from left to right. Waves keep moving inside the letters of WILD TIDE."></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/shatter.mp4">WILD TIDE</a> · <a href="examples/shatter.json">Config</a>
</td>
<td width="240" align="center" valign="top">
<strong>D02 · Fog wipe</strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/mist.mp4"><img src="docs/mist.gif" width="240" height="180" alt="Moving footage shows through the words Daily Vlog. A wipe reveals a dancer in a field of flowers."></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/mist.mp4">Daily Vlog</a> · <a href="examples/mist.json">Config</a>
</td>
<td width="240" align="center" valign="top">
<strong>T02 · Text fly-through</strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/portal.mp4"><img src="docs/portal.gif" width="240" height="180" alt="A sunset moves inside TRAVEL VLOG over a blue bay. The letters grow until the sunset fills the screen."></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/portal.mp4">TRAVEL VLOG</a> · <a href="examples/portal.json">Config</a>
</td>
</tr>
<tr>
<td width="240" align="center" valign="top">
<strong>D03 · Torn paper intro</strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/paper.mp4"><img src="docs/paper.gif" width="240" height="180" alt="Four torn scraps form a country road. The white edges disappear as the camera moves into the trees."></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/paper.mp4">Country Road</a> · <a href="examples/paper.json">Config</a>
</td>
<td width="240" align="center" valign="top">
<strong>D04 · Flash reveal</strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/flash.mp4"><img src="docs/flash.gif" width="240" height="180" alt="A travel poster opens onto a photo montage. A rotating card fills the screen with moving waves."></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/flash.mp4">Peaks to Coast</a> · <a href="examples/flash.json">Config</a>
</td>
<td width="240" align="center" valign="top">
<strong>V01 · Pop-out effect</strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/popout.mp4"><img src="docs/popout.gif" width="240" height="180" alt="The dancer reaches over a white brush title and breaks through the top edge."></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/popout.mp4">Wildflower Dance</a> · <a href="examples/popout.json">Config</a>
</td>
</tr>
<tr>
<td width="240" align="center" valign="top">
<strong>V02 · Freeze-frame profile</strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/freeze.mp4"><img src="docs/freeze.gif" width="240" height="180" alt="A florist looks up. Her outlined portrait freezes beside a painted name card."></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/freeze.mp4">Xia Tang</a> · <a href="examples/freeze.json">Config</a>
</td>
<td width="240" align="center" valign="top">
<strong>E01 · Cinematic curtain</strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/curtain.mp4"><img src="docs/curtain.gif" width="240" height="180" alt="Black panels meet in the middle. The surf keeps moving inside the farewell lettering."></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/curtain.mp4">Until We Meet Again</a> · <a href="examples/curtain.json">Config</a>
</td>
</tr>
</table>

## Editing techniques

| ID and style | What it does | Preview files |
| --- | --- | --- |
| **D01** `doodle` | Handwritten strokes spell 出发 (“Departure”), reveal the shot, then give way to your title. | MP4 and a transparent ProRes 4444 MOV · [Config](examples/doodle.json) |
| **G01** `multiply` | Choose a natural or warm golden grade for flat outdoor footage. Compare identical frames: original on the left, graded on the right. | Graded MP4 and a side-by-side MP4 · [Color settings](skills/edit-video/references/timeline.en.md#g01-multiply-grading) |
| **M01** `mosaic` | Select a moving object or a detail such as a label. The pixelated area tracks its position and size. | MP4 and per-frame mask coordinates in CSV · [Selection and corrections](skills/edit-video/references/timeline.en.md#m01-tracking-mosaic) |
| **T01** `shatter` | The image breaks apart from left to right, leaving moving footage inside the title on black. | MP4 and a transparent MOV · [Config](examples/shatter.json) · [Timing](skills/edit-video/references/timeline.en.md#t01-shatter-title) |
| **D02** `mist` | See the scene through letters on fogged glass, then watch the glass wipe clear. | MP4 and a transparent MOV specific to this shot · [Config](examples/mist.json) · [Settings](skills/edit-video/references/timeline.en.md#d02-fog-wipe) |
| **T02** `portal` | The next shot plays inside the title. Fly through a stroke to enter the new scene. | MP4 and the first shot with alpha · [Config](examples/portal.json) · [Timing](skills/edit-video/references/timeline.en.md#t02-text-fly-through) |
| **D03** `paper` | Assemble the first frame from four torn pieces, then play the shot from its in point. | MP4 and transparent MOV · [Config](examples/paper.json) · [Cuts and timing](skills/edit-video/references/timeline.en.md#d03-torn-paper-intro) |
| **D04** `flash` | Split a poster, flip through photos and fly through a rotating card into live video. | 5 s MP4 + MOV · [Config](examples/flash.json) · [Timing](skills/edit-video/references/timeline.en.md#d04-flash-reveal) |
| **V01** `popout` | A moving foreground crosses the letterbox bars and hides the title behind it. | MP4 + MOV · [Config](examples/popout.json) · [Matte and framing](skills/edit-video/references/timeline.en.md#v01-pop-out-effect) |
| **V02** `freeze` | Pause a live shot for an outlined cast card, then resume from the next frame. | MP4 + MOV · [Config](examples/freeze.json) · [Still matte and timing](skills/edit-video/references/timeline.en.md#v02-freeze-frame-profile) |
| **E01** `curtain` | Close from top and bottom, leaving live footage inside the lettering. | MP4 + alpha MOV · [Config](examples/curtain.json) · [End timing](skills/edit-video/references/timeline.en.md#e01-cinematic-curtain) |

Output is 1920×1080 landscape or 1080×1920 portrait at 30 fps, with a centered crop by default. You can add a local sound effect. The small GIFs are cropped and silent. Open the MP4 for the full frame and audio. The editor does not automatically identify objects, find highlights or transcribe speech.

## Quick start

Install Python 3.9+, FFmpeg with `libx264`, `aac` and `prores_ks`, and ffprobe. From the repository root, run:

```bash
python3 -m pip install -r skills/edit-video/requirements.txt
python3 skills/edit-video/scripts/edit.py doctor
python3 skills/edit-video/scripts/edit.py styles
python3 skills/edit-video/scripts/edit.py preview examples/first-run.json --work work-demo
```

Open **work-demo/preview.mp4**. This test cuts the included *Departure* clip into two shots and rejoins them in order. Check the cut and audio. You don't need your own footage for this step. Some terminal messages are in Chinese.

### Doodle reveal

Save a landscape clip at least four seconds long as `media/travel.mp4`, then run:

```bash
python3 skills/edit-video/scripts/edit.py preview examples/doodle.json --work work-trip
```

In `work-trip/` you'll find:

- `preview.mp4` — check that the title is legible, the crop keeps the subject in frame and the sound carries through the cuts.
- `overlay.mov` — place the transparent doodle layer above the video in your editor using normal blending. No background, sound or keying needed.
- `review.json` — source dimensions, selected ranges, planned duration, version and file checksums.

### Fog wipe

Save your video as `media/meadow.mp4`. Change the title and cut points in [mist.json](examples/mist.json). The example uses 12.9–16.9 seconds. For a shorter clip, choose another four-second range, such as 0–4.

```bash
python3 skills/edit-video/scripts/edit.py preview examples/mist.json --work work-mist
```

The footage plays inside the letters from the start. The wipe moves left to right. The glass layer uses the first frame of the selected shot, so align the MOV with that frame. Regenerate it when you change the source, in point or crop.

### Shatter title

Save a landscape clip at least seven seconds long as `media/surf.mp4`. Edit `title`, `in` and `out` in [shatter.json](examples/shatter.json).

```bash
python3 skills/edit-video/scripts/edit.py preview examples/shatter.json --work work-shatter
```

Choose a bright, moving subject behind the letters. The MOV contains only a black mask with transparency, so you can reuse it over other footage. The effect starts at the beginning of the timeline. To use it as an outro, process the last four seconds separately.

### Text fly-through

Choose two clips with contrasting colors. Put them at `media/bay.mp4` and `media/sunset.mp4`. In [portal.json](examples/portal.json), set a short title and select exactly four seconds of the first clip (the example uses 7–11 seconds) and at least four seconds of the second clip. Both start together.

```bash
python3 skills/edit-video/scripts/edit.py preview examples/portal.json --work work-portal
```

Check that the second shot moves inside the title from the first frame. The export lasts as long as the selected part of shot two, not the sum of both clips. The MOV contains the first shot, with a transparent opening for the second.

### Torn paper intro

Use your own footage as `media/avenue.mp4`. The [example](examples/paper.json) takes seconds 1.85–3.85 and adds a two-second paper intro. Adjust the range first. To trace a different scene, run the first command, open the local page, then paste the copied object into `paper.cuts` before previewing.

```bash
python3 skills/edit-video/scripts/edit.py pick examples/paper.json --output paper-cuts.html
python3 skills/edit-video/scripts/edit.py preview examples/paper.json --work work-paper
```

Drag points along the skyline and the left and right edges of the foreground. Change `paper.order` or `paper.beats` to set the sequence and cue times. The page embeds your frame. Keep it private.

### Flash reveal

Supply your own cover, 25 photos in playback order and a video. Paths in [flash.json](examples/flash.json) are relative to the JSON: put `cover.jpg`, `01.jpg` through `25.jpg`, and `beach.mp4` (at least 4.4 s) in `examples/media/`. The handwritten “旅行 Vlog” title is included. Set `axis` to `x` to open sideways. Change `step` and the photo count together for slower cuts. The sample uses custom sound effects; the example keeps your own video audio when the card fills the screen.

```bash
python3 skills/edit-video/scripts/edit.py preview examples/flash.json --work work-flash
```

### Pop-out effect

Start with a shot of a person raising a hand or an object crossing the frame. Use a matching white-on-black matte for the first four seconds of the chosen edit. [Matte guide](skills/edit-video/references/timeline.en.md#v01-pop-out-effect) includes an optional local person-mask tool for macOS. Other platforms can supply a matte directly. The [example](examples/popout.json) expects `examples/media/flowers.mp4` (12.9–16.9 s) and `examples/media/person.mkv` (120 frames at 30 fps starting at zero). The mask must follow the same crop and timing. Review hair and fingers at full size.

```bash
python3 skills/edit-video/scripts/edit.py preview examples/popout.json --work work-popout
```

### Freeze-frame profile

The [example](examples/freeze.json) freezes the last frame of a two-second shot, then holds a two-second cast card. Set the in point and prepare an aligned grayscale PNG using the [step-by-step guide](skills/edit-video/references/timeline.en.md#v02-freeze-frame-profile). Replace the fictional name and two lines of copy with your own. The preview ends on the card; a longer edit resumes with the next frame and its original sound.

```bash
python3 skills/edit-video/scripts/edit.py preview examples/freeze.json --work work-freeze
```

### Cinematic curtain

Use a final shot of at least four seconds. The [example](examples/curtain.json) reads `examples/media/shore.mp4` from 0 to 4 s. Set the out point to the end of your chosen shot. E01 previews **only the final four seconds**, not the opening. The curtain and optional audio cue end with your film. [Adjust the title, subtitle and timing](skills/edit-video/references/timeline.en.md#e01-cinematic-curtain).

```bash
python3 skills/edit-video/scripts/edit.py preview examples/curtain.json --work work-curtain
```

### Color grading

Use at least four seconds of SDR BT.709 footage. These commands start at the beginning and default to `natural` at strength 0.75. For the look in *Golden Wake*, set `"look": "golden"` and `"strength": 0.95` at the top level of the JSON before previewing.

```bash
python3 skills/edit-video/scripts/edit.py init look.json media/travel.mp4 --style multiply
python3 skills/edit-video/scripts/edit.py preview look.json --work work-look
```

Compare both sides in `work-look/comparison.mp4`, then inspect the full frame in `work-look/preview.mp4`. Reduce the strength if the shot is already dark. The final export contains only the graded image, without the split screen or labels.

### Track and pixelate a moving object

Run the first two commands. Adjust the cut points and framing in the JSON, then run the third command.

```bash
python3 -m pip install -r skills/edit-video/requirements-mosaic.txt
python3 skills/edit-video/scripts/edit.py init mask.json media/travel.mp4 --style mosaic
python3 skills/edit-video/scripts/edit.py pick mask.json --shot 1 --output pick.html
```

Open `pick.html` locally in a browser. Drag a box around the target and copy the resulting array into the first shot's `targets`. **Do not share the page. It contains an unmasked frame.**

```bash
python3 skills/edit-video/scripts/edit.py preview mask.json --work work-mask
```

Check every frame. [Correct the box at a specific frame](skills/edit-video/references/timeline.en.md#m01-tracking-mosaic) if the tracker drifts. The [kettle lid](examples/mosaic.json) is just an example. Select a new region for each new clip. Tracking is not a guarantee of privacy.

### Cut multiple clips and export

Create a project, then edit each shot's `in` and `out` in seconds before previewing. See the [timeline reference](skills/edit-video/references/timeline.en.md) for all settings.

```bash
python3 skills/edit-video/scripts/edit.py init trip.json media/road.mp4 media/lake.mp4 --ratio 9:16 --style doodle
python3 skills/edit-video/scripts/edit.py preview trip.json --work work-v1
```

Watch the preview. Only after you approve this version, run:

```bash
python3 skills/edit-video/scripts/edit.py export trip.json --work work-v1 --approved
```

The result is `work-v1/final.mp4`. If you change the settings, inputs, template or rendering code, preview again in a new directory. The editor does not overwrite your originals or publish your videos.

## Install the skill

Clone or download this repository. Copy the entire [skills/edit-video](skills/edit-video) folder into your Codex skills directory (usually `~/.codex/skills/`), then run the dependency checks above. Alternatively, ask an assistant that can install local skills:

> Install skills/edit-video from https://github.com/zhengkai400/video-edit-director. Check Python, FFmpeg and ffprobe, then list the available styles. Don't upload my footage.

Try one of these prompts:

> Use $edit-video to add the D02 fog wipe to my flower field clip. Title it Daily Vlog, keep the original audio and show me four seconds first.

> Use $edit-video to pixelate the moving kettle lid, not the whole kettle. Preview four seconds. If tracking fails, stop and tell me which frame needs correction.

> Use $edit-video to cut my two travel clips. Take seconds 2–7 from the first and 0–3 from the second. Use landscape, D01 and the title On the Road. Keep the location sound and show me four seconds first.

> Use $edit-video to cut two interviews together in portrait. Keep the audio from the first clip and mute the second. Tell me first if the crop would cut off a face.

> Use $edit-video to try G01 on my lake footage with the golden look at 0.95 strength. Keep the audio. Show me the same frame before and after, then a four-second side-by-side preview.

## Add a technique

Share a short reference you have permission to share. Describe the timing, where the transition starts and ends, and which part of the shot must stay visible. Each technique gets a stable ID, a sample configuration, a test clip and review criteria. See the [contributor guide](docs/add-technique.en.md).

The project structure was inspired by [Stickman Video Director](https://github.com/doorlessai/stickman-video-director). This independent project edits existing footage and does not use that project's animation engine.

[MIT license for code](LICENSE) · [Separate credits and terms for sample media](examples/CREDITS.en.md)
