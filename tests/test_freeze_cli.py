"""V02: extract the final live frame, add a card, then resume A/V in sync."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/edit-video/scripts"))
import edit


class FreezeCLI(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.plan = self.root / "project.json"
        self.work = self.root / "work"
        self.clip = self.root / "source.mp4"
        self.matte = self.root / "mask 1.png"
        resize = patch.dict(edit.SIZES, {"16:9": (320, 180)})
        resize.start()
        self.addCleanup(resize.stop)
        # Source frame 59 (red) must be followed by frame 60 (blue), even
        # though the card occupies output frames 45–119 after a .5 s in-point.
        subprocess.run([
            edit.FF, "-v", "error", "-f", "lavfi", "-i",
            "color=lime:s=320x180:r=30:d=3,drawbox=c=red:t=fill:enable='eq(n,59)',"
            "drawbox=c=blue:t=fill:enable='eq(n,60)'",
            "-f", "lavfi", "-i", "aevalsrc=0.1*sin(2*PI*t*if(lt(t\\,2)\\,330\\,880)):s=48000:d=3",
            "-c:v", "libx264", "-c:a", "aac", str(self.clip)
        ], check=True, timeout=30)
        im = Image.new("L", (320, 180))
        ImageDraw.Draw(im).ellipse((114, 20, 204, 172), fill=255)
        im.save(self.matte)
        self.cli("init", self.plan.name, self.clip.name, "--style", "freeze",
                 "--title", "Rae", "--matte", self.matte.name)
        self.cfg = edit.load(self.plan)

    def cli(self, *args, valid=True):
        result = subprocess.run([sys.executable, str(edit.HERE / "edit.py"), *args],
                                cwd=self.root, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode == 0, valid, result.stderr)

    def save(self, **kwargs):
        self.plan.write_text(json.dumps(dict(self.cfg, **kwargs)), encoding="utf-8")

    def test_snapshot(self):
        command = ("freeze-frame", self.clip.name, "--start", "0.5", "--at", "1.5",
                   "--output", "frame.png")
        self.cli(*command)
        self.cli(*command, valid=False)
        with Image.open(self.root / "frame.png") as image:
            self.assertEqual(image.size, (1920, 1080))
            self.assertGreater(image.getpixel((960, 540))[0], 225)
        with self.assertRaises(ValueError):
            edit.freeze_frame(self.clip, at=2.6)

    def test_config(self):
        self.assertEqual(edit.TECHNIQUES["freeze"].number, "V02")
        self.assertEqual(self.cfg["freeze"]["matte"], self.matte.name)
        self.cli("init", "bad.json", self.clip.name, "--style", "freeze",
                 "--matte", self.matte.name, valid=False)
        self.cli("init", "bad.json", self.clip.name, "--style", "freeze",
                 "--title", "Rae", valid=False)
        cfg, _, total, _ = edit.project(self.plan)
        self.assertEqual((cfg["freeze_at"], total), (60, 150))
        self.cfg["shots"][0]["out"] = 2
        self.save()
        self.assertEqual(edit.project(self.plan)[2], 120)  # no tail required
        bad = [{"file": self.clip.name, "out": 1.9}, {"file": self.clip.name}]
        for args in (dict(style="clean"), dict(title=" "), dict(shots=bad),
                     dict(freeze={}), dict(freeze=dict(self.cfg["freeze"], at=3))):
            with self.subTest(args=args), self.assertRaises(ValueError):
                self.save(**args)
                edit.project(self.plan)

    def test_insert_and_resume(self):
        self.cfg["freeze"]["at"] = 1.5
        self.cfg["shots"][0]["in"] = .5
        self.save()
        args = SimpleNamespace(command="preview", project=self.plan, work=self.work)
        edit.render(args)
        review = edit.load(self.work / "review.json")
        self.assertEqual(review["freeze"], {"source_index": 44, "inserted_frames": 75})
        self.assertEqual((review["frames"], review["planned_seconds"]), (120, 5))
        args.command, args.approved = "export", True
        original = self.matte.read_bytes()
        with Image.open(self.matte) as mask:
            shifted = mask.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        shifted.save(self.matte)
        with self.assertRaisesRegex(ValueError, "重新预览"):
            edit.render(args)
        self.assertFalse((self.work / "final.mp4").exists())
        self.matte.write_bytes(original)
        edit.render(args)
        cmd = [edit.FF, "-v", "error", "-i", str(self.work / "final.mp4")]
        raw = subprocess.check_output(cmd + [
            "-an", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"
        ], timeout=30)
        frames = np.frombuffer(raw, np.uint8).reshape(150, 180, 320, 3)
        self.assertGreater(frames[43, 90, 160, 1], 220)
        self.assertGreater(frames[44, 90, 160, 0], 220)
        self.assertGreater(frames[105, :, :, 1].std(), 15)  # not a plain red hold
        self.assertGreater(frames[120, 90, 160, 2], 220)
        self.assertGreater(frames[121, 90, 160, 1], 220)
        pcm = subprocess.check_output(cmd + [
            "-vn", "-ac", "1", "-ar", "48000", "-f", "s16le", "-"
        ], timeout=30)
        audio = np.frombuffer(pcm, dtype="<i2")
        self.assertLess(audio[1600*46:1600*119].std(), 30)
        # The two tones change at the same source instant as red to blue.
        for frame, hz in ((38, 330), (121, 880)):
            part = audio[1600*frame:1600*(frame+6)]
            self.assertGreater(part.std(), 500)
            self.assertEqual(np.abs(np.fft.rfft(part)).argmax() * 5, hz)
