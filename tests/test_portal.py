"""A moving second shot must fill the letters before it fills the screen."""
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
from portal import apertures


class PortalTest(unittest.TestCase):
    def test_zoom_through_a_stroke_not_the_space(self):
        self.assertEqual(edit.TECHNIQUES["portal"].number, "T02")
        for w, h in ((320, 180), (180, 320)):
            with self.subTest(size=(w, h)):
                masks = list(apertures((w, h), 10, "GO GO", None))
                self.assertEqual(len(masks), 40)
                self.assertTrue(all(m.mode == "L" and m.size == (w, h) for m in masks))
                first = np.asarray(masks[0])
                self.assertGreater(first.max(), 200)
                self.assertLess(first[h//2, w//2], 30)
                np.testing.assert_array_equal(first, np.asarray(masks[3]))
                self.assertGreater(np.asarray(masks[25]).mean(), first.mean())
                self.assertEqual(masks[-1].getextrema(), (255, 255))

    def test_overlap_and_preview(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(edit.SIZES, {"16:9": (320, 180)}):
            root = Path(tmp)
            for name, color in [("a", "red"), ("b", "blue")]:
                # B turns green at two seconds: freezing its first frame must fail.
                effect = "" if name == "a" else ",drawbox=c=lime:t=fill:enable='gte(t,2)'"
                subprocess.run([edit.FF, "-v", "error", "-f", "lavfi", "-i",
                                f"color={color}:s=320x180:r=30:d=5{effect}",
                                "-f", "lavfi", "-i",
                                f"sine=frequency={400 if name == 'a' else 900}:duration=5",
                                "-c:a", "aac", "-c:v", "libx264", str(root / f"{name}.mp4")],
                               check=True, timeout=30)
            project = root / "plan.json"
            a, b = {"file": "a.mp4", "out": 4}, {"file": "b.mp4"}

            def write(shots, title="GO GO"):
                project.write_text(json.dumps(dict(style="portal", ratio="16:9",
                                                   title=title, shots=shots)), encoding="utf-8")

            for shots in ([a], [a, b, b], [b, b], [a, dict(b, out=3)]):
                write(shots)
                with self.assertRaises(ValueError):
                    edit.project(project)
            write([a, b], "   ")
            with self.assertRaises(ValueError):
                edit.project(project)

            write([a, b])
            work = root / "work"
            edit.render(SimpleNamespace(command="preview", project=project, work=work))
            review = json.loads((work / "review.json").read_text(encoding="utf-8"))
            self.assertEqual((review["frames"], review["planned_seconds"]), (120, 5))
            raw = subprocess.check_output([
                edit.FF, "-v", "error", "-i", str(work / "preview.mp4"),
                "-vf", r"select=eq(n\,0)+eq(n\,66)+eq(n\,119),setpts=N/(30*TB)",
                "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], timeout=30)
            first, mid, last = np.frombuffer(raw, dtype=np.uint8).reshape(3, 320*180, 3)
            self.assertGreater((first.argmax(axis=1) == 0).mean(), .5)
            self.assertGreater((first.argmax(axis=1) == 2).mean(), .005)
            self.assertGreater((mid.argmax(axis=1) == 0).mean(), .05)
            self.assertGreater((mid.argmax(axis=1) == 1).mean(), .01)
            self.assertGreater((last.argmax(axis=1) == 1).mean(), .995)

            # Distinct test tones make an early hard cut or sequential mix detectable.
            pcm = subprocess.check_output([
                edit.FF, "-v", "error", "-i", str(work / "preview.mp4"),
                "-vn", "-ar", "8000", "-ac", "1", "-f", "s16le", "-"], timeout=30)
            samples = np.frombuffer(pcm, dtype="<i2")

            def levels(t):
                i = round(t*8000)
                return np.abs(np.fft.rfft(samples[i:i+800]))[[40, 90]]

            a, b = levels(.5)
            self.assertGreater(a, max(1000, b*10))
            a, b = levels(2.94)
            self.assertTrue(a > 1000 and .5 < b/a < 2)
            a, b = levels(3.75)
            self.assertGreater(b, max(1000, a*10))
