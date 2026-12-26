---
name: onetake
license: PolyForm Noncommercial 1.0.0 (免费用于非商业用途；见 LICENSE)
metadata:
  author: Patrick (github.com/feitangyuan)
  lineage: otk-7f3e1c
description: "用单个 HTML 合成逐帧渲染带运动模糊与声音的产品 / skill 动效短片（10–30 秒，配音演示可达约 60 秒），不使用 HyperFrames 或 Remotion。适用于 动效短片/产品宣传片/发布视频/launch video/promo/teaser、UI reel（界面元素轮流表演）、把真实页面或录屏剪成片、产品功能演示（截图还原 UI，不录屏）、配音/字幕/多语言版本、动效库/转场，以及诊断视频为什么像 PPT/没节奏/转场生硬。"
---

## 什么时候用这个 skill，什么时候不用

- App、页面、skill、某个功能的发布片 / 预告片 / 开场片——**用**。
- 配音功能演示（30–60 秒），展示产品怎么用，可能还要多语言——**用**：用 HTML 重建 UI 而不是录屏（§4，`references/product-demo.md`）。
- 用户有一条参考片，想要它的那种*感觉*——**用**，从 §1 开始。
- 3D 产品奇观——产品模型、数千个实例、连锁反应——**用**：Blender（MCP）只负责建模型，three.js 在同一个 `f(t)` 合成里把它画出来（`references/3d.md`、`cases/domino-25s`）。
- UI reel——产品自己的界面轮流表演——**用**：`references/ui-reel.md`。
- 用转场剪辑现成的长素材——**不用**。
- 用户明确点名 HyperFrames 或 Remotion——按他点名的来；否则用这套流程。

## 协议——按顺序执行，不得跳过

### 1 · 先量化拆解参考片，再动任何画面（硬规则）

```bash
python3 scripts/analyze_ref.py ref.mp4 --out ana/     # 能量图、剪辑点、静止占比、接触表、运动曲线
```

读能量图和接触表，写下这条片子必须对上的数字。能量图说明*什么时候*动；`motion:` 行说明*怎么*动——中位 t80（是脆切还是 S 曲线）与 smear（是否带运动模糊渲染）。决定 motion-web 那条片子的关键：参考片有 **34% 完全静止**、两次爆发中共 **7 个硬切**，且每个元素都**很小、留白很大**。这些看一遍片子是看不出来的，不测量就做出来的片子会两次落在均匀节奏上。`references/reference-deconstruction.md`。要「打败」参考片的片子，按参考片自己的数字来要求：infra 的第一版静止占比 62%，而参考片是 8.5%，回来就被判太慢（*Beating a reference*）。

### 1.5 · 文案照抄参考片、短时长先做取舍表（硬规则）

用户提供参考片时，**文案只能来自参考片本身**：逐帧（建议 1 fps 带时间戳接触表）读出全部原文案与出现时间，列成「时间 · 原文 · 中文 · 英文」清单。**禁止自创、改写、合并或发明卖点文案**；画面可以重做，文案不许替用户重新想。

当目标时长短于参考片（尤其 ≤ 15 秒）时，先写**取舍表**：逐条标出「保留 / 舍弃 / 移位」及理由。取舍原则：优先保留能串起同一条因果链的卖点，合并或舍弃语义重复的段落，落版必留；一般保留不超过 3 组核心卖点 + 1 个落版。取舍表定稿后才进入 §2 概念与 §3 分镜，分镜中每条字幕都必须能在取舍表里查到出处。

### 2 · 概念——随机组合至少三种核心画面创意（硬规则）

概念是关于*画面*的一句话，不是关于产品：某个段落由哪一个画面想法构成。先备好一个彼此不同的概念池——不是用同一套卡片讲三个故事：

- **一个元素贯穿变形**——一个点是光标，裂成技能列表，中空成加载环，展开成弹簧曲线，最后落成字标 i 上的那个点；
- **一个镜头穿过尺度**——从光标内部出发，拉到输入框，穿过发送键钻进工作，再从成片里出来（`cases/clearing-15s`：一年 → 一天 → 半小时 → 回来）；
- **前后分屏对照**——左边是同一套节拍的幻灯片，右边是承接版，直到右边破进左边；
- **连锁反应**——每个画面都是引发下一个画面的那次碰撞（`cases/knockon-15s`）；
- **分辨率显影**——一个对象是一个像素，随着数量增加，同一幅画面逐渐显清（1 → 3×3 → 10×10 → 32×32 → 100×100 台手机，最后停在留下来的那台上完整展示：`cases/domino-25s`）；
- **画面自身材料的状态变化**——每张图都以热的形式到场，冷却成照片，阴影先出、蒸汽最后，显影顺序由画面本身决定（`cases/infra-25s`）；
- **UI reel**——产品自己的组件各做招牌动作，每个都从上一个的一部分长出来，用失焦而非快门柔化，一条动态标语作脊柱（`references/ui-reel.md`；每个画面都要有 payoff，否则就是被否掉的那条灰 UI 片）；
- **一个物理隐喻**——用一个可感知的物理过程承载产品主张，画面按这套物理规律自行推进；
- **一整块连续表面**——（条目过简，待用到时补充完善：选中它时先按本节下方要求补全钩子帧、交接、排除项与视觉风格，再写分镜）；
- **一套文字系统**——（条目过简，待用到时补充完善：选中它时先按本节下方要求补全钩子帧、交接、排除项与视觉风格，再写分镜）。

