# Add an editing technique: from tutorial to reusable template

[简体中文](add-technique.md)

Separate **the editing technique** from **the footage used to demonstrate it**. D01, for example, reveals video through handwriting, sweeps broad strokes across the frame, then brings up the title. It works with more than one particular road scene.

1. **Mark the timing.** Watch the finished sequence, not the editor interface. Note where each action begins and ends, how the mask moves, and when each sound lands. Credit the reference.
2. **Choose where to implement it.** For changes to shot order, muting or pacing, an example JSON file may be enough. For a four-second transparent effect, add a module under `skills/edit-video/scripts/` using `doodle.py` and the interface below as a guide. If a technique changes shot durations or restructures the edit, extend the timeline instead of forcing it into an overlay.
3. **Register the technique.** Add a project key and ID in `skills/edit-video/scripts/techniques.py`. D04 is the flash reveal, so D05 is available for the next opener. Pass the overlay module name as `overlay_module`. Preserve existing keys and IDs. Never import arbitrary code from user JSON. Verify the entry with `python3 skills/edit-video/scripts/edit.py styles`.
4. **Review four seconds first (five for D04).** Use the checklist below. Only apply the technique to a longer edit after visual review and explicit user approval. Automated tests cannot replace watching the preview.
5. **Submit the complete example.** Include the code, required vector assets, parameter descriptions, tests, example JSON, a sample you have permission to publish, and credits. Add an exception in `.gitignore` for the exact sample filename. Keep personal filenames, absolute paths, font files, download credentials and unedited source clips out of the repository.

## Keep both languages in sync

Check these three pairs of documents whenever you add or change a technique. Both versions should use the same MP4, GIF and example JSON. Match IDs, parameters, timing and license terms.

| Content | 简体中文 | English |
| --- | --- | --- |
| Gallery, technique table and usage | [README.md](../README.md) | [README.en.md](../README.en.md) |
| Timeline parameters and limitations | [timeline.md](../skills/edit-video/references/timeline.md) | [timeline.en.md](../skills/edit-video/references/timeline.en.md) |
| Footage and sound credits | [CREDITS.md](../examples/CREDITS.md) | [CREDITS.en.md](../examples/CREDITS.en.md) |

## README gallery

Show only approved, standalone techniques. Leave out basic features and splice tests. Use up to three equal-width cells per row, with no empty placeholders in the last row.

- Copy a gallery `<td>` in each README. Replace the ID, name, GIF, MP4, configuration link and alt text. After three cells, start a new `<tr>`.
- Match D01: use a 320×240 GIF, set the image to `width="240" height="180"` and the cell to `width="240"`. Never stretch previews to fill a row.
- Use a silent four-second loop (five seconds for D04) that keeps the subject and text in view. Both the GIF and the sample title should link to the MP4. Mark the sample as silent if the source has no audio and you added no sound. Link the configuration to its JSON.
- Check the GIFs, links, examples and credits before publishing.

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
