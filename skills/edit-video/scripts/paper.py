"""D03: assemble four torn pieces of the selected first frame on the beat."""
import base64
import io
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from overlay import write_overlay


ORDER = ["bottom", "left", "right", "top"]
BEATS = [0, .5, 1, 1.5, 2]
CUTS = {
    "sky": [[0, .42], [.15, .37], [.28, .43], [.47, .48], [.57, .46],
            [.69, .31], [.77, .29], [.86, .4], [1, .38]],
    "left": [[.47, .46], [.39, .64], [.17, 1]],
    "right": [[.53, .46], [.64, .68], [.84, 1]],
}


def _number(value):
    return type(value) in (int, float) and 0 <= value <= 3 and math.isfinite(value)


def _line(points, axis, at):
    # Linear interpolation also extends the first point up to the skyline.
    return np.interp(at, [p[axis] for p in points], [p[1-axis] for p in points])


def timing(options, fps):
    """Validate before reading any image or embedding coordinates into HTML."""
    if not isinstance(options, dict) or set(options) - {"cuts", "beats", "order"}:
        raise ValueError("paper 只支持 cuts、beats 和 order。")
    order = options.get("order", ORDER)
    if not isinstance(order, list) or len(order) != 4 or any(n not in order for n in ORDER):
        raise ValueError("paper.order 需要 bottom、left、right、top 各一次。")
    beats = options.get("beats", BEATS)
    if (not isinstance(beats, list) or len(beats) != 5 or not all(map(_number, beats))
            or beats[0] != 0 or not 1 <= beats[-1] <= 3):
        raise ValueError("paper.beats 须为五个秒数，从 0 开始，结束于 1–3 秒。")
    times = [round(t*fps) for t in beats]
    if any(b-a < 3 for a, b in zip(times, times[1:])):
        raise ValueError("撕纸拍点须递增，且相隔至少三帧。")
    cuts = options.get("cuts", CUTS)
    if not isinstance(cuts, dict) or set(cuts) != set(CUTS):
        raise ValueError("paper.cuts 需包含 sky、left 和 right 三条线。")
    for name, pts in cuts.items():
        axis = 0 if name == "sky" else 1
        if (not isinstance(pts, list) or not 2 <= len(pts) <= 64 or
                any(not isinstance(p, list) or len(p) != 2 or
                    any(not _number(v) or v > 1 for v in p) for p in pts)):
            raise ValueError(f"{name} 需要 2–64 个 [x,y] 点，坐标范围 0–1。")
        if (any(b[axis] <= a[axis] for a, b in zip(pts, pts[1:])) or
                pts[-1][axis] != 1 or (axis == 0 and pts[0][0] != 0)):
            raise ValueError("sky 的 x 从 0 递增到 1；left、right 的 y 递增到 1。")
    ys = [0] + [p[1] for k in ("left", "right") for p in cuts[k]]
    if np.any(_line(cuts["left"], 1, ys) >= _line(cuts["right"], 1, ys)):
        raise ValueError("左右撕边不能相交或重叠。")
    return times


def picker(first_frame, options, dest):
    """Write only a local preview. No file names, external assets or uploads."""
    if dest.suffix.lower() != ".html":
        raise ValueError("请指定新的 .html 文件。")
    data = io.BytesIO()
    first_frame.save(data, format="PNG")
    template = Path(__file__).with_name("paper-picker.html").read_text(encoding="utf-8")
    src = template.replace("__FRAME_DATA__", base64.b64encode(data.getvalue()).decode("ascii"))
    src = src.replace("__CUTS_JSON__", json.dumps(options.get("cuts", CUTS), allow_nan=False))
    with dest.open("x", encoding="utf-8") as out:
        out.write(src)


def _noise(rng, size, step):
    w, h = size
    cells = (max(2, int(h/step)), max(2, int(w/step)))
    field = Image.fromarray(rng.standard_normal(cells, dtype=np.float32))
    return np.asarray(field.resize(size, Image.Resampling.BILINEAR))


