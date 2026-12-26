"""Torn paper assembles a still, then starts the selected video and audio together."""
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
from paper import _frames


class PaperTest(unittest.TestCase):
    def test_order_and_release(self):
        self.assertEqual(edit.TECHNIQUES["paper"].number, "D03")
        for size, options, first in [
            ((320, 180), {}, "bottom"),
            ((180, 320), {"order": ["top", "left", "right", "bottom"]}, "top"),
        ]:
            with self.subTest(first=first):
                frames = list(_frames(Image.new("RGB", size, "teal"), 10, options))
                self.assertEqual(len(frames), 40)
                self.assertTrue(all(f.mode == "RGBA" and f.size == size for f in frames))
                alpha = np.stack([np.asarray(f.getchannel("A")) for f in frames])
                # Just before the second beat, only the first edge has arrived.
                edge = 4 if first == "top" else -5
                self.assertGreater(alpha[4, edge].max(), 200)
                self.assertEqual(alpha[4, -edge].max(), 0)
                self.assertGreater(alpha[14].mean(), alpha[4].mean())
                self.assertFalse(alpha[20:].any())

    def test_preview_starts_at_in_point_after_intro(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(edit.SIZES, {"16:9": (320, 180)}):
            root = Path(tmp)
            # Red before the in point, green with tone for one second, then silent blue.
            subprocess.run([
                edit.FF, "-v", "error", "-f", "lavfi", "-i",
                "color=red:s=320x180:r=30:d=5,drawbox=c=lime:t=fill:enable='gte(t,1)',"
                "drawbox=c=blue:t=fill:enable='gte(t,2)'",
                "-f", "lavfi", "-i", "sine=frequency=500:sample_rate=48000:duration=5,"
                "volume=0:enable='lt(t,1)+gte(t,2)'",
                "-c:v", "libx264", "-c:a", "aac", str(root / "source.mp4")
            ], check=True, timeout=30)
            plan = root / "plan.json"
            work = root / "work"

            def write(options):
                cfg = dict(style="paper", ratio="16:9", paper=options,
                           shots=[{"file": "source.mp4", "in": 1, "out": 4}])
                plan.write_text(json.dumps(cfg), encoding="utf-8")

            cuts = {"sky": [[0, .46], [1, .46]], "left": [[.45, .45], [.18, 1]],
                    "right": [[.55, .45], [.82, 1]]}
            for bad in ({"beats": [0, .5, .5, 1.5, 2]}, {"beats": [0, .5, 1, 1.5, 4]},
                        {"order": ["bottom", "left", "left", "top"]},
                        {"cuts": dict(cuts, left=[[.45, .45], [.9, .7], [.18, 1]])}):
                write(bad)
                with self.subTest(options=bad), self.assertRaises(ValueError):
                    edit.project(plan)
            write({"cuts": cuts})
            edit.render(SimpleNamespace(command="preview", project=plan, work=work))
            receipt = json.loads((work / "review.json").read_text(encoding="utf-8"))
            self.assertEqual((receipt["frames"], receipt["planned_seconds"]), (120, 5))
            decode = [edit.FF, "-v", "error", "-i", str(work / "preview.mp4")]
            raw = subprocess.check_output(decode + [
                "-an", "-vf", "scale=32:18", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"
            ], timeout=30)
            rgb = np.frombuffer(raw, np.uint8).reshape(120, 18, 32, 3)
            self.assertGreater(rgb[39, :, :, 1].mean(), 60)  # paper uses the green frame
            self.assertGreater(rgb[60, :, :, 1].mean(), 220)
            self.assertGreater(rgb[95, :, :, 2].mean(), 220)
            pcm = subprocess.check_output(decode + [
                "-vn", "-ac", "1", "-ar", "8000", "-f", "s16le", "-"
            ], timeout=30)
            audio = np.frombuffer(pcm, dtype="<i2")
            self.assertLess(audio[:15600].std(), 20)
            self.assertGreater(audio[16400:23600].std(), 500)
            self.assertLess(audio[24400:31600].std(), 20)

    def test_custom_beats_and_offline_picker(self):
        from paper import picker, timing
        options = {"beats": [0, .4, .9, 1.3, 1.8]}
        self.assertEqual(timing(options, 30), [0, 12, 27, 39, 54])
        im = Image.new("RGB", (320, 180), "orange")
        seq = list(_frames(im, 10, options))
        self.assertEqual(seq[17].getchannel("A").getextrema(), (255, 255))
        self.assertIsNone(seq[18].getbbox())
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "cuts.html"
            picker(im, options, path)
            html = path.read_text(encoding="utf-8")
            self.assertNotIn("__FRAME_DATA__", html)
            self.assertNotIn("__CUTS_JSON__", html)
            self.assertIn("data:image/png;base64,iVBOR", html)
            self.assertIn("paper.cuts", html)
            with self.assertRaises(FileExistsError):
                picker(im, options, path)
