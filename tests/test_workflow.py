"""Exercise the installed-style CLI with only generated, temporary media."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


CLI = Path(__file__).resolve().parents[1] / "skills/edit-video/scripts/edit.py"
FFMPEG = os.getenv("FFMPEG", "ffmpeg")
FFPROBE = os.getenv("FFPROBE", "ffprobe")


def source(path, color, duration, audio=False):
    cmd = [FFMPEG, "-v", "error", "-f", "lavfi", "-i",
           f"color={color}:s=1920x1080:r=30:d={duration}"]
    if audio:
        cmd += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                "-shortest", "-c:a", "aac"]
    subprocess.run(cmd + ["-c:v", "libx264", "-preset", "ultrafast", str(path)],
                   check=True, timeout=60)


def center_pixel(path, at):
    return subprocess.check_output([
        FFMPEG, "-v", "error", "-ss", str(at), "-i", str(path), "-frames:v", "1",
        "-vf", "crop=16:16,scale=1:1", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"
    ], timeout=30)


class WorkflowTest(unittest.TestCase):
    def cli(self, *args, success=True):
        proc = subprocess.run([sys.executable, str(CLI), *args], cwd=self.root,
                              capture_output=True, text=True, timeout=180)
        self.assertEqual(proc.returncode == 0, success, proc.stdout + proc.stderr)

    def test_clean_preview_and_approval(self):
        with tempfile.TemporaryDirectory() as temp:
            self.root = Path(temp)
            source(self.root / "first clip.mp4", "red", 2.5, audio=True)
            source(self.root / "second.mp4", "blue", 3)
            self.cli("init", "project.json", "first clip.mp4", "second.mp4",
                     "--style", "clean", "--ratio", "16:9")
            project = self.root / "project.json"
            plan = json.loads(project.read_text(encoding="utf-8"))
            self.assertEqual(plan["style"], "clean")
            self.assertEqual(len(plan["shots"]), 2)
            plan["shots"][0].update({"in": 0.5, "out": 2.5})
            project.write_text(json.dumps(plan), encoding="utf-8")

            args = ("project.json", "--work", "work")
            self.cli("preview", *args)
            work = self.root / "work"
            preview = work / "preview.mp4"
            self.assertFalse((work / "overlay.mov").exists())
            metadata = json.loads(subprocess.check_output([
                FFPROBE, "-v", "error", "-show_entries", "format=duration:stream=codec_type",
                "-of", "json", str(preview)
            ], timeout=30))
            self.assertAlmostEqual(float(metadata["format"]["duration"]), 4, delta=0.06)
            self.assertIn("audio", [s["codec_type"] for s in metadata["streams"]])
            before = center_pixel(preview, 1.8)
            after = center_pixel(preview, 2.2)
            self.assertGreater(before[0] - max(before[1:]), 180)
            self.assertGreater(after[2] - max(after[:2]), 180)

            self.cli("export", *args, success=False)
            self.assertFalse((work / "final.mp4").exists())
            plan["shots"][0]["in"] = 0
            project.write_text(json.dumps(plan), encoding="utf-8")
            self.cli("export", *args, "--approved", success=False)
            self.assertFalse((work / "final.mp4").exists())


if __name__ == "__main__":
    unittest.main()
