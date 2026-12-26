"""Typeset two small, fixed video labels on an otherwise transparent strip."""
from PIL import Image, ImageDraw, ImageFont


def _labels(font):
    chinese = ("调色前", "调色后")
    candidates = [font] if font else [
        "NotoSansCJK-Bold.ttc", "STHeiti Medium.ttc", "msyhbd.ttc", "Hiragino Sans GB.ttc",
    ]
    for path in candidates:
        try:
            face = ImageFont.truetype(path, 60)
            missing = bytes(face.getmask("\U0010ffff"))
            if all(bytes(face.getmask(ch)) != missing for ch in "".join(chinese)):
                return face, chinese
        except OSError:
            continue
    english = ("BEFORE", "AFTER")
    for path in ("DejaVuSans-Bold.ttf", "Arial Bold.ttf", "LiberationSans-Bold.ttf"):
        try:
            return ImageFont.truetype(path, 48), english
        except OSError:
            continue
    try:
        return ImageFont.load_default(size=48), english
    except TypeError:  # Pillow 10.0
        return ImageFont.load_default(), english


def write_labels(path, panel_width, font=None):
    face, words = _labels(font)
    strip = Image.new("RGBA", (2 * panel_width, 160))
    draw = ImageDraw.Draw(strip)
    width = max(round(draw.textlength(word, font=face)) for word in words) + 72
    for i, word in enumerate(words):
        x = panel_width * i + 44
        draw.rounded_rectangle((x, 42, x + width, 142), radius=14, fill=(14, 18, 22, 194))
        accent = "#E2E7EB" if i == 0 else "#FFBE66"
        draw.rounded_rectangle((x + 19, 67, x + 25, 117), radius=3, fill=accent)
        l, t, r, b = draw.textbbox((0, 0), word, font=face)
        draw.text((x + (width + 12 - r - l) // 2, 92 - (b + t) // 2), word, font=face, fill="white")
    strip.save(path)
