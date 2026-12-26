"""E01: the reviewed tail is the exported tail, not a new opening shot."""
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


class CurtainCLI(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.plan = self.root / "plan.json"
        self.work = self.root / "work"
        resize = patch.dict(edit.SIZES, {"16:9": (320, 180)})
        resize.start()
        self.addCleanup(resize.stop)
        self.clip("head.mp4", "color=red:s=320x180:r=30:d=0.5", 440)
        # 25 fps. Trim away .4 s; yellow then lasts 30 output frames.
        self.clip("ending.mp4", "color=yellow:s=320x180:r=25:d=6,"
                  "drawbox=c=lime:t=fill:enable='gte(t,1.4)'", 660)
        subprocess.run([edit.FF, "-v", "error", "-f", "lavfi", "-i",
                        "sine=frequency=1000:sample_rate=48000:duration=0.4", "hit.wav"],
                       cwd=self.root, check=True, timeout=30)
        self.shots = [{"file": "head.mp4"}, {"file": "ending.mp4", "in": .4, "out": 5.4}]

    def clip(self, name, video, tone):
        subprocess.run([
            edit.FF, "-v", "error", "-f", "lavfi", "-i", video, "-f", "lavfi", "-i",
            f"sine=frequency={tone}:sample_rate=44100:duration=6",
            "-shortest", "-c:v", "libx264", "-c:a", "aac", name,
        ], cwd=self.root, check=True, timeout=30)

    def save(self, **fields):
        config = {"style": "curtain", "ratio": "16:9", "shots": self.shots, **fields}
        self.plan.write_text(json.dumps(config), encoding="utf-8")

    def test_defaults_and_validation(self):
        self.assertEqual(edit.TECHNIQUES["curtain"].number, "E01")
        command = [sys.executable, str(edit.HERE / "edit.py"), "init", self.plan.name,
                   "ending.mp4", "--style", "curtain"]
        subprocess.run(command, cwd=self.root, check=True, capture_output=True, timeout=30)
        cfg = edit.load(self.plan)
        self.assertEqual(cfg["title"], "后会有期")
        self.assertEqual(cfg["curtain"]["subtitle"], "Until we meet again")
        self.save()
        cfg, _, total, _ = edit.project(self.plan)
        self.assertEqual((cfg["title"], total), ("后会有期", 165))
        # Neither an earlier clip nor the remaining unselected source may
        # make up for a final shot that falls short of the closing window.
        short = [self.shots[0], dict(self.shots[1], out=4.3)]
        for fields in (dict(title=" "), dict(shots=short), dict(style="clean", curtain={}),
                       dict(curtain={"close": [2.7, .2]})):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                self.save(**fields)
                edit.project(self.plan)

    def decode(self, name):
        cmd = [edit.FF, "-v", "error", "-i", str(self.work / name)]
        raw = subprocess.check_output(cmd + [
            "-an", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"
        ], timeout=30)
        pcm = subprocess.check_output(cmd + [
            "-vn", "-ac", "1", "-ar", "48000", "-f", "s16le", "-"
        ], timeout=30)
        return (np.frombuffer(raw, np.uint8).reshape(-1, 180, 320, 3),
                np.frombuffer(pcm, dtype="<i2"))

    def test_tail_preview_and_export(self):
        self.save(sfx="hit.wav")
        args = SimpleNamespace(command="preview", project=self.plan, work=self.work)
        with patch.object(edit, "ff", wraps=edit.ff) as encoder:
            edit.render(args)
            for call in encoder.call_args_list:
                self.assertNotIn(str(self.root / "head.mp4"), call.args[0])
        report = edit.load(self.work / "review.json")
        self.assertEqual((report["frames"], report["planned_seconds"]), (120, 5.5))
        self.assertEqual(report["curtain"]["start_frame"], 45)
        preview, sound = self.decode("preview.mp4")
        self.assertGreater(preview[0, 90, 160, 1], 220)
        self.assertLess(preview[0, 90, 160, 0], 30)
        self.assertLess(preview[-1, 5, 5].max(), 30)
        self.assertGreater(preview[-1, :, :, 1].max(), 170)

        args.command, args.approved = "export", True
        # Changes outside the four-second review still invalidate approval.
        self.save(shots=self.shots[1:], sfx="hit.wav")
        with self.assertRaisesRegex(ValueError, "重新预览"):
            edit.render(args)
        self.assertFalse((self.work / "final.mp4").exists())
        self.save(sfx="hit.wav")
        edit.render(args)
        frames, audio = self.decode("final.mp4")
        self.assertEqual(len(frames), 165)
        self.assertGreater(frames[14, 90, 160, 0], 220)
        self.assertLess(frames[14, 90, 160, 1], 30)
        self.assertGreater(frames[15:45, 90, 160, :2].min(), 220)
        delta = preview.astype(np.int16) - frames[45:]
        self.assertLess(np.abs(delta).mean(), 3)

        def amplitude(samples, start, hz):
            block = samples[start*1600:(start+6)*1600]
            return abs(np.fft.rfft(block)[hz // 5]) * 2 / len(block)

        self.assertGreater(amplitude(audio, 3, 440), 1800)
        self.assertLess(amplitude(audio, 3, 1000), 80)
        self.assertGreater(amplitude(audio, 39, 660), 1800)
        self.assertLess(amplitude(audio, 39, 1000), 80)
        self.assertGreater(amplitude(sound, 1, 1000), 1800)
        self.assertGreater(amplitude(audio, 46, 1000), 1800)
        self.assertLess(amplitude(audio, 60, 1000), 80)
        self.assertGreater(amplitude(audio, 150, 660), 1800)
