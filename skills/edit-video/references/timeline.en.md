# Timeline reference

[简体中文](timeline.md) · **English**

Save your project as UTF-8 JSON. Use absolute paths or paths relative to the project JSON, not the current working directory. The editor reads local files only.

```json
{
  "style": "doodle",
  "ratio": "16:9",
  "title": "My Vlog",
  "shots": [
    {"file": "road.mp4", "in": 0.5, "out": 4.5},
    {"file": "lake.mp4", "in": 2, "out": 5, "mute": true}
  ]
}
```

- **Cuts and sound.** Shots play in array order with hard cuts. Set `in` (default: 0) and `out` (default: end of file) in seconds. Fractional times round to the nearest frame at 30 fps. The timeline, including any added intro, must run for at least four seconds (five for D04). The editor keeps the first audio track by default and inserts silence for shots without audio. Use `"mute": true` to silence a shot.
- **Framing.** Set `ratio` to `16:9` (1920×1080) or `9:16` (1080×1920). The default crop is centered. If there is extra width, set `crop_x` per shot from 0 (left) through 0.5 (center) to 1 (right). Both sides of a comparison use the same framing. Check that the crop keeps your subject in view. It does not track the subject, and upscaling adds no detail. Use standard SDR footage; there is no separate HDR grading workflow.
- **Cuts and doodles.** Choose `clean` for cuts and sound only. The `doodle` overlay covers the first four seconds without adding time. The handwritten characters 出发 (“Departure”) appear at 0–1.33 s. Broad strokes follow at 1.46–2.56 s, the mask expands at 2.56–3.49 s, and the title rises at about 3.11 s. The overlay ends at 4 s.
- **Doodle title.** The top-level `title` controls the title at the end of the intro. It defaults to `My Vlog`; set it to `""` to hide it. For Chinese text, specify a compatible font, e.g. `"font": "fonts/your-font.ttf"`. The opening handwriting comes from `assets/strokes.svg`, not `title`. Use one path per stroke, `data-in` and `data-out` in seconds, and explicit absolute M/L/Q/C/Z commands only.
- **Preview.** The preview covers the first four seconds by default, the first five for D04 and only the final four for E01.
- **Sound effects.** Set top-level `"sfx": "pen.wav"` to mix a local effect within the preview window. It starts four seconds before the end for E01 and at time zero for all other styles. D04, V02 and E01 use gain 1.0; other styles use 0.5. Omit it for no extra sound. The editor does not fetch sound effects or songs.
- **Review.** `review.json` records input digests, source dimensions, planned duration and output hashes. If an input file, project JSON, template script or graphic changes, preview again in a new directory. These checks help avoid version mix-ups; they do not verify identity or consent.

## G01 Multiply grading

- Set `"style": "multiply"`. The optional top-level `strength` ranges from 0 (no grade) to 1 (full multiply) and defaults to 0.75. Try `"strength": 0.95` for a stronger look. Cuts, cropping and frame-rate conversion still apply at zero. Strength does not affect volume. The grade applies to the whole timeline, not just the first four seconds.
- The top-level `look` applies only to `multiply`. The default, `natural`, uses a neutral second layer. With `golden`, each channel on that layer combines 20% of the original channel with 80% BT.709 luma. Separate red, green and blue curves give highlights a warm golden tone and shadows a cool blue tone. This is a creative grade, not automatic exposure correction. At higher strengths, check skin tones, shadow detail and gradients on water.
- Use **SDR BT.709 only**. The editor rejects conflicting color primaries, matrix or transfer tags. It treats untagged inputs as BT.709 and cannot reliably detect untagged HDR. For high contrast, backlit portraits or night scenes, try 0.3–0.5 first. Reduce strength further or use `clean` if you lose detail in hands, hair or dark fabric.
- The editor splits the source into two synchronized streams. The second layer enhances luma detail over 5×5 and 13×13 neighborhoods, then applies the selected curves. Both streams convert to full-range 16-bit planar RGB. For each normalized channel the result is `source × (1 − strength + strength × layer)`. The output converts back to limited-range BT.709 YUV 4:2:0. Strength controls this blend and need not match a slider in another editor.
- `preview.mp4` shows the grade alone. `comparison.mp4` shows **before on the left, after on the right** throughout. Each side keeps the same cuts and framing without extra cropping or stretching. Landscape comparisons are 3840×1080; portrait comparisons are 2160×1920. Only the comparison has labels. They fall back to BEFORE / AFTER if no suitable Chinese font is available. Set the top-level `font` to specify a Chinese font. Both previews use the same mix and have separate checksums. The final export shows only the graded video without labels.

