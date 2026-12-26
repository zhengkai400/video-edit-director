"""T01: opening cracks sweep through a moving image, leaving a live title.

The generated layer is pure black with variable coverage. Transparent facets
and the letterforms expose the same frame of the user's footage underneath.
"""
from dataclasses import dataclass
from math import cos, hypot, pi, sin
from random import Random

from PIL import Image, ImageChops, ImageDraw, ImageFont

from overlay import write_overlay


def _word(size, title, font):
    w, h = size
    window = Image.new("L", size)
    text = title.strip()
    if not text:
        return window
    if len(title) > 80 or not title.isprintable():
        raise ValueError("请使用不超过 80 个字符的单行片名。")
    candidates = [str(font)] if font else [
        "Arial Black.ttf", "ariblk.ttf", "DejaVuSans-Bold.ttf", "Impact.ttf", "impact.ttf",
        "LiberationSans-Bold.ttf", "NotoSansCJK-Bold.ttc", "STHeiti Medium.ttc",
        "msyhbd.ttc", "Hiragino Sans GB.ttc"]
    for name in candidates:
        try:
            probe = ImageFont.truetype(name, 40)
            missing = bytes(probe.getmask("\U0010ffff"))
            if all(bytes(probe.getmask(c)) != missing for c in set(text) if not c.isspace()):
                face = ImageFont.truetype(name, 350)
                break
        except OSError:
            continue
    else:
        raise ValueError("字体不支持此片名，请在 font 指定合适的本地字体文件。")
    l, t, r, b = face.getbbox(text)
    glyphs = Image.new("L", (max(1, r-l), max(1, b-t)))
    ImageDraw.Draw(glyphs).text((-l, -t), text, font=face, fill=255)
    if not glyphs.getbbox():
        raise ValueError("片名没有可见字形。")
    glyphs = glyphs.crop(glyphs.getbbox())
    # A modest forward lean is part of the title design, not a moving caption.
    slant = .17
    extra = round(glyphs.height*slant)
    glyphs = glyphs.transform((glyphs.width+extra, glyphs.height), Image.Transform.AFFINE,
                              (1, slant, -extra, 0, 1, 0), Image.Resampling.BICUBIC)
    scale = min((.71 if w > h else .84)*w/glyphs.width, .24*h/glyphs.height)
    stamp = glyphs.resize(tuple(max(1, round(n*scale)) for n in glyphs.size),
                          Image.Resampling.LANCZOS)
    window.paste(stamp, ((w-stamp.width)//2, (h-stamp.height)//2))
    return window


def _clip(poly, site, other):
    """Keep the half-plane closer to this site than to the adjacent site."""
    x, y = site
    dx, dy = other[0]-x, other[1]-y
    cut = dx*(x+.5*dx) + dy*(y+.5*dy)
    out = []
    a, b = poly[-1]
    u = a*dx+b*dy-cut
    for c, d in poly:
        v = c*dx+d*dy-cut
        if (u < 0) != (v < 0):
            f = u/(u-v)
            out.append((a+f*(c-a), b+f*(d-b)))
        if v < 0:
            out.append((c,d))
        a, b, u = c, d, v
    return out


def _cells(w, h, rng):
    # One jittered seed per tile. Visit nearby cells first, stopping once
    # the next bisector cannot reach the convex cell. Split some into slivers.
    side = (w*h/560)**.5
    cols, rows = max(1, round(w/side)), max(1, round(h/side))
    seeds = [((i+rng.uniform(.02,.98))*w/cols, (j+rng.uniform(.02,.98))*h/rows)
             for j in range(rows) for i in range(cols)]
    for x, y in seeds:
        poly = [(0.,0.), (w,0.), (w,h), (0.,h)]
        neighbors = sorted((hypot(u-x,v-y), u,v) for u,v in seeds if (u,v)!=(x,y))
        for dist,u,v in neighbors:
            if dist > 2*max(hypot(a-x,b-y) for a,b in poly):
                break
            poly = _clip(poly, (x,y), (u,v))
        if len(poly) >= 4 and rng.random() < .76:
            i = rng.randrange(len(poly))
            poly = poly[i:]+poly[:i]
            k = rng.randrange(2, len(poly)-1)
            yield poly[:k+1]
            yield poly[k:]+poly[:1]
        else:
            yield poly


@dataclass
class _Facet:
    points: list
    center: tuple
    start: float
    life: float
    velocity: tuple
    spin: float
    tilt: float
    gravity: float

    def project(self, age):
        # Facets separate along individual trajectories and tumble edge-on
        # in depth as gravity draws the slower ones down.
        t = age / self.life
        x, y = self.center
        dx, dy = self.velocity
        x += dx*t
        y += dy*t + self.gravity*t*t
        theta = self.spin*t
        a, b = cos(theta), sin(theta)
        tilt = cos(self.tilt*t)
        scale = (1-t**1.45)**.86
        poly = [(round(x+scale*(a*u-b*tilt*v)), round(y+scale*(b*u+a*tilt*v)))
                for u,v in self.points]
        light = (.53+.47*abs(tilt)) * min(1., (1-t)*5)
        return poly, round(255*light)


def _facets(size):
    w,h = size
    rng = Random(61029)
    unit = (w*h)**.5
    for poly in _cells(w,h,rng):
        x = sum(p[0] for p in poly)/len(poly)
        y = sum(p[1] for p in poly)/len(poly)
        u, v = x/w, y/h
        # A single coherent front, not a crossfade or random full-frame noise.
        curve = .097*sin(v*7.4+u*5.2) + .047*cos(v*18-u*8.1)
        start = max(.32, .45+2.18*u+curve+rng.uniform(-.089,.089))
        life = min(3.57-start, rng.uniform(.56,.98) + .23*rng.random()**6)
        wind = rng.uniform(-.092,.123) + .046*(u-.4)
        vel = (wind*unit, (rng.uniform(-.20,.11)+.11*(v-.5))*unit)
        yield _Facet([(a-x,b-y) for a,b in poly], (x,y), start, life, vel,
                     rng.choice([-1,1])*rng.uniform(.8,2.7)*pi,
                     rng.uniform(.8,2.6)*pi, unit*rng.uniform(.035,.112))


def _frames(size, fps, title, font):
    big = tuple(n*2 for n in size)
    lettering = _word(size, title, font)
    facets = sorted(_facets(big), key=lambda f:f.start)
    rest = Image.new("L", big, 255)
    draw = ImageDraw.Draw(rest)
    pos, flying = 0, []
    for i in range(4*fps):
        now = i/fps
        while pos < len(facets) and facets[pos].start <= now:
            part = facets[pos]
            draw.polygon(part.project(0)[0], fill=0)
            flying.append(part)
            pos += 1
        flying = [p for p in flying if now < p.start+p.life]
        frame = Image.new("RGBA", size)
        if pos:
            if not flying and pos == len(facets):
                opening = lettering
            else:
                surface = rest.copy()
                paint = ImageDraw.Draw(surface)
                for part in flying:
                    points, intensity = part.project(now-part.start)
                    paint.polygon(points, fill=intensity)
                opening = ImageChops.lighter(lettering, surface.resize(size, Image.Resampling.LANCZOS))
            frame.putalpha(ImageChops.invert(opening))
        yield frame


def make_overlay(path, width, height, fps, title="WILD TIDE", font=None, ffmpeg="ffmpeg"):
    write_overlay(path, width, height, fps, _frames((width,height),fps,title,font), ffmpeg)
