"""Four-second handwriting reveal. Only the aperture moves, never the footage."""
import math
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ASSETS = Path(__file__).resolve().parents[1] / "assets"
CENTER = np.array([360.0, 202.5])  # strokes.svg viewBox
AA = 2


def _contours(data):
    """Flatten the assets' explicit absolute SVG commands, preserving pen lifts."""
    tokens = iter(re.findall(r"[A-Za-z]|-?(?:\d+\.?\d*|\.\d+)", data))
    u = np.linspace(0, 1, 49)[1:, None]
    v = 1 - u
    points = []

    def point():
        return np.array([float(next(tokens)), float(next(tokens))])

    for op in tokens:
        if op in ("M", "Z"):
            if points:
                yield np.array(points)
            points = [point()] if op == "M" else []
        elif op == "L":
            points.append(point())
        elif op == "Q":
            a, b, c = points[-1], point(), point()
            points.extend(v*v*a + 2*v*u*b + u*u*c)
        elif op == "C":
            a, b, c, d = points[-1], point(), point(), point()
            points.extend(v**3*a + 3*v*v*u*b + 3*v*u*u*c + u**3*d)
        else:
            raise ValueError(f"Unsupported SVG command: {op}. Use M L Q C Z.")
    if points:
        yield np.array(points)


def _pixels(points):
    return list(map(tuple, np.rint(points).astype(int).tolist()))


@dataclass
class _Stroke:
    points: np.ndarray
    positions: np.ndarray
    start: float
    stop: float
    width: float
    broad: bool

    def at(self, time):
        """Pen location by arc length, not by unevenly spaced Bézier vertices."""
        a = min(1.0, max(0.0, (time - self.start) / (self.stop - self.start)))
        a -= (0.11 if self.broad else 0.50) * math.sin(math.tau * a) / math.tau
        idx = max(1, np.searchsorted(self.positions, a))
        left, right = self.positions[idx-1:idx+1]
        p, q = self.points[idx-1:idx+1]
        return idx, p + (q - p) * ((a - left) / (right - left))


def _read_strokes():
    for layer in ET.parse(ASSETS / "strokes.svg").iterfind(".//{*}g"):
        for path in layer.iterfind("{*}path"):
            points, = _contours(path.attrib["d"])
            distances = np.r_[0, np.linalg.norm(np.diff(points, axis=0), axis=1).cumsum()]
            start, stop = float(path.attrib["data-in"]), float(path.attrib["data-out"])
            if stop <= start or len(points) < 2 or not np.all(np.diff(distances) > 0):
                raise ValueError(f"Invalid stroke: {path.get('id')}")
            yield _Stroke(points - CENTER, distances / distances[-1], start, stop,
                          float(layer.attrib["stroke-width"]), layer.get("id") == "scrub")


def _paint(draw, stroke, time, scale, origin):
    diameter = max(1, round(stroke.width * scale))
    radius = diameter / 2

    def dab(position, amount):
        x, y = position * scale + origin
        draw.ellipse((round(x-radius), round(y-radius), round(x+radius), round(y+radius)),
                     fill=amount)

    # Integrate a short shutter interval at the moving nib only.
    if stroke.start <= time <= stroke.stop:
        samples = 24 if stroke.broad else 8
        for i in range(samples - 1):
            _, pen = stroke.at(time + (.5 - (i + .5) / samples) * .0024)
            dab(pen, round(255 * (i + 1) / samples))
        time -= .0012
    idx, pen = stroke.at(time)
    points = np.vstack((stroke.points[:idx], pen))
    draw.line(_pixels(points * scale + origin), fill=255, width=diameter, joint="curve")
    dab(stroke.points[0], 255)
    dab(pen, 255)


def _alpha(strokes, size, time):
    if time >= 3.49:
        return Image.new("L", size, 0)
    w, h = size
    # In portrait the writing stays horizontal. Only the final aperture needs
    # a larger expansion to reach the top and bottom of the tall canvas.
    base = min(w / 630, h / 405)
    end = max(w / 335, h / 155)
    u = min(1.0, max(0.0, (time - 2.556) / .932))
    eased = u - .64 * math.sin(math.tau * u) / math.tau
    scale = AA * base * (end / base) ** eased
    window = Image.new("L", (w * AA, h * AA))
    draw = ImageDraw.Draw(window)
    origin = np.array(window.size) / 2
    for stroke in reversed(strokes):
        if time > stroke.start:
            _paint(draw, stroke, time, scale, origin)
    return ImageChops.invert(window.resize(size, Image.Resampling.LANCZOS))