**随机组合与轮换（硬规则）：**

1. 一条片子**至少用到 3 种不同的核心画面创意**，不得从概念池里选一个然后整片一直用。
2. 写分镜前为本次片子取一个新的随机种子，用带种子的 PRNG（合成内对应 `OM.rng(seed)`）从概念池中抽样并排定段落顺序，保持随机性；**同一个画面创意不得在相邻段落连续使用**（允许隔开至少一段后再次出现）。
3. 随机性只发生在策划阶段：概念序列一经抽出即固定并写入节拍表，合成里的 `__seek(t)` 仍是时间的纯函数，渲染路径上不出现 `Math.random()`（见「一切都要确定性」）。
4. 把抽出的概念序列连同各自段落摆给用户确认；若用户否决某一段，只替换该段，并继续保持「≥ 3 种、相邻不重复」。
5. 概念轮换不等于换场景：每次概念切换都必须由同一个屏幕对象承载（见 §3 承接），否则判为换页。

每个被抽中的概念都要写清：钩子帧、每个交接处靠什么承接、它排除了什么（不用卡片？不硬切？），以及**它的视觉风格**——从 `looks/` 里选预设（`python3 scripts/look.py sheet` → `gallery/sheets/looks.png`：paper、dusk、tabletop、ultramarine、riso、ember、thermal，各自从一条通过的片子实测而来），或从产品自身取色（`look.py from-shot shots/*.png --out look.json`），或为这条片子新做。模板自带的故事——动态文字 → 键入提示词 → 跳动清单 → 结果 → 断奏撞击 → 黑底字标——只是概念池中的一个候选，最多只能占概念序列中的一段，永远不是默认：有一条按它做的功能演示通过了所有自动项（承接 1.00），却被打回「和 motion web 很像…没有创造力」。

### 3 · 分镜：同时写节奏 *和* 承接

把 §2 抽出的概念序列写成**节拍表**：`t · 画面 · 所用概念 · 什么在动 · 什么静止 · 什么带进下一画面`。概念每切换一次都要在表中标明，并点名那个跨越概念边界继续存在的屏幕对象；没有对象活下来就是换页，不算概念轮换。

**节奏。** 镜头长度相差 ≥ 4 倍（0.25 秒的词语挨着 2.5 秒的停顿）。画面和声音里至少有一处近乎静默。讲一个故事——概念的那个故事，不是产品目录。元素小，地盘大。

**承接。** 在每个段落边界，点名那个活下来并且继续运动的东西：手、主体、变成下一场景的容器（`morphRect`）、从主体打开的舞台（`iris`）、镜头推进一张卡片直到它成为场景（`zoomThrough`）、收拢成落版的群像（`gather` → `seal`）。如果没有东西活下来，那就是换页，不管节奏多好。裸切只属于撞击爆发段和落版，且需概念本身包含它们。`references/rhythm.md`。

### 4 · 实拍素材取自真实对象——或按截图重建 UI

```bash
python3 scripts/record_footage.py footage.json --out footage/
```

用 Playwright 实时驱动真实页面（按真实时间推进的扫动、滚轮步进、点击），按最终展示尺寸录制，并在输入开始的瞬间注入一个洋红标记，便于事后定位动作帧。输出 30 fps 的 JPEG 帧；指针路径一并保存，以便合成里把那只手画回来——**观众必须看见原因，而不只是结果**。配置格式见脚本 docstring。实时 3D 世界或游戏不按实时录制：`scripts/step_record.py` 通过同步的 `window.__step(t, dt)` 步进页面自己的时钟，并把子帧渲染平均进每一帧（真实快门模糊，不丢帧）。只有真实对象才能呈现的产品 UI 属于脚本化真机录屏（onetake Pro：`references/real-takes.md`）——但应优先提议下面的重建方案。

