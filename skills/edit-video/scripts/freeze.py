"""V02. A deliberately frozen cast card, not a replacement for live action.

Frames before the insert carry no pixels. The card uses the last live frame as
both its defocused background and its outlined paper portrait. Neither the
source nor the subject needs to be sent to a service.
"""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

from overlay import write_overlay


def _line(s, limit):
    return (isinstance(s, str) and 0 < len(s) <= limit and s.strip()
            and s.replace("\u3000", " ").isprintable())


def validate(options, size):
    if (not isinstance(options, dict)
            or set(options) - {"matte", "lines", "at", "side", "shift", "zoom"}
            or not isinstance(options.get("matte"), str)):
        raise ValueError("freeze 需要一个 PNG 遮罩 matte；请检查字段。")
    rows = options.get("lines", [])
    if not isinstance(rows, list) or len(rows) > 2 or not all(_line(s, 24) for s in rows):
        raise ValueError("freeze.lines 请提供零到两条简介，每条为 1–24 字的单行文本。")
    if options.get("side", "left") not in ("left", "right"):
        raise ValueError("freeze.side 是人物所在侧：left 或 right。")
    for key, lo, hi in (("at", 1, 2.4), ("shift", 0, .35), ("zoom", 1, 1.3)):
        val = options.get(key, lo)
        if type(val) not in (float, int) or not lo <= val <= hi:
            raise ValueError(f"freeze.{key} 应为 {lo}–{hi}。")
    with Image.open(options["matte"], formats=["PNG"]) as m:
        if (m.size != size or m.n_frames != 1 or m.mode != "L"
                or "transparency" in m.info):
            raise ValueError(f"请使用与画面 {size[0]}×{size[1]} 对齐的单帧 8 位灰度 PNG。")
        low, high = m.getextrema()
        if low >= 128 or high < 128:
            raise ValueError("遮罩需要黑色背景和白色前景。")
    return round(options.get("at", 2.0) * 30)


def _curve(t, start, span):
    q = max(0., min(1., (t - start) / span))
    return q * q * (3 - 2 * q)


def _face(text, path, display):
    # No embedded font files. Detect missing glyphs before rendering the card.
    families = ([str(path)] if path else
                (["Songti.ttc", "Georgia Bold.ttf", "DejaVuSerif-Bold.ttf"] if display else [])
                + ["Arial Bold.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf",
                   "NotoSansCJK-Bold.ttc", "msyhbd.ttc", "STHeiti Medium.ttc",
                   "Hiragino Sans GB.ttc", "wqy-zenhei.ttc"])
    for family in families:
        try:
            probe = ImageFont.truetype(family, 44)
        except OSError:
            continue
        missing = bytes(probe.getmask(chr(0x10ffff)))
        if all(bytes(probe.getmask(c)) not in (b"", missing)
               for c in set(text) if not c.isspace()):
            return family
    raise ValueError("角色名或介绍缺少字形，请提供覆盖全部文字的本地 font 字体路径。")


def _text(s, family, height, limit, name=False):
    """Rasterize a line once, with stops for revealing whole letters."""
    font = ImageFont.truetype(family, 240)
    stroke = 3 if name else 4
    left, top, right, bottom = font.getbbox(s, stroke_width=stroke)
    box = (right-left, bottom-top)
    scale = min(height/box[1], limit/box[0])
    size = tuple(max(1, round(d*scale)) for d in box)
    stops = [round((font.getlength(s[:i+1])-left)*scale) for i in range(len(s))]
    stops[-1] = size[0]
    ink = Image.new("L", box)
    ImageDraw.Draw(ink).text((-left, -top), s, font=font, fill=255, stroke_width=stroke)
    ink = ink.resize(size, Image.Resampling.LANCZOS)
    layer = Image.new("RGBA", size, "#fffaf0" if name else "#ffffff")
    # An ideographic space separates a short label from its value.
    if not name and "\u3000" in s:
        end = min(size[0], stops[s.index("\u3000")])
        layer.paste("#ffde72", (0, 0, end, size[1]))
    layer.putalpha(ink)
    return layer, stops