## M01 Tracking mosaic

**Select a region first.** You can track a moving kettle lid, a logo on a backpack or a document in someone's hand. The tracker uses texture inside your selection. It does not classify objects or automatically find every face in a video. The mask is rectangular and does not trace contours.

Run these commands from the skill directory:

1. Install the dependencies in `requirements-mosaic.txt` and initialize a project with `--style mosaic`. Use SDR BT.709 footage. Set the in-point and framing for each shot, and choose the project aspect ratio before selecting targets.
2. Run `python3 scripts/edit.py pick mask.json --shot 1 --output pick.html`. Open the offline page and drag a box around each target, including as little background as possible. **The page contains unmasked footage. Do not upload it.** Copy the array into the shot's `targets` field. Select 1–8 targets per shot. Reselect them if the in-point, framing or aspect ratio changes.
3. Run `python3 scripts/edit.py preview mask.json --work work-v1`. Check the MP4 and its matching CSV. The editor stops if targets are missing or it detects unreliable tracking. A successful run does not guarantee coverage. Strong rotation, occlusion, objects leaving the frame, reflections, low texture and similar objects crossing paths can all cause drift.
4. To correct frame 42 of shot 1, run `python3 scripts/edit.py pick mask.json --shot 1 --frame 42 --output fix-42.html`. Add the new `box` to the original target's `corrections`, then preview in a new directory. Corrections apply from that frame onward, not retroactively. At cuts or when a target leaves the frame, split the shot and select again.

Here is the **value of `targets`** for two targets in a single shot, not a complete project:

```json
[
  {"box": [100, 290, 150, 110], "pad": 0.2, "grid": [7, 5],
   "corrections": [{"frame": 42, "box": [330, 296, 170, 122]}]},
  {"box": [710, 145, 120, 125]}
]
```

- Enter `[left, top, width, height]` in whole pixels on the cropped frame, measured from its top-left corner. The minimum box is 24×24. Frame numbers start at 0 for each shot on the 30 fps timeline, not in the camera original. Correction frames must be in strictly increasing order.
- `pad` expands the mask on each side by a fraction of the box size (0–0.75, default 0.18) without changing the tracked area. `grid` specifies columns and rows (2–12 each, default 7×6). Smaller values make coarser blocks. Pixelation changes only the pixels inside the mask; it does not remove identifying information from audio or filenames.
- The preview covers only the first four seconds. Export only after explicit approval, then review the entire video frame by frame before sharing. If missed coverage is unacceptable, use an opaque mask and check every frame manually.

## T01 Shatter title

Use this effect for an ending or a standalone title. The picture breaks apart from left to right over four seconds. At the end, the footage keeps moving inside the letters against black. The editor also exports a four-second ProRes 4444 MOV with alpha. To reuse it, place it above your footage with matching dimensions and normal blending. No chroma key is needed. The effect does not freeze, zoom or rearrange the underlying footage.

- Set `"style": "shatter"` and a top-level `title`, e.g. `"潮汐"`. An empty string ends on solid black. Keep the title short: long text scales down to fit. Use a local bold font. Defaults vary by computer; for Chinese text, set `font` to a TTF, OTF or TTC file that includes the required glyphs. Check the license and do not distribute the font file.
- The example uses 3–7 s of `media/surf.mp4`. Adjust the path and times for your own footage. Both 16:9 and 9:16 work. Choose a shot with bright, high-contrast motion near the center, where the letters will appear. The source sound stays by default. Use `sfx` for a local sound effect.
- The effect starts at **project time zero**, not automatically at the last shot. The first gap opens around 0.33 s, the break reaches the middle at 2 s and the pieces clear by 3.57 s. On timelines longer than four seconds, the final cutout mask stays over the moving footage. To apply it only at the end, process the last four seconds separately or place the exported overlay there.
- A fixed seed generates irregular polygons that flip, shift and shrink independently. The pieces and letters define transparent regions in a black mask, revealing the same frame underneath. The title is not a white subtitle. No stock shatter matte is needed.

