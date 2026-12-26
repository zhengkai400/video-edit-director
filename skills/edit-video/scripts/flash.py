"""D04. A split aperture, physically projected photo cards, then the live shot.

The template owns only the lead-in; it consumes no time from the first shot.
No downloads, optical flow, pre-rendered templates or GPU are required.
"""
import math
from pathlib import Path
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

from overlay import write_overlay


def timing(options, fps):
    """Return the first carousel and first live frame, both zero-based."""
    if not isinstance(options, dict) or set(options) - {"cover", "photos", "step", "axis"}:
        raise ValueError("flash: cover, photos, step, axis")
    photos = options.get("photos")
    if not options.get("cover") or not isinstance(photos, list) or not 2 <= len(photos) <= 60:
        raise ValueError("请提供一张封面和 2–60 张快闪照片。")
    if options.get("axis", "y") not in ("x", "y"):
        raise ValueError("axis: x / y")
    step = options.get("step", .1)
    if type(step) not in (int, float) or not 0 < step <= 1.25 or step * fps < 1:
        raise ValueError("每张照片至少一帧，最多 1.25 秒。")
    split = round(step * fps) * len(photos)
    if not .4 <= split / fps <= 2.5:
        raise ValueError("按每张整帧计，快闪合计需为 0.4–2.5 秒。请调整张数或 step。")
    return [split, split + round(61 * fps / 30)]


def _ease(t, lo, hi):
    u = min(1., max(0., (t-lo)/(hi-lo)))
    return u*u*(3-2*u)


def _photo(path, size):
    with Image.open(path) as f:
        if f.format not in {"JPEG", "PNG", "WEBP"} or getattr(f, "is_animated", False):
            raise ValueError("请提供静态 JPEG、PNG 或 WebP：" + Path(path).name)
        img = ImageOps.exif_transpose(f).convert("RGB")
    return ImageOps.fit(img, size, method=Image.Resampling.LANCZOS)


def _split(cover, photo, progress, axis):
    """The poster stays still. A narrow contact shadow travels with each edge."""
    w, h = cover.size
    n = h if axis == "y" else w
    radius = n*.51*progress
    d = radius - np.abs(np.arange(n) + .5 - n/2)
    mask = Image.fromarray(np.uint8(np.clip(d+.5, 0., 1.)*255)[None, :])
    shade = np.clip((d+.5)/max(1,n*.038), 0., 1.)
    fade = Image.fromarray(np.uint8(255*(1-.48*(1-shade)**2))[None, :])
    if axis == "y":
        mask, fade = (x.transpose(Image.Transpose.TRANSPOSE) for x in (mask, fade))
    mask, fade = (x.resize((w,h), Image.Resampling.NEAREST) for x in (mask, fade))
    front = Image.composite(photo, Image.new("RGB", (w,h)), fade)
    return Image.composite(front, cover, mask).convert("RGBA")


def _letter_art():
    """Original hand-drawn default title, so CJK display needs no installed font."""
    from doodle import _contours
    path = Path(__file__).resolve().parents[1] / "assets/travel.svg"
    art = []
    for group in ET.parse(path).iterfind("{*}g"):
        lines = list(_contours(group.find("{*}path").get("d")))
        all_xy = np.vstack(lines)
        lo, hi = all_xy.min(0), all_xy.max(0)
        mid = (lo[0]+hi[0])/2
        sprite = Image.new("RGBA", (3*int(hi[0]-lo[0]+68), 3*258))
        draw = ImageDraw.Draw(sprite)
        for radius, color in [(21, "#11151e"), (18, "#ffcf13"), (11, "#111218")]:
            r = 3*radius
            for line in lines:
                xy = np.rint((line-[mid,110])*3+np.array(sprite.size)/2).astype(int).tolist()
                draw.line(list(map(tuple,xy)),color,2*r,joint="curve")
                for x,y in (xy[0],xy[-1]):
                    draw.ellipse((x-r,y-r,x+r,y+r),color)
        art.append((mid/824-.5, sprite, 2472))
    return art