def _paint(w, h):
    """A stable, irregular gouache swatch with separate dry bristles."""
    rng = random.Random(81)
    layer = Image.new("RGBA", (w, h))
    draw = ImageDraw.Draw(layer)
    def stroke(cy, depth, slope, tint, reach, bend, light=False):
        # Bundles of dry hairs share curvature but run out at different places.
        for _ in range(72):
            u = rng.uniform(-1, 1)
            s = rng.uniform(-.04, .085) + .06*abs(u)
            end = reach - abs(u)**4*.09 + rng.uniform(-.08, .06)
            y = cy + u*depth
            for _ in range(5):
                a, b = s+rng.uniform(-.024, .024), end+rng.uniform(-.03,.03)
                amp = bend+rng.uniform(-.007, .007)
                base = y + rng.uniform(-.008, .008)
                points = []
                for i in range(10):
                    x = a+(b-a)*i/9
                    z = base + x*slope + amp*math.sin(math.pi*x)
                    points.append((round(x*w), round(z*h)))
                weight = h*rng.uniform(.001,.004 if light else .012)
                draw.line(points, fill=tint, width=max(1, round(weight)), joint="curve")

    # Solid ink behind the text, with dry texture reserved for the edges.
    draw.polygon([(round(w*x),round(h*y)) for x,y in
                  [(.135,.219),(.416,.158),(.826,.124),(.835,.769),(.135,.799)]],
                 fill="#0759b7")
    stroke(.21, .045, -.132, "#69d9ff", .93, -.022, True)
    stroke(.79, .12, -.038, "#053877", .95, .011)
    stroke(.32, .14, -.101, "#168edc", .97, -.033)
    stroke(.55, .25, -.09, "#0262ae", 1.02, -.01)
    stroke(.54, .267, -.066, "#0a56bd", .91, .012)
    stroke(.88, .018, -.004, "#1684d4", .77, -.031, True)
    for _ in range(95):
        x = rng.choice((rng.uniform(.77, .995), rng.uniform(.025, .35)))
        y = rng.choice((rng.uniform(.08,.22)-.08*x, rng.uniform(.83, .965)-.04*x))
        r = h*rng.uniform(.0006,.005)
        draw.ellipse((x*w-r*2,y*h-r,x*w+r*2,y*h+r), fill=rng.choice(
            ("#459cee","#a0ddff","#045fa6")))
    # Cross-grain streaks remain locked to the printed card, not to the time.
    a = np.asarray(layer, dtype=np.float32)
    seed = np.random.default_rng(47)
    paper = seed.normal(0, 4, (h, w, 1))
    grain = seed.normal(0, 3, (h, 1, 1))
    x = np.linspace(0, 1, w)[None, :, None]
    a[:, :, :3] = a[:, :, :3]*(1.20-.44*x) + paper + grain
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"))


def _accent(layer, x, y, scale, width, ornament):
    pen = ImageDraw.Draw(layer)
    def path(pts, weight, fill):
        pen.line([(round(x+i*scale), round(y+j*scale)) for i,j in pts], fill=fill,
                 width=max(1, round(weight*scale)), joint="curve")
    yellow = "#ffdb53"
    path([(-4,0),(width*.42,-8),(width*.94,-5),(width+20,-1),
          (width*.53,-1),(26,5)], 7, yellow)
    path([(width*.58,7),(width*.88,5),(width+16,11)], 3, yellow)
    if ornament:
        # Hand-drawn five-loop flower with a dot of pollen.
        cx, cy = width+108, -106
        petals = []
        for t in np.linspace(0, 2*math.pi, 301):
            radius = 40 + 29*math.cos(5*t+.6) + 3*math.sin(3*t)
            petals.append((cx+radius*math.cos(t), cy+radius*math.sin(t)))
        path(petals, 7, yellow)
        path([(cx-5,cy),(cx+6,cy-2)], 9, "#fffcef")
        path([(cx+64,cy-52),(cx+90,cy-84)], 7, yellow)
        path([(cx+80,cy-21),(cx+123,cy-30)], 6, yellow)


