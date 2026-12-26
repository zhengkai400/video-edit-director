"""D02: a wet pane with live video in the lettering and a hand-wiped opening."""
import math

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from lettering import window_mask
from overlay import write_overlay


def _noise(size, rng, sx, sy):
    w, h = size
    data = rng.standard_normal((max(2, round(h/sy)), max(2, round(w/sx)))).astype('f')
    return np.asarray(Image.fromarray(data).resize(size, Image.Resampling.BICUBIC))


def _condensation(size, rng):
    """Draw water as a relief map. Small beads merge into running channels."""
    w, h = size
    k = min(size)/1080
    height = np.zeros((h,w), dtype='f')

    def drop(x, y, r, stretch):
        rx, ry = r, r*stretch
        left, top = max(0, int(x-rx*1.4)), max(0, int(y-ry*1.25))
        right, bottom = min(w, int(x+rx*1.4)+1), min(h, int(y+ry*1.2)+1)
        if right <= left or bottom <= top:
            return
        u = (np.arange(left, right, dtype='f')-x)/rx
        v = ((np.arange(top, bottom, dtype='f')-y)/ry)[:,None]
        # Larger drops taper toward their top, with a slightly irregular meniscus.
        u = (u + rng.uniform(-.17,.17)*v + .047*np.sin(4*v+rng.random()*6)) / (1+.14*v)
        profile = np.maximum(0., 1-u*u-v*v)
        stamp = r*.8*np.sqrt(profile)
        region = height[top:bottom,left:right]
        np.maximum(region, stamp, out=region)

    for _ in range(16):
        x0 = rng.uniform(0,w)
        end = rng.uniform(.12,1.4)*h
        start = end-rng.uniform(.24,1.15)*h
        r = rng.uniform(1.4,4.4)*k
        phase = rng.uniform(0,math.tau)
        for y in np.arange(start,end,max(1,k*2.1)):
            path = y/k
            x = x0 + k*(5*math.sin(path/45+phase)+2.5*math.sin(path/19)+1.2*math.cos(path/7+phase))
            drop(x,y,max(.7,r*(1+.27*math.sin(path/21+phase))),2.4)
        drop(x,end,max(.9,2.2*r),1.68)
    for n, a, b in [(950,.9,3.5),(320,3,7.6),(75,7.5,14.5)]:
        for _ in range(max(8, round(n*min(1,k)))):
            drop(rng.uniform(0,w),rng.uniform(0,h),k*rng.uniform(a,b),rng.uniform(.9,1.73))
    # Micro-beads accumulate in faint vertical tracks rather than a regular grid.
    for _ in range(125):
        x, y = rng.uniform(0,w), rng.uniform(0,h)
        for _ in range(max(3,round(26*min(1,k)))):
            drop(x+rng.normal(0,3*k), y+rng.normal(0,92*k), k*rng.uniform(.55,2.05),1.3)
    return height


