"""Stable project IDs. Only explicitly registered, reviewed modules may run."""
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Technique:
    number: str
    label: str
    overlay_module: Optional[str] = None
    grade_module: Optional[str] = None
    tracking_module: Optional[str] = None
    hold_overlay: bool = False
    needs_first_frame: bool = False
    overlap_pair: bool = False
    preview_seconds: int = 4


TECHNIQUES = {
    "clean": Technique("C01", "原声直剪 · 依次取段，保留现场声"),
    "doodle": Technique("D01", "出发 · 手写涂鸦开场", "doodle"),
    "multiply": Technique("G01", "正片叠底调色 · 保留高光，加深暗部", grade_module="multiply"),
    "mosaic": Technique("M01", "移动马赛克 · 框选物体或局部，逐帧跟随", tracking_module="mosaic"),
    "shatter": Technique("T01", "画面破碎 · 从左向右碎开，留下动态画面字",
                         overlay_module="shatter", hold_overlay=True),
    "mist": Technique("D02", "水雾擦除开场 · 从镂空片名擦到全幅实拍",
                      overlay_module="mist", needs_first_frame=True),
    "portal": Technique("T02", "文字穿梭转场 · 穿过片名进入第二个镜头",
                        overlay_module="portal", overlap_pair=True),
    "paper": Technique("D03", "撕纸开场 · 首帧分成四片，按拍点拼合后播放",
                       overlay_module="paper", needs_first_frame=True),
    "flash": Technique("D04", "开屏快闪 · 照片快切、立体相册与标题入场",
                       overlay_module="flash", needs_first_frame=True, preview_seconds=5),
    "popout": Technique("V01", "裸眼 3D 出框 · 让前景越过上下画框", overlay_module="popout"),
    "freeze": Technique("V02", "人物定格出场 · 暂停实拍，描边人物与资料卡入场", overlay_module="freeze"),
    "curtain": Technique("E01", "电影感闭幕 · 最后四秒收幕，片名透出动态画面", overlay_module="curtain"),
}