**或者重建它。** 当片子要走过一个 App 的功能（尤其带配音或其他语言时），用户只提供截图或参考录屏，UI 用 HTML 在参考片自己的像素框里重建。每句话都放在文案表里，每个状态都由纯函数 `set(state)` 写出，复刻件放在镜头可以任意推近的平面上。高亮区域从它的 DOM 实测得到（`lib/ui_kit.js`）。在每一条片子里，局部强调永远只是一圈发光的圆角矩形，或一道扫过文字的色块——绝不是下划线、变色/加粗、胶囊标签或贴纸（`references/product-demo.md` § highlights）。配音由 `scripts/vo_tools.py` 处理：试听、分句、词级时间、字幕。第二语言是同一份合成加 `?lang=`，用 `UIK.timeWarp` 在含义对应的词上打结，把配音映射到已编排的时间线，并用 `scripts/frame_diff.py` 检查源语言像素完全一致。内容始终是产品真实输出。方法、数字与踩过的坑：`references/product-demo.md`。这是一门技术，不是一种风格：配色、舞台、镜头语法和转场每次都在 §2 重新选。

**图片就是真实照片。** 当片子需要一张图像（产品输出、生成结果）时，去找有授权的照片。下载前先报出文件名、来源和尺寸，并记录作者与许可证。然后用 SVG 滤镜让它动起来：伪彩色映射、按像素值排序的阈值显影、马赛克显影。绝不在 `<canvas>` 里把图画出来，也不为它搭程序化 3D 布景：两者都被判过廉价（`references/composition.md` § *A real photo as material*、`cases/infra-25s`）。

**过渡必须生成「中间态」，不是把端点淡入淡出。** 当用户要求一镜到底、或给出一组关键画面时，禁止把参考片裁切帧当作各段落端点、再用交叉淡化 / 圆形遮罩 / 缩放把它们连起来——那只是「一张图一张图做效果」，自动探针的承接分会被淡化骗过去，人眼仍判为幻灯片。正确做法是：先定 3–5 个视觉锚点，再为每对相邻锚点**用 AI 图生图（如 ImageGen 多图编辑）生成真实的过渡中间态**——同一块材料在两状态之间的形变、翻卷、显影或尺度穿越；也可使用首末帧视频生成做连续桥接。所有锚点与过渡帧统一机位、光线方向与配色，再在合成里用一条不中断的 `OM.camera` 航向和视差层把它们串成一次连续运动，过渡帧本身要占可见时长，不能只存在 0.1 秒的闪帧里。

**画面必须与参考片拉开相似度。** 参考片裁切帧只用于读文案、取色与核对产品特征，**不得直接作为成片主画面**。用生成的锚点帧重做构图、机位角度、光影方向与材质表现；产品可识别、卖点一致，但画面不撞车。交付前把成片关键帧与参考片对应帧做感知哈希或特征距离核对，明显过近的帧必须重做（`references/composition.md` § *Bridge states and visual distance*）。

### 5 · 合成——一个文件，时间的纯函数，动作取自动作库

```bash
mkdir -p cases/my-film && cp templates/comp.html lib/motion.js cases/my-film/   # 模板加载 motion.js → window.OM
python3 scripts/probe.py my-film/comp.html        # 一能从头跑到尾就立刻跑：每个交接承接什么、每段动作的曲线
```

看着 `gallery/sheets/<move>.png` 来挑动作——那是在某条速度曲线上取样的六帧。库里有 44 个：入场、承接、接触与实时模拟、镜头及其投影助手、流体组（光场、涟漪、丝绸、传送带、SwiftUI 弹簧），以及 heat 组（热字、点亮按键、拖尾角标的括号字、其下闭式解的 `chase`）；每个都是时间的函数，返回数字供 DOM transform 或 canvas 调用。绝不用固定常数自己重推弹簧或缓动。模板是 motion-web 那条片子（动态文字、键入提示词、跳动清单、穿越、实时模拟、停顿、断奏撞击、所有模拟共用一条连续的手部路径）——只有 §2 抽出的某个段落恰好是这个概念时才照搬它的节拍（其余段落另写）；否则保留它的合约与辅助函数，写概念自己的节拍。一切都是 `f(t)`；模拟在 240 Hz 下预演一次再采样。用 `?play` 预览，用 `?t=6.4&hud` 定帧。`references/motion-library.md`、`references/composition.md`。

