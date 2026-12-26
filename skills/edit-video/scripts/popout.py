"""V01: dynamic letterbox and a title occluded by the real moving foreground.

A white subject in an aligned black-and-white matte punches through the graphic
layers. The source pixels, crop, motion and timing stay in the main video.
"""
import math
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from overlay import write_overlay

DEFAULTS = {
    "top": .38, "bottom": .18, "close": [.75,1.75], "reveal": [1.6,2.08],
    "release": [3.58,4.], "title_y": .39, "title_width": .70, "spill": "both",
}


def validate(options):
    if (not isinstance(options, dict) or set(options) - set(DEFAULTS) - {"matte"}
            or not isinstance(options.get("matte"), str) or not options["matte"].strip()):
        raise ValueError("popout 需提供 matte 遮罩视频，并仅使用已定义的参数。")
    o = {**DEFAULTS, **options}
    def valid(x, limit):
        return type(x) in (float,int) and 0 <= x <= limit and math.isfinite(x)
    if not all(valid(o[k],1) for k in ("top","bottom","title_width","title_y")):
        raise ValueError("黑边高度、片名宽度与纵坐标须为 0–1 的比例。")
    if not 0 < o["top"] + o["bottom"] <= .86 or o["title_width"] < .1:
        raise ValueError("画面须保留至少 14% 的开口，片名宽度至少 0.1。")
    if o["spill"] not in ("top","bottom","both"):
        raise ValueError("spill: top / bottom / both")
    if ((o["spill"] == "top" and not o["top"]) or
            (o["spill"] == "bottom" and not o["bottom"])):
        raise ValueError("指定出框方向的黑边不能为零。")
    for k in ("close","reveal","release"):
        pair = o[k]
        if not (isinstance(pair,list) and len(pair)==2 and
                all(valid(x,4) for x in pair) and pair[0]<pair[1]):
            raise ValueError(f"{k} 需要 0–4 秒内递增的起止时刻。")
    if max(o["close"][1],o["reveal"][1]) > o["release"][0]:
        raise ValueError("请在收框和片名入场完成后再开始还原画幅。")
    return o


def _matte(path, size, count, ffmpeg):
    """Never loop, pad or retime a missing frame in a tracked mask."""
    cmd = [ffmpeg, "-v","error","-nostdin","-xerror","-protocol_whitelist","file",
           "-noautorotate","-i",path,"-map","0:v:0","-an","-frames:v",str(count+1),
           "-fps_mode","passthrough","-pix_fmt","gray","-f","rawvideo","-"]
    n = size[0]*size[1]
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as proc:
        try:
            with proc.stdout:
                for i in range(count):
                    b = proc.stdout.read(n)
                    if len(b) != n:
                        raise ValueError(f"遮罩在第 {i+1} 帧不完整，应为 {count} 帧。")
                    yield Image.frombytes("L", size, b)
                if proc.stdout.read(n):
                    raise ValueError(f"遮罩超出 {count} 帧。")
        finally:
            if proc.poll() is None and not proc.stdout.closed:
                proc.stdout.close()
        if proc.wait():
            raise subprocess.CalledProcessError(proc.returncode,cmd)


def _ease(time, interval):
    a,b = interval
    u = max(0.,min(1.,(time-a)/(b-a)))
    return u*u*(3-2*u)


def _art(title, font):
    if not title.strip():
        return None
    if len(title)>32 or not title.isprintable():
        raise ValueError("出框片名请使用单行，最多 32 字。")
    from doodle import _contours, _pixels, _typeset
    if title.strip() != "花舞" or font:
        return _typeset(title,font)
    file = Path(__file__).resolve().parents[1]/"assets/huawu.svg"
    im = Image.new("L",(4000,2000))
    pen = ImageDraw.Draw(im)
    for stroke in ET.parse(file).iterfind("{*}path"):
        for contour in _contours(stroke.attrib["d"]):
            pen.polygon(_pixels(contour*2), fill=255)
    return im


def _mask_layer(size, ink, color, strength):
    layer = Image.new("RGBA",size,color)
    layer.putalpha(ink.point(lambda x:x*strength))
    return layer


def _type_layer(size, art, o, k):
    w,h = size
    factor = min(w*o["title_width"]/art.width, .76*h/art.height)
    s = factor * (.58+.42*k)
    dims = tuple(max(1,round(x*s)) for x in art.size)
    glyphs = art.resize(dims,Image.Resampling.LANCZOS)
    x = (w-dims[0])//2
    y = round((o["title_y"]+.033*(1-k))*h-dims[1]/2)
    y = max(0,min(h-dims[1],y))
    base = Image.new("L",size)
    base.paste(glyphs,(x,y))
    unit = min(size)/1080
    soften = Image.new("L",size)
    soften.paste(glyphs,(x+round(7*unit),y+round(16*unit)))
    shadow = soften.filter(ImageFilter.GaussianBlur(19*unit))
    layer = _mask_layer(size,shadow,"#080b17",.88*k)
    layer.alpha_composite(_mask_layer(size,base,"#fffdf6",k))
    return layer


def _frames(size, fps, masks, title, font, options):
    o = validate(options)
    art = _art(title,font)
    w,h = size
    steady = None
    for i,matte in enumerate(masks):
        t = (i+1)/fps
        end = _ease(t,o["release"])
        amount = (1-end)*_ease(t,o["close"])
        text = _ease(t,o["reveal"])*(1-_ease(t,[o["release"][0],sum(o["release"])/2]))
        y1,y2 = round(h*o["top"]*amount), h-round(h*o["bottom"]*amount)
        frame = Image.new("RGBA",size)
        if y1:
            frame.paste((0,0,0,255),(0,0,w,y1))
        if y2<h:
            frame.paste((0,0,0,255),(0,y2,w,h))
        if text>0 and art is not None:
            if text == 1 and steady is None:
                steady = _type_layer(size,art,o,1.)
            graphic = steady if text==1 else _type_layer(size,art,o,text)
            frame.alpha_composite(graphic)
            # Cast a local shadow only on the letters behind the moving figure.
            offset = Image.new("L",size)
            unit = min(size)/1080
            offset.paste(matte,(round(10*unit),round(12*unit)))
            shadow = offset.filter(ImageFilter.GaussianBlur(10*unit))
            frame.alpha_composite(_mask_layer(size,ImageChops.multiply(
                graphic.getchannel('A'),shadow),"#0a1020",.49))
        frame.putalpha(ImageChops.multiply(frame.getchannel("A"),ImageChops.invert(matte)))
        # Keep the opposite bar intact for a one-sided breakout.
        if o["spill"]=="top" and y2<h:
            frame.paste((0,0,0,255),(0,y2,w,h))
        if o["spill"]=="bottom" and y1:
            frame.paste((0,0,0,255),(0,0,w,y1))
        yield frame


def make_overlay(path,width,height,fps,title,font,ffmpeg,*,options):
    size = (width,height)
    validate(options)
    masks = _matte(options["matte"],size,fps*4,ffmpeg)
    try:
        frames = _frames(size,fps,masks,title,font,options)
        write_overlay(path,width,height,fps,frames,ffmpeg)
    finally:
        masks.close()
