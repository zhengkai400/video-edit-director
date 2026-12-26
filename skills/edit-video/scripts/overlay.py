"""Common transparent video writer for four-second effects."""
from pathlib import Path
import shutil
import subprocess
import tempfile


def write_overlay(path, width, height, fps, frames, ffmpeg):
    """Write a silent 4 s ProRes 4444 MOV with straight alpha; never overwrite."""
    if not all(isinstance(v, int) and v > 0 for v in (width, height, fps)):
        raise ValueError("width, height and fps must be positive integers")
    path = Path(path)
    if path.exists():
        raise FileExistsError(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as temp:
        movie = Path(temp) / "overlay.mov"
        cmd = [ffmpeg, "-v", "error", "-n", "-f", "rawvideo", "-pix_fmt", "rgba",
               "-s", f"{width}x{height}", "-r", str(fps), "-i", "pipe:0", "-an",
               "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuva444p10le",
               "-c:v", "prores_ks", "-profile:v", "4", "-threads", "4", "-qscale:v", "6",
               "-alpha_bits", "16", "-colorspace", "bt709", "-color_trc", "bt709",
               "-color_primaries", "bt709", "-color_range", "tv", str(movie)]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
            try:
                with proc.stdin:
                    for frame in frames:
                        proc.stdin.write(frame.tobytes())
            except BrokenPipeError:
                raise subprocess.CalledProcessError(proc.wait(), cmd) from None
            if proc.wait():
                raise subprocess.CalledProcessError(proc.returncode, cmd)
        with movie.open("rb") as source, path.open("xb") as dest:
            shutil.copyfileobj(source, dest)
