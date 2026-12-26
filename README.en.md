[简体中文](README.md) · **English**

![Video Edit Director — preview the edit before exporting the full video](docs/cover.svg)

# Video Edit Director

Use the Codex skill or the command line to edit video locally. Review a short preview before exporting the full cut. No API key required.

**[Browse by category](#sample-gallery) · [Quick start](#quick-start) · [Install the skill](#install-the-skill) · [Add a technique](docs/add-technique.en.md)**

<a name="editing-techniques"></a>

## Sample gallery

Choose a category to watch full clips and find settings and commands.

<table>
<tr>
<td width="240" align="center" valign="top">
<strong><a href="effects/intros/README.en.md">Intros</a></strong><br>
<a href="effects/intros/README.en.md"><img src="docs/departure.gif" width="240" height="180" alt="Intros · Doodle reveal"></a><br>
<sub>Doodles, fog, paper and photos</sub><br>
<a href="effects/intros/README.en.md">View more →</a>
</td>
<td width="240" align="center" valign="top">
<strong><a href="effects/transitions/README.en.md">Transitions</a></strong><br>
<a href="effects/transitions/README.en.md"><img src="docs/portal.gif" width="240" height="180" alt="Transitions · Text fly-through"></a><br>
<sub>Shatter and text fly-through</sub><br>
<a href="effects/transitions/README.en.md">View more →</a>
</td>
<td width="240" align="center" valign="top">
<strong><a href="effects/visual/README.en.md">Visual effects</a></strong><br>
<a href="effects/visual/README.en.md"><img src="docs/popout.gif" width="240" height="180" alt="Visual effects · Pop-out effect"></a><br>
<sub>Pop-out and freeze-frame</sub><br>
<a href="effects/visual/README.en.md">View more →</a>
</td>
</tr>
<tr>
<td width="240" align="center" valign="top">
<strong><a href="effects/adjustments/README.en.md">Image adjustments</a></strong><br>
<a href="effects/adjustments/README.en.md"><img src="docs/golden-wake.gif" width="240" height="180" alt="Image adjustments · Multiply grading"></a><br>
<sub>Grading and tracking mosaic</sub><br>
<a href="effects/adjustments/README.en.md">View more →</a>
</td>
<td width="240" align="center" valign="top">
<strong><a href="effects/endings/README.en.md">Endings</a></strong><br>
<a href="effects/endings/README.en.md"><img src="docs/curtain.gif" width="240" height="180" alt="Endings · Cinematic curtain"></a><br>
<sub>Cinematic curtain</sub><br>
<a href="effects/endings/README.en.md">View more →</a>
</td>
</tr>
</table>

[Media credits](examples/CREDITS.en.md)

## Quick start

Install Python 3.9+, FFmpeg with `libx264`, `aac` and `prores_ks`, and ffprobe. From the repository root, run:

```bash
python3 -m pip install -r skills/edit-video/requirements.txt
python3 skills/edit-video/scripts/edit.py doctor
python3 skills/edit-video/scripts/edit.py styles
python3 skills/edit-video/scripts/edit.py preview examples/first-run.json --work work-demo
```

Open **work-demo/preview.mp4**. This test cuts the included *Departure* clip into two shots and rejoins them in order. Check the cut and audio. You don't need your own footage for this step. Some terminal messages are in Chinese.

Previews use the first four seconds by default, the first five for Flash reveal and the last four for Cinematic curtain. Output: 1920×1080 landscape or 1080×1920 portrait at 30 fps. Check the crop and sound in the preview.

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

> Use $edit-video to add the fog wipe to my flower field clip. Title it Daily Vlog, keep the original audio and show me four seconds first.

> Use $edit-video to pixelate the moving kettle lid, not the whole kettle. Preview four seconds. If tracking fails, stop and tell me which frame needs correction.

> Use $edit-video to cut my two travel clips. Take seconds 2–7 from the first and 0–3 from the second. Use landscape, the doodle reveal and the title On the Road. Keep the location sound and show me four seconds first.

> Use $edit-video to cut two interviews together in portrait. Keep the audio from the first clip and mute the second. Tell me first if the crop would cut off a face.

> Use $edit-video to try multiply grading on my lake footage with the golden look at 0.95 strength. Keep the audio. Show me the same frame before and after, then a four-second side-by-side preview.

## Add a technique

Share a short reference you have permission to share. Describe the timing, where the transition starts and ends, and which part of the shot must stay visible. Add new techniques to their category with a sample configuration, test clip and review criteria. See the [contributor guide](docs/add-technique.en.md).

The project structure was inspired by [Stickman Video Director](https://github.com/doorlessai/stickman-video-director). This independent project edits existing footage and does not use that project's animation engine.

[MIT license for code](LICENSE) · [Separate credits and terms for sample media](examples/CREDITS.en.md)