**视觉风格随合成一起交付。** `python3 scripts/look.py apply ember cases/my-film/comp.html`（或一份 `look.json`）会在旁边写出 `look.js`：八个颜色作为 CSS 变量与 `LOOK.color`，三款 OFL 字体按合成实际用到的字形做子集并内联，使 `file://` 渲染也能拿到真字体。在合成脚本之前加载它，对着 `var(--ink)` / `var(--display)` 或 `LOOK.font('display', 96)` 写样式，并把 `window.__ready` 链在 `LOOK.ready` 上。改文案后重新跑一次；它会报出字体缺哪个字（中文 / 日文 / 韩文用 `--cjk <font>`）。

**镜头：关键帧是编排出来的，但要有摄影感。** `OM.camera(t, keys)` 把镜头放到每个画面需要的位置；摄影感来自关键帧怎么摆：用 `sineInOut` 让关键帧落在主体前方约 0.1 秒处做跟随；用 `expoInOut` 把落点关键帧提前放好，甩过去；加一点手持（缓慢双正弦浮动，在停顿处归零），并在每次落点加 `OM.shake`。在更远处画一层淡淡的 `OM.lattice`，否则空底上看不出运动。带镜头时，`__track` 返回屏幕坐标框（`OM.projectBox`），`__motion` 把位移交给 render.py，`__meta.inFrame` 指明绝不能出画的东西。方法与代码：`references/composition.md` → *A camera*。

### 6 · 渲染——草稿 1080p30，验收通过后才出 4K60

```bash
python3 scripts/stills.py comp.html --times 0.7,2.4,3.8,6.2,9.9,12.7 --out stills.png   # 渲染前先看静帧
python3 scripts/render.py comp.html --out draft.mp4 --sfx sfx.wav            # 1920×1080 · 30 fps · 180° 快门
python3 scripts/render.py comp.html --out film.mp4 --final --sfx sfx.wav     # 3840×2160 · 60 fps，镜头定稿后
python3 scripts/render.py --remux draft.mp4 --sfx mix.wav                    # 换混音进已渲染成片，视频直接复制
```

快门是真实运动模糊：每个运动帧都在张开的快门期间多次 seek，在线性光下平均；停顿会被检测出来并跳过。一次截图约 150 ms（页面本身绘制不到 1 ms），所以 render.py 用 `--workers` 个浏览器并行跑（默认核数 − 2，最多 8，并受空闲内存限制：预留 4 GB，草稿每个 worker 约 1 GB，`--final` 约 2 GB）。中断渲染时也要杀掉 worker（`pgrep -f multiprocessing.spawn`，再 `kill <PID>`）——只杀父进程会留下 8 个吃 CPU 的孤儿进程，让之后一次素材渲染慢好几倍。如果页面定义了 `window.__motion(t0, t1)`（包含镜头在内，画面上任何东西的最远位移），render.py 会按「相邻副本间隔 6 px」决定每帧采样次数（4–48）；固定 8 次会把 one-dot 开场 633 px/帧的运动切成条带。预算参考：one-dot 的镜头版在 8 个 worker 下 2,480 次采样耗时 103 秒（单浏览器约 0.2 秒一次，约 8.5 分钟）——开始长渲染前先告诉用户预估时间。**WebGL 合成需要 `--gpu`**（render、stills、probe、verify 都要）：否则无头 Chromium 走 SwiftShader，成本约高 4 倍；加上后 domino 的 12,346 台实例化手机在 6 个 worker 下 4,382 次采样耗时 119 秒。

### 7 · 声音——一个空间里的素材组，不是一个事件一声「哔」

**先定音乐，绝不用统计指标挑曲。** 如果参考片有音乐，用指纹认出它（每 12 秒取一段用 Shazam；onetake Pro 自带 `scripts/music_id.py`）——两条通过的片子都是这么拿到音乐的（发布片与 domino 片），而五首在速度、能量、低频上和参考片数值匹配的免费曲库曲目，在 domino 片里全被否。然后用 `music_map.py` 分析选定曲目，把合成放到它的网格上。维护一份清单，记录每条片子用过或用户评判过的曲目及结论。

```bash
python3 dump_events.py && python3 score.py         # 合成的 __events() → 录制素材混音（新片唯一做法）
python3 scripts/sfx_palette.py --demo demo.wav     # 旧的合成素材组——保留供旧案例的 score.py 导入；新片不用
```

**合成素材组**（air、wood、glass、sub、bubble、wobble、tick 同处一个混响；`templates/sfx_score.example.py`）已是历史：旧案例的 score.py 仍导入它，`Score`、`gate`、`varispeed`、`pan_of`、`periodicity` 和房间混响对录制素材依然有用，但那些合成音色本身不再用于新片（见下）。自 one-dot 以来每条通过的片子都用一份 **score.py**：录制素材（Kenney 的 CC0 包、UIowa MIS、Mixkit、Voxengo IR——本仓库不含，需自行下载；那些片子在底层还叠了合成，新片不叠），按 `window.__events()` 定时、定声像，加卷积混响，撞击处压低音乐，母带做到 −16 LUFS，上限压到足够低（−3.5 至 −4 dBTP），使 AAC 渲染 stays under verify 的 −3 dBFS。无论哪种方式，事件数都少于画面数：motion-web 第一版给每个事件都放了一记裸正弦「啵」，一分钟内就被判「低劣」。把录制素材打包进产品前先查许可证（Mixkit 的许可证不允许再分发文件）。`references/sound.md`。

