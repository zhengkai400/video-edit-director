# Add an editing technique: from tutorial to reusable template

[简体中文](add-technique.md)

Separate **the editing technique** from **the footage used to demonstrate it**. D01, for example, reveals video through handwriting, sweeps broad strokes across the frame, then brings up the title. It works with more than one particular road scene.

1. **Mark the timing.** Watch the finished sequence, not the editor interface. Note where each action begins and ends, how the mask moves, and when each sound lands. Credit the reference.
2. **Choose where to implement it.** For changes to shot order, muting or pacing, an example JSON file may be enough. For a four-second transparent effect, add a module under `skills/edit-video/scripts/` using `doodle.py` and the interface below as a guide. If a technique changes shot durations or restructures the edit, extend the timeline instead of forcing it into an overlay.
3. **Register the technique.** Add a project key and ID in `skills/edit-video/scripts/techniques.py`. D04 is the flash reveal, so D05 is available for the next opener. Pass the overlay module name as `overlay_module`. Preserve existing keys and IDs. Never import arbitrary code from user JSON. Verify the entry with `python3 skills/edit-video/scripts/edit.py styles`.
4. **Review the preview first.** Check the first four seconds by default, the first five for D04, or the last four for E01. Use the checklist below. Only apply the technique to a longer edit after visual review and explicit user approval. Automated tests cannot replace watching the preview.
5. **Submit the complete example.** Include the code, required vector assets, parameter descriptions, tests, example JSON, a sample you have permission to publish, and credits. Add an exception in `.gitignore` for the exact sample filename. Keep personal filenames, absolute paths, font files, download credentials and unedited source clips out of the repository.

## Keep both languages in sync

When adding or updating a technique, check its category page, settings and credits in both languages. Both versions should use the same MP4, GIF and example JSON. Match IDs, parameters, timing and license terms.

| Content | 简体中文 | English |
| --- | --- | --- |
| Sample cards and instructions | `effects/<category>/README.md` | `effects/<category>/README.en.md` |
| Timeline parameters and limitations | [timeline.md](../skills/edit-video/references/timeline.md) | [timeline.en.md](../skills/edit-video/references/timeline.en.md) |
| Footage and sound credits | [CREDITS.md](../examples/CREDITS.md) | [CREDITS.en.md](../examples/CREDITS.en.md) |

## Categories and sample cards

The [Chinese](../README.md) and [English](../README.en.md) homepages show one card per category. Both the name and the GIF link to the category directory in Chinese and its `README.en.md` in English. **Add a new technique to its category, not to the homepage.**

| Category | Internal IDs |
| --- | --- |
| [Intros](../effects/intros/README.en.md) | D |
| [Transitions](../effects/transitions/README.en.md) | T |
| [Visual effects](../effects/visual/README.en.md) | V |
| [Image adjustments](../effects/adjustments/README.en.md) | G (color grading) and M (tracked pixelation) |
| [Endings](../effects/endings/README.en.md) | E |

- Add an approved sample card and instructions to both category pages. Link the technique name to its instructions on the same page and omit the ID from the title. Keep the existing IDs and project keys. Do not add splice tests or private source media to `effects/`.
- Use up to three `<td>` cells per `<tr>`, with no empty placeholders. Set each cell to `width="240"` and image to `width="240" height="180"`. Use a 320×240 silent loop, four seconds long (five for D04). Keep the subject and lettering in frame.
- Use `../../docs/<sample>.gif` and `../../examples/<style>.json`. Link the GIF and the sample title to the same raw MP4 on GitHub. Label silent samples.
- Run `python3 -m unittest discover -s tests -p test_gallery.py -v` from the repository root, then check both pages, links and credits before publishing.

## Overlay interface

`make_overlay(path, width, height, fps, title, font, ffmpeg)` writes a ProRes 4444 MOV with an alpha channel for the registered preview_seconds (four by default; five for D04). Pass an unused output path, pixel dimensions, frame rate, title (empty to disable), optional font path and FFmpeg executable.

D01 and T01 do not depend on the underlying footage, so the default call passes no source frame. For modules such as D02 and D03, register `needs_first_frame=True` and accept the keyword argument `first_frame`. This RGB image reflects the selected in-point, aspect ratio and crop. Regenerate the overlay when you change footage. Add JSON validation and documentation for any new parameters. Reuse the existing trimming, mixing, compositing, approval and verification steps.

## Full-timeline grading interface

Follow `scripts/multiply.py`. Register `grade_module="module_name"` and provide `DEFAULT_STRENGTH`, a tuple of preset names called `LOOKS`, `DEFAULT_LOOK` and `make_grade(filters, source, strength, look)`. Append operations to the FFmpeg filter list and return the output label without square brackets. Preserve frame count and timestamps.

Grading currently accepts only SDR BT.709. The main pipeline handles audio mixing, verification and a frame-matched comparison (original on the left, graded on the right, twice the width and unchanged height). Test highlights and shadows with a grayscale ramp. Check zero strength, left/right order and timing. Do not apply multiply blending directly to YUV chroma channels.

## Review checklist for each technique

| Item | What to include in the submission |
| --- | --- |
| Identity | Stable ID, project key, use cases and limitations |
| Action | First frame, key contact or transition frames, last frame, what black and white mean in the mask, and opacity |
| Framing | Native-size checks in landscape and portrait, subject position and title-safe area |
| Sound | Whether the original audio is retained, whether the action reads on mute, and whether effects land on cue at normal speed |
| Regression | Run `python3 -m unittest discover -s tests -v` and render a preview from the example in a fresh work directory |
| Credits | Sources and permissions for video, fonts and sound. Exclude files you cannot publish |

GitHub Actions only checks synthetic media, overlays and repository examples. It does not run users’ editing jobs.