## D02 Fog wipe

The moving footage first appears inside the letters. Rounded strokes wipe the glass back and forth from left to right, then the opening expands to fill the frame. The footage plays from time zero. Only the fogged glass uses the first frame. This works with landscapes, everyday scenes, people in motion and other subjects.

- Set `"style": "mist"` at the top level. Choose the project ratio and the first shot's `in`, `out` and `crop_x` first. Ideally, the first shot lasts at least four seconds, with contrasting colors and a subject moving toward the center. Landscape and portrait are both supported.
- Use a short, single-line `title` (for example, a few English words or 2–6 Chinese characters). Set `font` to a local font path if needed. An empty string keeps the wipe but hides the title. The letters reveal the video directly, without white text, green-screen footage or keying fringes. If the title is hard to read, adjust the framing or in-point, or try a bolder font.
- Wiping starts around 0.67 s. The last stroke ends at 3.06 s, then only the mask expands. The frame is clear by about 3.6 s. The intro adds no time and preserves the original motion. The source audio stays by default. Use `sfx` for your own wiping sound.
- `preview.mp4` shows the four-second composite. `overlay.mov` is a four-second ProRes 4444 file with alpha, droplets and a blurred background derived from the first frame. **Use it only with the matching shot, crop and start time.** Generate a new preview when you change footage. Do not share overlays that contain private imagery. Fog is not a privacy mask.

## T02 Text fly-through

The first shot surrounds the title. The second plays inside the letters from frame zero. Only the opening grows. Neither video is frozen, scaled for the effect, or restarted when the second shot fills the frame.

- Set `"style": "portal"` and supply exactly two shots. Their in points align at time zero. After rounding to 30 fps, the first selection must be 120 frames, and the second at least 120. A four-second first shot and a seven-second second shot give **seven seconds**, not eleven. The preview covers the first four seconds. For a transition in the middle of a longer edit, prepare the overlapping section separately.
- Use a short, nonempty, single-line `title`. A bold, condensed font works well. Use `font` to specify a local file with the required characters. The renderer chooses a solid part of a letter near the center rather than zooming into a space or the hole in an O. If strokes are too thin, shorten the title or change fonts. Each shot can have its own `crop_x`.
- The full title holds for 0.4 seconds. The opening grows slowly at first, accelerates at 2.4 seconds, and fills the frame by about 3.56 seconds. The white bevel and shadow belong to the first layer. Check that the second shot has visible detail behind the letters.
- The two source tracks crossfade from 2.4 to 3.56 seconds. Use `mute` per shot or add a local `sfx`. Silent footage stays silent without added audio. No music or stock clips are downloaded.
- The silent four-second ProRes 4444 `overlay.mov` **contains shot one**. Place it above shot two, starting at the same time with normal blending. Do not share the overlay if the first shot is private. Regenerate the preview after changing either source or the settings.

## D03 Torn paper intro

Set `"style": "paper"`. The editor takes the first frame **after trimming and cropping**, cuts it into four textured paper pieces and assembles them over black. This is a graphic intro, not an attempt to animate the subjects in a photograph. At cue five, the edges disappear and the original picture and sound start together from the selected in point.

- **Duration:** the intro adds time. Two seconds of paper plus six seconds of footage give eight seconds. The preview is always the first four seconds. Supply at least four seconds including the intro. The first shot may be followed by additional cuts.
- **Cues:** `paper.beats` defaults to `[0, 0.5, 1, 1.5, 2]` in seconds. Use five increasing numbers starting at zero. The last cue must be 1–3 seconds. Leave at least three frames between cues after rounding to 30 fps. These are manual cue times, not automatic music analysis. Supply your own local `sfx` to mix up to four seconds of sound from time zero.
- **Direction:** `paper.order` defaults to `["bottom", "left", "right", "top"]`. Each piece slides in from its named edge. Use each exactly once. Try top first for a landscape dominated by the sky. This effect does not add a title.
- **Cut lines:** omit `paper.cuts` for a generic layout. The example follows one particular road. For other footage, run `pick` on shot 1, frame 0. Use the offline editor to trace the skyline from left to right and the sides of the foreground from top to bottom. Paste the result as the value of `paper.cuts`. The editor does not write to the project. Recheck the lines after changing the crop, in point or source.
- Each of `sky`, `left` and `right` takes 2–64 normalized `[x,y]` pairs, measured from the top left. The skyline's x coordinates must increase from 0 to 1. Side y coordinates must increase and end at 1. Sides must not touch or cross. The central piece begins at the higher of the two side tips. Allow room for the rough paper edges.
- **Privacy:** the HTML page and four-second ProRes 4444 overlay both contain your source image. Keep them local. When composing manually, place the overlay on black at time zero and start the video and its audio at cue five. The remaining overlay frames are transparent.

