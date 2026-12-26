"""Optional macOS helper: obtain an aligned, silent first-pass person matte.

This is not required to edit with a matte made in another tool. The generated
file contains a moving silhouette; inspect it locally before previewing.
"""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from edit import FF, FPS, SIZES, WINDOW, video_filter, seconds, local, info, stream


def generate(src, dest, start, ratio, crop):
    if sys.platform != "darwin" or not shutil.which("swiftc"):
        raise ValueError("需要 macOS 12+ 和 swiftc；其他平台可自备 4 秒灰度遮罩视频。")
    if dest.exists() or dest.suffix.lower() != ".mkv":
        raise ValueError("请指定未占用的输出文件名，扩展名 .mkv。")
    start = seconds(start)
    if not 0 <= crop <= 1:
        raise ValueError("--crop-x 应为 0 到 1。")
    source = local(Path.cwd(), str(src))
    meta = info(source)
    video = stream(meta,"video")
    if not video or start + 4 > float(video.get("duration") or meta["format"]["duration"]) + .001:
        raise ValueError("从该入点起需有四秒连续视频。")
    size = SIZES[ratio]
    w,h = size
    dest.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as name:
        tmp = Path(name)
        exe = tmp / "person_mask"
        output = tmp / "mask.mkv"
        subprocess.run(["swiftc","-O",str(Path(__file__).with_suffix(".swift")),
                        "-o",str(exe)],check=True)
        rgb = [FF,"-v","error","-xerror","-nostdin","-protocol_whitelist","file",
               "-ss",str(start),"-i",str(source),"-an","-map","0:v:0",
               "-vf",video_filter(size,crop,WINDOW),"-frames:v",str(WINDOW),
               "-pix_fmt","rgb24","-f","rawvideo","-"]
        encode = [FF,"-v","error","-xerror","-nostdin","-n","-f","rawvideo",
                  "-pix_fmt","gray","-s",f"{w}x{h}","-r",str(FPS),"-i","-",
                  "-an","-c:v","ffv1","-g","1","-level","3","-color_range","pc",str(output)]
        with subprocess.Popen(rgb,stdout=subprocess.PIPE) as decode:
            with subprocess.Popen([str(exe),str(w),str(h)],stdin=decode.stdout,
                                  stdout=subprocess.PIPE) as segment:
                decode.stdout.close()
                with subprocess.Popen(encode,stdin=segment.stdout) as writer:
                    segment.stdout.close()
                    if writer.wait() or segment.wait() or decode.wait():
                        raise RuntimeError("分割失败，未保存不完整的遮罩。")
        from popout import _matte
        for _ in _matte(str(output),size,WINDOW,FF):
            pass
        with dest.open("xb") as dst, output.open("rb") as inp:
            shutil.copyfileobj(inp,dst)
    print(f"{dest} · 120 frames. Review the silhouette and correct edge errors before use.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source",type=Path)
    cli.add_argument("--output",type=Path,required=True)
    cli.add_argument("--ratio",choices=list(SIZES),default="16:9")
    cli.add_argument("--start",type=float,default=0)
    cli.add_argument("--crop-x",type=float,default=.5)
    opts = cli.parse_args()
    try:
        generate(opts.source,opts.output,opts.start,opts.ratio,opts.crop_x)
    except (OSError,ValueError,RuntimeError,subprocess.CalledProcessError) as err:
        cli.exit(1,f"person_mask: {err}\n")