def _letters(text, font):
    if not text.strip():
        return []
    if not text.isprintable() or len(text) > 24:
        raise ValueError("开屏快闪标题请使用单行，最多 24 个字符。")
    if not font and text.strip() in ("旅行 Vlog", "旅行Vlog"):
        return _letter_art()
    candidates = [str(font)] if font else [
        "Arial Rounded Bold.ttf", "DejaVuSans-Bold.ttf", "arialbd.ttf",
        "NotoSansCJK-Bold.ttc", "msyhbd.ttc", "STHeiti Medium.ttc", "Hiragino Sans GB.ttc"]
    for name in candidates:
        try:
            face = ImageFont.truetype(name, 288)
            missing = bytes(face.getmask(chr(0x10ffff)))
            if all(bytes(face.getmask(c)) != missing for c in set(text) if not c.isspace()):
                break
        except OSError:
            pass
    else:
        raise ValueError("本机无相应字形，请使用 font 指定本地字体。")
    widths = [face.getlength(c)+20 for c in text]
    length = sum(widths)
    result = []
    x = 0
    for c, width in zip(text, widths):
        if not c.isspace():
            im = Image.new("RGBA",(round(width)+110,512))
            pen = ImageDraw.Draw(im)
            for stroke,color in [(24,"#11151e"),(19,"#ffcf13"),(5,"#111218")]:
                pen.text((im.width/2,im.height/2), c, font=face, anchor="mm",
                         fill="#111218", stroke_width=stroke, stroke_fill=color)
            result.append(((x+.5*width)/length-.5, im, max(length,1180)))
        x += width
    return result


def _title(canvas, letters, t):
    w,h = canvas.size
    span = min(w*.77, h*.915)
    for p, art, base in letters:
        k = _ease(t, .015+(p+.5)*.075, .145+(p+.5)*.075)
        k *= 1-_ease(t, .725+(p+.5)*.048, .843+(p+.5)*.048)
        if k < .02:
            continue
        wave = math.tau*(.84*p - 1.47*t)
        x = w*.5 + span*p
        y = h*.5 + span*(.055*math.sin(wave)-.097*p+.12*(1-k))
        factor = span/base*(.44+.56*k)
        tile = art.resize(tuple(max(1,round(i*factor)) for i in art.size), Image.Resampling.LANCZOS)
        tile = tile.rotate(6-11*math.cos(wave),resample=Image.Resampling.BICUBIC,expand=True)
        if k < 1:
            tile.putalpha(tile.getchannel("A").point(lambda a:a*k))
        canvas.alpha_composite(tile,(round(x-tile.width/2),round(y-tile.height/2)))


def _card(image, k=0.):
    """White enamel edge, rounded corners. The hero sheds both in the push-in."""
    w,h = image.size
    if k >= 1:
        return image.convert("RGBA")
    r = max(1, int(.065*min(w,h)*(1-k)))
    edge = max(1, round(min(w,h)*.017*(1-k)))
    photo = image.convert("RGBA")
    alpha = Image.new("L",(w,h))
    ImageDraw.Draw(alpha).rounded_rectangle((0,0,w-1,h-1),r,fill=255)
    ImageDraw.Draw(photo).rounded_rectangle((0,0,w-1,h-1),r,outline="#fffaf2",width=edge)
    photo.putalpha(alpha)
    return photo


def _warp(background, photo, points):
    """Project one rigid plane. Work only inside its on-screen bounding box."""
    left,top = np.maximum(0,np.floor(points.min(0)-1).astype(int))
    right,bottom = np.minimum(background.size,np.ceil(points.max(0)+1).astype(int))
    if right <= left or bottom <= top:
        return
    # A small supersampled patch smooths the very thin edges as cards turn.
    aa = 2 if right-left < 900 else 1
    x,y = ((points-[left,top])*aa).T
    # Render the same image on the reverse of the card without mirroring type.
    area = (x[1]-x[0])*(y[3]-y[0])-(x[3]-x[0])*(y[1]-y[0])
    if abs(area) < 2:
        return
    w,h = photo.size
    uv = [(0,0),(w,0),(w,h),(0,h)]
    if area < 0:
        uv = [uv[i] for i in [1,0,3,2]]
    matrix, values = [], []
    for a,b,(u,v) in zip(x,y,uv):
        matrix.extend([[a,b,1,0,0,0,-u*a,-u*b], [0,0,0,a,b,1,-v*a,-v*b]])
        values.extend([u,v])
    try:
        inv = np.linalg.solve(matrix, values)
    except np.linalg.LinAlgError:
        return
    size = (int(right-left),int(bottom-top))
    layer = photo.transform(tuple(n*aa for n in size),Image.Transform.PERSPECTIVE,
                            inv,Image.Resampling.BICUBIC)
    if aa > 1:
        layer = layer.resize(size,Image.Resampling.LANCZOS)
    background.alpha_composite(layer,(int(left),int(top)))


