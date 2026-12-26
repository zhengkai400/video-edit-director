# 新增剪法：从教程到独立模板

[English](add-technique.en.md)

先分清 **要学的剪法** 与 **用于演示的素材**。比如 D01 学的是「手写窗口 → 粗笔涂抹 → 铺满画面 → 片名」，不是固定某一条公路。

1. **登记时间点。** 以成品窗口为准，记录每个动作的起点、终点、遮罩边界、声音落点。注明参考素材来源。不要把剪辑软件界面当成样片。
2. **选择扩展位置。** 只改变取段顺序、静音和节奏时，可以直接写示例 JSON。需要四秒透明效果时，在 `skills/edit-video/scripts/` 中新增独立模块，照着 `doodle.py` 实现下列接口。需要改变镜头时长或整片结构时应另加时间线能力，不要硬塞进透明层。
3. **注册。** 在 `skills/edit-video/scripts/techniques.py` 中增加项目键与编号。例如，D04 已用于开屏快闪，下一款开场可用 D05。将图层模块名传给 `overlay_module`。保留既有键和编号，不从用户的 JSON 导入任意代码。运行 `python3 skills/edit-video/scripts/edit.py styles` 核对。
4. **实测。** 对照下方检查项，默认预览开头四秒（D04 取开头五秒，E01 取片尾四秒）。视觉通过且用户明确同意后才用于长片。不要用自动化测试冒充主观审片。
5. **提交。** 一起提交代码、所需矢量资产、可读参数说明、测试、示例 JSON、获授权的样片和来源。将新样片按精确文件名加入 `.gitignore` 白名单。避免把个人文件名、绝对路径、字体文件、下载凭证或未剪辑原片写入仓库。

## 同步中英文说明

新增或修改技巧时，同步检查所属分类页、参数说明和署名。中英文版共用同一份样片、动图和示例 JSON，编号、参数、时间点和授权范围必须一致。

| 内容 | 简体中文 | English |
| --- | --- | --- |
| 分类小窗与用法 | `effects/<category>/README.md` | `effects/<category>/README.en.md` |
| 时间线参数与限制 | [timeline.md](../skills/edit-video/references/timeline.md) | [timeline.en.md](../skills/edit-video/references/timeline.en.md) |
| 素材与声音署名 | [CREDITS.md](../examples/CREDITS.md) | [CREDITS.en.md](../examples/CREDITS.en.md) |

## 分类目录与样片小窗

[中文首页](../README.md)和[英文首页](../README.en.md)每类只放一个入口。分类名和代表动图都链接到分类页：中文指向目录，英文指向该目录下的 `README.en.md`。**新增剪法放进对应分类，不在首页另加一格。**

| 分类 | 内部编号前缀 |
| --- | --- |
| [开场特效](../effects/intros/) | D |
| [转场特效](../effects/transitions/) | T |
| [视觉特效](../effects/visual/) | V |
| [画面处理](../effects/adjustments/) | G（调色）和 M（移动马赛克） |
| [片尾特效](../effects/endings/) | E |

- 在分类的中英文页同时添加已确认的样片小窗和用法。用剪法名称作标题，链接到本页用法，不带编号。保留内部编号和项目键。不把拼接自检或私人原片放进 `effects/`。
- 每行 `<tr>` 最多三个 `<td>`，不补空卡。单元格设为 `width="240"`，图片设为 `width="240" height="180"`。GIF 统一为 320×240，静音循环四秒（D04 五秒），保持主体和文字完整。
- 动图用 `../../docs/<样片名>.gif`，配置用 `../../examples/<项目键>.json`。动图和片名都链接到同一个 GitHub 原始 MP4 文件。无声样片请注明静音。
- 在仓库根目录运行 `python3 -m unittest discover -s tests -p test_gallery.py -v`，发布前核对两版分类页、链接和署名。

## 图层接口

`make_overlay(path, width, height, fps, title, font, ffmpeg)` 按注册的 preview_seconds 写出带透明通道的 ProRes 4444 MOV（默认四秒；D04 五秒）。输入是空闲输出路径、像素宽高、帧率、标题（空字符串表示关闭）、可选字体路径和 FFmpeg 程序。默认不传底片，D01 与 T01 的轨迹不依赖源视频。对依赖首帧的模块（如 D02、D03），注册时设 `needs_first_frame=True`，函数再接收关键字参数 `first_frame`（按入点、比例与裁切提取的 RGB 图像），换片要重新生成。需要专属参数时，同步补充 JSON 校验和说明。其余部分复用取段、混音、合成、审批和校验。

## 整条时间线调色接口

参考 `scripts/multiply.py`，登记 `grade_module="模块名"`，提供默认强度 `DEFAULT_STRENGTH`、预设名元组 `LOOKS`、默认预设 `DEFAULT_LOOK` 和 `make_grade(filters, source, strength, look)`。向 FFmpeg 滤镜列表写入处理步骤，返回无方括号的输出标签；不能改变帧数或时间戳。当前的调色入口限定为 SDR BT.709。主流程负责产生同帧左右对比（左原片、右调色，宽度加倍，高度不变）、混音和校验。新接口至少用灰阶检验高光和暗部、强度为零时的行为、左右方向和时序。不要直接对 YUV 色度做正片叠底。

## 每个技巧的验收卡

| 项 | 提交时要写清楚 |
| --- | --- |
| 标识 | 稳定编号、项目键、应用场景和局限 |
| 动作 | 第一帧、关键接触或切换帧、最后一帧；遮罩的黑白含义与透明度 |
| 构图 | 横版和竖版的原尺寸检查、主体位置、片名安全区 |
| 声音 | 现场声是否保留，静音时动作能否看懂，正常速度下音效是否合拍 |
| 回归 | `python3 -m unittest discover -s tests -v`；在空目录复现一次 EXAMPLE → PREVIEW |
| 来源 | 视频、字体和声音各自的出处及授权范围；不能发布的文件不入库 |

GitHub Actions 只运行合成素材、图层和仓库示例检查，不托管用户的剪辑任务。
