"""Track user-selected regions, not object classes. No face / plate detector."""
import base64
import csv
import math
from pathlib import Path
import subprocess

import numpy as np

try:
    import cv2 as cv
except ImportError as exc:
    raise ImportError("M01 需安装 opencv-python-headless，见 requirements-mosaic.txt") from exc


def validate(targets, size, frames):
    def check_box(box):
        if not isinstance(box, list) or len(box) != 4 or any(type(v) is not int for v in box):
            raise ValueError("box 应为整数像素 [左, 上, 宽, 高]。")
        x, y, w, h = box
        if min(w, h) < 24 or min(x, y) < 0 or x+w > size[0] or y+h > size[1]:
            raise ValueError(f"请在 {size} 画面内至少选取 24×24 的区域。")

    if not isinstance(targets, list) or not 1 <= len(targets) <= 8:
        raise ValueError("每个镜头都需要 1–8 个 targets；先用 pick 框选。")
    for t in targets:
        if not isinstance(t, dict) or set(t) - {"box", "grid", "pad", "corrections"}:
            raise ValueError("目标支持 box、pad、grid 和 corrections。")
        check_box(t.get("box"))
        pad = t.get("pad", .18)
        if type(pad) not in (float, int) or not 0 <= pad <= .75:
            raise ValueError("pad 须为 0 至 0.75。")
        grid = t.get("grid", [7, 6])
        if not (isinstance(grid, list) and len(grid) == 2 and
                all(type(n) is int and 2 <= n <= 12 for n in grid)):
            raise ValueError("grid 应为 [列数, 行数]，各 2–12 格。")
        corrections = t.get("corrections", [])
        if not isinstance(corrections, list):
            raise ValueError("corrections 须为数组。")
        last = 0
        for c in corrections:
            if not isinstance(c, dict) or set(c) != {"frame", "box"}:
                raise ValueError("校正需提供 frame 和 box。")
            if type(c["frame"]) is not int or not last < c["frame"] < frames:
                raise ValueError("校正帧须严格递增，且在本镜头首帧之后、末帧以内。")
            check_box(c["box"])
            last = c["frame"]


def advance(prev, gray, box):
    # Detect only inside the tight selection. Padding is for the mask, not tracking.
    x, y, w, h = box
    x0, y0 = round(x), round(y)
    roi = prev[y0:round(y+h), x0:round(x+w)]
    p = cv.goodFeaturesToTrack(roi, 100, .01, max(3, min(w,h)/35), blockSize=5)
    if p is None or len(p) < 5:
        raise ValueError("目标纹理不足")
    p += np.float32([x0,y0])
    opts = dict(winSize=(21, 21), maxLevel=3,
                criteria=(cv.TERM_CRITERIA_EPS | cv.TERM_CRITERIA_COUNT, 30, .01))
    q, ok1, _ = cv.calcOpticalFlowPyrLK(prev, gray, p, None, **opts)
    back, ok2, _ = cv.calcOpticalFlowPyrLK(gray, prev, q, None, **opts)
    valid = (ok1 & ok2).ravel().astype(bool) & (np.linalg.norm(p-back, axis=2).ravel() < 1.5)
    if valid.sum() < max(5, .35*len(p)):
        raise ValueError("特征丢失")
    tr, votes = cv.estimateAffinePartial2D(p[valid], q[valid], method=cv.RANSAC,
                                          ransacReprojThreshold=min(5., max(2.5, .022*min(w,h))))
    if tr is None or votes.sum() < 5 or votes.mean() < .55:
        raise ValueError("目标运动不一致")
    s = math.hypot(tr[0, 0], tr[1, 0])
    center = np.array([x+w/2, y+h/2])
    new = tr[:, :2] @ center + tr[:, 2]
    if not .88 < s < 1.14 or np.linalg.norm((new-center) / [w,h]) > .85:
        raise ValueError("位置或比例跳变")
    w, h = w*s, h*s
    return (new[0]-w/2, new[1]-h/2, w, h)


