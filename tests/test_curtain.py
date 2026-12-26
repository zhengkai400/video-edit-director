"""The two closing panels must never cover the moving lettering."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/edit-video/scripts"))
import curtain


class CurtainTest(unittest.TestCase):
    def test_geometry(self):
        for size in ((320, 180), (180, 320)):
            cfg = curtain.validate({})
            label = curtain._window(size, "后会有期", None, cfg)
            left, top, right, bottom = label.getbbox()
            w, h = size
            self.assertTrue(0 < left < right < w and 0 < top < bottom < h)
            alpha = []
            for frame in curtain._frames(size, 30, "后会有期", None, cfg):
                self.assertFalse(frame.convert("RGB").getbbox())
                alpha.append(np.array(frame.getchannel("A")))
            self.assertEqual(len(alpha), 120)
            self.assertTrue(all(not a.any() for a in alpha[:20]))
            self.assertGreater(alpha[30].sum(), 0)
            self.assertTrue(all((a <= b).all() for a,b in zip(alpha,alpha[1:])))
            self.assertTrue(all(np.array_equal(a, 255-np.array(label)) for a in alpha[80:]))
            self.assertTrue(np.array_equal(alpha[50][:,0], alpha[50][::-1,0]))
            self.assertEqual(alpha[50][h//2,0], 0)
            self.assertEqual(alpha[80][h//2,0], 255)

    def test_parameters(self):
        for options in ({"close":[.3,.3]}, {"width":1.1}, {"width":True},
                        {"close":[0,4]}, {"subtitle":"a\nb"}, {"wrong":42},
                        {"close":[-.5,2]}, {"close":[0,float('nan')]}):
            with self.subTest(options), self.assertRaises(ValueError):
                curtain.validate(options)
        with self.assertRaises(ValueError):
            curtain._window((320,180), "  ", None, curtain.validate({}))

    def test_two_lines(self):
        cfg = curtain.validate({"subtitle":"Until we meet again","width":.75})
        both = curtain._window((320,180), "END", None, cfg)
        one = curtain._window((320,180), "END", None, curtain.validate({"width":.75}))
        self.assertGreater(both.getbbox()[3], one.getbbox()[3])
        self.assertIsNone(curtain._panels(175, 0).getbbox())
        self.assertEqual(curtain._panels(175, 87.5).getextrema(), (255,255))