def _wordmark():
    svg = ET.parse(ASSETS / "wordmark.svg")
    width, height = map(int, svg.getroot().get("viewBox").split()[2:])
    image = Image.new("L", (width * 2, height * 2))
    draw = ImageDraw.Draw(image)
    for glyph in svg.iterfind("{*}path"):
        for n, contour in enumerate(_contours(glyph.attrib["d"])):
            draw.polygon(_pixels(contour * 2), fill=0 if n else 255)
    return image


def _typeset(text, font):
    if len(text) > 80 or not text.isprintable():
        raise ValueError("Use a single-line title of at most 80 characters.")
    names = [str(font)] if font else [
        "Georgia Bold.ttf", "georgiab.ttf", "DejaVuSerif-Bold.ttf", "LiberationSerif-Bold.ttf",
        "NotoSansCJK-Bold.ttc", "Hiragino Sans GB.ttc", "msyhbd.ttc", "STHeiti Medium.ttc",
    ]
    for name in names:
        try:
            probe = ImageFont.truetype(name, 40)
            missing = bytes(probe.getmask("\U0010ffff"))
            if any(bytes(probe.getmask(ch)) == missing for ch in set(text) if not ch.isspace()):
                continue
            face = ImageFont.truetype(name, 384)
        except OSError:
            continue
        x0, y0, x1, y1 = face.getbbox(text)
        mask = Image.new("L", (x1 - x0, y1 - y0))
        ImageDraw.Draw(mask).text((-x0, -y0), text, font=face, fill=255)
        if mask.getbbox():
            return mask
    raise ValueError("No usable font covers this title. Supply a compatible TTF/OTF font path.")


def _title(text, font, unit):
    if not text.strip():
        return None
    mask = _wordmark() if text == "My Vlog" and not font else _typeset(text, font)
    mask = mask.crop(mask.getbbox())
    ratio = min(unit * 755 / mask.width, unit * 195 / mask.height)
    mask = mask.resize(tuple(max(1, round(s * ratio)) for s in mask.size), Image.Resampling.LANCZOS)
    pad = round(68 * unit)
    shadow = Image.new("L", (mask.width + 2*pad, mask.height + 2*pad))
    shadow.paste(mask, (pad, pad + round(6 * unit)))
    layer = Image.new("RGBA", shadow.size, (5, 19, 32, 0))
    layer.putalpha(shadow.filter(ImageFilter.GaussianBlur(14 * unit)).point(lambda x: x * .51))
    white = Image.new("RGBA", mask.size, "white")
    white.putalpha(mask)
    layer.alpha_composite(white, (pad, pad))
    return layer


def _frames(size, fps, title, font):
    width, height = size
    unit = min(width / 1080, height / 1080)
    strokes = list(_read_strokes())
    mark = _title(title, font, unit)
    for i in range(4 * fps):
        time = (i + .5) / fps
        frame = Image.new("RGBA", size)
        frame.putalpha(_alpha(strokes, size, time))
        if mark and time > 3.105:
            remaining = max(0.0, 1 - (time - 3.105) / .509)
            top = round((height - mark.height) / 2 + unit * (9 + 276 * remaining**3.1))
            visible = min(mark.height, round(height / 2 + 188 * unit) - top)
            if visible > 0:
                frame.alpha_composite(mark, ((width - mark.width) // 2, top),
                                      (0, 0, mark.width, visible))
        yield frame


def make_overlay(path: Path, width: int, height: int, fps: int, title: str = "My Vlog",
                 font: Optional[str] = None, ffmpeg: str = "ffmpeg") -> None:
    """Write a silent 4 s ProRes 4444 MOV with straight alpha; never overwrite."""
    if not all(isinstance(v, int) and v > 0 for v in (width, height, fps)):
        raise ValueError("width, height and fps must be positive integers")
    path = Path(path)
    if path.exists():
        raise FileExistsError(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as temp:
        movie = Path(temp) / "overlay.mov"
        cmd = [ffmpeg, "-v", "error", "-n", "-f", "rawvideo", "-pix_fmt", "rgba",
               "-s", f"{width}x{height}", "-r", str(fps), "-i", "pipe:0", "-an",
               "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuva444p10le",
               "-c:v", "prores_ks", "-profile:v", "4", "-threads", "4", "-qscale:v", "6",
               "-alpha_bits", "16", "-colorspace", "bt709", "-color_trc", "bt709",
               "-color_primaries", "bt709", "-color_range", "tv", str(movie)]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
            try:
                with proc.stdin:
                    for frame in _frames((width, height), fps, title, font):
                        proc.stdin.write(frame.tobytes())
            except BrokenPipeError:
                raise subprocess.CalledProcessError(proc.wait(), cmd) from None
            if proc.wait():
                raise subprocess.CalledProcessError(proc.returncode, cmd)
        with movie.open("rb") as source, path.open("xb") as dest:
            shutil.copyfileobj(source, dest)