def mask(frame, box, target):
    H, W = frame.shape[:2]
    x,y,w,h = box
    if x < 0 or y < 0 or x+w > W or y+h > H or min(w,h) < 12:
        raise ValueError("目标出画或过小")
    pad = target.get("pad", .18)
    x0 = max(0, math.floor(x-w*pad))
    y0 = max(0, math.floor(y-h*pad))
    x1 = min(W, math.ceil(x+w*(1+pad)))
    y1 = min(H, math.ceil(y+h*(1+pad)))
    crop = frame[y0:y1, x0:x1]
    cols, rows = target.get("grid", [7, 6])
    tiles = cv.resize(crop, (min(cols, (x1-x0)//5), min(rows, (y1-y0)//5)),
                      interpolation=cv.INTER_AREA)
    crop[:] = cv.resize(tiles, (x1-x0, y1-y0), interpolation=cv.INTER_NEAREST)
    return [x0, y0, x1-x0, y1-y0]


def track_frames(images, targets):
    corrections = [{0:t["box"], **{c["frame"]:c["box"] for c in t.get("corrections", [])}}
                   for t in targets]
    states = [None] * len(targets)
    prev = None
    for frame, image in enumerate(images):
        gray = cv.cvtColor(image, cv.COLOR_RGB2GRAY)
        result = image.copy()
        boxes = []
        for j, t in enumerate(targets):
            try:
                states[j] = (corrections[j][frame] if frame in corrections[j]
                             else advance(prev, gray, states[j]))
                boxes.append(mask(result, states[j], t))
            except (ValueError, cv.error) as exc:
                raise ValueError(f"第 {frame} 帧目标 {j+1}：{exc}。请校正框选或拆镜头。") from exc
        prev = gray  # Never track on the pixelated output, even for overlapping boxes.
        yield result, boxes


def decoder(ffmpeg, path, start, vf):
    return [ffmpeg, "-v", "error", "-nostdin", "-xerror", "-protocol_whitelist", "file",
            "-ss", str(start), "-i", str(path), "-map", "0:v:0", "-an",
            "-vf", vf + ",scale=in_color_matrix=bt709"]


def picker(cmd, dest, frame):
    if dest.suffix.lower() != ".html":
        raise ValueError("请选择新的 .html 文件。")
    cmd = cmd.copy()
    cmd[cmd.index("-vf")+1] += f",select=eq(n\\,{frame})"
    png = subprocess.check_output(cmd + ["-frames:v", "1", "-c:v", "png", "-f", "image2pipe", "-"])
    if not png.startswith(b"\x89PNG"):
        raise ValueError("未读到此帧。")
    template = Path(__file__).with_name("mosaic-picker.html").read_text(encoding="utf-8")
    uri = "data:image/png;base64," + base64.b64encode(png).decode("ascii")
    with dest.open("x", encoding="utf-8") as out:
        out.write(template.replace("__FRAME_DATA__", uri))


def stream(jobs, size, log):
    w,h = size
    with log.open("x", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["shot", "frame", "target", "x", "y", "width", "height"])
        for shot, (cmd, count, targets) in enumerate(jobs, 1):
            with subprocess.Popen(cmd + ["-pix_fmt", "rgb24", "-f", "rawvideo", "-"],
                                  stdout=subprocess.PIPE) as proc:
                def images():
                    for _ in range(count):
                        raw = proc.stdout.read(w*h*3)
                        if len(raw) != w*h*3:
                            raise ValueError("镜头解码帧不足。")
                        yield np.frombuffer(raw, np.uint8).reshape(h,w,3)
                try:
                    for idx, (image, boxes) in enumerate(track_frames(images(), targets)):
                        for target, box in enumerate(boxes, 1):
                            writer.writerow([shot, idx, target, *box])
                        yield image.data
                except ValueError as exc:
                    raise ValueError(f"镜头 {shot}：{exc}") from exc
                finally:
                    if proc.poll() is None and not proc.stdout.closed:
                        proc.stdout.close()
                if proc.wait():
                    raise ValueError("FFmpeg 解码失败。")
