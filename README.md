**简体中文** · [English](README.en.md)

![Video Edit Director · 先看样片，再剪全片](docs/cover.svg)

# Video Edit Director · 剪辑导演

用 Codex 技能或命令行在本地剪视频。先看试片，确认后再导出全片，无需 API 密钥。

**[按分类浏览](#样片预览) · [直接试用](#直接试用) · [安装技能](#安装技能) · [添加新剪法](docs/add-technique.md)**

<a name="剪辑技巧"></a>

## 样片预览

选择分类，查看完整样片、示例配置和使用方法。

<table>
<tr>
<td width="240" align="center" valign="top">
<strong><a href="effects/intros/">开场特效</a></strong><br>
<a href="effects/intros/"><img src="docs/departure.gif" width="240" height="180" alt="开场特效 · 涂鸦开场"></a><br>
<sub>涂鸦 · 水雾 · 撕纸 · 快闪</sub><br>
<a href="effects/intros/">点击查看更多 →</a>
</td>
<td width="240" align="center" valign="top">
<strong><a href="effects/transitions/">转场特效</a></strong><br>
<a href="effects/transitions/"><img src="docs/portal.gif" width="240" height="180" alt="转场特效 · 文字穿梭转场"></a><br>
<sub>画面破碎 · 文字穿梭</sub><br>
<a href="effects/transitions/">点击查看更多 →</a>
</td>
<td width="240" align="center" valign="top">
<strong><a href="effects/visual/">视觉特效</a></strong><br>
<a href="effects/visual/"><img src="docs/popout.gif" width="240" height="180" alt="视觉特效 · 裸眼 3D 出框"></a><br>
<sub>裸眼 3D 出框 · 人物定格</sub><br>
<a href="effects/visual/">点击查看更多 →</a>
</td>
</tr>
<tr>
<td width="240" align="center" valign="top">
<strong><a href="effects/adjustments/">画面处理</a></strong><br>
<a href="effects/adjustments/"><img src="docs/golden-wake.gif" width="240" height="180" alt="画面处理 · 正片叠底调色"></a><br>
<sub>正片叠底调色 · 移动马赛克</sub><br>
<a href="effects/adjustments/">点击查看更多 →</a>
</td>
<td width="240" align="center" valign="top">
<strong><a href="effects/endings/">片尾特效</a></strong><br>
<a href="effects/endings/"><img src="docs/curtain.gif" width="240" height="180" alt="片尾特效 · 电影感闭幕"></a><br>
<sub>电影感闭幕</sub><br>
<a href="effects/endings/">点击查看更多 →</a>
</td>
</tr>
</table>

[样片素材与声音来源](examples/CREDITS.md)

## 直接试用

需要 Python 3.9+、FFmpeg 和 ffprobe。FFmpeg 要有 libx264、aac、prores_ks。终端进入项目目录后运行：

```bash
python3 -m pip install -r skills/edit-video/requirements.txt
python3 skills/edit-video/scripts/edit.py doctor
python3 skills/edit-video/scripts/edit.py styles
python3 skills/edit-video/scripts/edit.py preview examples/first-run.json --work work-demo
```

打开 **work-demo/preview.mp4**。自检示例使用仓库已有的《出发》样片，按原顺序拼回两段画面，检查剪点和声音，无需另找素材。

试剪默认取开头 4 秒，开屏快闪取开头 5 秒，电影感闭幕取片尾 4 秒。输出为横屏 1920×1080 或竖屏 1080×1920，30 fps。请在试片中检查裁切、文字和声音。

**剪多段素材：** 下面的例子创建项目，再按需要修改 JSON 中每段视频的 `in` 和 `out`（秒）。[完整字段](skills/edit-video/references/timeline.md)

```bash
python3 skills/edit-video/scripts/edit.py init trip.json media/road.mp4 media/lake.mp4 --ratio 9:16 --style doodle
python3 skills/edit-video/scripts/edit.py preview trip.json --work work-v1
```

检查预览并决定采用这一版后，才执行：

```bash
python3 skills/edit-video/scripts/edit.py export trip.json --work work-v1 --approved
```

输出 `work-v1/final.mp4`。更改方案、输入、模板或渲染代码后，换一个新目录重新预览。脚本不覆盖原件，也不会自行发布视频。

## 安装技能

下载或克隆本仓库，将 [skills/edit-video](skills/edit-video) 整个文件夹复制到 Codex 的技能目录（通常是 `~/.codex/skills/`），完成上面的依赖检查。也可把这段话交给能安装本地技能的 AI：

> 请从 https://github.com/zhengkai400/video-edit-director 安装 skills/edit-video，检查 Python、FFmpeg 和 ffprobe，列出可用的剪法。不要上传我的素材。

试试这样说：

> 用 $edit-video 给花田视频做水雾擦除开场，片名用 Daily Vlog。保留原声，先给我看四秒。

> 用 $edit-video 给移动的水壶盖打马赛克，不要遮住整把壶。先看四秒，如果跟丢了就停下来告诉我在哪一帧。

> 用 $edit-video 剪这两条旅行视频。第一条取 2 到 7 秒，第二条取 0 到 3 秒。横屏，涂鸦开场，片名改为 On the Road。保留现场声，先给我看四秒。

> 用 $edit-video 把这两段采访竖屏拼接，第一段保留原声，第二段静音。先告诉我裁切会不会挡住人脸。

> 用 $edit-video 给湖面视频试正片叠底的 golden 金色调，强度 0.95，保留原声，先看同一帧的颜色变化和四秒对比。

## 一起加新技巧

有新的剪辑参考？描述你想保留的节奏、转场起止和最重要的画面，附上你有权分享的短片。新剪法放进对应的分类目录，附示例配置、样片和验收要点。参见 [新增剪法指南](docs/add-technique.md)。

项目组织方式参考 [Stickman Video Director](https://github.com/doorlessai/stickman-video-director)。本项目面向已有视频的剪辑，不是该项目的官方版本，也不依赖其动画引擎。

[MIT 代码许可](LICENSE) · [样片另行注明来源，不含在 MIT 许可中](examples/CREDITS.md)
