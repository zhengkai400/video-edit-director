[← All categories](../../README.en.md#sample-gallery) · [简体中文](README.md) · **English**

# Image adjustments

Grade the entire image or pixelate only the region you select. Track a face, an object or a small detail, not just license plates. **The kettle demo is silent.**

Click a preview to play the MP4, or a technique name to jump to its instructions.

<table>
<tr>
<td width="240" align="center" valign="top">
<strong><a href="#multiply-grading">Multiply grading</a></strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/golden-wake.mp4"><img src="../../docs/golden-wake.gif" width="240" height="180" alt="The same boat on a lake, with the original on the left and the golden grade on the right."></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/golden-wake.mp4">Golden Wake</a> · <a href="../../examples/multiply.json">Config</a>
</td>
<td width="240" align="center" valign="top">
<strong><a href="#tracking-mosaic">Tracking mosaic</a></strong><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/mosaic.mp4"><img src="../../docs/mosaic.gif" width="240" height="180" alt="Pixelation follows the kettle lid as the kettle moves across the shot."></a><br>
<a href="https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/mosaic.mp4">Kettle Lid</a> · <a href="../../examples/mosaic.json">Config</a>
</td>
</tr>
</table>

Run the commands from the repository root. For setup, see [Quick start](../../README.en.md#quick-start).

## Multiply grading

`multiply` · [Settings](../../skills/edit-video/references/timeline.en.md#g01-multiply-grading)

Use at least four seconds of SDR BT.709 footage. These commands start at the beginning and default to `natural` at strength 0.75. For the look in *Golden Wake*, set `"look": "golden"` and `"strength": 0.95` at the top level of the JSON before previewing.

```bash
python3 skills/edit-video/scripts/edit.py init look.json media/travel.mp4 --style multiply
python3 skills/edit-video/scripts/edit.py preview look.json --work work-look
```

Compare the original on the left with the graded frame on the right in `work-look/comparison.mp4`, then inspect the full frame in `work-look/preview.mp4`. Reduce the strength if the shot is already dark. The final export contains only the graded image, without the split screen or labels.

## Tracking mosaic

`mosaic` · [Settings](../../skills/edit-video/references/timeline.en.md#m01-tracking-mosaic)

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

Check every frame. [Correct the box at a specific frame](../../skills/edit-video/references/timeline.en.md#m01-tracking-mosaic) if the tracker drifts. The [kettle lid](../../examples/mosaic.json) is just an example. Select a new region for each new clip. Tracking is not a guarantee of privacy. The CSV records the mask coordinates for every frame.

[← All categories](../../README.en.md#sample-gallery) · [Media credits](../../examples/CREDITS.en.md)
