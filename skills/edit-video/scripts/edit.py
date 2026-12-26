"""Video Edit Director: deterministic local cuts with a separate, reviewable intro."""
import argparse
import hashlib
from importlib import import_module
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from techniques import TECHNIQUES

HERE = Path(__file__).resolve().parent
FF = os.environ.get("FFMPEG", "ffmpeg")
PROBE = os.environ.get("FFPROBE", "ffprobe")
FPS = 30
WINDOW = 4 * FPS
SIZES = {"16:9": (1920, 1080), "9:16": (1080, 1920)}
STYLES = tuple(TECHNIQUES)


def fail(message):
    raise ValueError(message)


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for part in iter(lambda: f.read(1024 * 1024), b""):
            h.update(part)
    return h.hexdigest()


def load(path):
    with path.open(encoding="utf-8-sig") as f:
        return json.load(f)


def save(path, data):
    with path.open("x", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def info(path):
    raw = subprocess.check_output([
        PROBE, "-v", "error", "-protocol_whitelist", "file", "-print_format", "json",
        "-show_entries", "format=duration:stream=codec_type,width,height,duration,pix_fmt,nb_frames",
        str(path.resolve()),
    ])
    return json.loads(raw)


def stream(meta, kind):
    return next((s for s in meta["streams"] if s["codec_type"] == kind), None)


def local(base, value):
    if not isinstance(value, str) or not value.strip():
        fail("请输入本地文件路径。")
    path = (base / Path(value).expanduser()).resolve(strict=True)
    if not path.is_file():
        fail(f"不是普通文件：{path}")
    return path


def fields(data, allowed):
    if not isinstance(data, dict) or set(data) - set(allowed):
        fail("对象字段不正确；支持：" + ", ".join(allowed))


def seconds(value):
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        fail("时间必须为非负的有限秒数。")
    return value


def project(path):
    cfg = load(path)
    fields(cfg, ["style", "ratio", "title", "font", "shots", "sfx"])
    if cfg.get("ratio") not in SIZES or cfg.get("style") not in STYLES:
        fail("可选 style：" + ", ".join(STYLES) + "；ratio：16:9 / 9:16。")
    if not isinstance(cfg.get("shots"), list) or not cfg["shots"]:
        fail("shots 不能为空。")
    if not isinstance(cfg.get("title", ""), str) or len(cfg.get("title", "")) > 80:
        fail("片名需为 80 字以内的字符串。")
    base = path.parent
    sources = {}
    timing = []
    for shot in cfg["shots"]:
        fields(shot, ["file", "in", "out", "mute"])
        src = local(base, shot.get("file"))
        if src not in sources:
            sources[src] = info(src)
        meta = sources[src]
        video = stream(meta, "video")
        if not video:
            fail(f"没有视频流：{src.name}")
        duration = seconds(float(video.get("duration") or meta.get("format", {}).get("duration", 0)))
        start = seconds(shot.get("in", 0))
        end = seconds(shot.get("out", duration))
        frames = round((end - start) * FPS)
        if end > duration + .001 or frames < 1:
            fail(f"{src.name} 取段 {start}–{end} 秒超出范围或不足一帧，源长 {duration} 秒。")
        if type(shot.get("mute", False)) is not bool:
            fail("mute 只能是 true/false。")
        sound = bool(stream(meta, "audio")) and not shot.get("mute")
        timing.append((src, start, frames, sound, video["width"], video["height"]))
    total = sum(row[2] for row in timing)
    if total < WINDOW:
        fail("镜头合计不足四秒。请换长一点的素材，不做定格补时。")
    for key in ("font", "sfx"):
        if cfg.get(key) is not None:
            obj = local(base, cfg[key])
            if key == "sfx" and not stream(info(obj), "audio"):
                fail("sfx 文件中没有音频流。")
            sources[obj] = None
            cfg[key] = str(obj)
    # Match approvals to the exact inputs, timeline and renderer, not a filename.
    files = sorted(HERE.glob("*.py")) + sorted((HERE.parent / "assets").glob("*.svg"))
    fingerprints = [sha(p) for p in [path, *sources, *files]]
    digest = hashlib.sha256("".join(fingerprints).encode()).hexdigest()
    return cfg, timing, total, digest


def ff(args):
    cmd = [FF, "-hide_banner", "-v", "error", "-nostdin", "-xerror", "-n", *args]
    subprocess.run(cmd, check=True)


def compose(cfg, shots, length, overlay, target):
    width, height = SIZES[cfg["ratio"]]
    inputs, filters, pins = [], [], []
    left = length
    for i, (path, start, count, audio, _, _) in enumerate(shots):
        if not left:
            break
        count = min(count, left)
        left -= count
        dt = count / FPS
        inputs += ["-protocol_whitelist", "file", "-ss", str(start), "-t", f"{dt:.9f}", "-i", str(path)]
        filters.append(
            f"[{i}:v:0]setpts=PTS-STARTPTS,fps={FPS},"
            f"scale={width}:{height}:force_original_aspect_ratio=increase:force_divisible_by=2:flags=lanczos,"
            f"crop={width}:{height},setsar=1,format=yuv420p,trim=end_frame={count},setpts=N/({FPS}*TB)[v{i}]")
        audio_in = f"[{i}:a:0]aresample=48000" if audio else "anullsrc=r=48000:cl=stereo"
        filters.append(
            f"{audio_in},aformat=sample_fmts=fltp:channel_layouts=stereo,apad,"
            f"atrim=end_sample={count * (48000 // FPS)},asetpts=N/SR/TB[a{i}]")
        pins.append(f"[v{i}][a{i}]")
    n = len(pins)
    filters.append("".join(pins) + f"concat=n={n}:v=1:a=1[cut][live]")
    v, a = "cut", "live"
    if overlay is not None:
        inputs += ["-i", str(overlay)]
        filters.append(f"[cut][{n}:v:0]overlay=eof_action=pass:repeatlast=0:format=yuv420[styled]")
        v = "styled"
        n += 1
    if cfg.get("sfx"):
        inputs += ["-protocol_whitelist", "file", "-t", "4", "-i", cfg["sfx"]]
        filters.append(f"[{n}:a:0]aresample=48000,asetpts=PTS-STARTPTS,volume=0.5[fx]")
        filters.append("[live][fx]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95:latency=1[mix]")
        a = "mix"
    ff([*inputs, "-filter_complex", ";".join(filters), "-map", f"[{v}]", "-map", f"[{a}]",
        "-map_metadata", "-1", "-map_chapters", "-1", "-c:v", "libx264", "-crf", "16",
        "-preset", "fast", "-r", str(FPS), "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000",
        "-b:a", "192k", "-movflags", "+faststart", str(target)])


def inspect(path, size, frames):
    meta = info(path)
    v, a = stream(meta, "video"), stream(meta, "audio")
    if not v or (v["width"], v["height"]) != size or int(v.get("nb_frames", 0)) != frames:
        fail("导出帧数或尺寸不符，请检查剪点及可变帧率源片。")
    if not a or abs(float(a["duration"]) - frames / FPS) > .05:
        fail("音频时长异常。")
    ff(["-i", str(path), "-map", "0:v", "-map", "0:a", "-f", "null", "-"])


def verify_receipt(folder, digest, has_overlay):
    receipt = folder / "review.json"
    if not receipt.is_file():
        fail("请先生成并查看预览。")
    previous = load(receipt)
    if previous["revision"] != digest:
        fail("方案、素材或渲染代码有变化，请另建目录重新预览。")
    names = ["preview.mp4"] + (["overlay.mov"] if has_overlay else [])
    for name in names:
        if sha(folder / name) != previous["outputs"][name]:
            fail(f"{name} 已变化，请重新预览。")


def render(args):
    release = args.command == "export"
    if release and not args.approved:
        fail("请先取得用户对本次预览的明确确认。未提供 --approved。")
    path = args.project.resolve(strict=True)
    folder = args.work.resolve()
    cfg, shots, total, digest = project(path)
    module = TECHNIQUES[cfg["style"]].overlay_module
    size = SIZES[cfg["ratio"]]
    if release:
        verify_receipt(folder, digest, bool(module))
    elif folder.exists() and any(folder.iterdir()):
        fail("预览目录不为空。请使用新的 --work 目录。")
    folder.mkdir(parents=True, exist_ok=True)
    name = "final.mp4" if release else "preview.mp4"
    note = "delivery.json" if release else "review.json"
    if any((folder / x).exists() for x in (name, note)):
        fail("拒绝覆盖成品或检查记录。")
    length = total if release else WINDOW
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        tmp = Path(temp)
        outputs = [name]
        overlay = None
        if module:
            overlay = (folder if release else tmp) / "overlay.mov"
            if not release:
                make_overlay = import_module(module).make_overlay
                make_overlay(overlay, *size, FPS, cfg.get("title", "My Vlog"), cfg.get("font"), FF)
                outputs.append("overlay.mov")
        compose(cfg, shots, length, overlay, tmp / name)
        inspect(tmp / name, size, length)
        report = {
            "revision": digest, "style": cfg["style"], "size": list(size), "fps": FPS,
            "frames": length, "duration": length / FPS, "planned_seconds": total / FPS,
            "sources": [{"size": [w,h], "in": start, "frames": f, "keep_sound": keep}
                        for _, start, f, keep, w, h in shots],
            "outputs": {x: sha(tmp / x) for x in outputs},
            "status": "exported_after_confirmation" if release else "awaiting_user_review",
        }
        save(tmp / note, report)
        for x in [*outputs, note]:
            if (folder / x).exists():
                fail(f"拒绝覆盖 {x}")
            (tmp / x).rename(folder / x)
    print(folder / name, f"({length/FPS:.2f} s)")
    if not release:
        print("请检查实际预览，修改后需重新预览；明确确认后才能导出全片。")


def doctor():
    import PIL
    import numpy
    for exe in (FF, PROBE):
        if not shutil.which(exe):
            fail(f"找不到 {exe}，请配置 PATH 或 FFMPEG / FFPROBE。")
        print(subprocess.check_output([exe, "-version"], text=True).splitlines()[0])
    encoders = subprocess.check_output([FF, "-hide_banner", "-encoders"], text=True)
    for enc in ("libx264", "aac", "prores_ks"):
        if enc not in encoders:
            fail(f"FFmpeg 缺少 {enc}。")
    print("Python", sys.version.split()[0], "Pillow", PIL.__version__, "NumPy", numpy.__version__)


def init(args):
    root = args.project.resolve().parent
    root.mkdir(parents=True, exist_ok=True)
    shots = []
    for file in args.files:
        path = file.resolve(strict=True)
        if not path.is_file():
            fail(f"不是文件：{path}")
        shots.append({"file": os.path.relpath(path, root), "in": 0})
    save(args.project, {"ratio": args.ratio, "style": args.style, "title": args.title, "shots": shots})
    print(args.project.resolve())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor")
    sub.add_parser("styles")
    start = sub.add_parser("init")
    start.add_argument("project", type=Path)
    start.add_argument("files", nargs="+", type=Path)
    start.add_argument("--style", choices=STYLES, default="doodle")
    start.add_argument("--ratio", choices=list(SIZES), default="16:9")
    start.add_argument("--title", default="My Vlog")
    for name in ("preview", "export"):
        stage = sub.add_parser(name)
        stage.add_argument("project", type=Path)
        stage.add_argument("--work", type=Path, required=True)
        if name == "export":
            stage.add_argument("--approved", action="store_true")
    args = parser.parse_args()
    if args.command == "doctor":
        doctor()
    elif args.command == "styles":
        for key, tech in TECHNIQUES.items():
            print(f"{tech.number}  {key:<12} {tech.label}")
    elif args.command == "init":
        init(args)
    else:
        render(args)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, ImportError, subprocess.CalledProcessError) as exc:
        sys.exit(f"edit-video: {exc}")
