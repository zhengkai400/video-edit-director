"""G01: check actual decoded pixels, not just the generated filter string."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/edit-video/scripts"
sys.path.insert(0, str(SCRIPTS))
import edit

FF = os.getenv("FFMPEG", "ffmpeg")


def samples(path):
    # Check every frame, inside each panel and away from its upper-left label.
    vf = "scale=24:18:flags=neighbor"
    raw = subprocess.check_output([
        FF, "-v", "error", "-i", str(path), "-vf", vf,
        "-pix_fmt", "rgb24", "-f", "rawvideo", "-"
    ], timeout=60)
    frames = np.frombuffer(raw, np.uint8).reshape(120, 18, 24, 3)
    return frames[:, [4, 9, 15]][:, :, [8, 20]].mean(axis=-1)


class GradeTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.plan = self.root / "grade.json"
        # The middle band's two changes expose any offset between the panels.
        bars = ("color=gray:s=320x180:r=30:d=4,"
                "drawbox=0:0:iw:60:0x404040:fill,drawbox=0:120:iw:60:white:fill,"
                "drawbox=0:60:iw:60:0x606060:fill:enable='between(n,30,89)'")
        subprocess.run([
            FF, "-v", "error", "-f", "lavfi", "-i", bars, "-c:v", "libx264",
            "-preset", "ultrafast", "-colorspace", "bt709", "-color_trc", "bt709",
            "-color_primaries", "bt709", str(self.root / "bars.mp4")
        ], check=True, timeout=30)

    def configure(self, style="multiply", **options):
        cfg = {"ratio": "16:9", "style": style, "shots": [{"file": "bars.mp4"}], **options}
        self.plan.write_text(json.dumps(cfg), encoding="utf-8")

    def test_strength(self):
        self.configure()
        edit.project(self.plan)
        invalid = (-0.01, 1.01, True, "1", None, float("nan"), float("inf"))
        cases = [("multiply", n) for n in invalid] + [("clean", 0), ("doodle", 0.5)]
        for style, value in cases:
            with self.subTest(style=style, strength=value):
                self.configure(style, strength=value)
                with self.assertRaises(ValueError):
                    edit.project(self.plan)

    def test_look(self):
        for options in ({}, {"look": "natural"}, {"look": "golden"}):
            self.configure(**options)
            self.assertEqual(edit.project(self.plan)[0]["look"], options.get("look", "natural"))
        for style, look in (("multiply", "unknown"), ("clean", "natural"), ("doodle", "golden")):
            self.configure(style, look=look)
            with self.assertRaises(ValueError):
                edit.project(self.plan)

    def test_crop_x(self):
        for style, x in (("clean", 0), ("doodle", 0.35), ("multiply", 1)):
            self.configure(style, shots=[{"file": "bars.mp4", "crop_x": x}])
            edit.project(self.plan)
        for x in (-0.01, 1.01, False, True, "0.5", None, float("nan")):
            self.configure(shots=[{"file": "bars.mp4", "crop_x": x}])
            with self.assertRaises(ValueError):
                edit.project(self.plan)

    def test_preview_and_side_by_side(self):
        original = samples(self.root / "bars.mp4")
        for strength in (0, 1):
            self.configure(strength=strength)
            work = self.root / str(strength)
            subprocess.run([sys.executable, str(SCRIPTS / "edit.py"), "preview",
                            str(self.plan), "--work", str(work)], check=True, timeout=240)
            receipt = json.loads((work / "review.json").read_text(encoding="utf-8"))
            for name, width in (("preview.mp4", 1920), ("comparison.mp4", 3840)):
                meta = edit.info(work / name)
                video = edit.stream(meta, "video")
                self.assertEqual((video["width"], video["height"]), (width, 1080))
                self.assertAlmostEqual(float(meta["format"]["duration"]), 4.0, delta=0.06)
                digest = hashlib.sha256((work / name).read_bytes()).hexdigest()
                self.assertEqual(receipt["outputs"][name], digest)
            graded = samples(work / "preview.mp4")
            panels = samples(work / "comparison.mp4")
            np.testing.assert_allclose(panels[:, :, 0], original[:, :, 0], atol=5)
            np.testing.assert_allclose(panels[:, :, 1], graded[:, :, 1], atol=5)
            if not strength:
                np.testing.assert_allclose(graded, original, atol=5)
                continue
            self.assertTrue((graded[:, 0] <= original[:, 0] - 15).all())
            self.assertTrue((graded[:, 1] <= original[:, 1] - 5).all())
            self.assertTrue((graded[:, 2] > 240).all())
            technique = edit.TECHNIQUES["multiply"]
            edit.verify_receipt(work, receipt["revision"], technique)
            (work / "comparison.mp4").write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "comparison.mp4"):
                edit.verify_receipt(work, receipt["revision"], technique)


if __name__ == "__main__":
    unittest.main()
