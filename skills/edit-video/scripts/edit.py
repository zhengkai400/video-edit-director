"""本地剪辑：先预览四秒（D04 五秒，E01 末四秒），确认后再导出全片。"""
import argparse
from fractions import Fraction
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
CURTAIN_TITLE = "后会有期"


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
        "-show_entries", "format=duration:stream=codec_type,width,height,duration,pix_fmt,nb_frames,"
                         "avg_frame_rate,r_frame_rate,start_time,color_range,color_space,color_transfer,color_primaries",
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


def intro_frames(cfg):
    """Additional lead-in frames before the first video and its sound start."""
    return cfg.get("flash_frames", cfg.get("paper_frames", [0]))[-1]


def flash_inputs(cfg, base, sources):
    from flash import timing
    options = cfg.get("flash")
    fields(options, ["cover", "photos", "axis", "step"])
    if not isinstance(options.get("photos"), list) or not options["photos"] or not options.get("cover"):
        fail("开屏快闪需要 flash.cover 封面和 flash.photos 照片列表。")
    if options.get("axis", "y") not in ("x", "y") or seconds(options.get("step", .1)) <= 0:
        fail("flash.axis 须为 x 或 y，flash.step 须为正数（秒）。")

    def photo(value):
        path = local(base, value)
        sources[path] = None
        return str(path)

    options["cover"] = photo(options["cover"])
    options["photos"] = [photo(value) for value in options["photos"]]
    cfg["flash_frames"] = timing(options, FPS)
    if not 0 < cfg["flash_frames"][0] < intro_frames(cfg) < TECHNIQUES["flash"].preview_seconds * FPS:
        fail("开屏快闪须在五秒预览内露出正片，请减少照片或缩短每张时长。")


def popout_inputs(cfg, base, sources):
    """The matte is pre-aligned to the first four seconds of the cropped edit."""
    options = cfg.get("popout")
    if not isinstance(options, dict) or not options.get("matte"):
        fail("裸眼 3D 出框需要 popout.matte：黑底白前景的灰度遮罩视频。")
    matte = local(base, options["matte"])
    video = stream(info(matte), "video")
    if not video:
        fail("popout.matte 中没有视频流。")
    width, height = SIZES[cfg["ratio"]]
    if (video["width"], video["height"]) != (width, height):
        fail(f"popout.matte 需匹配裁切后画幅 {width}×{height}，请重新生成遮罩。")
    rate = video.get("avg_frame_rate")
    if rate in (None, "0/0"):
        rate = video.get("r_frame_rate")
    if not rate or rate == "0/0" or Fraction(rate) != FPS:
        fail(f"popout.matte 需为 {FPS} fps。")
    # Some containers (notably Matroska) omit nb_frames. The renderer also
    # checks the decoded length, so a missing header count is not conclusive.
    if float(video.get("start_time", 0)) != 0 or int(video.get("nb_frames", WINDOW)) != WINDOW:
        fail(f"popout.matte 应从零秒开始，恰好 {WINDOW} 帧。")
    from popout import validate
    options["matte"] = str(matte)
    validate(options)
    sources[matte] = None


def freeze_inputs(cfg, base, sources, count):
    from freeze import validate
    options = cfg.get("freeze")
    if not cfg.get("title", "").strip():
        fail("人物定格出场需要非空的角色名 title。")
    if not isinstance(options, dict) or not options.get("matte"):
        fail("人物定格出场需要 freeze.matte：对齐定格帧的黑底白前景 PNG。")
    matte = local(base, options["matte"])
    options["matte"] = str(matte)
    at = validate(options, SIZES[cfg["ratio"]])
    if count < at:
        fail(f"人物定格出场的第一段镜头需至少 {at} 帧。")
    sources[matte] = None
    cfg["freeze_at"] = at