## D04 Flash reveal

Set `"style": "flash"`. The cover opens from the center, revealing a rapid sequence of photos. The photos form a rotating 3D carousel under a wavy outlined title. The first frame of the opening shot fills the screen, then the video and its sound start together at the selected in point.

**Rapid image changes.** Warn viewers before playback. Choose photos of similar brightness and avoid alternating black and very bright frames. For a slower cut, use fewer photos and increase `step`.

Run these commands from your workspace in Bash or Zsh. Set `CLI` to the local script path. Supply your own cover, photos named 01.jpg through 25.jpg and video. If your shell does not expand braces, list each photo path in order.

```sh
CLI="/path/to/edit-video/scripts/edit.py"
python3 "$CLI" init trip.json media/beach.mp4 --style flash --title '旅行 Vlog' \
  --cover media/cover.jpg --photos media/0{1..9}.jpg media/{10..25}.jpg --step 0.1 --axis y
python3 "$CLI" preview trip.json --work work-flash
```

- **Images:** the top-level `flash` object requires `cover` (one image path) and `photos` (an ordered list of 2–60 paths). Use still JPEG, PNG or WebP images. The cover and rapid cuts use a centered crop that fills the frame. The carousel crops photos into landscape cards even in portrait projects. Check the framing. Supply video through the usual top-level `shots` array.
- **Direction and speed:** `flash.axis` defaults to `"y"` (open up and down); `"x"` opens left and right. `flash.step` defaults to 0.1 seconds per photo and accepts 1/30 to 1.25 seconds. Round each photo to whole frames at 30 fps before multiplying: `split = round(step × 30) × photo count`. The rapid cuts must total **12–75 frames (0.4–2.5 seconds)**. Five photos at 0.5 seconds each also fill 2.5 seconds.
- **Title:** top-level `title` defaults to `My Vlog`. With no `font` specified, `旅行 Vlog` and `旅行Vlog` use built-in hand lettering, so no font installation is needed. Use a single line of up to 24 characters for custom titles and set `font` to a local file if needed. An empty string hides the title.
- **Timing:** frame numbers start at zero. The carousel and push-in take 61 frames. The intro adds `lead = split + 61` frames without skipping any source footage. For 25 photos at 0.1 seconds each, `review.json` reports `"flash_frames": [75, 136]`: the carousel begins at frame 75 and the first shot and its sound start at frame 136 (about 4.53 seconds). The five-second preview has 150 frames, so this example needs at least 14 frames of video. Set top-level `sfx` to add a local effect from time zero.
- **Overlay:** the silent five-second ProRes 4444 `overlay.mov` **contains the cover, photos and first video frame**. It is not a generic mask. When compositing manually, place it over black at frame zero. Start the video and sound at frame `lead`, where the overlay becomes fully transparent. Keep private overlays offline. If you change any source or setting, preview again in a new directory.

## V01 Pop-out effect

`popout` brings in black bars and places a title behind the foreground during the first four seconds. As a person raises a hand, the fingers pass in front of the letters and over the bar. The motion comes from the footage, not a generated performance or stereoscopic 3D. Nothing outside the recorded frame can be recovered. **Select at least four seconds from the first shot.** The video and its sound start together at the in point. The effect adds no time.

**Align the matte first.** Choose `in`, `ratio` and `crop_x` before making a grayscale video of the first four seconds of the cropped shot. White reveals the original subject, black keeps the graphics and gray softens edges. The matte must start at time zero and contain exactly 120 frames at a constant 30 fps. Use 1920×1080 for landscape or 1080×1920 for portrait. Bake in the orientation rather than relying on rotation metadata. Realign the matte after changing the clip, in point or crop.

