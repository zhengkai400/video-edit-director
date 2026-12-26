"""V01: test moving hold-outs, both orientations, timing and bad inputs."""
import sys
import unittest
from pathlib import Path
from PIL import Image, ImageDraw

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"skills/edit-video/scripts"))
from popout import _frames, validate


class PopoutTest(unittest.TestCase):
    def test_settings(self):
        for bad in [dict(top=.61,bottom=.44),dict(title_width=float("nan")),
                    dict(top=0,spill="top"),dict(spill="side"),
                    dict(reveal=[2,1]),dict(close=[1,4]),dict(unknown=True)]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                validate(dict(matte="mask.mkv",**bad))
        self.assertEqual(validate(dict(matte="mask.mkv"))["spill"],"both")

    def test_one_sided_cutout(self):
        for size in [(90,160),(160,90)]:
            for mode in ("top","bottom","both"):
                with self.subTest(size=size,mode=mode):
                    x,y=size[0]//2,size[1]-1
                    mask=Image.new("L",size)
                    ImageDraw.Draw(mask).line((x,0,x,y),fill=255,width=4)
                    frames=list(_frames(size,30,[mask]*120,"",None,dict(matte="m",spill=mode)))
                    self.assertIsNone(frames[0].getbbox())
                    self.assertIsNone(frames[-1].getbbox())
                    mid=frames[84].getchannel("A")
                    self.assertEqual(mid.getpixel((0,0)),255)
                    self.assertEqual(mid.getpixel((x,0)),255 if mode=="bottom" else 0)
                    self.assertEqual(mid.getpixel((x,y)),255 if mode=="top" else 0)

    def test_title_behind_subject(self):
        size=(192,108)
        m=Image.new("L",size)
        ImageDraw.Draw(m).rectangle((0,0,95,107),fill=255)
        frames=list(_frames(size,30,[m]*120,"花舞",None,dict(matte="m")))
        mid=frames[88]
        self.assertIsNone(mid.crop((0,0,96,108)).getchannel("A").getbbox())
        self.assertGreater(mid.crop((96,0,192,108)).getchannel("R").getextrema()[1],230)