def project(path, picking=False):
    cfg = load(path)
    fields(cfg, ["style", "ratio", "title", "font", "shots", "sfx", "strength", "look",
                 "paper", "flash", "popout", "freeze", "curtain"])
    if cfg.get("ratio") not in SIZES or cfg.get("style") not in STYLES:
        fail("可选 style：" + ", ".join(STYLES) + "；ratio：16:9 / 9:16。")
    grade = TECHNIQUES[cfg["style"]].grade_module
    tracker = TECHNIQUES[cfg["style"]].tracking_module
    if cfg["style"] == "paper":
        from paper import timing as paper_timing
        cfg["paper_frames"] = paper_timing(cfg.setdefault("paper", {}), FPS)
    elif "paper" in cfg:
        fail("只有撕纸开场支持 paper 配置。")
    if "flash" in cfg and cfg["style"] != "flash":
        fail("只有开屏快闪支持 flash 配置。")
    if "popout" in cfg and cfg["style"] != "popout":
        fail("只有裸眼 3D 出框支持 popout 配置。")
    if "freeze" in cfg and cfg["style"] != "freeze":
        fail("只有人物定格出场支持 freeze 配置。")
    if "curtain" in cfg and cfg["style"] != "curtain":
        fail("只有电影感闭幕支持 curtain 配置。")
    if picking and not tracker and cfg["style"] != "paper":
        fail("pick 仅用于移动马赛克和撕纸开场。")
    if grade:
        grader = import_module(grade)
        if cfg.setdefault("look", grader.DEFAULT_LOOK) not in grader.LOOKS:
            fail("可选 look：" + ", ".join(grader.LOOKS))
        strength = cfg.setdefault("strength", grader.DEFAULT_STRENGTH)
        if type(strength) not in (int, float) or not 0 <= strength <= 1:
            fail("strength 须为 0 到 1 的数值。")
    elif "strength" in cfg or "look" in cfg:
        fail("只有调色剪法支持 strength 和 look。")
    if not isinstance(cfg.get("shots"), list) or not cfg["shots"]:
        fail("shots 不能为空。")
    if not isinstance(cfg.get("title", ""), str) or len(cfg.get("title", "")) > 80:
        fail("片名需为 80 字以内的字符串。")
    base = path.parent
    sources = {}
    timing = []
    for shot in cfg["shots"]:
        keys = ["file", "in", "out", "mute", "crop_x"]
        fields(shot, keys + (["targets"] if tracker else []))
        crop_x = shot.get("crop_x", 0.5)
        if type(crop_x) not in (int, float) or not 0 <= crop_x <= 1:
            fail("crop_x 须为 0 到 1 的数值。")
        src = local(base, shot.get("file"))
        if src not in sources:
            sources[src] = info(src)
        meta = sources[src]
        video = stream(meta, "video")
        if not video:
            fail(f"没有视频流：{src.name}")
        if grade or tracker:
            for tag in ("color_space", "color_transfer", "color_primaries"):
                if video.get(tag) not in (None, "unknown", "bt709"):
                    fail(f"{src.name} 的 {tag} 非 BT.709，请先转换为 SDR BT.709。")
        duration = seconds(float(video.get("duration") or meta.get("format", {}).get("duration", 0)))
        start = seconds(shot.get("in", 0))
        end = seconds(shot.get("out", duration))
        frames = round((end - start) * FPS)
        if end > duration + .001 or frames < 1:
            fail(f"{src.name} 取段 {start}–{end} 秒超出范围或不足一帧，源长 {duration} 秒。")
        if type(shot.get("mute", False)) is not bool:
            fail("mute 只能是 true/false。")
        if tracker and not picking:
            import_module(tracker).validate(shot.get("targets"), SIZES[cfg["ratio"]], frames)
        sound = bool(stream(meta, "audio")) and not shot.get("mute")
        timing.append((src, start, frames, sound, video["width"], video["height"], crop_x))
    total = sum(row[2] for row in timing)
    if TECHNIQUES[cfg["style"]].overlap_pair:
        if len(timing) != 2 or timing[0][2] != WINDOW or timing[1][2] < WINDOW:
            fail("文字穿梭需要两个同步播放的镜头：第一段恰好四秒，第二段至少四秒。")
        if not cfg.get("title", "").strip():
            fail("文字穿梭需要非空片名。")
        total = timing[1][2]
    if cfg["style"] == "flash":
        flash_inputs(cfg, base, sources)
    if cfg["style"] == "popout":
        if timing[0][2] < WINDOW:
            fail("裸眼 3D 出框的第一段镜头至少需要四秒。")
        popout_inputs(cfg, base, sources)
    if cfg["style"] == "freeze":
        freeze_inputs(cfg, base, sources, timing[0][2])
        total += WINDOW - cfg["freeze_at"]
    if cfg["style"] == "curtain":
        from curtain import validate
        if timing[-1][2] < WINDOW:
            fail("电影感闭幕的最后一个镜头至少需要四秒。")
        if not cfg.setdefault("title", CURTAIN_TITLE).strip():
            fail("电影感闭幕需要非空片名 title。")
        cfg["curtain"] = validate(cfg.get("curtain", {}))
    total += intro_frames(cfg)
    window = TECHNIQUES[cfg["style"]].preview_seconds
    if total < window * FPS:
        fail(f"时间轴不足 {window} 秒。请换长一点的素材，不做定格补时。")
    for key in ("font", "sfx"):
        if cfg.get(key) is not None:
            obj = local(base, cfg[key])
            if key == "sfx" and not stream(info(obj), "audio"):
                fail("sfx 文件中没有音频流。")
            sources[obj] = None
            cfg[key] = str(obj)
    # Match approvals to the exact inputs, timeline and renderer, not a filename.
    files = (sorted(HERE.glob("*.py")) + sorted(HERE.glob("*.swift"))
             + sorted((HERE.parent / "assets").glob("*.svg")))
    fingerprints = [sha(p) for p in [path, *sources, *files]]
    digest = hashlib.sha256("".join(fingerprints).encode()).hexdigest()
    return cfg, timing, total, digest