def _glass(first_frame):
    size = w,h = first_frame.size
    k = min(size)/1080
    rng = np.random.default_rng(27061)
    # This still is only the surface of the pane. All clear areas show live footage.
    soft = np.asarray(first_frame.filter(ImageFilter.GaussianBlur(54*k)),dtype='f')
    value = soft[h//3:2*h//3,w//6:5*w//6].mean()
    tint = np.array((12,25,37) if value > 138 else (231,238,245),dtype='f')
    fog = soft*.47 + tint*.53
    if value > 138:
        # Milkiness scatters light into deep shadows; otherwise dark details
        # in the moving letterforms would disappear against the same dark pane.
        fog += .52*np.maximum(0, 135-soft.mean(axis=2))[:,:,None]
    noise = (5*_noise(size,rng,165*k,150*k) + 2*_noise(size,rng,32*k,65*k)
             + 3.75*_noise(size,rng,4*k,120*k) + 2.8*_noise(size,rng,1.25*k,3*k))
    noise += 2.15*rng.standard_normal((h,w)).astype('f')
    # Shadowed film toward the perimeter; slight luminance variation in the mist.
    yy,xx = np.ogrid[:h,:w]
    edge = ((xx/w-.5)**2+(yy/h-.5)**2).astype('f')
    fog += (noise-29*edge)[:,:,None]
    z = _condensation(size,rng)
    z *= 1 + .105*_noise(size,rng,4*k,4*k)
    gy,gx = np.gradient(z)
    norm = 1/np.sqrt(1+gx*gx+gy*gy)
    nx, ny = gx*norm, gy*norm
    wet = np.clip(z/max(.4,1.3*k),0,1)
    # Refract a softly focused copy, not the sharp subject. Model a dark top
    # rim, a lower caustic and a small reflection of the light source.
    fx = np.clip((xx-nx*(58*k+10*z)).astype(np.int32),0,w-1)
    fy = np.clip((yy-ny*(85*k+13*z)).astype(np.int32),0,h-1)
    refracted = soft[fy,fx]
    glint = np.exp(-((nx-.34)**2+(ny-.56)**2)*28)
    light = -15 - 79*ny - 18*nx + 128*glint + 42*np.maximum(0,-ny)**3
    fog += wet[:,:,None]*(.38*(refracted-fog)+light[:,:,None])
    return Image.fromarray(np.clip(fog,0,255).astype('uint8'))


def _stroke(size):
    """Normalized tip trajectory, alternating upward and downward arcs."""
    w,h = size
    top = [.331,.271,.231,.202,.213,.192,.218,.188,.219,.236,.284]
    low = [.626,.671,.707,.756,.771,.747,.787,.760,.782,.734,.688]
    knots = [(.152,.48)]
    for j,(up,down) in enumerate(zip(top,low)):
        knots.extend([(.163+.073*j,up),(.143+.068*j,down)])
    knots.append((.907,.36))
    result = []
    for j,((x0,y0),(x1,y1)) in enumerate(zip(knots,knots[1:])):
        for m in range(52):
            v = m/52
            a = .5-.5*math.cos(v*math.pi)
            bow = math.sin(v*math.pi)
            x = x0+(x1-x0)*a + .006*bow*math.sin(j*4.1)
            if w < h:
                x = .5 + (x-.5)*1.075
            y = y0+(y1-y0)*a
            radius = .047*w*(1+.044*math.sin(1.31*j+v))
            result.append((round(w*x),round(h*y),round(radius)))
    return result


def _windows(size, fps, title, font):
    w,h = size
    lettering = window_mask(size, title, font, slant=0., width=.645)
    # An open aperture has value 255. It never closes over an exposed region.
    scale = 2
    large = (w*scale,h*scale)
    swept = Image.new("L", large)
    draw = ImageDraw.Draw(swept)
    points = _stroke(large)
    idx = 0
    cleared = lettering
    for frame in range(4*fps):
        t = frame/fps
        if t < .66:
            yield lettering
            continue
        if t >= 3.64:
            yield Image.new("L",size,255)
            continue
        u = min(1.,(t-.66)/2.40)
        # Get to the subject early, then settle at the right edge.
        u += .126*math.sin(math.pi*u)
        stop = int(len(points)*u)
        while idx < stop:
            x,y,r = points[idx]
            draw.ellipse((x-r,y-r,x+r,y+r),fill=255)
            idx += 1
        if t <= 3.06:
            reveal = swept.resize(size, Image.Resampling.LANCZOS)
        else:
            # Only enlarge the wipe mask, never zoom the subject.
            v = (t-3.06)/.58
            zoom = 1 + (1.04 if w > h else 1.28)*v*v*(3-2*v)
            a,b = w/zoom,h/zoom
            reveal = swept.resize(size, Image.Resampling.BICUBIC, box=(w-a,h-b,w+a,h+b))
        cleared = ImageChops.lighter(cleared, reveal)
        yield cleared


def _frames(size, fps, title, font, first_frame):
    if first_frame.mode != 'RGB' or first_frame.size != size:
        raise ValueError("水雾层起始帧须为与项目尺寸相同的 RGB 画面。")
    glass = _glass(first_frame)
    k = min(size)/1080
    for opening in _windows(size,fps,title,font):
        # A narrow wet rim remains just OUTSIDE the wiped area.
        shade = opening.filter(ImageFilter.GaussianBlur(6*k))
        layer = Image.composite(Image.new('RGB',size,(19,29,37)),glass,
                                shade.point(lambda p: round(.6*p)))
        # The narrow band of moisture picks up a highlight on its bevel.
        lip = opening.filter(ImageFilter.GaussianBlur(max(.65, 3.5*k)))
        layer = Image.composite(Image.new('RGB',size,(240,246,250)),layer,
                                lip.point(lambda p: min(160,round(1.22*p))))
        layer.putalpha(ImageChops.invert(opening))
        yield layer


def make_overlay(path, width, height, fps, title, font, ffmpeg, *, first_frame):
    frames = _frames((width,height), fps, title, font, first_frame)
    write_overlay(path, width, height, fps, frames, ffmpeg)
