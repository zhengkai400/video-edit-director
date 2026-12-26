"""Check the moving fracture front and the title cutout without encoding video."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/edit-video/scripts"))
from shatter import _frames
from techniques import TECHNIQUES


class ShatterTest(unittest.TestCase):
    def test_registration_and_empty_title(self):
        self.assertEqual(TECHNIQUES["shatter"].overlay_module, "shatter")
        last = list(_frames((384, 216), 6, "", None))[-1]
        self.assertEqual(last.getextrema(), ((0, 0), (0, 0), (0, 0), (255, 255)))

    def test_fracture_and_title(self):
        fps = 6
        for w, h in [(384, 216), (216, 384)]:
            with self.subTest(size=(w, h)):
                args = ((w, h), fps, "WILD TIDE", None)
                frames = list(_frames(*args))
                self.assertEqual(len(frames), 4 * fps)
                self.assertTrue(all(f.mode == "RGBA" and f.size == (w, h) for f in frames))
                self.assertIsNone(frames[0].getchannel("A").getbbox())
                mid = np.asarray(frames[2 * fps])
                left = mid[:, :w // 4]
                self.assertGreater(np.all(left == [0, 0, 0, 255], axis=2).mean(), .5)
                self.assertGreater((mid[:, 3 * w // 4:, 3] == 0).mean(), .5)
                last = np.asarray(frames[-1])
                self.assertEqual(last[:, :, :3].max(), 0)
                ys, xs = np.where(last[:, :, 3] < 64)
                self.assertGreater(xs.size, .005 * w * h)
                for coords, side in ((xs, w), (ys, h)):
                    self.assertGreater(coords.min(), 0)
                    self.assertLess(coords.max(), side - 1)
                    self.assertAlmostEqual((coords.min() + coords.max()) / 2,
                                           side / 2, delta=.08 * side)
                repeated = list(_frames(*args))
                self.assertEqual(len(repeated), len(frames))
                for i, (a, b) in enumerate(zip(frames, repeated)):
                    self.assertTrue(a.tobytes() == b.tobytes(), f"Frame {i} changed")