**旧素材组已经用腻了**——用户已经厌倦。对 76 条发布片的研究（sound.md，*What Krea and Higgsfield do with sound*）发现它们几乎不给事件配乐：一首曲子撑全片，只有 1–3 个瞬间拥有自己的声音（揭晓前的静默、上升音接吸气的下坠、一个标志性音效）。从曲目出发，为揭晓做门控。**声音本身是录制的，不是合成的仿制品**（一组合成 glide / datatone / lowswell / thud 被判廉价并删除）：鼠标点击、按键、撞击、呼啸和木槌都来自录制素材库（Kenney CC0、Iowa MIS、Mixkit、Voxengo IR），手驱动的 UI 保留它自己的点击声。另一种做法是让音乐当节拍器、每个动作都有自己的录制音效：一首歌一路向前，绝不两首，自己的空拍留着不填（sound.md）。

**音乐默认免版权。** 找允许复用的曲目（NCS、Pixabay Music、YouTube Audio Library、允许复用的 CC 许可 Free Music Archive），把来源和许可证放在 score 旁边。商业或受版权保护的曲目，只有用户提供并明确说明时才使用；绝不自行引入。

### 8 · 给人看之前先验收

```bash
python3 scripts/verify_promo.py draft.mp4 --comp comp.html --ref ref.mp4 --shots 0,1.6,3.0,4.8,7.0,9.6,12.1,13.25,14.3
```

节奏项会判掉镜头长度均匀、没有静止段、音频削波或始终不安静。**burst** 仅当 `--ref` 有爆发而本片没有时才判失败；没有参考片时只是警告——没有撞击的概念并不算错。**continuity** 会判掉互相替换的段落（承接分 < 0.5）——这是唯一一项同时判掉两版被否 Pocket Weather 的指标（v1 0.00、v2 0.40），而通过的片子都过了（v3 0.75；motion-web 0.56，警告）。**curves** 判掉没有快门模糊的快动作（> 80 px/帧）。**framing** 判掉 `__meta.inFrame` 中任何 id 出画的帧（或标了 `'whole'` 却被裁切的帧）——one-dot 第一版镜头渲染时，一个甩镜把点甩丢了，别的项都没发现。带 `--ref` 时，会同时打印参考片的能量图与运动曲线作对照。

## 硬规则（每一条都是用一次被否换来的）

