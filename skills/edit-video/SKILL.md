---
name: edit-video
description: "剪辑用户提供的本地视频：按镜头取段、拼接、保留原声，制作手写涂鸦、水雾擦除、撕纸拼贴、开屏快闪与立体相册开场、裸眼 3D 出框、人物定格出场、电影感闭幕和透明 MOV，进行正片叠底调色与同帧对比，制作画面破碎、动态镂空片名与双镜头文字穿梭转场，或为框选的移动目标跟踪打码。Use for local video editing with four-second previews (five for D04), doodle, fog and torn paper reveals, split-screen photo flashes and 3D carousels, subject pop-outs with tracked mattes, freeze-frame profiles, cinematic closing curtains, multiply grading, tracked pixelation, shatter titles and text fly-through transitions. Not for generating source footage or publishing it."
---

# Video Edit Director

[中文参数说明](references/timeline.md) · [English timeline and effect settings](references/timeline.en.md)

在技能目录调用 `python3 scripts/edit.py`。项目文件、素材和渲染目录放在用户的工作区，**不要**写进已安装的技能。先执行 `doctor` 检查 FFmpeg、ffprobe 和 Python 依赖；`styles` 列出实际可用的剪法。只有在需要配置时再看 [时间线与模板](references/timeline.md)。

1. 确认用户指的是哪几段本地素材、保留顺序及横竖比。若给了参考，先对照有效画幅、剪点和声音，不把教程字幕、界面、旁白当作成片内容。没有目标素材就问，不把示范片冒充用户的素材。
2. 对实际素材查看首尾和候选剪点，分清环境声、对白和静音。用户指定时间或顺序时优先照办；否则给出简单的镜头表，标明文件、入点、出点、声音处理。不要臆测精彩片段。直剪使用 clean；指定涂鸦时用 doodle；需要正片叠底调色时用 multiply，仅适用于 SDR BT.709。默认 natural；明确想要暖金倒影和冷色阴影时可选 golden。左右两侧构图要一致，不为夸大效果把左侧做灰。未实现的效果不要说已套用。
   - M01 移动马赛克使用 `mosaic`，额外依赖见 requirements-mosaic.txt。用户可指明人物、物品或局部，**不要默认是车牌**。先确定每一段的取景，用 `pick 项目.json --shot 1 --output pick.html` 框选，或按已明确的目标在实际输出首帧上量取坐标。目标有歧义时让用户选框，不决定该遮谁。不要发布选框页。
   - 检查 MP4 和同名 CSV 的逐帧遮挡，尤其转动、遮挡、交叉、出画处。若漂移，按[纠偏方法](references/timeline.md#m01-移动马赛克)补框或拆镜头，不声称自动跟踪确保隐私。
   - T01 画面破碎用 `shatter`。确认片名，选画面中心有足够亮度和运动的片段。请看[时长规则](references/timeline.md#t01-画面破碎)：适合单独处理末段，不要把遮罩误套在长片开头。核对碎片方向、文字留白及末帧字内的真实动感。
   - D02 水雾擦除用 `mist`，不是把字画成白色。先核对首帧裁切和字内主体。请看[水雾开场](references/timeline.md#d02-水雾擦除开场)；第一镜头尽量保持连续，检查关键动作是否在擦开后可见。玻璃层包含源帧信息，禁止跨素材误用。
   - D03 [撕纸开场](references/timeline.md#d03-撕纸开场)用 `paper`。先定入点、取景和五个拍点。可用 `pick` 打开首帧描边页，勿上传含图页面。只用静帧做四片拼贴，第五拍才同步开始原片和原声，不能跳过开头。开场增加总时长。
   - D04 [开屏快闪](references/timeline.md#d04-开屏快闪)用 `flash`。确认封面、照片顺序、展开方向、节奏、片名和第一段视频的入点。先提醒用户有快速切换，避免相邻照片明暗反差过大。核对五秒试片中从立体相册到实拍的衔接，原声与实拍同步开始。透明 MOV 含照片及首帧，不要上传私人图层。
   - V01 [裸眼 3D 出框](references/timeline.md#v01-裸眼-3d-出框)用 `popout`。先选至少四秒、主体确实会越过画框的连续实拍。按入点、比例和裁切准备逐帧前景遮罩；macOS 可用 Vision 初抠，其他平台也可自备遮罩。检查发丝、指尖、遮挡与标题前后关系。若下半身与背景混在一起，改用 `spill: "top"`，不要把初抠说成精修或把效果说成双目 3D。遮罩和图层含主体轮廓，勿公开私人素材。
   - V02 [人物定格出场](references/timeline.md#v02-人物定格出场)用 `freeze`。适合“人物出场介绍”“定格描边”“角色介绍卡”。先选真实动作停得住的一帧，确认角色名和资料，不把虚构资料当作演员的真实身份。用 `freeze-frame` 导出定格底图，按相同取景准备单张灰度 PNG 遮罩。检查白边、文字避让和原声停顿。卡片会增加片长，不用它填补缺失的动作。底图和 MOV 都含人物原貌，勿公开私人素材。
   - T02 [文字穿梭转场](references/timeline.md#t02-文字穿梭转场)用 `portal`。两段同步起播，第一段取四秒，第二段至少四秒。确认片名及字内的第二段主体。核对穿过实心笔画后第二段不中断、不重播，声音按两段交叉淡化。MOV 含第一段实拍，不是纯遮罩。
   - E01 [电影感闭幕](references/timeline.md#e01-电影感闭幕)用 `curtain`。适合“上下合幕”“片尾字里透出视频”。最后一镜取段至少四秒，确认片名和可选副标题。检查合拢处无漏缝、字内仍有实拍运动、原声连续；音效只混在末四秒。
3. 以绝对路径调用 `init <项目.json> <视频...> --style doodle --ratio 16:9`，或直接写一个新 JSON。使用 `preview <项目.json> --work <新目录>`。默认预览开头四秒；D04 取开头五秒，E01 只取全片最后四秒。原视频只读；不擅自上传、下载素材、换声、加音乐或覆盖已确认版本。
4. 先静音查看实际 MP4 的裁切、剪点和转场，再以正常速度带声检查节奏；放大检查笔触、标题是否完整、画面四角有没有黑边。短片有跨镜头动作时检查接触和连续性，不能用定格或拉伸补表演。保留已确认的其它部分。技术报告不代表观感通过，不能完成的检查要说清楚。
5. G01 同时查看 comparison.mp4（全程左原片、右调色后，两边各一幅完整画面）和 preview.mp4，检查肤色、暗部纹理和高光。提供预览链接、镜头时间表和可选的透明层或对比片，**停下来等明确确认**。用户只要试片或透明层时到此结束。不要替用户确认。修改后另建目录重新预览。
6. 仅在用户明确确认该版并要求全片后，对同一项目与目录调用 `export <项目.json> --work <目录> --approved`。核对成片所有剪点、片尾、音画时长和音量，交付实际路径。要求改一处时不重写无关镜头。
