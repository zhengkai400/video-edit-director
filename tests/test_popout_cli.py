"""V01: verify local matte inputs, timing, review identity and compositing."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/edit-video/scripts"))
import edit


class PopoutCLI(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.plan = self.root / "plan.json"
        self.work = self.root / "work"
        size = patch.dict(edit.SIZES, {"16:9": (320, 180)})
        size.start()
        self.addCleanup(size.stop)
        # Continuous green shot with a tone from time zero. Blue after the effect.
        subprocess.run([
            edit.FF, "-v", "error", "-f", "lavfi", "-i",
            "color=lime:s=320x180:r=30:d=5,drawbox=c=blue:t=fill:enable='gte(t,4)'",
            "-f", "lavfi", "-i", "sine=frequency=500:sample_rate=48000:duration=5",
            "-c:v", "libx264", "-c:a", "aac", "clip.mp4"
        ], cwd=self.root, check=True, timeout=30)
        self.mask("mask 1.mkv")
        self.init("popout", "--matte", "mask 1.mkv")
        self.cfg = edit.load(self.plan)

    def mask(self, name, size="320x180", rate=30, x=120):
        subprocess.run([
            edit.FF, "-v", "error", "-f", "lavfi", "-i",
            f"color=black:s={size}:r={rate}:d=4,drawbox=x={x}:y=4:w=80:h=168:c=white:t=fill,"
            "format=gray", "-c:v", "ffv1", name,
        ], cwd=self.root, check=True, timeout=30)

    def init(self, style, *options, valid=True):
        name = "plan.json" if valid else "bad.json"
        result = subprocess.run([
            sys.executable, str(edit.HERE / "edit.py"), "init", name, "clip.mp4",
            "--style", style, "--title", "", *options
        ], cwd=self.root, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode == 0, valid, result.stderr)
        self.assertEqual((self.root / name).exists(), valid)

    def test_popout_config(self):
        self.init("popout", valid=False)
        self.init("clean", "--matte", "mask 1.mkv", valid=False)
        self.assertEqual(edit.TECHNIQUES["popout"].number, "V01")
        self.assertEqual(self.cfg["popout"], {"matte": "mask 1.mkv"})
        cfg, _, total, _ = edit.project(self.plan)
        self.assertEqual(Path(cfg["popout"]["matte"]), self.root / "mask 1.mkv")
        self.assertEqual(total, 150)
        self.mask("small.mkv", size="160x90")
        self.mask("slow.mkv", rate=25)
        subprocess.run([
            edit.FF, "-v", "error", "-i", "clip.mp4", "-vn", "-c:a", "copy", "audio.m4a"
        ], cwd=self.root, check=True, timeout=30)
        # A short first shot cannot borrow time from shot two.
        bad_shots = [{"file": "clip.mp4", "out": 2}, {"file": "clip.mp4"}]
        for fields in (dict(shots=bad_shots), dict(style="clean"), dict(popout={}),
                       dict(popout={"matte": "small.mkv"}), dict(popout={"matte": "slow.mkv"}),
                       dict(popout={"matte": "audio.m4a"}),
                       dict(popout={"matte": "mask 1.mkv", "spill": "unknown"})):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                self.plan.write_text(json.dumps(dict(self.cfg, **fields)), encoding="utf-8")
                edit.project(self.plan)

    def test_popout_review_and_playback(self):
        args = SimpleNamespace(command="preview", project=self.plan, work=self.work)
        edit.render(args)
        report = edit.load(self.work / "review.json")
        self.assertEqual((report["frames"], report["planned_seconds"]), (120, 5))
        self.assertIn("overlay.mov", report["outputs"])
        cmd = [edit.FF, "-v", "error", "-i", str(self.work / "preview.mp4")]
        raw = subprocess.check_output(cmd + [
            "-an", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"
        ], timeout=30)
        frames = np.frombuffer(raw, np.uint8).reshape(120, 180, 320, 3)
        # At 2.8 s the upper margin hides the sides, not the white matte's subject.
        self.assertGreater(frames[84, 20, 160, 1], 210)
        self.assertLess(frames[84, 20, 30, 1], 50)
        pcm = subprocess.check_output(cmd + [
            "-vn", "-ar", "8000", "-ac", "1", "-f", "s16le", "-"
        ], timeout=30)
        self.assertGreater(np.frombuffer(pcm, dtype="<i2")[400:1600].std(), 500)

        args.command, args.approved = "export", True
        mask = self.root / "mask 1.mkv"
        original = mask.read_bytes()
        self.mask("other.mkv", x=40)
        (self.root / "other.mkv").replace(mask)
        with self.assertRaises(ValueError):
            edit.render(args)
        self.assertFalse((self.work / "final.mp4").exists())

        mask.write_bytes(original)
        edit.render(args)
        self.assertEqual(edit.load(self.work / "delivery.json")["frames"], 150)
        tail = subprocess.check_output([
            edit.FF, "-v", "error", "-ss", "4.5", "-i", str(self.work / "final.mp4"),
            "-an", "-vf", "scale=1:1", "-frames:v", "1", "-pix_fmt", "rgb24",
            "-f", "rawvideo", "-"
        ], timeout=30)
        self.assertGreater(tail[2], 220)

        # Fingerprint Swift helpers without modifying the installed scripts.
        with patch.object(edit, "HERE", self.root):
            helper = self.root / "helper.swift"
            helper.write_text("// version 1", encoding="utf-8")
            revision = edit.project(self.plan)[3]
            helper.write_text("// version 2", encoding="utf-8")
            self.assertNotEqual(edit.project(self.plan)[3], revision)
