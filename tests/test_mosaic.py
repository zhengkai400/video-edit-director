"""M01: use synthetic moving textures, with no footage or identifiers."""
from importlib.util import find_spec
from pathlib import Path
import sys
import unittest

import numpy as np

HAS_CV = find_spec("cv2") is not None
if HAS_CV:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/edit-video/scripts"))
    import mosaic


@unittest.skipUnless(HAS_CV, "M01 requires OpenCV")
class MosaicTest(unittest.TestCase):
    def test_targets(self):
        box = [296, 156, 24, 24]
        size = (320, 180)
        mosaic.validate([{"box": box}], size, 10)
        mosaic.validate([{"box": [30*i, 0, 24, 24]} for i in range(8)], size, 10)
        invalid = [None, [], [{}], [{"box": box}] * 9]
        for bad in ([0, 0, 24], [0, 0, 23, 24], [0, 0, 24, 23], [-1, 0, 24, 24],
                    [297, 0, 24, 24], [0, 157, 24, 24], [True, 0, 24, 24], [0, 0, 24.5, 24]):
            invalid.append([{"box": bad}])
        for frames in ([0], [10], [1.5], [True], [4, 4], [4, 2]):
            invalid.append([{"box": box, "corrections": [{"frame": f, "box": box} for f in frames]}])
        invalid.append([{"box": box, "corrections": [{"frame": 2, "box": [0, 0, 6, 6]}]}])
        for targets in invalid:
            with self.subTest(targets=targets), self.assertRaises(ValueError):
                mosaic.validate(targets, size, 10)

    def test_independent_motion(self):
        patches = np.random.default_rng(42).integers(0, 256, (2, 64, 64, 3), dtype=np.uint8)

        def positions(i):
            return [(36 + 5*i, 48), (252 - 5*i, 176)]

        def image(i):
            frame = np.full((288, 352, 3), 40, dtype=np.uint8)
            for patch, (x, y) in zip(patches, positions(i)):
                frame[y:y+64, x:x+64] = patch
            return frame

        targets = [{"box": [x, y, 64, 64]} for x, y in positions(0)]
        frames = list(mosaic.track_frames((image(i) for i in range(25)), targets))
        self.assertEqual(len(frames), 25)
        for i, (masked, boxes) in enumerate(frames):
            self.assertEqual(len(boxes), 2)
            outside = np.ones(masked.shape[:2], dtype=bool)
            for (x, y), (left, top, w, h) in zip(positions(i), boxes):
                self.assertTrue(left <= x+32 < left+w and top <= y+32 < top+h)
                center = masked[y+16:y+48, x+16:x+48].reshape(-1, 3)
                self.assertLess(len(np.unique(center, axis=0)), 512)
                outside[top:top+h, left:left+w] = False
            self.assertTrue(outside[0, 0])
            np.testing.assert_array_equal(masked[outside], image(i)[outside])

    def test_blank_fails_instead_of_leaking(self):
        frames = (np.full((160, 320, 3), v, np.uint8) for v in (40, 50))
        with self.assertRaises(ValueError):
            list(mosaic.track_frames(frames, [{"box": [40, 48, 64, 64]}]))

    def test_correction_resets_after_jump(self):
        patch = np.random.default_rng(9).integers(0, 256, (64, 64, 3), dtype=np.uint8)
        frames = np.zeros((4, 160, 400, 3), dtype=np.uint8)
        for frame, x in zip(frames, [40, 44, 284, 288]):
            frame[48:112, x:x+64] = patch
        target = {"box": [40, 48, 64, 64], "corrections": [{"frame": 2, "box": [284, 48, 64, 64]}]}
        mosaic.validate([target], (400, 160), 4)
        result = list(mosaic.track_frames(iter(frames), [target]))
        self.assertEqual(len(result), 4)
        for i, cx in enumerate([72, 76, 316, 320]):
            left, top, w, h = result[i][1][0]
            self.assertTrue(left <= cx < left+w and top <= 80 < top+h)


if __name__ == "__main__":
    unittest.main()
