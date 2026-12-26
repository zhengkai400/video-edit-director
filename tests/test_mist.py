"""Check mist coverage and first-frame sampling without encoding a video."""
import sys
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/edit-video/scripts"))
from mist import _frames
from techniques import TECHNIQUES


class MistTest(unittest.TestCase):
    def test_registration_and_source_color(self):
        self.assertEqual(TECHNIQUES["mist"].overlay_module, "mist")
        self.assertTrue(TECHNIQUES["mist"].needs_first_frame)
        colors = []
        for color in ("navy", "gold"):
            source = Image.new("RGB", (384, 216), color)
            first = next(iter(_frames(source.size, 6, "", None, source)))
            colors.append(np.asarray(first.convert("RGB")).mean(axis=(0, 1)))
        self.assertGreater(np.abs(colors[0] - colors[1]).max(), 5)

    def test_title_and_wipe(self):
        fps = 6
        for w, h in ((384, 216), (216, 384)):
            for title in ("Daily Vlog", ""):
                with self.subTest(size=(w, h), title=title):
                    source = Image.new("RGB", (w, h), "teal")
                    original = source.tobytes()
                    alpha = []
                    for frame in _frames(source.size, fps, title, None, source):
                        self.assertEqual((frame.mode, frame.size), ("RGBA", (w, h)))
                        alpha.append(np.asarray(frame.getchannel("A")))
                    self.assertEqual(len(alpha), 4 * fps)
                    self.assertEqual(source.mode, "RGB")
                    self.assertEqual(source.tobytes(), original)
                    if title:
                        self.assertTrue((alpha[0][::h-1, ::w-1] == 255).all())
                        center = alpha[0][h//3:2*h//3, w//6:5*w//6]
                        self.assertGreater(np.count_nonzero(center == 0), w*h*.001)
                    else:
                        self.assertTrue((alpha[0] == 255).all())
                        mid = alpha[2*fps][h//3:2*h//3]
                        self.assertLess(mid[:, :w//2].mean(), mid[:, w//2:].mean())
                    self.assertFalse(alpha[-1].any())


class FirstFrameTest(unittest.TestCase):
    def test_in_point_and_crop_are_used_for_the_pane(self):
        """A later source segment has a red left edge and a blue right edge."""
        import subprocess
        import tempfile
        from edit import FF, first_image
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "pane test.mp4"
            subprocess.run([
                FF, "-v", "error", "-f", "lavfi", "-i",
                "color=green:s=320x180:r=30:d=1,"
                "drawbox=x=0:y=0:w=160:h=180:c=red:t=fill:enable='gte(t,0.5)',"
                "drawbox=x=160:y=0:w=160:h=180:c=blue:t=fill:enable='gte(t,0.5)'",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", str(p)
            ], check=True, timeout=30)
            for start, crop_x, channel in ((0, 0, 1), (.6, 0, 0), (.6, 1, 2)):
                shot = (p, start, 10, False, 320, 180, crop_x)
                sample = first_image(shot, (108, 192))
                self.assertEqual(sample.size, (108, 192))
                self.assertEqual(np.asarray(sample).mean(axis=(0, 1)).argmax(), channel)
