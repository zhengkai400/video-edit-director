# Sample credits and licensing

[简体中文](CREDITS.md) · **English**

The [MIT license](../LICENSE) covers the code, **not the sample media**. The finished edits and previews are demonstrations. Do not redistribute them or their third-party footage as a stock library. For original footage, visit the source pages below and follow the license for each clip.

## D01 · Departure (出发)

[4-second MP4 with sound](departure.mp4) · [Silent README preview](../docs/departure.gif)

| Part of the shot | Source | How it was used |
| --- | --- | --- |
| Road, grass and foreground | [Mixkit · Scenic highway with mountains and open sky](https://mixkit.co/free-stock-video/scenic-highway-with-mountains-and-open-sky-100341/) | Opening driving shot, retimed and color graded |
| Snowy peaks, clouds and sky | [Mixkit · Landscape of a mountain range](https://mixkit.co/free-stock-video/landscape-of-a-mountain-range-4366/) | Footage from around 2.8 seconds, masked along the ridge, color matched and composited |

Both clips are listed under the [Mixkit Stock Video Free License](https://mixkit.co/license/#videoFree). This composite does not imply that the two locations are on the same road. The source clips, third-party fonts and tutorial recording are not included.

- **Technique:** Inspired by the vlog doodle intro demonstrated by 悦悦学剪辑. The handwriting, doodle mask and title use original vector paths and code.
- **Sound:** Brush strokes and whooshes generated with OpenAI Sound, then cut, leveled and panned to match the picture. No music or tutorial audio.
- **Format:** This four-second, 1920×1080 sample comes from the original prototype, with a 60 fps graphics timeline and 30 fps composite footage. The installable version outputs 30 fps. The example configuration demonstrates the technique without downloading or recreating the landscape.
- Original MP4 SHA-256: `9367ee0aa20db8711611130a4f12ce5ab1d2f11427ec45a2addb00806ee706e6`.

## G01 · Golden Wake

[Side-by-side MP4](golden-wake.mp4) · [GIF preview](../docs/golden-wake.gif) · [Still comparison](../docs/golden-wake.jpg)

- **Footage:** [Mixkit · Small boat in a great heavenly place](https://mixkit.co/free-stock-video/small-boat-in-a-great-heavenly-place-4997/), listed under the [Mixkit Stock Video Free License](https://mixkit.co/license/#videoFree). The sample uses 8–12 seconds of the silent 3840×2160 version at 24000/1001 fps. To reproduce the picture, provide `media/boat-4k.mp4` and use the [example configuration](multiply.json). The script does not download footage.
- **Technique:** Inspired by the same-frame Multiply blend demonstrated by 悦悦学剪辑. No tutorial video or audio was used. The custom `golden` curve separates warm and cool tones at strength 0.95. Both sides use the same portrait crop (`crop_x: 0.39`): original on the left, graded on the right. The comparison is 2160×1920, 30 fps, four seconds. The still is from the two-second mark. Only the corner labels use the system font STHeiti Medium. No font file is bundled.
- **Sound:** Lake ambience and a distant boat generated with OpenAI Sound, with low-frequency cleanup, gain adjustment and fades. No music or location recording. Neither the source footage nor the separate effects are included. The example keeps your clip’s audio by default.
- MP4 SHA-256: `172f17e5cd9019bd5de2cdece3e021955996defbfd924c6cb67b4e497e7cf936`.

## M01 · Kettle Lid Tracking

[4-second silent MP4](mosaic.mp4) · [GIF preview](../docs/mosaic.gif) · [Example configuration](mosaic.json)

- **Footage:** [Mixkit · Man serving hot water in the forest](https://mixkit.co/free-stock-video/man-serving-hot-water-in-the-forest-2771/), listed under the [Mixkit Stock Video Free License](https://mixkit.co/license/#videoFree). The sample uses 2.60–6.60 seconds of the 1920×1080 version at 24000/1001 fps. The source has no audio track, so the sample is silent.
- **Technique:** The lid was selected only in the first frame. The tracker follows the region’s position and size and applies an 8×8 mosaic. The MP4 is 1920×1080 at 30 fps. Only the GIF uses a fixed crop and the label “跟踪打码” (tracking mosaic). Region tracking alone does not guarantee anonymization.
- **Reproduction:** Obtain the matching clip from the source page and save it as `media/kettle.mp4`. Select a new region when changing clips. The repository does not include the source footage, private tutorial video or selection page with the original frame embedded.
- MP4 SHA-256: `dca2a616a2076a15a68940890abfe6c4f3f9baab87f7aa58ba57909289b2fb19`.

## T01 · WILD TIDE

[4-second MP4 with sound](shatter.mp4) · [GIF preview](../docs/shatter.gif) · [Example configuration](shatter.json)

- **Footage:** [Mixkit · Turquoise ocean background with foaming waves](https://mixkit.co/free-stock-video/turquoise-ocean-background-with-foaming-waves-2091/), listed under the [Mixkit Stock Video Free License](https://mixkit.co/license/#videoFree). The sample uses 3–7 seconds of the 1920×1080 version at 24000/1001 fps. Output: 1920×1080 at 30 fps.
- **Technique:** Inspired by the shatter effect demonstrated by 悦悦学剪辑. Code generates the fragments and letter cutouts. The same wave footage keeps playing in sync inside the letters. The title uses a local copy of Arial Black. The font, tutorial and original footage are not included.
- **Sound:** The source was silent. Wave ambience and shattering effects were generated separately with OpenAI Sound, then mixed after adjusting timing, panning and dynamics. No music or standalone audio files are included.
- **Reproduction:** Provide the matching footage as `media/surf.mp4`. The example keeps the source audio by default. Use `sfx` to supply your own effects. Fonts may vary by device; see [title and overlay settings](../skills/edit-video/references/timeline.en.md#t01-shatter-title).
- MP4 SHA-256: `e9dc9a6b831a880e5e733c1cd997dfb56e48dd04fba3a927a09bc9cdaf372b1c`.

## D02 · Daily Vlog

[4-second MP4 with sound](mist.mp4) · [GIF preview](../docs/mist.gif) · [Example configuration](mist.json)

- **Footage:** [Mixkit · Girl dancing happily in a field of flowers](https://mixkit.co/free-stock-video/girl-dancing-happily-in-a-field-of-flowers-4702/), listed under the [Mixkit Stock Video Free License](https://mixkit.co/license/#videoFree). The sample uses 12.9–16.9 seconds of the 1920×1080 version at 30000/1001 fps. Output: 1920×1080 at 30 fps.
- **Technique:** Inspired by the fog wipe intro demonstrated by 悦悦学剪辑. The first frame provides the backdrop for the fogged glass and droplets. The moving meadow is visible through the title before the fog clears from left to right. The title uses a local copy of Arial Black. The tutorial, source footage and font files are not included.
- **Sound:** The source was silent. Meadow ambience and glass-wiping effects were generated with OpenAI Sound, then cut, retimed and mixed to match the wipe. No music or standalone audio files are included.
- **Reproduction:** Provide the matching footage as `media/meadow.mp4`. The example keeps your clip’s audio by default. Use `sfx` for custom effects. Regenerate the glass layer whenever you change clips; see [fog wipe settings](../skills/edit-video/references/timeline.en.md#d02-fog-wipe).
- MP4 SHA-256: `cbbdbe35ce851013fad6ea57bab8320330e9877f7129b4f23e34794519a8a03a`.

## T02 · TRAVEL VLOG

[4-second MP4 with sound](portal.mp4) · [Gallery GIF](../docs/portal.gif) · [Example JSON](portal.json)

- Shot A: [Mixkit · Turquoise blue water bay from above](https://mixkit.co/free-stock-video/turquoise-blue-water-bay-from-above-5008/), 7–11 s at 24000/1001 fps. Shot B: [Mixkit · Stunning sunset seen from the sea](https://mixkit.co/free-stock-video/stunning-sunset-seen-from-the-sea-4119/), 0–4 s at 30 fps. Both 1920×1080 source videos are silent. Both pages list the [Mixkit Stock Video Free License](https://mixkit.co/license/#videoFree). The finished MP4 and GIF are demonstrations, not MIT-licensed stock footage.
- Technique inspired by the text fly-through tutorial by 悦悦学剪辑. A moving alpha mask, bevel and shadow let the viewer pass through the L into the sunset. The demo uses the local Impact font. No tutorial recording, source files or fonts are included.
- Wind and sea sounds were generated separately with OpenAI Sound, timed to the zoom and mixed. No music. The example configuration uses your own source audio and does not include separate sound files. See [timing and audio](../skills/edit-video/references/timeline.en.md#t02-text-fly-through).
- MP4 SHA-256: `6d7ac32e9a15179103be03508169bdffcfd9553ed17b7be0d69f976d96ac1bed`.

## D03 · Country Road

[4-second MP4 with sound](paper.mp4) · [Gallery GIF](../docs/paper.gif) · [Config](paper.json)

- [Mixkit · Traveling on an empty road covered in trees](https://mixkit.co/free-stock-video/traveling-on-an-empty-road-covered-in-trees-4852/), [Mixkit Stock Video Free License](https://mixkit.co/license/#videoFree). The 1920×1080, 24000/1001 fps original is silent. The editor assembles the in-point frame over two seconds, then plays the 1.85–3.85 s selection. The finished MP4 and GIF are demonstrations, not MIT-licensed stock footage.
- Inspired by 悦悦学剪辑’s torn paper Vlog tutorial. The contours follow this road and the tree line. Code generates the paper edges and shadows. OpenAI Sound generated paper and road ambience separately. The effects were edited and mixed to the four entrances. No music, tutorial recording, original clip, populated HTML page or isolated sounds are bundled.
- MP4 SHA-256: `48a1a11d411cdb404f58f44721699d8a6aaf2723d3d06ecd3e1581ef754ad3b4`.

## Basic cut test · From Mountains to Lake

[4-second MP4 with sound](straight-cut.mp4) · [GIF preview](../docs/straight-cut.gif) · [Exact cut points](straight-cut.json)

- **Sources:** Only the published examples above are used: 2.6–4.0 seconds of *Departure* and 1.4–4.0 seconds of *Golden Wake*. The pictures and effects retain their original credits and licenses. Neither the sample nor its GIF is covered by the code’s MIT license.
- **Edit:** C01 cuts directly at 1.4 seconds without adding a transition, title or grade. The handwritten intro and split-screen comparison come from the input files. The second shot is center-cropped to landscape. Output: 1920×1080 at 30 fps.
- **Purpose:** This is a basic cut test, not a separate gallery technique. The playback indicator and cut marker below the GIF do not appear in the MP4.
- MP4 SHA-256: `45afc53b14726b0ef29f7c728c16b4134da88e154ecf143e2af40876c5014a86`.

## D04 · Peaks to Coast

[5-second MP4](flash.mp4) · [Silent GIF](../docs/flash.gif) · [Settings](flash.json)

The finished edit and GIF are not covered by the code MIT license. Images 01–25 are individual stills from the following local clips, listed by sequence number and time in seconds. The source pages were recorded as [Mixkit Stock Video Free License](https://mixkit.co/license/#videoFree). No full stock files or individual stills are distributed.

| Source | Photo number @ seconds |
| --- | --- |
| [Jeep in the road between nature](https://mixkit.co/free-stock-video/jeep-in-the-road-between-nature-2025/) | 01 @ 6.8, 12 @ 3.3 |
| [A red sports car traveling along a curvy asphalt road](https://mixkit.co/free-stock-video/a-red-sports-car-traveling-along-a-curvy-asphalt-road-52427/) | 02 @ 0.1, 15 @ 6.3 |
| [Traveling on an empty road covered in trees](https://mixkit.co/free-stock-video/traveling-on-an-empty-road-covered-in-trees-4852/) | 03 @ 0.55, 11 @ 4.48 |
| [Aerial view of a road that crosses through nature](https://mixkit.co/free-stock-video/aerial-view-of-a-road-that-crosses-through-nature-41389/) | 04 @ 5.4 |
| [Scenic highway with mountains and open sky](https://mixkit.co/free-stock-video/scenic-highway-with-mountains-and-open-sky-100341/) | 05 @ 3.1 |
| [Highway in the middle of a mountain range](https://mixkit.co/free-stock-video/highway-in-the-middle-of-a-mountain-range-4633/) | 06 @ 12 |
| [Time lapse of a green meadow](https://mixkit.co/free-stock-video/time-lapse-of-a-green-meadow-4070/) | 07 @ 1.1, 17 @ 19 |
| [Landscape of a mountain range](https://mixkit.co/free-stock-video/landscape-of-a-mountain-range-4366/) | 08 @ 3.6 |
| [Snowy mountains landscape](https://mixkit.co/free-stock-video/snowy-mountains-landscape-2602/) | 09 @ 10 |
| [Girl dancing happily in a field of flowers](https://mixkit.co/free-stock-video/girl-dancing-happily-in-a-field-of-flowers-4702/) | 10 @ 16.61 |
| [Man serving hot water in the forest](https://mixkit.co/free-stock-video/man-serving-hot-water-in-the-forest-2771/) | 13 @ 3.7 |
| [People pouring a warm drink around a campfire](https://mixkit.co/free-stock-video/people-pouring-a-warm-drink-around-a-campfire-513/) | 14 @ 7.8 |
| [Turquoise blue water bay from above](https://mixkit.co/free-stock-video/turquoise-blue-water-bay-from-above-5008/) | 16 @ 0.6, 19 @ 14.4 |
| [Small boat in a great heavenly place](https://mixkit.co/free-stock-video/small-boat-in-a-great-heavenly-place-4997/) | 18 @ 13.9, 21 @ 2.3 |
| [Waves coming to the beach](https://mixkit.co/free-stock-video/waves-coming-to-the-beach-5016/) | 20 @ 0.1 |
| [Turquoise ocean background with foaming waves](https://mixkit.co/free-stock-video/turquoise-ocean-background-with-foaming-waves-2091/) | 22 @ 18.9 |
| [Sunset from a peaceful beach](https://mixkit.co/free-stock-video/sunset-from-a-peaceful-beach-44496/) | 23 @ 7.3, 25 @ 0.3 |
| [Stunning sunset seen from the sea](https://mixkit.co/free-stock-video/stunning-sunset-seen-from-the-sea-4119/) | 24 @ 0.4 |

- The front card opens into *Waves coming to the beach* from 0.4 s. The poster, lettering and perspective animation were created for this edit. Technique reference: 悦悦学剪辑’s flash reveal tutorial. No tutorial audio, video or music was reused.
- OpenAI Sound generated the camera clicks, bell and air effects. The edit times them to the 25 cuts, the orbit and the push. The portable example does not include the standalone sound effects or media.
- MP4 SHA-256: `33a98a3e69b497c3f1284bcdcee810925e23c2ea9fd54aed8dfdca6653681082`

## V01 · Wildflower Dance

[4-second MP4](popout.mp4) · [GIF](../docs/popout.gif) · [Settings](popout.json)

- Footage: [Mixkit · Girl dancing happily in a field of flowers](https://mixkit.co/free-stock-video/girl-dancing-happily-in-a-field-of-flowers-4702/) ([Mixkit Stock Video Free License](https://mixkit.co/license/#videoFree)). The same 1920×1080 shot as D02, 12.9–16.9 s. V01 preserves the movement and uses a moving foreground matte, a closing frame and hand-drawn lettering. The finished MP4 and GIF are not MIT-licensed stock.
- The example uses a local Apple Vision first pass with extra edge work against the sky. It protects the upper body only because the skirt blends into the flowers. Use your own aligned mask; neither the footage nor masks are bundled. The script alone will not reproduce the shot-specific corrections.
- Technique reference: the supplied Xiaohongshu “无极” pop-out tutorial. No tutorial pixels, music, voices or typefaces are included. OpenAI Sound generated the field ambience, cloth and light chime effects. They were edited to the dancer’s movement. The example JSON uses the sound of your own video by default.
- MP4 SHA-256: `c554bfd1b952df4b782836bb705065d74f72a512e8711f47bb74d3f1278a874c`

## V02 · Xia Tang

[Four-second MP4 with sound](freeze.mp4) · [GIF](../docs/freeze.gif) · [Config](freeze.json)

- Footage: [Mixkit · Girl in love smells a bouquet of flowers](https://mixkit.co/free-stock-video/girl-in-love-smells-a-bouquet-of-flowers-42596/), archived as [Mixkit Stock Video Free License](https://mixkit.co/license/#videoFree). The 1920×1080 live shot runs from 4.65 to 6.65 s, then freezes for the card. The sample and GIF are not licensed as MIT code or offered as stock footage.
- Xia Tang, her occupation and preferences are fictional, not information about the performer. The mask was refined at the hair, coat and roses after a local Apple Vision pass. The blue brush and flower are drawn in code. The source shot, matte and fonts are not included.
- Technique inspired by a user-supplied Xiaohongshu freeze-frame tutorial. No frames, stickers, voices or music from the tutorial are used. Original OpenAI Sound instrumental and Foley: camera shutter, paper, paint and key taps. The config does not bundle an audio track.
- MP4 SHA-256: `e1f6c56c3c854d50d7b8efe7fdd9ee3deff18e3aed6b6b9afb922f4da8eb54b0`

## E01 · Until We Meet Again

[Four-second MP4 with sound](curtain.mp4) · [GIF](../docs/curtain.gif) · [Config](curtain.json)

- Footage: [Mixkit · Waves coming to the beach](https://mixkit.co/free-stock-video/waves-coming-to-the-beach-5016/), listed under the [Mixkit Stock Video Free License](https://mixkit.co/license/#videoFree). The silent 1920×1080 source runs at 30000/1001 fps. The edit uses 0–4 s at 30 fps. The sample and GIF are not covered by the MIT code license or offered for stock redistribution.
- Original brush lettering: [后会有期](../skills/edit-video/assets/zaijian.svg). The subtitle uses a local italic font. A single moving shot remains visible through both lines. No source video or font files are bundled.
- Inspired by a user-provided Xiaohongshu closing-title tutorial. None of its footage, letter art, dialogue or music is used. Original piano, strings and wind were generated with OpenAI Sound and mixed to the closing point. The example config does not contain the separate audio track.
- MP4 SHA-256: `e0fdc53782b9443c2494f196c423372f5a7b850405cbfa93055eb7302ccc1673`