- **文案照抄参考片，短片先交取舍表。** 不许替用户想文案；目标时长短于参考片时，先列「保留 / 舍弃 / 移位」取舍表再写分镜（§1.5）。
- **一镜到底靠中间态，不靠淡化。** 不得把若干张静帧用交叉淡化、圆形遮罩或缩放连成「一张图一张图」；必须生成可见的形变过渡帧，配一条不中断的相机航向（§4）。
- **画面不得与参考片撞车。** 参考片帧只作文案、配色与产品特征依据，不得直接裁切成主画面；重做构图、机位、光影并做相似度核对（§4）。
- **绝不整片只用一种概念。** 一条片子至少用到 3 种不同的核心画面创意，用带种子的随机序列排定段落，相邻段落不得重复使用同一概念；模板故事最多占其中一段（§2）。按模板节拍做的新片，无论工艺多好，读起来都像模板。
- **绝不把上一条片子的视觉风格带进下一条。** 配色、舞台、镜头语法、转场都要重选；工具（复刻件、配音、时间扭曲）可复用，风格不可复用。在概念轮里把这些选择写明。从 `looks/` 里按名字选预设可以，默默套默认不行。
- **第二语言绝不另开一份合成。** 用 `?lang=`、时间扭曲，并用像素完全一致检查源语言版本。复制一份合成会让之后每处修复都翻倍。
- **绝不按节拍器剪。** 镜头长度相等，无论单镜多好，读起来都是幻灯片。
- **绝不替换画面——要承接它。** 每个段落边界都要有屏幕上的东西活下来，并且明显地移动或缩放成下一个画面。互斥场景（`display:none` 切换）即使节奏完美也是幻灯片。例外只有硬切撞击爆发段和落版。
- **绝不把整页缩成缩略图指望观众看懂它的动效。** 要么全屏加那只手，要么让页面里的一个*组件*在卡片里实时活动。整页小卡片什么都看不出来。
- **绝不让画面始终在动——除非参考片从不休息。** 停顿才让爆发落得下来；motion-web 的参考片有三分之一静止。奇观类参考片可以只静止 0.4%、音乐铺满（domino 片）；那种片子的停顿取自曲目自身的中断，而不是冻结画面（显得刻意），且 `verify --ref` 会把静止与音频的要求压到参考片自身数字的一半。
- **元素小，地盘大。** 这一片型的画面约 70% 是留白。满幅实拍是例外（一处平静的停顿），不是常规。
- **原因必须可见。** 从录制路径画出的手，或概念自己的主体——一个分裂的点、一个落下的球。页面自己毫无来由地反应，读起来像屏保。
- **动作取自动作库，曲线按 t80 选。** 到处手写一个 smootherstep，会让所有动作都是同一条柔和 S 曲线；脆切（`ease.expoOut`，t80 .23）和弹簧才是落点。
- **快动作要开快门。** 超过 80 px/帧不加运动模糊会频闪成重影。render.py 默认快门就是解法；CSS 模糊不是。
- **镜头要追着主体，绝不能把它跟丢。** 静止镜头让 one-dot 被评「就缺灵动的跟踪运镜」；追赶每个画面所框内容的镜头则获通过。声明 `__meta.inFrame`；遇到甩镜，在运动之前先把落点打成关键帧。
- **动作服务信息，绝不反过来。** 当某个词或数字承载含义（关键词、计数、公式、配音点名的东西），镜头欠观众一个可读的瞬间，就在它自己的节拍里：足够大、足够正、足够久、不被第二个主体挤占。可以保留运动——升起、随打字沿行滑动、掠过、落在它上面——但要设计成*把它送到*观众眼前，而不是擦肩而过。domino 插入段的 MCP 列表美术上通过了仍被打回：那个角度读不出关键词。每条片子都要为它找到自己的动作（`references/3d.md` § text in the world）；用数字核对，而不是靠眼睛（`scripts/legible.py`）。
- **草稿用 30 fps。** 镜头定稿前不渲 60 fps。
- **DOM UI 复刻件：不 3D，下方也不叠合成层。** 平面上不加 `rotateX` / `rotateY`，连运动时的轻微倾斜也不加（3D 路径：按 scale 1 栅格化，再随 zoom 拉伸）；它后面或里面也不放 `<canvas>`（canvas 永远是合成层，画在它之上的内容会被提升，并沿用旧 zoom 的栅格比例）。两者都只在 render.py 的成片里让字变糊，新截的静帧看不出来。1080p 足够。镜头在小字上缓慢移动时，每帧重新栅格化会像热浪一样抖动：这种复刻件用 `render.py --plate 2` 渲染（每个停留的 zoom 栅格化一次，逐帧重采样——`product-demo.md` § 3）。不显示的元素用 `display:none`，绝不用 `opacity:0` 或残留的 `clip-path` / `drop-shadow`（不可见层仍会提升旁边的窗口、让它的字变糊）。
- **不要粒子 / 彩纸 / 碎点爆发。** 一看就是模板。某拍需要点缀时，让文字自己用挤压和摇晃落下来。
- **不要用现成 MG 图标词汇。** 带齿孔的胶片卡、▶ 三角播放键、图片占位符（框 + 山 + 太阳）、金币 / ¥ / $、代表「API」的钥匙、齿轮、闪电：传统动效的剪贴画。不管手绘还是精修，读起来都是老气 Traditional MG（一堆胶片卡把角色埋掉；前面摆着金币柱和金钥匙，太直白）。某拍需要「一段视频」「一张图」「钱」时，展示片子里真实的东西（它自己的一帧素材、一笔正在画开的画）或概念自己的材料，绝不用对应的图标。
- **低频重的曲子，低频归音乐。** infra 的 v4 听着发闷：拟音的六记 sub 把 72% 的能量压在 300 Hz 以下，而曲子已经占着那里。挪网格相位用户听不出差别；留一记 sub、把拟音总线高通才解决。拆分分轨、测量频段占比、只留一记 sub、其余高通（`references/sound.md` § *A messy mix*）。当 `music_map.py` 警告各频段在 beat0 相位不一致时，用 `--click` 靠耳朵判断网格。
- **声音只用一套素材、一个空间。** 每个事件各配一个合成音色，就是音频版的幻灯片。
- **完全相同的撞击齐步响起会变成一种音调。** 多条同节奏的连锁同时撞上，用户听成青蛙叫；打散对齐和雷同，并靠耳朵检查（`periodicity()` 会标出这种情况）。
- **每拍都重新构图的镜头是节拍器。** 左右来回切换机位显得僵硬；获通过的片子都有移动的理由（`rhythm.md`、domino 树）。为这条片子找到它自己的理由。
- **一切都要确定性。** `__seek(t)` 调用两次必须给出同一帧——快门依赖这一点；模拟从固定种子预计算；渲染路径上不出现 `Math.random()`（用 `OM.rng(seed)`）。