- **Any platform:** supply your own per-frame matte in `popout.matte`. Rendering does not perform segmentation, loop a matte or pad missing frames.
- **Optional on macOS 12+:** with `swiftc`, FFmpeg (including the FFV1 encoder) and ffprobe, use Apple Vision for an initial person matte. The helper writes a silent, lossless grayscale video. Pass an unused `.mkv` path to `--output`. Run the following from the repository root. Match `--start` (default 0) and `--crop-x` (default 0.5) to the first shot. For an installed skill, use absolute script paths and work in your own directory.

```sh
python3 skills/edit-video/scripts/person_mask.py media/flowers.mp4 --start 12.9 --ratio 16:9 --output media/person.mkv
```

Save this project as `flowers.json` (the example needs at least 16.9 seconds of footage). Alternatively, pass `--style popout --matte media/person.mkv` to `init`, then edit the in point and the breakout side.

```json
{
  "style": "popout",
  "ratio": "16:9",
  "title": "花舞",
  "shots": [{"file": "media/flowers.mp4", "in": 12.9, "out": 16.9, "crop_x": 0.5}],
  "popout": {"matte": "media/person.mkv", "spill": "top"}
}
```

```sh
python3 skills/edit-video/scripts/edit.py preview flowers.json --work work-popout
```

All `popout` fields except `matte` are optional:

| Field | Default | How to use it |
| --- | --- | --- |
| `spill` | `"both"` | Use both bars for a clearly visible, unobstructed subject. Use `"top"` or `"bottom"` to keep the opposite bar solid. The selected bar must have nonzero height. |
| `top`, `bottom` | 0.38, 0.18 | Maximum bar heights as fractions of frame height. Each is 0–1; their sum must be positive and no greater than 0.86. |
| `close`, `reveal`, `release` | [0.75, 1.75], [1.6, 2.08], [3.58, 4.0] | Bring in the bars, introduce the title, then restore the full frame. Each interval is in seconds from the start of the shot: 0 ≤ start < end ≤ 4. The first two may overlap but must finish by the start of the last. |
| `title_y`, `title_width` | 0.39, 0.70 | Vertical center measured from the top (0–1) and target width as a fraction of frame width (0.1–1). Title height is capped at 76% of frame height. |

Use a single line of up to 32 characters for the top-level `title`; set it to `""` to hide it. With no `font` specified, “花舞” uses the included hand lettering, so it requires no installed font. Supply a local font for other titles if needed.

**Review the preview.** Compare hair, fingers and edges crossing the bars against the original, frame by frame. Look for misalignment, halos, flicker and clipped limbs. In the example the red skirt blends into the flowers, so `top` keeps the lower bar intact. The sample also uses an extra edge correction against the blue sky after the initial Vision pass. The command above does not reproduce that correction. Fix any remaining gaps in the matte and preview again in a new directory. Align the transparent bars and title in `overlay.mov` with frame zero of the same cropped shot. Both the overlay and the matte reveal the subject's silhouette.

## V02 Freeze-frame profile

`freeze` plays live footage and pauses on one frame for a character introduction. In the example, the subject looks up from a bouquet. The background blurs, a white-outlined portrait moves left and a brush stroke reveals the name and two lines of text on the right. **This is an editorial pause, not a new performance.** The name Xia Tang (夏棠), the florist role and the preference for coral roses are fictional, not facts about the performer.

**1. Pick a frame.** Run these commands from the repository root. For an installed skill, work in your own directory and use absolute script paths. Supply a clip at least 6.65 seconds long as `media/bouquet.mp4`. Both tools require unused output paths.

```sh
python3 skills/edit-video/scripts/edit.py freeze-frame media/bouquet.mp4 --start 4.65 --at 2 --ratio 16:9 --crop-x 0.5 --output frame.png
```

Match `--start` to the first shot’s `in` point. Measure `--at` from there, not from the start of the file. Extract a new frame and remake the matte after changing the footage, in point, freeze time, aspect ratio or crop.

**2. Mask just this frame.** On any platform, use `frame.png` to make a single 8-bit grayscale PNG. White keeps the subject, black removes the background and gray softens edges. Match the output dimensions (1920×1080 landscape or 1080×1920 portrait). Do not crop to the face or use the V01 video matte. On macOS 12+ with `swiftc`, you can start with an Apple Vision matte:

```sh
python3 skills/edit-video/scripts/still_mask.py frame.png --output media/hero.png
```