def _planes(size, t):
    """Pinhole camera over three staggered tiers of a rotating photo drum."""
    w,h = size
    unit = min(w/1360,h/1080)
    f, radius = 1840., 383.
    cx,cy = w/2,h/2
    grow = .18+.82*_ease(t, -.015,.155)
    push = _ease(t,.786,1.)
    # Constant angular velocity, with a braking interval as the hero arrives.
    spin = 6.75*(t-.77) if t < .67 else -3.375*max(0.,.87-t)**2/.2
    layers = []
    for j in range(12):
        row = [0,-1,1][j//4]
        theta = spin + (j%4)*math.pi/2 + row*.76
        sn,cs = math.sin(theta), math.cos(theta)
        x,z = radius*sn,radius*cs
        y = row*238 - 27*sn + 15*math.sin(2*theta+3*t)*(1-push)
        # The front card aligns to centre, then fills the exact target aspect.
        if j == 0:
            y *= 1-_ease(t,.69,.84)
        hw,hh = (188,106) if w>=h else (174,106)
        if j == 0 and w < h:
            hw,hh = 78,139
        local = np.array([[-hw,-hh],[hw,-hh],[hw,hh],[-hw,hh]])
        across,up = local.T
        perspective = f/(f-z+across*sn)
        corners = np.column_stack((x+across*cs,y+up))
        quad = corners*(grow*unit*perspective[:,None])+[cx,cy]
        depth = z
        if j == 0 and push:
            quad = (1-push)*quad+push*np.array([[0,0],[w,0],[w,h],[0,h]])
            depth += 500*push
        layers.append((depth,j,quad))
    return sorted(layers, key=lambda item:item[0])


def _stage(size):
    w,h = size
    y,x = np.ogrid[-1:1:complex(h),-1:1:complex(w)]
    bloom = np.exp(-4*(x*x+y*y))
    rgb = np.uint8(np.array([2,3,6])+bloom[:,:,None]*[14,19,28])
    return Image.fromarray(rgb).convert("RGBA")


def frames(size, fps, first_frame, title, font, options):
    split, lead = timing(options, fps)
    photos = options["photos"]
    step = split // len(photos)
    cover = _photo(options["cover"],size)
    axis = options.get("axis","y")
    for i, path in enumerate(photos):
        image = _photo(path, size)
        for j in range(step):
            u = (i*step+j)/(split-1)
            yield _split(cover,image,.024+.976*u,axis)
    letters = _letters(title,font)
    stage = _stage(size)
    deck = [None] + [_card(_photo(photos[round(j*(len(photos)-1)/10)],(752,424)))
                     for j in range(11)]
    hero = first_frame.convert("RGB")
    # Keep the high-resolution original for the push; use a mip level on orbit.
    small = _card(hero.resize(tuple(max(1,n//2) for n in hero.size),Image.Resampling.LANCZOS))
    for frame in range(lead-split):
        t = (frame+.5)/(lead-split)
        scene = stage.copy()
        deck[0] = small if t < .80 else _card(hero,_ease(t,.85,.986))
        for depth,j,points in _planes(size,t):
            _warp(scene, deck[j], points)
        _title(scene, letters, t)
        yield scene
    # Match the full preview window, even for short photo lists.
    for _ in range(fps*5-lead):
        yield Image.new("RGBA",size)


def make_overlay(path, width, height, fps, title, font, ffmpeg, *, first_frame, options):
    write_overlay(path,width,height,fps,
                  frames((width,height),fps,first_frame,title,font,options),ffmpeg)