## 文件

| 路径 | 用途 |
|---|---|
| `lib/motion.js` | 动作库 → `window.OM`：曲线、弹簧、入场、承接、接触、模拟、镜头、流体、heat |
| `looks/looks.json` | 七套起始视觉风格（各八个颜色 token、三款字体），从通过的片子实测；`looks/fonts/` 是 OFL 字体及其许可证 |
| `scripts/look.py` | `list` / `sheet` / `check` 风格，`from-shot` 从产品截图提取风格，`apply` → `look.js`（字体子集并内联） |
| `lib/ui_kit.js` | → `window.UIK`：平面上的 UI 重建工具（`stage`、`domLocal`、`rectCache`、`flow`）、贴合内容的 `glowRing`、可读性（`screenPx`、`zoomFor`）、多语言（`tr`、`loadFont`）、配音与时间线之间的 `timeWarp`、`subAt` |
| `gallery/gallery.html` | 每个动作一个实时演示（`?demo=ribbon&play`）；`gallery/sheets/<move>.png` 六帧 + 速度曲线；`gallery/sheets/looks.png` 视觉预设表 |
| `scripts/analyze_ref.py` | 参考片 → 能量图、剪辑点、静止占比、接触表、运动曲线（t80、smear）、JSON |
| `scripts/record_footage.py` | 配置 → 带动作标记的实时录制 → 30 fps 帧 + 路径 |
| `scripts/step_record.py` | 实时 WebGL/canvas 页面（3D 世界、游戏）→ 经 `window.__step(t, dt)` 步进时钟输出帧（+ `--mp4`），每帧为 180° 快门内 `--sub` 次渲染的平均；仅 rAF 的页面用 `--readback screenshot` |
| `scripts/probe.py` | 合成 → 每帧屏幕上有什么 → 每个边界的承接、每段动作的曲线 |
| `scripts/render.py` | 合成 → mp4：默认 1080p30 草稿，`--final` 4K60，由 `__motion` 决定快门模糊的采样数（`__motion` 非有限值会中止渲染），并行 `--workers`，输出 `.render.json`；`__meta.read` 窗口不静止则判失败（`<out>.FAILED.mp4`，退出码 1） |
| `scripts/stills.py` | 合成 → 指定时间点的接触表；拼图保持合成宽高比（`--width/--height`），`--query` 追加 URL 参数（`zones=1`） |
| `scripts/vo_tools.py` | 配音：`tts`（Kokoro，英语与日语假名读法、试听）、`words`（faster-whisper）、`plan`（分句起点）、`subs`（分块定时字幕） |
| `scripts/legible.py` | 采样合成的 `__legible(t)`：每个词在其阅读窗口内最差的字高与挤压、FAIL 行；`--zones zones.json` 标出会被其他层（字幕、说话人窗口）盖住的区域 |
| `scripts/frame_diff.py` | 两份合成（或一份加 `?lang=`）在指定时间 → 是否像素一致，附差异图 |
| `scripts/music_map.py` | 曲目 → BPM ±0.05、beat0（含低频相位及不一致警告）、小节图（level / sub / hats）、首个完整小节、间奏、中断（曲内的静默拍）、最重的 8 小节、调性；`--click DIR` 为各相位写出节拍点击轨 |
| `scripts/sfx_palette.py` | 声音素材（含 `tick` 连锁接触；`gate`、`varispeed` 用于剪切或弯折录制混音）、房间、`Score` 助手（+ `Score.gate`）、密集拟音的 `periodicity()`、`--demo` |
| `scripts/verify_promo.py` | 验收裁判：节奏项（相对 `--ref` 的静止与音频），配合 `--comp` 还有承接、曲线与构图 |
| `scripts/gallery.py` | gallery 演示 → 接触表 |
| `scripts/test_motion.js` | `node scripts/test_motion.js` —— 动作库的数值自检 |
| `templates/comp.html` | 合成骨架（motion-web 那条片子），基于动作库 |
| `templates/footage.example.json` | 按 motion-web 所用格式写的实拍配置 |
| `templates/sfx_score.example.py` | motion-web 的声音 score（合成素材组——历史，不用于新片） |
| `references/reference-deconstruction.md` | 如何用数字读一条参考片 |
| `references/ui-reel.md` | 实测 X 上 30 条 UI reel（浅色、深色、系统片、段落循环）：零件间承接、绝不挤压内容的容器、用失焦代替快门、色彩接力、标语语法、UI reel 候选动作 |
| `references/rhythm.md` | 节奏（motion-web 的三版）与承接（Pocket Weather 的三版） |
| `references/motion-library.md` | 每个动作、如何用于 DOM 或 canvas、曲线表、哪种边界用哪种承接 |
| `references/composition.md` | `f(t)` 架构、图元、手部路径、探针、渲染与快门 |
| `references/sound.md` | 素材组、空间、电平、哪些听起来廉价 |
| `references/3d.md` | 3D 片子：Blender（MCP）模型 → GLB → 合成里的 three.js、`file://` 用的 IIFE 打包、`--gpu`、实例化 LOD、屏幕着色器、不用物理引擎把连锁写成 f(t)、3D 摄影机调度、模型轮次带来的教训 |
| `references/product-demo.md` | 不录屏的功能演示：复刻件、可读性、从 DOM 测高亮、配音、多语言与时间扭曲、品牌收尾、踩过的坑 |
| `cases/motion-web-15s/README.md` | 案例 1：节奏片——节拍表与数字 |
| `cases/one-dot-15s/README.md` | 案例 3：一个点撑起整条片子——概念步骤、摄影机调度、录制 + 合成声音 |
| `cases/knockon-15s/README.md` | 案例 4：轻型连锁反应片——因果承接、由影子定高度、按 `__events()` 摆声音 |
| `cases/clearing-15s/README.md` | 案例 5：一镜到底穿越尺度——各层级用自己的单位绘制、1×–300× 的屏幕空间镜头、由缩放速度驱动声音 |
| `cases/pith-21s/README.md` | 案例 6：反向穿越——从一个荧光像素 440× → 0.52× 拉出，产品自带的暗→亮主题切换作为全片唯一的转场，吉祥物特写作为节奏断点，用画面上已有的七个物件拼出一句主张 |
| `cases/ebb-15s/` | 案例 7：一镜穿过五个地方，由一片光场承接——带手持、震动与景深的镜头关键帧、里程表数字、像退潮一样一圈圈退进下一场景的漫光、三条景深上传送带上的丝绸卡片 |
| `cases/domino-25s/README.md` | 案例 9：12,346 台手机，每台一个像素——实测的 Blender 模型在 three.js 里实例化、触发时刻落在音乐网格上、第一人称穿越与按拍阶梯拉远、密集连锁的拟音群 |
| `cases/infra-25s/README.md` | 案例 10：每张图都从热开始——用参考片自己的运动语言做的 2D 片、热伪彩与逐像素冷却作为真实照片上的 SVG 滤镜（不用 canvas）、画面落在实测音乐网格上、靠测量修好的混音（141 ms 的错拍，再让拟音与曲目共用一个低频段） |
| `cases/clawd-desktop-19s/README.md` | 案例 11：吉祥物就是指针——three.js 里把 macOS 桌面做成玻璃台面、用透射做 Liquid Glass 窗口、每个 UI 动作都由角色身体引发（点击、打字、拖拽、窗口的「不」）、沿 Dock 滑行并升到调度中心的镜头、曲目自身的中断作为下坠前的呼吸 |
| `cases/onetake-2-launch-36s/README.md` | 案例 12：onetake 2.0 发布片，一条 UI reel——三个 Agent App 用 HTML 重建在一条横向镜头上、一圈淡淡的单色光晕作承接、真实剪辑的时间线、一首歌一路向前、由录制拟音主导 |
| `cases/<film>/` | 用这个 skill 做的每一条片子：成片 + 一份 README（节拍表、数字、被否掉的版本及原因）。另有 overlap、unbroken、skill-demo 和 onetake 自己的发布片。**不含片子的源代码** |

依赖：python3，需装 `playwright`（chromium）、`numpy`、`scipy`、`Pillow`、`matplotlib`、`fonttools` + `brotli`（视觉风格）；运动曲线需要 `opencv-python`；`ffmpeg` / `ffprobe`；动作库测试需要 `node`。配音需要 `faster-whisper`（python3），以及装在独立 venv 里的 Kokoro（`kokoro-onnx`、`soundfile`，日语还需 `misaki[ja]` 和 `unidic-lite`，见 `scripts/vo_tools.py` 的 `KPY`）。所有驱动 Chromium 的环节用同一个装了 playwright 及匹配 chromium 的 python（playwright 升级后执行 `python3 -m playwright install chromium`）。
