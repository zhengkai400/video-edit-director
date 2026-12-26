"""Check relative aperture area, title isolation and both geometries off-line."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/edit-video/scripts"))
from doodle import _frames


class DoodleTest(unittest.TestCase):
    def test_aperture(self):
        for size in [(320, 180), (180, 320)]:
            with self.subTest(size=size):
                frames = list(_frames(size, 10, "", None))
                self.assertEqual(len(frames), 40)
                area = [frame.getchannel("A").histogram()[0] for frame in frames]
                self.assertGreater(area[13], area[0])
                self.assertGreater(area[25], area[13])
                self.assertIsNone(frames[-1].getchannel("A").getbbox())
                last = list(_frames(size, 10, "My Vlog", None))[-1]
                box = last.getchannel("A").getbbox()
                self.assertTrue(0 < box[0] < box[2] < size[0])
                self.assertTrue(0 < box[1] < box[3] < size[1])
