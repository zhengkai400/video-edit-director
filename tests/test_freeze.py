"""Check the card itself independently of FFmpeg's timeline and audio tests."""
from pathlib import Path
import sys
import tempfile
import unittest

from PIL import Image, ImageChops, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/edit-video/scripts"))
import freeze


class ProfileTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.file = Path(tmp.name) / "m.png"

    def matte(self, size):
        w, h = size
        im = Image.new("L", size)
        ImageDraw.Draw(im).rectangle((.38*w, .08*h, .62*w, h), fill=255)
        im.save(self.file)
        return {"matte": str(self.file), "lines": ["Florist", "Roses"]}

    def test_options(self):
        size = (320, 180)
        base = self.matte(size)
        self.assertEqual(freeze.validate(dict(base, at=2.4, lines=["职业　花艺师"]), size), 72)
        self.assertEqual(freeze.validate(dict(base, at=1, lines=[]), size), 30)
        for bad in [dict(at=True), dict(at=0), dict(shift=.45), dict(zoom=.99),
                    dict(side="middle"), dict(lines="a"), dict(lines=["a\nb"]),
                    dict(lines=[" "]), dict(lines=["a"]*3), dict(lines=["a"*25]),
                    dict(foo=2), dict(zoom=float("nan"))]:
            with self.subTest(bad), self.assertRaises(ValueError):
                freeze.validate(dict(base, **bad), size)
        with self.assertRaises(ValueError):
            freeze.validate(base, size[::-1])
        for mode, value in [("L", 0), ("L", 255), ("RGBA", "white")]:
            Image.new(mode, size, value).save(self.file)
            with self.assertRaises(ValueError):
                freeze.validate(base, size)

    def test_both_sides_and_portrait(self):
        for size, side in [((320, 180), "left"), ((320, 180), "right"), ((180, 320), "left")]:
            with self.subTest(size=size, side=side):
                opts = dict(self.matte(size), side=side)
                im = Image.new("RGB", size, "#bb3311")
                data = list(freeze._frames(im, "Rae", None, opts))
                self.assertEqual(len(data), 120)
                self.assertTrue(all(not frame.getbbox() for frame in data[:60]))
                self.assertTrue(all(frame.getchannel("A").getextrema() == (255,255)
                                    for frame in data[60:]))
                self.assertEqual(data[119].tobytes(), data[108].tobytes())
                diff = ImageChops.difference(data[60].convert("RGB"),data[119].convert("RGB"))
                self.assertTrue(diff.getbbox())
                w, h = size
                point = (round(w*(.66 if side == "right" else .34)), round(.26*h))
                self.assertEqual(data[119].getpixel(point)[:3], im.getpixel(point))