Inspect the hair, clothing and bouquet at full size. Fix holes and stray background pixels. Save the following as `florist.json`. Use a font that covers all characters, setting the top-level `font` to a local font file if needed.

```json
{
  "style": "freeze",
  "ratio": "16:9",
  "title": "夏棠",
  "shots": [{"file": "media/bouquet.mp4", "in": 4.65, "out": 6.65, "crop_x": 0.5}],
  "freeze": {
    "matte": "media/hero.png",
    "at": 2.0,
    "lines": ["职业　花艺师", "偏爱　珊瑚玫瑰"],
    "side": "left", "shift": 0.18, "zoom": 1.06
  }
}
```

```sh
python3 skills/edit-video/scripts/edit.py preview florist.json --work work-freeze
```

**3. Adjust the card.** The top-level `title` is required. Use a single-line character name of up to 16 characters. Set these fields in `freeze`:

| Field | Default | How to use it |
| --- | --- | --- |
| `matte` | Required | Path to the single grayscale PNG aligned with the freeze frame. |
| `at` | 2.0 | Play 1.0–2.4 seconds of footage before inserting the card. |
| `lines` | Optional | Zero to two nonempty lines of up to 24 characters each. |
| `side` | `"left"` | Move the portrait left or right (`"right"`). |
| `shift`, `zoom` | 0.16, 1.08 | Horizontal offset as a fraction of frame width (0–0.35) and portrait magnification (1–1.3). |

**Timing and sound.** Count frames from zero. The first shot must have at least `N = round(at × 30)` frames. After playing N frames, the editor builds the card from frame N−1 and inserts `120 − N` frames with a matching pause in the original audio. Optional top-level `sfx` starts at time zero. This example freezes frame 59 and displays the card on frames 60–119, where the four-second preview ends. If footage remains, the full edit resumes at 4 s with frame N and its matching audio, or starts the next shot. No source frames are skipped to make room for the card.

**Review the preview.** In landscape the brush stroke sits behind the portrait. In portrait the text covers the lower part of the picture. Check the outline, name and text for clipping and keep faces and hands clear. The four-second `overlay.mov` is transparent for the first N frames, then contains the entire opaque card, including the original portrait and background. It is not a text-only layer. Keep private frames and overlays offline. After changes, preview in a new directory and wait for explicit approval before exporting the full edit.

## E01 Cinematic curtain

`curtain` closes two black panels from the top and bottom until the moving footage shows only through the lettering. **Select at least four seconds from the last shot.** Choose bright motion near the center. The footage and its sound keep playing. There is no freeze or added time.

Supply `media/shore.mp4`, save this as `ending.json` and run the preview from the repository root:

```json
{
  "style": "curtain",
  "ratio": "16:9",
  "title": "后会有期",
  "shots": [{"file": "media/shore.mp4", "in": 0, "out": 4}],
  "curtain": {"close": [0.65, 2.65], "width": 0.84, "subtitle": "Until we meet again"}
}
```

```sh
python3 skills/edit-video/scripts/edit.py preview ending.json --work work-curtain
```

- **Timing:** `curtain.close` defaults to `[0.65, 2.65]`. Measure the start and finish in seconds from the beginning of the final four seconds. Start at or after 0, allow at least 0.1 s and finish by 3.9 s. For a ten-second edit, the preview covers 6–10 s and the panels close from 6.65 to 8.65 s by default.
- **Title:** Use a nonempty single line of up to 32 characters for the top-level `title`. The default 后会有期 uses original SVG lettering when `font` is unset. For custom titles, set the top-level `font` to a local font file if needed. `curtain.width` limits the title width as a fraction of frame width (0.2–0.96, default 0.84).
- **Subtitle:** `init --style curtain` adds an English subtitle with the default title. If writing JSON by hand, omit `curtain.subtitle` or set it to `""` to disable it. Subtitles use a local font, not the SVG. Keep to one line of up to 60 characters.
- **Review and placement:** The preview uses the same final 120 frames and corresponding source audio as the full edit. Optional `sfx` mixes only in this window. Check that no light leaks through the center seam and that motion remains visible inside the letters. To composite manually, start the silent `overlay.mov` at the zero-based `curtain.start_frame` in `review.json` and cover only the final four seconds. It contains just black and transparency, not the source footage.