def ff(args, images=None):
    cmd = [FF, "-hide_banner", "-v", "error", "-nostdin", "-xerror", "-n", *args]
    if images is None:
        subprocess.run(cmd, check=True)
        return
    # Only masked frames enter the encoder. No decoded source frames on disk.
    from contextlib import closing
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder, closing(images):
        for data in images:
            encoder.stdin.write(data)
        encoder.stdin.close()
        if encoder.wait():
            raise subprocess.CalledProcessError(encoder.returncode, cmd)


def video_filter(size, crop_x, count, scale_options=""):
    width, height = size
    return (f"setpts=PTS-STARTPTS,fps={FPS},"
            f"scale={width}:{height}:force_original_aspect_ratio=increase:force_divisible_by=2:flags=lanczos{scale_options},"
            f"crop={width}:{height}:(iw-ow)*{crop_x}:(ih-oh)/2,setsar=1,format=yuv420p,"
            f"trim=end_frame={count},setpts=N/({FPS}*TB)")


def first_image(shot, size):
    """Use the same in-point, fps, fit and crop as the final composition."""
    path, start, _, _, _, _, crop = shot
    return _frame(path, start, crop, size, 0)


def _frame(path, start, crop, size, index):
    from PIL import Image
    vf = video_filter(size, crop, index + 1)
    if index:
        vf += f",trim=start_frame={index},setpts=PTS-STARTPTS"
    raw = subprocess.check_output([
        FF, "-v", "error", "-nostdin", "-xerror", "-protocol_whitelist", "file",
        "-ss", str(start), "-i", str(path), "-map", "0:v:0", "-an",
        "-vf", vf, "-frames:v", "1",
        "-pix_fmt", "rgb24", "-f", "rawvideo", "-"])
    if len(raw) != size[0]*size[1]*3:
        fail(f"无法提取第 {index} 帧，请检查取段和视频格式。")
    return Image.frombytes("RGB", size, raw)


def freeze_frame(source, start=0, at=2.0, ratio="16:9", crop_x=0.5):
    """Extract the last visible frame before the card for a matching matte."""
    if not 1 <= seconds(at) <= 2.4:
        fail("--at 须为 1.0 到 2.4 秒。")
    if type(crop_x) not in (int, float) or not 0 <= crop_x <= 1:
        fail("--crop-x 须为 0 到 1。")
    path = local(Path.cwd(), str(source))
    return _frame(path, seconds(start), crop_x, SIZES[ratio], round(at * FPS) - 1)