def _layout(size, title, rows, font, right):
    w, h = size
    tall = h > w
    # Work in a common 1080-unit coordinate system for both orientations.
    k = min(size)/1080
    max_width = 700 if tall else 610
    x = (191 if tall else 243 if right else 1074)
    baseline = (1378 if tall else 511) + (2-len(rows))*48
    text = []
    for i, s in enumerate([title, *rows]):
        family = _face(s, font, i == 0)
        art, stops = _text(s, family, (164 if not i else 66)*k, max_width*k, i == 0)
        at = (round(k*x), round(k*(baseline+(45+(i-1)*105 if i else -37))) -
              (0 if i else art.height))
        text.append((art, stops, at))
    flair = Image.new("RGBA", size)
    name_width = text[0][0].width/k
    _accent(flair, x*k, (baseline-10)*k, k, name_width, name_width+238 < max_width)
    width, height = round(k*1140), round(k*742)
    start = (round((x-275)*k), round((baseline-357)*k))
    return text, flair, _paint(width, height), start


def _portrait(frame, matte):
    # Stroke only on the exterior of the silhouette. The small mask is used
    # solely to expand the white border; the photograph stays full resolution.
    unit = min(frame.size)/1080
    mask = matte.resize(tuple(max(1, x//3) for x in matte.size))
    delta = max(1, round(6*unit))
    rim = mask.filter(ImageFilter.MaxFilter(2*delta+1)).resize(
        matte.size, Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(max(.4, unit)))
    shade = Image.new("RGBA", frame.size, "#120d24")
    shadow = Image.new("L", frame.size)
    shadow.paste(rim, (round(13*unit),round(21*unit)))
    shade.putalpha(shadow.filter(ImageFilter.GaussianBlur(21*unit)).point(lambda v:v*.5))
    outline = Image.new("RGBA", frame.size, "#fffdf7")
    outline.putalpha(rim)
    shade.alpha_composite(outline)
    cutout = frame.convert("RGBA")
    cutout.putalpha(matte)
    shade.alpha_composite(cutout)
    return shade


def _place(layer, dx, scale):
    w, h = layer.size
    # A single rigid editorial move of the entire freeze card; no pose animation.
    return layer.transform((w, h), Image.Transform.AFFINE,
                           (1/scale, 0, w/2-(w/2+dx)/scale,
                            0, 1/scale, h/2-h/(2*scale)),
                           Image.Resampling.BICUBIC)


def _frames(frame, title, font, options):
    size = w, h = frame.size
    at = validate(options, size)
    if not _line(title, 16):
        raise ValueError("角色名请使用 1–16 字的单行文本。")
    right = options.get("side") == "right"
    direction = 1 if right else -1
    shift = direction * w * options.get("shift", .16)
    zoom = options.get("zoom", 1.08)
    rows = [s.strip() for s in options.get("lines", [])]
    text, flair, paint, offset = _layout(size, title.strip(), rows, font, right)
    with Image.open(options["matte"]) as mask:
        subject = _portrait(frame, mask)
    full = frame.convert("RGBA")
    blurred = ImageEnhance.Brightness(frame.filter(
        ImageFilter.GaussianBlur(min(size)*.023))).enhance(.69).convert("RGBA")
    empty = Image.new("RGBA", size)
    for _ in range(at):
        yield empty
    locked = None
    for i in range(120 - at):
        t = i / (120-at)
        blur = _curve(t, 0, .085)
        push = _curve(t, .015, .21)
        out = Image.blend(full, blurred, blur) if blur < 1 else blurred.copy()
        if push == 1 and locked is None:
            locked = _place(subject, shift, zoom)
        person = locked if locked is not None else _place(subject, shift*push, 1+(zoom-1)*push)
        if h > w:
            out.alpha_composite(person)
        q = _curve(t, .105, .20)
        if q:
            x, y = offset
            if right:
                x = round(-paint.width*(1-q) + x*q)
            else:
                x = round(w*(1-q) + x*q)
            out.alpha_composite(paint, (x, y))
        if h <= w:
            out.alpha_composite(person)
        if t >= .385:
            out.alpha_composite(flair)
        for n, (art, stops, pos) in enumerate(text):
            phase = (t - (.25, .425, .58)[n]) / .145
            if phase < 0:
                continue
            end = stops[min(len(stops)-1, int(phase*len(stops)))]
            if end > 0:
                out.alpha_composite(art.crop((0, 0, min(end,art.width), art.height)), pos)
        yield out


def make_overlay(path, width, height, fps, title, font, ffmpeg, *, options, first_frame):
    if fps != 30 or first_frame.size != (width, height):
        raise ValueError("定格帧画幅错误或帧率非 30 fps。")
    frames = _frames(first_frame, title, font, options)
    write_overlay(path, width, height, fps, frames, ffmpeg)
