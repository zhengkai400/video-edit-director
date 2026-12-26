"""T02: a moving foreground with a title-shaped opening onto a second shot."""
import math
import subprocess

import numpy as np
from PIL import Image, ImageFilter, ImageOps

from lettering import window_mask
from overlay import write_overlay


def _focus(mask):
    """Find a solid stroke near the centre, even inside a title like 'GO GO'.

    A summed-area table tests every possible square of ink at a given radius.
    The final viewport must fit inside that square, not just hit one ink pixel.
    """
    w, h = mask.size
    l, t, r, b = mask.getbbox()
    ink = np.asarray(mask.crop((l, t, r, b))) == 255
    sat = np.pad(ink, ((1, 0), (1, 0))).cumsum(0, dtype=np.int32).cumsum(1, dtype=np.int32)

    def centres(radius):
        d = 2*radius + 1
        full = sat[d:, d:] - sat[d:, :-d] - sat[:-d, d:] + sat[:-d, :-d] == d*d
        y, x = np.nonzero(full)
        return x + radius + l, y + radius + t

    low, high = 0, min(ink.shape)//2 + 1
    while high - low > 1:
        k = (high + low)//2
        if centres(k)[0].size:
            low = k
        else:
            high = k
    if low < 3:
        raise ValueError("笔画太细，请缩短片名或选择更粗的字体。")
    # Prefer a slightly narrower central stem over a thick stroke at the edge.
    best = None
    for fraction in (1., .90, .80, .7, .6, .5):
        radius = max(3, round(low*fraction))
        x, y = centres(radius)
        distance = np.hypot(x-w/2, y-h/2)
        i = distance.argmin()
        score = distance[i] + (1-radius/low)*min(w, h)*.23
        if best is None or score < best[0]:
            best = (score, x[i]+.5, y[i]+.5, radius-1)
    return best[1:]


def _scale(sec, final):
    # Hold the complete title for reading. Match the velocity at the second key.
    if sec < .4:
        return 1.
    if sec <= 2.4:
        return 1 + 2.35*((sec-.4)/2)**1.55
    u = min(1., (sec-2.4)/1.16)
    speed = 2.35*1.55/2/3.35*1.16
    return 3.35 * math.exp(speed*u + (math.log(final/3.35)-speed)*u**2.1)


def apertures(size, fps, title, font):
    """Yield coverage of shot B. Only the shape scales; neither shot zooms."""
    if not title.strip():
        raise ValueError("文字穿梭需要非空片名。")
    width, height = size
    base = (2304, 1296) if width > height else (1296, 2304)
    mask = window_mask(base, title, font, slant=.18, width=.677, condensed=True)
    x, y, radius = _focus(mask)
    w, h = mask.size
    final = max(4., max(x, w-x, y, h-y)/radius)
    # Smooth coverage before extreme magnification. Interpolate this field
    # in float, then cut at half coverage to preserve the slanted edge.
    smooth = mask.filter(ImageFilter.GaussianBlur(1.85)).convert("F")
    for frame in range(fps*4):
        zoom = _scale(frame/fps, final)
        box = (x-x/zoom, y-y/zoom, x+(w-x)/zoom, y+(h-y)/zoom)
        magnification = zoom*width/w
        if magnification <= 1.25:
            aperture = mask.resize(size, Image.Resampling.LANCZOS, box=box)
        else:
            edge = smooth.resize(size, Image.Resampling.BICUBIC, box=box)
            contrast = min(38., 3.1*magnification)
            aperture = edge.point(lambda v: (v-127.5)*contrast+127.5).convert("L")
            if magnification < 2.25:
                sharp = mask.resize(size, Image.Resampling.LANCZOS, box=box)
                aperture = Image.blend(sharp, aperture, magnification-1.25)
        yield aperture


def _shift(mask, dx, dy):
    shifted = Image.new("L", mask.size)
    shifted.paste(mask, (dx, dy))
    return shifted


def _relief(scene, opening, sec):
    """Dark cast shadow and a fine light-catching upper-left bevel."""
    w, h = scene.size
    unit = min(w, h)/1080 * (1 + 2.3*min(1., sec/3.6)**3)
    small = opening.resize((w//4, h//4), Image.Resampling.BILINEAR)
    shade = _shift(small, round(3*unit), round(4*unit))
    shade = shade.filter(ImageFilter.GaussianBlur(max(1., 4.5*unit)))
    shade = shade.point(lambda v: v*.90).resize(scene.size, Image.Resampling.BILINEAR)
    scene.paste((6, 13, 24), mask=shade)
    rim = _shift(opening, -max(1, round(3.8*unit)), -max(1, round(3.1*unit)))
    scene.paste((255, 249, 232), mask=rim)
    scene.putalpha(ImageOps.invert(opening))
    return scene


def make_overlay(path, width, height, fps, title, font, ffmpeg, *, foreground):
    """Encode shot A with straight alpha; never write unmasked frames to disk."""
    size = (width, height)
    cmd = [*foreground, "-pix_fmt", "rgb24", "-f", "rawvideo", "-"]

    def frames():
        with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
            try:
                for i, hole in enumerate(apertures(size, fps, title, font)):
                    data = proc.stdout.read(width*height*3)
                    if len(data) != width*height*3:
                        raise ValueError("第一个镜头解码不足四秒。")
                    yield _relief(Image.frombytes("RGB", size, data), hole, i/fps)
            finally:
                proc.stdout.close()
            if proc.wait():
                raise subprocess.CalledProcessError(proc.returncode, cmd)

    write_overlay(path, width, height, fps, frames(), ffmpeg)