def pick(args):
    cfg, shots, _, _ = project(args.project.resolve(strict=True), picking=True)
    if not 1 <= args.shot <= len(shots):
        fail("镜头号从 1 开始，且不能超出镜头数。")
    path, start, count, _, _, _, crop = shots[args.shot-1]
    if not 0 <= args.frame < count:
        fail("帧号从 0 开始，且不能超出当前镜头。")
    if cfg["style"] == "paper":
        if args.shot != 1 or args.frame != 0:
            fail("撕纸只可编辑第一段第 0 帧的轮廓。")
        from paper import picker
        picker(first_image(shots[0], SIZES[cfg["ratio"]]), cfg["paper"], args.output)
        print(args.output.resolve(), "首帧撕纸轮廓 · 页面含原始画面，勿上传。")
        return
    tracker = import_module(TECHNIQUES[cfg["style"]].tracking_module)
    vf = video_filter(SIZES[cfg["ratio"]], crop, args.frame + 1)
    tracker.picker(tracker.decoder(FF, path, start, vf), args.output, args.frame)
    print(args.output.resolve(), f"镜头 {args.shot} 第 {args.frame} 帧 · 内含未打码原画面，勿上传。")


def insert_card(filters, at, count):
    """Pause the first shot before frame at. Trim in native frame/sample units."""
    gap = WINDOW - at
    samples = 48000 // FPS
    video = f"tpad=stop={gap}:stop_mode=clone"
    audio = f"apad=pad_len={gap * samples}"
    if count == at:
        # Four-second preview or a cut precisely at the freeze point.
        filters.extend([f"[v0]{video}[cardv]", f"[a0]{audio}[carda]"])
    else:
        filters.extend([
            "[v0]split[headv][tailv]", "[a0]asplit[heada][taila]",
            f"[headv]trim=end_frame={at},{video}[prev]",
            f"[heada]atrim=end_sample={at * samples},{audio}[prea]",
            f"[tailv]trim=start_frame={at},setpts=PTS-STARTPTS[postv]",
            f"[taila]atrim=start_sample={at * samples},asetpts=N/SR/TB[posta]",
            "[prev][prea][postv][posta]concat=n=2:v=1:a=1[cardv][carda]",
        ])
    return "[cardv][carda]"


