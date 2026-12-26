"""Static aperture used by reveals, portals and closing titles."""
from PIL import Image, ImageDraw, ImageFont


def window_mask(size, title, font, *, slant=.17, width=.71, condensed=False):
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
    if condensed and not font:
        candidates = ["Impact.ttf", "impact.ttf"] + candidates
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
    extra = round(glyphs.height*slant)
    glyphs = glyphs.transform((glyphs.width+extra, glyphs.height), Image.Transform.AFFINE,
                              (1, slant, -extra, 0, 1, 0), Image.Resampling.BICUBIC)
    scale = min((width if w > h else .84)*w/glyphs.width, .24*h/glyphs.height)
    stamp = glyphs.resize(tuple(max(1, round(n*scale)) for n in glyphs.size),
                          Image.Resampling.LANCZOS)
    window.paste(stamp, ((w-stamp.width)//2, (h-stamp.height)//2))
    return window
