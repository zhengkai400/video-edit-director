"""Optional local Apple Vision cutout for a single V02 freeze-frame PNG."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from PIL import Image


def generate(source, output):
    if output.exists() or output.suffix.lower() != ".png":
        raise ValueError("请指定未占用的输出文件名，扩展名 .png。")
    if sys.platform != "darwin" or not shutil.which("swiftc"):
        raise ValueError("需要 macOS 12+ 和 swiftc；其他平台可自行绘制灰度 PNG。")
    with Image.open(source, formats=["PNG"]) as frame:
        if frame.size not in ((1920, 1080), (1080, 1920)) or frame.n_frames != 1:
            raise ValueError("请使用 freeze-frame 提取的单张横屏或竖屏高清底图。")
        rgb = frame.convert("RGB")
    with tempfile.TemporaryDirectory() as temp:
        exe = Path(temp) / "vision"
        code = Path(__file__).with_name("person_mask.swift")
        subprocess.run(["swiftc", "-O", str(code), "-o", str(exe)], check=True)
        data = subprocess.check_output([str(exe), str(rgb.width), str(rgb.height)],
                                       input=rgb.tobytes())
    if len(data) != rgb.width * rgb.height or max(data) < 128:
        raise ValueError("未获得完整的人物遮罩，请手动抠图。")
    mask = Image.frombytes("L", rgb.size, data)
    output.parent.mkdir(exist_ok=True, parents=True)
    with output.open("xb") as dst:
        mask.save(dst, format="PNG")
    print(f"{output} · Check the hair, clothing and props before previewing.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("--output", required=True, type=Path)
    args = cli.parse_args()
    try:
        generate(args.source, args.output)
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        cli.exit(1, f"still_mask: {exc}\n")
