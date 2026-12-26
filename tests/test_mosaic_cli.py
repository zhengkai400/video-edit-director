"""CLI tests for masking, audio routing, approval and safe failure."""
import base64
import csv
from importlib.util import find_spec
import json
import os
from pathlib import Path
import re
import subprocess as sp
import sys
import tempfile
import unittest

import numpy as np

FF = os.getenv("FFMPEG", "ffmpeg")
CLI = Path(__file__).resolve().parents[1] / "skills/edit-video/scripts/edit.py"


@unittest.skipUnless(find_spec("cv2"), "M01 requires OpenCV")
class MosaicCLI(unittest.TestCase):
    def cli(self, *cmd, success=True):
        r = sp.run([sys.executable, str(CLI), *cmd], capture_output=True,
                   cwd=self.tmp, text=True, timeout=120)
        self.assertEqual(r.returncode == 0, success, r.stdout + r.stderr)
        return r.stderr

    def test_shots_and_failure(self):
        with tempfile.TemporaryDirectory() as temp:
            self.tmp = Path(temp)
            # Static test texture, blank failure region and a noise track, not footage.
            image = np.full((480, 270, 3), 64, dtype=np.uint8)
            image[100:165, 40:105] = np.random.default_rng(0).integers(
                0, 256, (65, 65, 3), dtype=np.uint8)
            sp.run([FF, "-v", "error", "-f", "rawvideo", "-s", "270x480", "-pix_fmt",
                    "rgb24", "-framerate", "30", "-i", "-", "-f", "lavfi", "-i",
                    "anoisesrc=d=2:r=48000:a=0.1", "-vf", "tpad=stop_mode=clone:stop=59",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "clip.mp4"],
                   input=image.tobytes(), cwd=self.tmp, check=True, timeout=30)
            self.cli("init", "a.json", "clip.mp4", "clip.mp4", "--style", "mosaic", "--ratio", "9:16")
            config = self.tmp / "a.json"
            data = json.loads(config.read_text())
            self.assertEqual(data["shots"][0]["targets"], [])
            self.cli("pick", "a.json", "--shot", "2", "--frame", "17", "--output", "pick.html")
            html = (self.tmp / "pick.html").read_text(encoding="utf-8")
            self.assertNotIn("__FRAME_DATA__", html)
            png = base64.b64decode(re.search(r'data:image/png;base64,([^"]+)', html)[1])
            self.assertEqual(int.from_bytes(png[16:20], "big"), 1080)
            self.assertEqual(int.from_bytes(png[20:24], "big"), 1920)
            args = ("a.json", "--work", "render")
            self.assertIn("targets", self.cli("preview", *args, success=False))
            for shot in data["shots"]:
                shot["targets"] = [{"box": [500, 1280, 180, 180]}]
            config.write_text(json.dumps(data))
            self.assertIn("纹理不足", self.cli("preview", *args, success=False))
            work = self.tmp / "render"
            self.assertEqual(list(work.iterdir()), [])
            for shot in data["shots"]:
                shot["targets"] = [{"box": [160, 400, 260, 260]}]
            data["shots"][1]["mute"] = True
            config.write_text(json.dumps(data))
            self.cli("preview", *args)
            with (work/"preview.csv").open() as f:
                rows = list(csv.DictReader(f))
            self.assertEqual([(int(r["shot"]), int(r["frame"])) for r in rows],
                             [(s, i) for s in (1, 2) for i in range(60)])
            samples = sp.check_output([FF, "-v", "error", "-i", str(work/"preview.mp4"),
                                       "-vn", "-ac", "1", "-ar", "8000", "-f", "f32le", "-"])
            audio = np.frombuffer(samples, dtype="<f4")
            self.assertGreater(audio[1000:15000].std(), .001)
            self.assertLess(audio[17000:31000].std(), 1e-5)
            self.cli("export", *args, success=False)
            (work/"preview.csv").write_text("changed")
            self.assertIn("preview.csv", self.cli("export", *args, "--approved", success=False))
            self.assertFalse((work/"final.mp4").exists())