def _regions(size, cuts, rng):
    """One shared partition: all four interiors fit exactly, even at a junction."""
    w, h = size
    unit = min(size)/1080
    x = (np.arange(w, dtype=np.float32)+.5)/w
    y = (np.arange(h, dtype=np.float32)+.5)/h
    ridge = _line(cuts["sky"], 0, x).astype(np.float32)
    left = _line(cuts["left"], 1, y).astype(np.float32)
    right = _line(cuts["right"], 1, y).astype(np.float32)
    # Perturb cut boundaries only. The photographic pixels never move within a piece.
    def rough():
        return sum(_noise(rng, size, max(1, step*unit))*(amp*unit)
                   for step, amp in [(37, 5.4), (12, 3.9), (4, 2.1), (1.2, 1.1)])
    above = y[:, None] < ridge + rough()/h
    across = x + rough()/w
    # Above the road tip, the two sides meet. A tall tree on one side
    # should never create a floating sliver on the central piece.
    tip = min(cuts["left"][0][1], cuts["right"][0][1])
    high = y[:, None] + rough()*.6/h < tip
    join = ((left + right)*.5)[:, None]
    before = across < np.where(high, join, left[:, None])
    after = across >= np.where(high, join, right[:, None])
    masks = {"top": above, "left": ~above & before, "right": ~above & after,
             "bottom": ~(above | before | after)}
    if any(area.mean() < .002 for area in masks.values()):
        raise ValueError("有纸片面积太小，请调整 paper.cuts 轮廓。")
    return masks


def _scrap(photo, area, rng):
    """Ragged warm paper fibres, an uneven overhanging lip and a soft cast shadow."""
    size = photo.size
    unit = min(size)/1080
    solid = Image.fromarray(area.astype(np.uint8)*255)
    lip = np.asarray(solid.filter(ImageFilter.GaussianBlur(max(1, 10*unit))), np.float32)
    tooth = _noise(rng, size, max(1, 9*unit))
    grain = _noise(rng, size, 1)
    edge = lip - np.clip(40 + 18*tooth + 4*grain, 17, 88)
    opacity = Image.fromarray(np.clip(126 + 10*edge, 0, 255).astype(np.uint8))
    opacity = opacity.filter(ImageFilter.GaussianBlur(.55))
    # Preserve the whole photo interior. Only the exposed backing has paper grain.
    paper = np.clip(237 + 9*grain + 10*tooth, 170, 255).astype(np.uint8)
    layer = Image.fromarray(np.stack((paper, paper-3, paper-12), axis=-1))
    layer.paste(photo, mask=solid.filter(ImageFilter.GaussianBlur(.52)))
    layer.putalpha(opacity)
    shadow = Image.new("RGBA", size, (10, 6, 2, 0))
    shade = opacity.filter(ImageFilter.GaussianBlur(max(1, 11*unit)))
    shadow.putalpha(shade.point(lambda a: a*.65))
    out = Image.new("RGBA", size)
    out.alpha_composite(shadow, (round(3*unit), round(8*unit)))
    out.alpha_composite(layer)
    box = out.getbbox()
    return box, out.crop(box)


def _frames(first_frame, fps, options):
    times = timing(options, fps)
    size = first_frame.size
    rng = np.random.default_rng(310031)
    regions = _regions(size, options.get("cuts", CUTS), rng)
    scraps = {k: _scrap(first_frame, area, rng) for k, area in regions.items()}
    still = Image.new("RGBA", size)
    order = options.get("order", ORDER)
    for name, start, end in zip(order, times, times[1:]):
        (x, y, r, b), scrap = scraps[name]
        dx, dy = {"bottom": (0, size[1]-y), "left": (-r, 0),
                  "right": (size[0]-x, 0), "top": (0, -b)}[name]
        travel = max(2, round((end-start)*.8))
        for i in range(end-start):
            # Each piece slides in once and rests in register until the next beat.
            remain = max(0., 1-(i+1.25)/(travel+.25))**2.45
            frame = still.copy()
            frame.alpha_composite(scrap, (x+round(dx*remain), y+round(dy*remain)))
            yield frame
        still = frame
    clear = Image.new("RGBA", size)
    for _ in range(fps*4-times[-1]):
        yield clear


def make_overlay(path, width, height, fps, title, font, ffmpeg, *, first_frame, options):
    if first_frame.size != (width, height):
        raise ValueError("撕纸首帧与输出画幅不一致。")
    write_overlay(path, width, height, fps, _frames(first_frame, fps, options), ffmpeg)
