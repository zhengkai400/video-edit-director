"""D04: a five-second review, then playback of the unskipped first shot."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/edit-video/scripts"))
import edit


class FlashCLI(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name).resolve()
        self.plan = root / "plan.json"
        self.work = root / "work"
        photos = [f"photo {i}.png" for i in range(25)]
        for i, name in enumerate(photos):
            Image.new("RGB", (320, 180), (22, 20 + 9*i, 80)).save(root / name)
        Image.new("RGB", (320, 180), "firebrick").save(root / "cover.png")
        # Red before in point, green for 0.3 s, then blue. Audio starts at in point.
        subprocess.run([
            edit.FF, "-v", "error", "-f", "lavfi", "-i",
            "color=red:s=320x180:r=30:d=3,drawbox=c=lime:t=fill:enable='gte(t,1)',"
            "drawbox=c=blue:t=fill:enable='gte(t,1.3)'",
            "-f", "lavfi", "-i", "sine=frequency=500:sample_rate=48000:duration=3,"
            "volume=0:enable='lt(t,1)'", "-c:v", "libx264", "-c:a", "aac", "clip.mp4",
        ], cwd=root, check=True, timeout=30)
        subprocess.run([
            sys.executable, str(edit.HERE / "edit.py"), "init", "plan.json", "clip.mp4",
            "--style", "flash", "--title", "", "--cover", "cover.png", "--photos", *photos,
        ], cwd=root, check=True, timeout=30, stdout=subprocess.PIPE)
        self.cfg = edit.load(self.plan)
        self.assertEqual(self.cfg["flash"]["photos"], photos)
        self.cfg["shots"][0].update({"in": 1, "out": 2})

    def write(self, cfg):
        self.plan.write_text(json.dumps(cfg), encoding="utf-8")

    def test_flash_validation_and_fingerprints(self):
        self.write(self.cfg)
        cfg, _, total, revision = edit.project(self.plan)
        self.assertEqual(edit.TECHNIQUES["flash"].number, "D04")
        self.assertEqual(cfg["flash_frames"], [75, 136])
        self.assertEqual(total, 166)
        for path in (cfg["flash"]["cover"], cfg["flash"]["photos"][-1]):
            self.assertTrue(Path(path).is_absolute())
            Image.new("RGB", (320, 180), "purple").save(path)
            changed = edit.project(self.plan)[3]
            self.assertNotEqual(changed, revision)
            revision = changed
        self.write(dict(self.cfg, style="clean"))
        with self.assertRaises(ValueError):
            edit.project(self.plan)
        for bad in (dict(axis="z"), dict(step=True), dict(photos=[]),
                    dict(cover=""), dict(unknown=True), dict(step=1)):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.write(dict(self.cfg, flash=dict(self.cfg["flash"], **bad)))
                edit.project(self.plan)
        self.cfg["shots"][0]["out"] = 1.2
        self.write(self.cfg)
        with self.assertRaises(ValueError):
            edit.project(self.plan)

    def test_flash_preview_and_handoff(self):
        subprocess.run([
            edit.FF, "-v", "error", "-f", "lavfi", "-i",
            "sine=frequency=900:sample_rate=48000:duration=5,"
            "volume=0:enable='lt(t,4.1)+gte(t,4.3)'", str(self.plan.parent / "fx.wav"),
        ], check=True, timeout=30)
        self.write(dict(self.cfg, sfx="fx.wav"))
        with patch.dict(edit.SIZES, {"16:9": (320, 180)}):
            args = SimpleNamespace(command="preview", project=self.plan, work=self.work)
            edit.render(args)
            report = edit.load(self.work / "review.json")
            self.assertEqual((report["frames"], report["flash_frames"]), (150, [75, 136]))
            self.assertAlmostEqual(report["intro_seconds"], 136/30)
            preview = self.work / "preview.mp4"
            decode = [edit.FF, "-v", "error", "-i", str(preview)]
            rgb = subprocess.check_output(decode + [
                "-an", "-vf", "scale=32:18", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"
            ], timeout=30)
            frames = np.frombuffer(rgb, np.uint8).reshape(150, 18, 32, 3)
            self.assertGreater(frames[136, :, :, 1].mean(), 220)
            self.assertGreater(frames[149, :, :, 2].mean(), 220)
            pcm = subprocess.check_output(decode + [
                "-vn", "-ar", "8000", "-ac", "1", "-f", "s16le", "-"
            ], timeout=30)
            sound = np.frombuffer(pcm, dtype="<i2")
            self.assertLess(sound[:32000].std(), 25)
            self.assertGreater(sound[33300:34000].std(), 500)  # SFX not cut at 4 s
            self.assertLess(sound[35000:35800].std(), 25)
            self.assertGreater(sound[37000:39700].std(), 500)  # main audio
            args.command, args.approved = "export", False
            with self.assertRaises(ValueError):
                edit.render(args)
            args.approved = True
            edit.render(args)
            self.assertEqual(edit.load(self.work / "delivery.json")["frames"], 166)
