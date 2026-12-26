"""D04: check the real cover aperture and the end of the projected push."""
from pathlib import Path
import sys
import tempfile
import unittest
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/edit-video/scripts"))
import flash


class FlashGeometry(unittest.TestCase):
    def test_timings_and_invalid_options(self):
        o = dict(cover="cover.jpg", photos=["p.jpg"]*5, step=.5)
        self.assertEqual(flash.timing(o,30),[75,136])
        self.assertEqual(flash.timing(dict(o,step=.1),30),[15,76])
        for kw in [dict(step=True),dict(step=.02),dict(step=.08),dict(step=.6),
                   dict(photos=[]),dict(cover=""),dict(axis="z"),dict(unknown=True)]:
            with self.subTest(kw=kw), self.assertRaises(ValueError):
                flash.timing(dict(o,**kw),30)

    def test_axes_and_corners(self):
        for size in [(192,108),(108,192)]:
            w,h=size
            red=Image.new("RGB",size,"red")
            blue=Image.new("RGB",size,"blue")
            for axis in ("x","y"):
                a=flash._split(red,blue,.45,axis)
                self.assertEqual(a.getpixel((w//2,h//2)),(0,0,255,255))
                self.assertEqual(a.getpixel((1,1)),(255,0,0,255))
                self.assertEqual(a.getpixel((1,h//2))[2],255 if axis=="y" else 0)

    def test_portrait_release(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"test.png"
            size=(108,192)
            Image.new("RGB",size,"blue").save(path)
            scene=Image.new("RGB",size,"green")
            opts=dict(cover=str(path),photos=[str(path)]*4,axis="x")
            frames=list(flash.frames(size,30,scene,"旅行 Vlog",None,opts))
            self.assertEqual(len(frames),150)
            self.assertEqual(frames[72].getpixel((54,96)),(0,128,0,255))
            self.assertTrue(all(not f.getbbox() for f in frames[73:]))