def curtain_tail(filters, pins, frames, preview):
    """Isolate the exact same 120 frames and PCM samples for preview and export."""
    index = len(pins) - 1
    pins.pop()
    v, a = f"[v{index}]", f"[a{index}]"
    start = frames - WINDOW
    sample = start * (48000 // FPS)
    if start and not preview:
        # Keep the prefix outside the overlay and sound-effect limiter.
        filters.extend([
            f"{v}split[headv][tailv]", f"{a}asplit[heada][taila]",
            f"[headv]trim=end_frame={start}[prefixv]",
            f"[heada]atrim=end_sample={sample}[prefixa]",
        ])
        pins.append("[prefixv][prefixa]")
        v, a = "[tailv]", "[taila]"
    filters.extend([
        f"{v}trim=start_frame={start},setpts=PTS-STARTPTS[cut]",
        f"{a}atrim=start_sample={sample},asetpts=N/SR/TB[live]",
    ])


def compose(cfg, shots, length, overlay, target, comparison=None):
    grade = TECHNIQUES[cfg["style"]].grade_module
    # Untagged SDR is assumed to be BT.709. Normalize range before splitting.
    scale_options = ":out_range=tv:in_color_matrix=bt709:out_color_matrix=bt709" if grade else ""
    width, height = SIZES[cfg["ratio"]]
    tracker_name = TECHNIQUES[cfg["style"]].tracking_module
    tracker = import_module(tracker_name) if tracker_name else None
    inputs, filters, pins, jobs = [], [], [], []
    pair = TECHNIQUES[cfg["style"]].overlap_pair
    # Keep the selected in point. An intro delays both picture and sound.
    lead = intro_frames(cfg)
    at = cfg.get("freeze_at")
    left = length - lead - (WINDOW - at if at else 0)
    ending = cfg["style"] == "curtain"
    if ending and length == WINDOW:
        # Don't seek again at a fractional source time: FPS and resampling
        # must start at the same in-point as in a full export.
        shots = shots[-1:]
        left = shots[0][2]
    for i, (path, start, count, audio, _, _, crop_x) in enumerate(shots):
        if not left:
            break
        count = min(count, left)
        if not pair or i != 0:
            left -= count
        dt = count / FPS
        inputs += ["-protocol_whitelist", "file", "-ss", str(start), "-t", f"{dt:.9f}", "-i", str(path)]
        vf = video_filter((width, height), crop_x, count, scale_options)
        if i == 0 and lead:
            vf += f",tpad=start={lead}:start_mode=add:color=black"
        if tracker:
            jobs.append((tracker.decoder(FF, path, start, vf), count, cfg["shots"][i]["targets"]))
        elif not pair or i != 0:
            filters.append(f"[{i}:v:0]{vf}[v{i}]")
        audio_in = f"[{i}:a:0]aresample=48000" if audio else "anullsrc=r=48000:cl=stereo"
        delay = f",adelay={lead*(48000//FPS)}S:all=1" if i == 0 and lead else ""
        filters.append(
            f"{audio_in},aformat=sample_fmts=fltp:channel_layouts=stereo,apad,"
            f"atrim=end_sample={count * (48000 // FPS)},asetpts=N/SR/TB{delay}[a{i}]")
        if i == 0 and at:
            pins.append(insert_card(filters, at, count))
        else:
            pins.append(f"[a{i}]" if tracker else f"[v{i}][a{i}]")
    n = len(pins)
    images = None
    if ending:
        curtain_tail(filters, pins, shots[-1][2], length == WINDOW)
    elif pair:
        # A's picture is already in the alpha overlay. The two clips start
        # together, and the soundtrack crosses over as the aperture opens.
        filters += ["[v1]null[cut]", "[a0]afade=t=out:st=2.4:d=1.16[leaving]",
                    "[a1]afade=t=in:st=2.4:d=1.16[arriving]",
                    "[leaving][arriving]amix=inputs=2:duration=longest:normalize=0[live]"]
    elif tracker:
        filters.append("".join(pins) + f"concat=n={n}:v=0:a=1[live]")
        inputs += ["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{height}",
                   "-framerate", str(FPS), "-i", "pipe:0"]
        filters.append(f"[{n}:v:0]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[cut]")
        images = tracker.stream(jobs, (width, height), target.with_suffix(".csv"))
        n += 1
    else:
        filters.append("".join(pins) + f"concat=n={n}:v=1:a=1[cut][live]")
    v, a = "cut", "live"
    if comparison:
        filters.append("[cut]split[before][input_grade]")
        v = "input_grade"
    if grade:
        v = import_module(grade).make_grade(filters, v, cfg["strength"], cfg["look"])
    if overlay is not None:
        inputs += ["-i", str(overlay)]
        # A reveal disappears at EOF; a closing matte keeps the title open.
        eof = "repeat:repeatlast=1" if TECHNIQUES[cfg["style"]].hold_overlay else "pass:repeatlast=0"
        filters.append(f"[{v}][{n}:v:0]overlay=eof_action={eof}:format=yuv420[styled]")
        v = "styled"
        n += 1
    if cfg.get("sfx"):
        seconds_fx = TECHNIQUES[cfg["style"]].preview_seconds
        inputs += ["-protocol_whitelist", "file", "-t", str(seconds_fx), "-i", cfg["sfx"]]
        gain = 1.0 if cfg["style"] in ("flash", "freeze", "curtain") else 0.5
        filters.append(f"[{n}:a:0]aresample=48000,asetpts=PTS-STARTPTS,volume={gain}[fx]")
        level = ":level=0" if ending else ""
        filters.append(f"[live][fx]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95:latency=1{level}[mix]")
        a = "mix"
    if ending and pins:
        pins.append(f"[{v}][{a}]")
        filters.append("".join(pins) + f"concat=n={len(pins)}:v=1:a=1[fullv][fulla]")
        v, a = "fullv", "fulla"
    outputs = []
    if comparison:
        # Both complete frames share a timestamp. Only the review copy gets labels.
        from comparison import write_labels
        labels = comparison.parent / "labels.png"
        write_labels(labels, width, cfg.get("font"))
        label_index = n + int(bool(cfg.get("sfx")))
        inputs += ["-framerate", str(FPS), "-i", str(labels)]
        filters += [f"[{v}]split[after][right]",
                    "[before][right]hstack=inputs=2:shortest=1[pair]",
                    f"[pair][{label_index}:v:0]overlay=0:0:eof_action=repeat:format=yuv420[side_by_side]",
                    f"[{a}]asplit[master][review]"]
        outputs.append(("side_by_side", "review", comparison))
        v, a = "after", "master"
    outputs.append((v, a, target))
    args = [*inputs, "-filter_complex", ";".join(filters)]
    for video, audio, dest in outputs:
        args += ["-map", f"[{video}]", "-map", f"[{audio}]", "-map_metadata", "-1",
                 "-map_chapters", "-1", "-c:v", "libx264", "-crf", "16", "-preset", "fast",
                 "-r", str(FPS), "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-b:a", "192k"]
        if grade or tracker:
            args += ["-colorspace", "bt709", "-color_primaries", "bt709",
                     "-color_trc", "bt709", "-color_range", "tv"]
        args += ["-movflags", "+faststart", str(dest)]
    ff(args, images)


def inspect(path, size, frames):
    meta = info(path)
    v, a = stream(meta, "video"), stream(meta, "audio")
    if not v or (v["width"], v["height"]) != size or int(v.get("nb_frames", 0)) != frames:
        fail("导出帧数或尺寸不符，请检查剪点及可变帧率源片。")
    if not a or abs(float(a["duration"]) - frames / FPS) > .05:
        fail("音频时长异常。")
    ff(["-i", str(path), "-map", "0:v", "-map", "0:a", "-f", "null", "-"])


def verify_receipt(folder, digest, technique):
    receipt = folder / "review.json"
    if not receipt.is_file():
        fail("请先生成并查看预览。")
    previous = load(receipt)
    if previous["revision"] != digest:
        fail("方案、素材或渲染代码有变化，请另建目录重新预览。")
    names = ["preview.mp4"]
    if technique.overlay_module:
        names.append("overlay.mov")
    if technique.grade_module:
        names.append("comparison.mp4")
    if technique.tracking_module:
        names.append("preview.csv")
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
    technique = TECHNIQUES[cfg["style"]]
    module = technique.overlay_module
    size = SIZES[cfg["ratio"]]
    if release:
        verify_receipt(folder, digest, technique)
    elif folder.exists() and any(folder.iterdir()):
        fail("预览目录不为空。请使用新的 --work 目录。")
    folder.mkdir(parents=True, exist_ok=True)
    name = "final.mp4" if release else "preview.mp4"
    note = "delivery.json" if release else "review.json"
    if any((folder / x).exists() for x in (name, note)):
        fail("拒绝覆盖成品或检查记录。")
    length = total if release else technique.preview_seconds * FPS
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        tmp = Path(temp)
        outputs = [name]
        overlay = None
        if module:
            overlay = (folder if release else tmp) / "overlay.mov"
            if not release:
                make_overlay = import_module(module).make_overlay
                extra = {}
                if technique.needs_first_frame:
                    extra["first_frame"] = first_image(shots[0], size)
                if cfg["style"] == "freeze":
                    src, start, _, _, _, _, crop = shots[0]
                    extra["first_frame"] = _frame(src, start, crop, size, cfg["freeze_at"] - 1)
                if intro_frames(cfg) or cfg["style"] in ("popout", "freeze", "curtain"):
                    extra["options"] = cfg[cfg["style"]]
                if technique.overlap_pair:
                    src, start, count, _, _, _, crop = shots[0]
                    extra["foreground"] = [
                        FF, "-v", "error", "-nostdin", "-xerror", "-protocol_whitelist", "file",
                        "-ss", str(start), "-i", str(src), "-map", "0:v:0", "-an",
                        "-vf", video_filter(size, crop, count)]
                make_overlay(overlay, *size, FPS, cfg.get("title", "My Vlog"),
                             cfg.get("font"), FF, **extra)
                outputs.append("overlay.mov")
        comparison = tmp / "comparison.mp4" if technique.grade_module and not release else None
        compose(cfg, shots, length, overlay, tmp / name, comparison)
        if comparison:
            comparison_size = (2 * size[0], size[1])
            inspect(comparison, comparison_size, length)
            outputs.append(comparison.name)
        if technique.tracking_module:
            outputs.append(Path(name).with_suffix(".csv").name)
        inspect(tmp / name, size, length)
        report = {
            "revision": digest, "style": cfg["style"], "size": list(size), "fps": FPS,
            "frames": length, "duration": length / FPS, "planned_seconds": total / FPS,
            "sources": [{"size": [w,h], "in": start, "frames": f, "keep_sound": keep,
                         "crop_x": crop_x} for _, start, f, keep, w, h, crop_x in shots],
            "outputs": {x: sha(tmp / x) for x in outputs},
            "status": "exported_after_confirmation" if release else "awaiting_user_review",
        }
        if intro_frames(cfg):
            key = cfg["style"] + "_frames"
            report[key] = cfg[key]
            report["intro_seconds"] = intro_frames(cfg) / FPS
        if cfg["style"] == "freeze":
            report["freeze"] = {"source_index": cfg["freeze_at"] - 1,
                                "inserted_frames": WINDOW - cfg["freeze_at"]}
        if cfg["style"] == "curtain":
            report["curtain"] = {"start_frame": total - WINDOW, "frames": WINDOW,
                                 "start_seconds": (total - WINDOW) / FPS}
        if technique.overlap_pair:
            report["overlap_seconds"] = WINDOW/FPS
            report["audio_crossfade"] = [2.4, 3.56]
        if technique.grade_module:
            report["strength"] = cfg["strength"]
            report["look"] = cfg["look"]
        if comparison:
            report["comparison"] = {"layout": "side_by_side", "left": "original",
                                    "right": "graded", "size": list(comparison_size)}
        save(tmp / note, report)
        for x in [*outputs, note]:
            if (folder / x).exists():
                fail(f"拒绝覆盖 {x}")
            (tmp / x).rename(folder / x)
    print(folder / name, f"({length/FPS:.2f} s)")
    if comparison:
        print(folder / comparison.name, "（全程并排：左原片、右调色后）")
    if technique.tracking_module:
        print("请对照同名 CSV 逐帧检查所有目标；光流会漂移，不能保证脱敏。")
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
    if args.style == "freeze" and not (args.title or "").strip():
        fail("人物定格出场请指定 --title 角色名。")
    if args.title is None:
        args.title = CURTAIN_TITLE if args.style == "curtain" else "My Vlog"
    if args.style == "curtain" and not args.title.strip():
        fail("电影感闭幕的片名不能为空。")
    root = args.project.resolve().parent
    root.mkdir(parents=True, exist_ok=True)
    shots = []
    for file in args.files:
        path = file.resolve(strict=True)
        if not path.is_file():
            fail(f"不是文件：{path}")
        shots.append({"file": os.path.relpath(path, root), "in": 0})
        if TECHNIQUES[args.style].tracking_module:
            shots[-1]["targets"] = []
    if TECHNIQUES[args.style].overlap_pair:
        if len(shots) != 2 or not args.title.strip():
            fail("文字穿梭需要两段视频和非空片名。")
        shots[0]["out"] = WINDOW / FPS
    cfg = {"ratio": args.ratio, "style": args.style, "title": args.title, "shots": shots}
    if args.style == "curtain":
        cfg["curtain"] = {"subtitle": "Until we meet again" if args.title == CURTAIN_TITLE else ""}
    if args.style == "flash":
        if not args.cover or not args.photos:
            fail("开屏快闪请指定 --cover 封面.jpg --photos 01.jpg 02.jpg …")
        cfg["flash"] = {
            "cover": os.path.relpath(local(Path.cwd(), args.cover), root),
            "photos": [os.path.relpath(local(Path.cwd(), p), root) for p in args.photos],
            "step": args.step if args.step is not None else .1,
            "axis": args.axis or "y",
        }
        # Validate timings now but keep paths relative in the saved project.
        flash_inputs({"flash": cfg["flash"].copy()}, root, {})
    elif any(getattr(args, name, None) is not None for name in ("cover", "photos", "step", "axis")):
        fail("--cover、--photos、--step、--axis 仅用于开屏快闪。")
    if args.style == "popout":
        if not args.matte:
            fail("裸眼 3D 出框请指定 --matte mask.mkv。")
        cfg["popout"] = {"matte": os.path.relpath(local(Path.cwd(), args.matte), root)}
    elif args.style == "freeze":
        if not args.matte:
            fail("人物定格出场请指定 --matte hero.png。")
        cfg["freeze"] = {"matte": os.path.relpath(local(Path.cwd(), args.matte), root),
                         "at": 2.0, "lines": ["Florist", "Coral roses"]}
    elif getattr(args, "matte", None) is not None:
        fail("--matte 仅用于裸眼 3D 出框及人物定格出场。")
    save(args.project, cfg)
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
    start.add_argument("--title", help="V02 必填角色名，E01 默认后会有期，其他剪法默认 My Vlog")
    start.add_argument("--cover", help="D04 开屏封面图片")
    start.add_argument("--matte", help="黑底白前景：V01 同步的 4 秒遮罩视频；V02 定格帧遮罩 PNG")
    start.add_argument("--photos", nargs="+", help="D04 快闪照片，按播放顺序指定")
    start.add_argument("--step", type=float, help="D04 每张照片的秒数（默认 0.1）")
    start.add_argument("--axis", choices=["x", "y"], help="D04 水平 x / 垂直 y 展开（默认 y）")
    still = sub.add_parser("freeze-frame", help="V02 提取裁切后的定格原帧，供本地抠像")
    still.add_argument("source", type=Path)
    still.add_argument("--start", type=float, default=0, help="第一镜头入点（秒）")
    still.add_argument("--at", type=float, default=2, help="从入点起播放多久后暂停（1–2.4 秒）")
    still.add_argument("--ratio", choices=list(SIZES), default="16:9")
    still.add_argument("--crop-x", type=float, default=.5)
    still.add_argument("--output", type=Path, required=True)
    select = sub.add_parser("pick", help="离线框选或撕纸描边，页面含原始画面")
    select.add_argument("project", type=Path)
    select.add_argument("--shot", type=int, default=1)
    select.add_argument("--frame", type=int, default=0)
    select.add_argument("--output", type=Path, required=True)
    for name in ("preview", "export"):
        help_text = "预览四秒（D04 五秒，E01 末四秒）" if name == "preview" else "确认预览后导出完整时间轴"
        stage = sub.add_parser(name, help=help_text, description=help_text)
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
    elif args.command == "pick":
        pick(args)
    elif args.command == "freeze-frame":
        if args.output.suffix.lower() != ".png" or args.output.exists():
            fail("请指定未占用的 --output frame.png。")
        frame = freeze_frame(args.source, args.start, args.at, args.ratio, args.crop_x)
        args.output.parent.mkdir(exist_ok=True, parents=True)
        with args.output.open("xb") as f:
            frame.save(f, "PNG")
        print(args.output.resolve(), "· 定格原帧，勿直接用作遮罩或上传。")
    elif args.command == "init":
        init(args)
    else:
        render(args)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, ImportError, subprocess.CalledProcessError) as exc:
        sys.exit(f"edit-video: {exc}")
