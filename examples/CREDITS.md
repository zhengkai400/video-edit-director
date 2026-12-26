# 样片与素材来源 / Sample credits

**简体中文** · [English](CREDITS.en.md)

## D01 · 出发

[4 秒有声 MP4](departure.mp4) 与 [README 无声 GIF](../docs/departure.gif) 是完成剪辑的演示作品，**不在代码 MIT 许可范围内**。请勿将演示文件或其中的第三方镜头当作 MIT 素材库分发。需要原素材时，请访问下列作品页并适用其各自许可。

| 画面 | 来自 | 演示中做的处理 |
| --- | --- | --- |
| 公路、草地、前景 | [Mixkit · Scenic highway with mountains and open sky](https://mixkit.co/free-stock-video/scenic-highway-with-mountains-and-open-sky-100341/) | 取开头行车镜头，调整速度及色彩 |
| 雪山、云层、天空 | [Mixkit · Landscape of a mountain range](https://mixkit.co/free-stock-video/landscape-of-a-mountain-range-4366/) | 从约 2.8 秒处取景，做山脊遮罩、色调匹配与合成 |

两个作品页均标注 [Mixkit Stock Video Free License](https://mixkit.co/license/#videoFree)。这是一组复合镜头，并不表示两地处在同一条公路上。未打包原始素材、第三方字体或教程录屏。

- 创意参考：悦悦学剪辑的 Vlog 涂鸦开场演示。手写轨迹、涂鸦遮罩和片名通过独立绘制的矢量路径及代码实现。
- 声音：OpenAI Sound 生成的画笔与气流拟音，按画面重新剪接、调整电平和声像；不含音乐或教程原声。
- 样片来自首版试验工程：1920×1080、4 秒，60 fps 图形时间轴，合成外景为 30 fps。可安装版统一按 30 fps 输出，示例配置演示剪法，不会下载或还原该外景。
- 原始演示 MP4 SHA-256：`9367ee0aa20db8711611130a4f12ce5ab1d2f11427ec45a2addb00806ee706e6`。

The finished MP4 and GIF are demonstration media, not MIT-licensed stock footage. See the source pages above for the applicable terms.

## G01 · 金色航迹

[左右对比 MP4](golden-wake.mp4)、[小窗动图](../docs/golden-wake.gif) 与 [同帧预览图](../docs/golden-wake.jpg) 用于演示剪辑，**不适用代码的 MIT 许可**。原始镜头和独立拟音未打包，不能将演示文件作为素材库重新分发。

- 镜头：[Mixkit · Small boat in a great heavenly place](https://mixkit.co/free-stock-video/small-boat-in-a-great-heavenly-place-4997/)，作品页标注 [Mixkit Stock Video Free License](https://mixkit.co/license/#videoFree)。取实测 3840×2160、24000/1001 fps、无音轨版本的 8–12 秒。自行准备 `media/boat-4k.mp4` 后可用 [示例配置](multiply.json) 复现画面，脚本不会联网下载。
- 参考悦悦学剪辑演示的同帧正片叠底思路，未使用教程录屏和音轨。这里另设计 `golden` 冷暖分色曲线，强度 0.95。两路同一竖幅取景（`crop_x: 0.39`），左未调色，右为金色调。并排 2160×1920，30 fps，4 秒。预览图取自 2 秒处。系统黑体 STHeiti Medium 仅用于角标，字体文件不随包分发。
- 声音：OpenAI Sound 生成的湖面和远处船声拟音，做低频清理、增益和淡入淡出。没有配乐，非现场收音。示例配置默认保留自备素材的原声。
- MP4 SHA-256：`172f17e5cd9019bd5de2cdece3e021955996defbfd924c6cb67b4e497e7cf936`。

## M01 · 水壶盖跟踪

[4 秒静音 MP4](mosaic.mp4) · [小窗动图](../docs/mosaic.gif) · [示例配置](mosaic.json)

- 镜头：[Mixkit · Man serving hot water in the forest](https://mixkit.co/free-stock-video/man-serving-hot-water-in-the-forest-2771/)，作品页标注 [Mixkit Stock Video Free License](https://mixkit.co/license/#videoFree)。取 1920×1080、24000/1001 fps 版本的 2.60–6.60 秒。原片无音轨，样片保持静音。演示 MP4 和 GIF 不适用代码的 MIT 许可，不能作为素材库分发。
- 只在首帧框选壶盖，跟踪区域的位置和大小，应用 8×8 分块。MP4 为 1920×1080、30 fps。动图使用固定裁切并标注「跟踪打码」，标签不会写入 MP4。示例仅演示区域跟踪，不保证自动脱敏。
- 如需复现，请自行从作品页取得对应版本并放到 `media/kettle.mp4`。换视频请重新选框。仓库不含源片、个人教程视频或嵌入原帧的选框页面。
- MP4 SHA-256：`dca2a616a2076a15a68940890abfe6c4f3f9baab87f7aa58ba57909289b2fb19`。

## T01 · WILD TIDE

[4 秒有声 MP4](shatter.mp4) · [小窗动图](../docs/shatter.gif) · [示例配置](shatter.json)

- 镜头：[Mixkit · Turquoise ocean background with foaming waves](https://mixkit.co/free-stock-video/turquoise-ocean-background-with-foaming-waves-2091/)，作品页标注 [Mixkit Stock Video Free License](https://mixkit.co/license/#videoFree)。取 1920×1080、24000/1001 fps 版本的 3–7 秒。成品为 1920×1080、30 fps。演示 MP4 和 GIF 不属于代码的 MIT 许可，不能作为素材库分发。
- 剪法参考悦悦学剪辑的画面破碎演示。程序生成碎片和镂空字形，文字中播放同一时刻的海浪画面。片名使用本机 Arial Black，未打包字体、用户教程或原始镜头。
- 原镜头无声。海浪环境声与碎裂声由 OpenAI Sound 分别生成，调整时序、声像和动态后混合，没有配乐。独立音轨不随仓库分发。
- 复现画面请自行取得对应素材并放在 `media/surf.mp4`。示例配置默认保留素材原声；可通过 `sfx` 指定自己的音效。换机字体可能不同，见[文字与图层说明](../skills/edit-video/references/timeline.md#t01-画面破碎)。
- MP4 SHA-256：`e9dc9a6b831a880e5e733c1cd997dfb56e48dd04fba3a927a09bc9cdaf372b1c`。

## D02 · Daily Vlog

[4 秒有声 MP4](mist.mp4) · [小窗动图](../docs/mist.gif) · [示例配置](mist.json)

- 镜头：[Mixkit · Girl dancing happily in a field of flowers](https://mixkit.co/free-stock-video/girl-dancing-happily-in-a-field-of-flowers-4702/)，作品页标注 [Mixkit Stock Video Free License](https://mixkit.co/license/#videoFree)。取 1920×1080、30000/1001 fps 版本的 12.9–16.9 秒。成品为 1920×1080、30 fps。演示 MP4 和 GIF 不属于代码的 MIT 许可，不能作为素材库分发。
- 剪法参考悦悦学剪辑的水雾擦除开场演示。程序用镜头首帧生成雾面和水滴，先透过片名看见正在播放的花田，再由左向右擦开。片名使用本机 Arial Black。未打包教程、原始镜头或字体文件。
- 原片无声。花田环境声和擦玻璃拟音由 OpenAI Sound 生成，按擦拭动作剪接、调速和混音。没有配乐，独立音轨不随仓库分发。
- 复现画面请自行取得对应素材并放在 `media/meadow.mp4`。示例配置默认保留自备素材原声，可用 `sfx` 指定音效。换片后需重新生成雾面，详见[水雾擦除用法](../skills/edit-video/references/timeline.md#d02-水雾擦除开场)。
- MP4 SHA-256：`cbbdbe35ce851013fad6ea57bab8320330e9877f7129b4f23e34794519a8a03a`。

## T02 · TRAVEL VLOG

[4 秒有声 MP4](portal.mp4) · [小窗动图](../docs/portal.gif) · [示例配置](portal.json)

- 第一段：[Mixkit · Turquoise blue water bay from above](https://mixkit.co/free-stock-video/turquoise-blue-water-bay-from-above-5008/)，取 7–11 秒，24000/1001 fps。第二段：[Mixkit · Stunning sunset seen from the sea](https://mixkit.co/free-stock-video/stunning-sunset-seen-from-the-sea-4119/)，取 0–4 秒，30 fps。两段均为 1920×1080 无声实拍，作品页标注 [Mixkit Stock Video Free License](https://mixkit.co/license/#videoFree)。成品 MP4 与 GIF 不适用代码的 MIT 许可，不能作为素材库分发。
- 剪法参考悦悦学剪辑的文字穿梭转场演示。程序生成镂空字形、亮边和阴影，穿过字母 L 进入海上落日。试片用本机 Impact 字体，未打包教程、原始镜头或字体文件。
- 海浪声与气流拟音由 OpenAI Sound 分开生成，按穿入时机重新剪接和混音，无配乐。示例配置使用自备素材的声音，不附独立音轨。见[画面与声音规则](../skills/edit-video/references/timeline.md#t02-文字穿梭转场)。
- MP4 SHA-256：`6d7ac32e9a15179103be03508169bdffcfd9553ed17b7be0d69f976d96ac1bed`。

## D03 · 林荫路

[4 秒有声 MP4](paper.mp4) · [小窗动图](../docs/paper.gif) · [示例配置](paper.json)

- 镜头：[Mixkit · Traveling on an empty road covered in trees](https://mixkit.co/free-stock-video/traveling-on-an-empty-road-covered-in-trees-4852/)，作品页标注 [Mixkit Stock Video Free License](https://mixkit.co/license/#videoFree)。原片 1920×1080、24000/1001 fps、无声。用入点首帧拼合两秒，再播放 1.85–3.85 秒的实拍。演示 MP4 和 GIF 不属于代码的 MIT 许可，不能作为素材库分发。
- 剪法参考悦悦学剪辑的 Vlog 撕纸开场。轮廓按本片道路和树冠绘制，毛边与阴影由程序生成。纸张拟音、公路环境声由 OpenAI Sound 分别生成，按四次进场重新剪接和混音。无配乐，未打包教程、原片、含图选区页面或独立音效。
- MP4 SHA-256：`48a1a11d411cdb404f58f44721699d8a6aaf2723d3d06ecd3e1581ef754ad3b4`。

## 基础拼接测试 · 从山到湖

[4 秒有声 MP4](straight-cut.mp4) · [小窗动图](../docs/straight-cut.gif) · [可复现的剪点配置](straight-cut.json)

- 仅取本仓库已发布的《出发》2.6–4.0 秒和《金色航迹》1.4–4.0 秒。沿用原有画面和拟音，来源、许可见上方两节。样片和动图均不属于代码的 MIT 许可。
- C01 在 1.4 秒直接切换，不额外加转场、标题或调色。手写开场和左右对比均来自输入文件。第二段按横屏居中裁切，MP4 为 1920×1080、30 fps。
- 本例仅用于测试基础拼接，不作为独立技巧在首页展示。测试动图下方的播放位置与剪点仅作示意，不写入成片。
- MP4 SHA-256：`45afc53b14726b0ef29f7c728c16b4134da88e154ecf143e2af40876c5014a86`。

## D04 · 山海

[5 秒有声 MP4](flash.mp4) · [无声动图](../docs/flash.gif) · [配置](flash.json)

成品与动图不属于代码 MIT 许可。25 张快闪照片取自以下实拍，按照片编号和取帧秒数列出。本地留档的来源说明标注 [Mixkit Stock Video Free License](https://mixkit.co/license/#videoFree)。不随包分发原片及独立照片。

| 实拍来源 | 照片编号 @ 秒 |
| --- | --- |
| [Jeep in the road between nature](https://mixkit.co/free-stock-video/jeep-in-the-road-between-nature-2025/) | 01 @ 6.8, 12 @ 3.3 |
| [A red sports car traveling along a curvy asphalt road](https://mixkit.co/free-stock-video/a-red-sports-car-traveling-along-a-curvy-asphalt-road-52427/) | 02 @ 0.1, 15 @ 6.3 |
| [Traveling on an empty road covered in trees](https://mixkit.co/free-stock-video/traveling-on-an-empty-road-covered-in-trees-4852/) | 03 @ 0.55, 11 @ 4.48 |
| [Aerial view of a road that crosses through nature](https://mixkit.co/free-stock-video/aerial-view-of-a-road-that-crosses-through-nature-41389/) | 04 @ 5.4 |
| [Scenic highway with mountains and open sky](https://mixkit.co/free-stock-video/scenic-highway-with-mountains-and-open-sky-100341/) | 05 @ 3.1 |
| [Highway in the middle of a mountain range](https://mixkit.co/free-stock-video/highway-in-the-middle-of-a-mountain-range-4633/) | 06 @ 12 |
| [Time lapse of a green meadow](https://mixkit.co/free-stock-video/time-lapse-of-a-green-meadow-4070/) | 07 @ 1.1, 17 @ 19 |
| [Landscape of a mountain range](https://mixkit.co/free-stock-video/landscape-of-a-mountain-range-4366/) | 08 @ 3.6 |
| [Snowy mountains landscape](https://mixkit.co/free-stock-video/snowy-mountains-landscape-2602/) | 09 @ 10 |
| [Girl dancing happily in a field of flowers](https://mixkit.co/free-stock-video/girl-dancing-happily-in-a-field-of-flowers-4702/) | 10 @ 16.61 |
| [Man serving hot water in the forest](https://mixkit.co/free-stock-video/man-serving-hot-water-in-the-forest-2771/) | 13 @ 3.7 |
| [People pouring a warm drink around a campfire](https://mixkit.co/free-stock-video/people-pouring-a-warm-drink-around-a-campfire-513/) | 14 @ 7.8 |
| [Turquoise blue water bay from above](https://mixkit.co/free-stock-video/turquoise-blue-water-bay-from-above-5008/) | 16 @ 0.6, 19 @ 14.4 |
| [Small boat in a great heavenly place](https://mixkit.co/free-stock-video/small-boat-in-a-great-heavenly-place-4997/) | 18 @ 13.9, 21 @ 2.3 |
| [Waves coming to the beach](https://mixkit.co/free-stock-video/waves-coming-to-the-beach-5016/) | 20 @ 0.1 |
| [Turquoise ocean background with foaming waves](https://mixkit.co/free-stock-video/turquoise-ocean-background-with-foaming-waves-2091/) | 22 @ 18.9 |
| [Sunset from a peaceful beach](https://mixkit.co/free-stock-video/sunset-from-a-peaceful-beach-44496/) | 23 @ 7.3, 25 @ 0.3 |
| [Stunning sunset seen from the sea](https://mixkit.co/free-stock-video/stunning-sunset-seen-from-the-sea-4119/) | 24 @ 0.4 |

- 正面卡片使用 *Waves coming to the beach* 在 0.4 秒入点的首帧，随后从该入点播放。票根封面、手绘字标和透视动画为本次制作。剪法参考悦悦学剪辑的开屏快闪教程，未使用教程画面、声音或配乐。
- OpenAI Sound 生成快门、铃声与气流拟音，按 25 次切换、相册旋转和放大衔接重新剪接混音。公开示例不含独立音效或原片。
- MP4 SHA-256: `33a98a3e69b497c3f1284bcdcee810925e23c2ea9fd54aed8dfdca6653681082`

## V01 · 花舞

[4 秒有声 MP4](popout.mp4) · [动图](../docs/popout.gif) · [配置](popout.json)

- 画面：[Mixkit · Girl dancing happily in a field of flowers](https://mixkit.co/free-stock-video/girl-dancing-happily-in-a-field-of-flowers-4702/)，本地留档标注 [Mixkit Stock Video Free License](https://mixkit.co/license/#videoFree)。与 D02 同一条 1920×1080 实拍，取 12.9–16.9 秒，保留真实舞步。样片及 GIF 不适用代码 MIT 许可，不能作为素材库再分发。
- Apple Vision 本地初抠后，针对蓝天补回快速抬手时的轮廓，并柔化边缘。红裙和花丛颜色相近，只让上半身越过上沿。片名「花舞」独立绘制。使用时请换成自己对齐的遮罩，初抠工具不会自动还原特定镜头的修边。未打包原片及遮罩。
- 剪法参考用户提供的小红书「无极」裸眼 3D 教程。未使用教程画面、音乐、配音或字体。花田风声、薄绸与轻响为 OpenAI Sound 生成的拟音，按舞者动作重新剪接。示例配置默认沿用你的视频原声。
- MP4 SHA-256: `c554bfd1b952df4b782836bb705065d74f72a512e8711f47bb74d3f1278a874c`

## V02 · 夏棠

[4 秒有声 MP4](freeze.mp4) · [动图](../docs/freeze.gif) · [配置](freeze.json)

- 画面：[Mixkit · Girl in love smells a bouquet of flowers](https://mixkit.co/free-stock-video/girl-in-love-smells-a-bouquet-of-flowers-42596/)，本地留档标注 [Mixkit Stock Video Free License](https://mixkit.co/license/#videoFree)。实拍原片 1920×1080，取 4.65–6.65 秒，再接两秒定格卡。样片和 GIF 不适用代码 MIT 许可，不作为素材库分发。
- 姓名、职业和喜好均为虚构角色设定，不是演员个人资料。Apple Vision 本地初抠后修整了发丝、衣领和玫瑰交界，蓝色笔刷和小花由代码绘制。未附原片、遮罩或字体文件。
- 剪法参考用户提供的小红书「人物出场」教程，未使用其中的画面、贴纸、人声或音乐。轻快配乐、相机快门、纸张、笔刷和键帽声由 OpenAI Sound 原创生成并重新剪接。配置不附独立音轨。
- MP4 SHA-256: `e1f6c56c3c854d50d7b8efe7fdd9ee3deff18e3aed6b6b9afb922f4da8eb54b0`

## E01 · 后会有期

[4 秒有声 MP4](curtain.mp4) · [动图](../docs/curtain.gif) · [配置](curtain.json)

- 画面：[Mixkit · Waves coming to the beach](https://mixkit.co/free-stock-video/waves-coming-to-the-beach-5016/)，作品页标注 [Mixkit Stock Video Free License](https://mixkit.co/license/#videoFree)。原片 1920×1080、30000/1001 fps、无声，取 0–4 秒，导出 30 fps。样片和 GIF 不适用代码 MIT 许可，不作为素材库分发。
- 中文为原创毛笔字标[「后会有期」](../skills/edit-video/assets/zaijian.svg)，英文副标题使用本地斜体。两行字共用同一个实拍镜头，笔画内的海水随原片继续流动。不附完整原片或字体文件。
- 参考用户提供的小红书「电影感闭幕结尾」教程的剪法，未使用教程画面、字图、对白或音乐。钢琴、弦乐和风声由 OpenAI Sound 原创生成，按合幕点混音。示例配置不附独立音轨。
- MP4 SHA-256: `e0fdc53782b9443c2494f196c423372f5a7b850405cbfa93055eb7302ccc1673`
