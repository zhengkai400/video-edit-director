"""E01: close two black panels around a title cut from the live video.

A black overlay outside the lettering implements the same operation as a
multiply blend against white text on black. Neither the source nor its audio
is duplicated, frozen or retimed by the effect.
"""
from pathlib import Path
import xml.etree.ElementTree as ET

from PIL import Image, ImageChops, ImageDraw

from overlay import write_overlay


def validate(options):
    if not isinstance(options, dict) or set(options) - {"close", "width", "subtitle"}:
        raise ValueError("curtain 仅支持 close、width 和 subtitle。")
    cfg = dict({"close": [.65, 2.65], "width": .84, "subtitle": ""}, **options)
    times = cfg["close"]
    if not (isinstance(times, list) and len(times) == 2
            and all(type(n) in (int, float) and 0 <= n <= 4 for n in times)
            and times[1] - times[0] >= .1 and times[1] <= 3.9):
        raise ValueError("close 为尾段内 [起始秒, 合拢秒]，至少 0.1 秒，最晚 3.9 秒合拢。")
    if type(cfg["width"]) not in (float, int) or not .2 <= cfg["width"] <= .96:
        raise ValueError("curtain.width 须为 0.2–0.96 的画宽比例。")
    sub = cfg["subtitle"]
    if not isinstance(sub, str) or len(sub) > 60 or not sub.replace("　", " ").isprintable():
        raise ValueError("curtain.subtitle 仅支持单行，最多 60 个字符。")
    cfg["subtitle"] = sub.strip()
    return cfg


def _ink():
    from doodle import _contours, _pixels
    path = Path(__file__).resolve().parents[1] / "assets" / "zaijian.svg"
    svg = ET.parse(path).getroot()
    _, _, w, h = map(float, svg.attrib["viewBox"].split())
    ink = Image.new("L", (round(w*4), round(h*4)))
    draw = ImageDraw.Draw(ink)
    for element in svg.iterfind(".//{*}path"):
        for shape in _contours(element.attrib["d"]):
            draw.polygon(_pixels(4*shape), fill=255)
    return ink.crop(ink.getbbox())


def _letters(text, font, italic=False):
    from doodle import _typeset
    if not italic:
        return _typeset(text, font)
    candidates = ([str(font)] if font else []) + [
        "Georgia Bold Italic.ttf", "georgiaz.ttf", "DejaVuSerif-BoldItalic.ttf",
        "LiberationSerif-BoldItalic.ttf", "Times New Roman Bold Italic.ttf"]
    for name in candidates:
        try:
            return _typeset(text, name)
        except ValueError:
            continue
    return _typeset(text, font)


def _fit(ink, max_w, max_h):
    ink = ink.crop(ink.getbbox())
    scale = min(max_w/ink.width, max_h/ink.height)
    return ink.resize(tuple(max(1, round(x*scale)) for x in ink.size),
                      Image.Resampling.LANCZOS)


def _window(size, title, font, cfg):
    """One fixed aperture for both panels, preserving negative spaces."""
    if (not isinstance(title, str) or not title.strip() or len(title) > 32
            or not title.replace("　", " ").isprintable()):
        raise ValueError("闭幕片名须为 1–32 个字符的单行文字。")
    w, h = size
    title = title.strip().replace("　", " ")
    sub = cfg["subtitle"].replace("　", " ")
    special = title == "后会有期" and not font
    main = _ink() if special else _letters(title, font)
    label = _fit(main, w*cfg["width"], h*(.59 if sub else .68))
    total = label.height
    if sub:
        base = min(w, h)
        secondary = _fit(_letters(sub, font, True), min(.52, cfg["width"])*w, .065*base)
        total += round(.043*base) + secondary.height
    window = Image.new("L", size)
    top = round((h-total)/2)
    window.paste(label, ((w-label.width)//2, top))
    if sub:
        window.paste(secondary, ((w-secondary.width)//2, top+total-secondary.height))
    return window


def _panels(h, depth):
    """Fractional coverage at the two horizontal leading edges."""
    line = Image.new("L", (1,h))
    whole = int(depth)
    if whole:
        line.paste(255, (0,0,1,whole))
        line.paste(255, (0,h-whole,1,h))
    if 2*whole < h:
        frac = (depth-whole) * (2 if 2*whole+1 == h else 1)
        level = round(frac*255)
        line.putpixel((0,whole), level)
        line.putpixel((0,h-1-whole), level)
    return line


def _frames(size, fps, title, font, options):
    cfg = validate(options)
    solid = ImageChops.invert(_window(size, title, font, cfg))
    start, finish = cfg["close"]
    for i in range(4*fps):
        t = (i/fps-start)/(finish-start)
        layer = Image.new("RGBA", size)
        if t >= 1:
            layer.putalpha(solid)
        elif t > 0:
            # A smooth, symmetric approach, with a sharp, gap-free final seam.
            depth = .5*size[1]*t*t*(3-2*t)
            panels = _panels(size[1], depth).resize(size, Image.Resampling.NEAREST)
            layer.putalpha(ImageChops.multiply(panels, solid))
        yield layer


def make_overlay(path, width, height, fps, title, font, ffmpeg, *, options):
    write_overlay(path, width, height, fps,
                  _frames((width, height), fps, title, font, options), ffmpeg)
