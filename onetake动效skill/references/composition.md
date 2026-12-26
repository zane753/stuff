# 合成——一个 HTML 文件，每个数值都是时间的函数

## 合约

```js
window.__seek  = async (t) => { ... ; return true; }   // 设置时间 t 的全部样式；图像解码完成后 resolve
window.__ready = document.fonts.ready.then(() => { measure(); simulate(); return seek(0); });
window.__meta  = { dur: 15, fps: 30 };                 // render.py 读 dur；probe.py 还读 cuts: [t, …]（你有意的裸切）与 inFrame: {id: [t0, t1] | [t0, t1, 'whole']}
window.__track = (t) => ({ hand: [x, y], card: { x, y, w, h, op } });   // 可选——probe.py 改为跟踪这些；带镜头时给屏幕坐标框；一个点不承载边界
window.__motion = (t0, t1) => px;                     // 可选——t0 与 t1 之间屏幕上最远位移（元素 + 镜头）；render.py 据此决定每帧快门采样数
```

URL 参数：`?play` 在浏览器里实时播放，`?t=6.4&hud` 定帧并显示 HUD。

`seek(t)` 必须**纯**：以 6.4 → 2.0 → 6.4 的顺序调用，得到的帧必须完全一致。所以：不能有跨调用累积的状态；弹簧用闭式解；确实需要积分的东西（软体、Verlet 弦、依赖手部历史的磁力拉扯）要从固定种子以 240 Hz **预演一次**再按下标采样——`OM.sim.*` 正是如此。纯净也是运动模糊的前提：render.py 要在帧间 seek。

## 动作来自 `lib/motion.js`

把它复制到合成旁边；`templates/comp.html` 已经加载了 `motion.js` 并从它取辅助函数：

```js
const {clamp, lerp, sstep, ssstep, spring: spr, ring, spline} = OM;
place(el, x, y, s, op, blur)   // 模板里每元素每帧只写一次 transform
```

每个动作都是绝对时间的函数，返回数值——`OM.wordRise(t, 0.15)` → `{op, y, s}`——由你写进 transform 或 canvas 调用。目录、曲线表、DOM 与 canvas 对照：`references/motion-library.md`；长什么样：`gallery/sheets/<move>.png`。不要用固定常数手写 `ease` / `spring`：Pocket Weather v3 这么做过，结果里面每个动作都落在同一条对称 S 曲线上。

## 图元，以及各自的用途

| 图元 | 动作 | 片型中的角色 | 参数 |
|---|---|---|---|
| 动态文字 | `wordRise` | 开场句；一拍一词 | 词时刻、一个强调色 |
| 字标字母 | `letterDrop` | 名字；字母落下时带**落地挤压**（速度 → scaleY） | 错开 0.055 s，ζ 0.5 |
| 提示卡 | `popIn` · `typeOn` · `press` · `liftOut` | 「用户键入了什么」；约 38 cps 打字；手点发送 | 文本、点击时刻 |
| 清单面板 | `tick` | 「它做什么」；逐行打勾，最后一行是证据 | 行内容、间隔 0.24 s |
| 飞行屏幕 | `flyThrough` | 产出；1000×625，Y 轴倾斜 −18°→−9°，从右入、向左出 | 素材、停留 0.9 s |
| 微卡 | `sim.magnet` · `sim.follow` · `sim.jelly` · `sim.verlet` · `press` · `squash` | 460×270 canvas 中实时运行的机制；手逐一戳 | 模拟类型、位置、窗口 |
| 浏览器停顿 | `popIn` × `drift` | 唯一平静的一拍；缓慢推近 1.00→1.07 | 素材、1.2 s |
| 断奏词 | `staccato` | 撞击；硬切、大写、小字 | 每个 0.22–0.36 s |
| 那只手 | `cursor` on `spline` | 一切反应的原因 | 节点、点击时刻 |
| 落版 | — | 黑底、字标 | |

模板是 motion-web 那条片子，而那条片子没有承接。把一个画面接到下一个的动作——`morphRect`、`iris`、`zoomThrough`、`hop`、`gather`、`ribbon`、`seal`、`impactSplit`、`camera` / `view`——都在库里，来自 Pocket Weather。哪种边界用哪个：`motion-library.md` → *carry*。

## 那只手

全片只有一个 `HAND` 数组，元素是 `{t,x,y}` 节点；`hand(t)` 是穿过它的样条。光标 SVG 由它绘制，**每个模拟也都读它**，所以原因与结果在构造上就一致。点击是一组时刻；`OM.cursor` 在每次点击时把指针缩到 0.84，持续 0.14 秒。

实拍镜头里，手来自 `footage/paths.json`（真正驱动页面的轨迹）：按等时段重建，每段内部用 smoothstep，与录制时完全一致地移动。

## 合成中的实拍素材

帧是 `footage/frames/<name>/NNNN.jpg`，30 fps。`info.json` 给出 `n` 与 `mark`（输入开始的那一帧）。若某镜头从 `t0` 开始，要展示 0.2 秒后的反应：

```js
f = clamp(mark - round(0.2*30) + round((t - t0)*30), 0, n-1)
```

只在帧号变化时设 `img.src`，并把 `img.decode()` 推入 `seek` 返回的待决列表——渲染器会 await 它，不会截到解码一半的帧。

## 探针——渲染前先读合成

```bash
python3 scripts/probe.py comp.html                  # 每个边界的承接 + 每段动作的曲线
python3 scripts/probe.py comp.html --out probe/     # 额外输出 tracks.json 与 curves.png（主要元素的速度）
```

每次 `__seek` 后，它列出屏幕上有什么——DOM 元素按变换后的矩形与有效不透明度，canvas 的每次 `drawImage` / `fillText` / 填充按 context 变换定位——因此不需要任何标注。它打印每个节拍边界靠什么承接（或 `bare`），以及每个动作的 t80 与峰值 px/帧。分镜一能从头跑到尾就立刻跑：裸切边界是改合成的事，不是重渲的事。阈值与校准所用片子：`rhythm.md` → *carry*。`verify_promo.py --comp` 把这些数字变成验收项。

## 渲染

```bash
python3 scripts/stills.py comp.html --times 0.7,2.4,6.2 --out stills.png      # 渲染前先看静帧
python3 scripts/render.py comp.html --out draft.mp4 --sfx sfx.wav              # 1920×1080 · 30 fps · 180° 快门——每一轮审片
python3 scripts/render.py comp.html --out film.mp4 --final --sfx sfx.wav       # 3840×2160 · 60 fps——只在镜头定稿后
```

**定稿前一律草稿。** 给一版会被否的片子渲 4K60，是白花几分钟；通过前每一轮都是 1080p30。

**快门。** 截图只是一个瞬间，所以快动作会频闪成一连串锐利副本；摄影机在快门张开期间是积分的。对每一帧，render.py 在张开的快门（180° = 半帧间隔，以帧时刻为中心）内多次 seek 并在线性光下平均这些截图——默认 `--samples` 8 次，或当页面定义了 `__motion` 时，按使屏幕上相邻副本间隔 `--gap` px 决定次数（4–48，由 `--samples-min` / `--samples-max` 设定）。它先抓两端；若两端相同，则该帧为停顿，原样写出。因为 `__seek` 是纯的，这就是真实积分，不是模糊滤镜：一个 100 px 的方块在 30 fps 下移动 167 px/帧，留下 173 px 的拖影、27 px 的实心核——正是 180° 快门的理论值——而停顿帧与未加模糊的渲染逐字节一致。它绝不跨剪辑点积分：若相邻两次采样之间恰好跨过变化，只取帧时刻那一侧的采样来平均。此前 Pocket Weather v3 在 11.5 s 的硬切曾被融成单帧叠化，这条规则就是为此加的。`--shutter 0` 可关闭。CSS `filter: blur()` 不是运动模糊（它沿运动方向和垂直方向糊得一样多）；留着做景深即可。

成本就是采样次数：停顿取 2 次，运动帧取其采样数，且停顿必须逐字节一致——弹簧还在余振的 canvas 合成很少能做到（把关键帧按平、让手离开，镜头落定后才算静）。Pocket Weather v3 的 15 秒草稿固定 8 次，450 帧中有 93 个停顿：共 3,042 次采样，单浏览器 7.4 分钟，而不带快门的 motion-web 草稿只用了 24 秒。拖影是重叠的副本，所以固定次数在最快动作上会看出阶梯：v3 的轨道约 340 px/帧，8 次采样拖出 170 px、间隔 21 px，静帧里文字和边缘能看出台阶，one-dot 开场 633 px/帧则断成条带。`__motion` 把采样放在真正有位移的地方：one-dot 镜头版 411 个运动帧里有 293 帧只用 4 次、3 帧用 48 次——共 2,480 次；固定 8 次要 3,366 次且仍有阶梯。一次采样约 0.2 秒，大头是 Chrome 编码截图（156 ms；canvas 绘制不到 1 ms），所以 render.py 把帧分给 `--workers` 个进程，各带一个 Chromium（默认核数 − 2，最多 8）：那一版在 8 worker 下 103 秒完成，单浏览器约 8.5 分钟。不带快门的 900 帧 4K60 用了 116 秒。

render.py 写出 `<out>.render.json`（fps、scale、shutter、samples——一个数字，或 `adaptive` 及每个运动帧的采样数——workers、停顿与剪辑帧、总采样数、耗时）；verify_promo.py 会读取它。PNG 帧、libx264 crf 16、转 `yuv420p` 并标记 BT.709，同一次混流合入 SFX（比片子短时补静音）。实拍素材在 60 fps 渲染里保持 30 fps（每帧显示两次）；拿到 60 的是合成自身的运动。

## 镜头

一个镜头，用 `OM.camera` 打关键帧，各层透过它观看。以世界坐标创作（zoom 1 时是 1920×1080 版式），绘制每层前先设好它的矩阵；底色的渐变与暗角留在屏幕空间。关键帧写明某时刻镜头在哪、用什么曲线到那里；摄影感来自叠在其上的三层：手持（缓慢双正弦浮动，在停顿处归零）、落点震动、以及供相对滑动的远处网格。

```js
KEYS = [                                                              // 在 __ready 里，measure() 之后
  { t: 0, x: 540, y: 0, zoom: 2.3 },
  { t: 3.95, x: 1330, y: 2, zoom: 2.15, curve: OM.ease.sineInOut },  // 骑在光标上
  { t: 5.35, x: 0, y: -12, zoom: 0.93, rot: -0.008, curve: OM.ease.quintInOut },
];
HITS = [[4.4, 6, 10], [12.7, 10, 9]];                                 // [t, amp, decay]
const handEnv = t => OM.sstep(0.1, 0.6, t) * (1 - OM.sstep(15.5, 15.9, t));   // 画面必须死静处归零
function camAt(t) {
  const c = OM.camera(t, KEYS), e = handEnv(t) * 4.2;
  let x = c.x + e * (Math.sin(1.7 * t) + 0.6 * Math.sin(2.9 * t + 1)) / c.zoom, y = c.y + e * (Math.sin(1.3 * t + 2) + 0.5 * Math.sin(3.3 * t)) / c.zoom;
  let rot = c.rot;
  for (const [th, amp, decay] of HITS) { const s = OM.shake(t, th, { amp, decay, seed: Math.round(th * 100) }); x += s.x / c.zoom; y += s.y / c.zoom; rot += s.rot; }
  return { x, y, zoom: c.zoom, rot };
}
function seek(t) {
  CAM = camAt(t);
  ground();                                                           // 屏幕空间
  const G = OM.lattice(CAM, { depth: 1.2 }); mat(G.matrix);          // 在每个网格点画半径为 G.r 的点
  mat(OM.view(CAM));                                                  // 世界层：故事画的一切
  TRACK = { dot: part(dot, t), … };
}
```

**要提前追，不要跟在后面。** 落在主体*将要*到达位置的关键帧、用 `expoInOut` 抵达，读起来像摄影机抢先甩过去；用 `sineInOut` 落后主体约 0.1 秒的关键帧，读起来像在跟随。要比主体运动更快的甩镜，就把落点关键帧设在主体到达之前。停顿处把手持归零：浮动镜头永远不死静，而停顿正是让动作落得下来的东西。

**上报屏幕，不是世界。** 带镜头时，`__track` 返回屏幕坐标框（`OM.projectBox(OM.view(CAM), box)`），这样 probe 量到的才是观众看到的运动。`__motion(t0, t1)` 取 `OM.screenTravel(cam(t0), cam(t1), cam(mid))` 与每个框在这两个时刻之间的边缘位移中较大者；render.py 据此决定每帧快门采样（见上 *Render*）。`__meta.inFrame = { dot: [0.5, 15], mark: [12.2, 15, 'whole'] }` 会让 verify 在点出画或名字被裁的任何帧判失败。

**深缩放：给屏幕打关键帧，不是给世界。** 超过约 20× 后，世界坐标里 1 像素误差就会让主体摆过一个画面宽度。改为给锚点 A 在屏幕上的位置与 zoom 的对数打关键帧，再反推镜头：

```js
const s = screenKeysAt(t);                                               // { x, y, zoom }：A 的屏幕位置、对数缓动的 zoom
CAM = { x: A[0] + (960 - s.x) / s.zoom, y: A[1] + (540 - s.y) / s.zoom, zoom: s.zoom, rot };
```

俯冲时，对数 zoom 用 `cubicInOut` 缓动，同时目标的屏幕位置线性移向中心。震动要把 x、y 除以 zoom，所以越深越看不见：在反推镜头之前先把 `OM.shake` 加到屏幕位置上。clearing 就是这么做 1× → 300× → 1× 的。

**嵌套层级用自己的单位绘制。** 一天是 24 px 单元格里一张 1440 px 的页面：在 `mul(VIEW, [s, 0, 0, s, ox, oy])` 下以正常字号绘制，任何缩放下都清晰。按父级在屏幕上的大小淡入每层的细节（`sstep(70, 260, 24 * zoom)`）并剔除画面外内容，这样「年」这一层绝不会画 364 页。

**Canvas 特效不认变换。** `shadowBlur`、`shadowOffsetX/Y` 和 `filter: blur()` 都以设备像素为单位。要手动乘 DPR × zoom，否则镜头拉远时阴影会缩小（`cases/knockon-15s`、`lift`）。

**3D 镜头**（three.js，`references/3d.md`）：同样以 eye / look / fov / roll 打关键帧，每次 seek 采样；domino 的分裂树展示了怎么让它踩拍（`rhythm.md` 最后一部分）。

## 自然媒材——一支笔

unbroken 的 ensō 是无贴图的程序化水墨（`cases/unbroken-15s/`）。一笔是每约 4 px 采样一次的弧线——位置、径向法线、宽度、干度——用铺开在笔宽上的 56 条发丝折线绘制：

- **宽度** = 落笔的鼓起 × 呼吸般的笔身（`vnoise(d / 260)`）× 收锋；写短了的笔画则迅速变细；
- **干度** 沿笔画递增。当 `0.72 · vnoise(i · 0.055) + 0.28 · vnoise(i · 0.45)` 低于 `dry × (0.45 + 0.9·|o|^1.5 + 0.45·(1 − load))` 时，某根发丝跳过，于是边缘发丝和含墨少的发丝先断，留下飞白；
- **两头是圆的**：边缘发丝约晚 4 个采样落笔、早 5 个采样收笔（∝ o²）；
- **画到 k**：每根发丝画到自己的比例，笔头在采样之间插值，因此快门能把它们拖出残影。

读不出来的做法：几根又粗又匀的发丝（像塑料带）；落笔时宽度从零鼓起（像扇子）；短于约 140 px 的笔画（像毛团）。

## 把真实照片当材料——伪彩、阈值显影、马赛克（不用 canvas）

当片子需要一张图（产品输出、生成图像），用真实、有授权的照片。不要用代码或 `<canvas>` 画一张，也不要搭程序化 3D 布景：两者都被判过廉价，用户要求改为搜索来的真实照片（`cases/infra-25s`）。下载前先报出文件、来源与尺寸并取得同意；在案例 README 里记录 url、作者与许可证；Pro 里交付的内容按 id 取图，不打包（Unsplash：可用，不可转售）。运动由 SVG 滤镜施加在照片上，滤镜属性都是每次 seek 设定的纯函数：

- **伪彩（热成像）**：先做亮度 `feColorMatrix`，再接 `feComponentTransfer`，其 `feFuncR/G/B` 的 `tableValues` 是按约 48 级采样的渐变。渐变就是风格：infra 取了参考片自己的色标。一个滤镜可供任意多个 `<img>` 使用。
- **阈值显影（冷却）**：`luminanceToAlpha` → `feFuncA` 线性（slope −9、intercept `9·thr`）→ 4 px 模糊 → `feComposite in`。照片只保留比 `thr` 暗的像素，叠在它的伪彩副本上；提高 `thr` 就按像素值顺序显影，于是阴影先出、蒸汽最后。按画面自身数值排序的显影，读起来是画面在改变状态，而不是擦除。每张图用自己的滤镜，好让一道波扫过整组（infra 的扇形，由远及近，镜头跟着走）。
- **马赛克显影**：预先把每种网格（12×8 / 24×16 / 48×32）的单元格均值算进一个 `.js` 数据文件，再按伪彩渐变把单元格画成 DOM div，按数值顺序到场。下一级是一张很小的照片副本，加 `image-rendering: pixelated` 与同一滤镜，最后是原照片。每一级都踩在一拍上，配一记撞击。
- 把这些层远离 `will-change`，也不要放进 3D 变换。叠在上面的文字在 3× 缩放下依旧锐利。

## 一镜到底的两条路线：统一世界优先，中间态桥接兜底

参考片能给出产品长什么样、文案与节奏，但把参考片裁成几张图再用淡化/圆遮罩/缩放串起来，只会得到「一张图一张图做效果」：`probe.py` 的承接分会被 opacity 渐变骗到 1.00，人眼却看不到任何连续形变。区分标准很简单——**相邻两秒之间能不能指出一个具体的物在变形或移动**，而不是「上一张淡出、下一张淡入」。

### 路线 A（首选）：一个统一世界，零过渡帧

本仓库 `clearing-15s` 及一次完整本地复刻（承接 1.00、8 项验收 PASS）验证过的机制：

1. **一个坐标系、一条绘制管线**：所有层级都从 t=0 起共存于同一世界坐标系。尺度嵌套时用复合矩阵：如 `clearing` 把 1440 px 的日页用 `DS = 24/1440` 缩进 24 px 的年格，屏幕矩阵统一写成 `OM.view(CAM, {W,H})` 乘世界缩放；产品曲面则把织纹、蜂窝、剖层都画在同一参数化曲面的不同坐标层上。
2. **相机反推锚点**：写 `want(t)` 给「锚点世界坐标 + 屏幕目标位置 + 目标对数缩放 `log(zoom)`」打关键帧，再反解 `CAM = {x, y, zoom}`，保证镜头精确落在每个尺度落点上，而不是手工凑 x/y/zoom。震动用 `OM.shake` 加在屏幕偏移上，不污染世界锚点。
3. **LOD 按屏幕尺寸淡入细节**：定义屏幕尺寸 `sz = 基准尺寸 * CAM.zoom`，用平滑阈值函数（如 `sstep`）控制文字、刻度、边缘高光何时清晰、何时因过小或过大退出。细节显隐是连续分辨率问题，不是段落开关，因此没有「切到下一张图」的瞬间。
4. **材质贴图真实**：产品质感不靠 canvas 画假 3D 花纹，用 1–2 张 AI 生成无缝材质贴图（颜色 + 法线/凹凸）或授权实拍贴图映射到同一几何，随相机缩放自然放大。
5. **验收用 `__track` 跟踪同一锚点对象**：`__meta.inFrame` 标出全程必须在画内的锚点 id，`__motion` 对屏幕内有效锚点求最大位移（对出画或宽度退化为 0 的框先做有效性判断，否则 `NaN` 会让 render.py 的快门采样失效）。

### 路线 B（次选）：AI 锚点 + 中间态桥接

仅当统一几何确实建不出来、且用户接受「视觉上连续、本质是多张生成图衔接」时使用：

1. 先定 3–5 个视觉锚点（材料状态、结构层次、光影氛围各不同），逐张写清机位角、光线方向、主色与产品可识别特征。
2. 为每对相邻锚点生成 1–2 张**中间态**：用 AI 图生图多图编辑（ImageGen 传入前、后锚点作参考）描述「同一块材料从 A 状态连续变成 B 状态」的中间瞬间；或做首末帧视频生成取中段真实帧。固定画幅、色温与光线方向，避免每张各打一套灯。
3. 把锚点与中间态排在**同一条不中断的 `OM.camera` 航向**上，按对应特征设 `depth` 视差；中间态占 0.6–1.5 s 可见时长，不压成 0.1 s 闪帧。注意它仍不是严格几何意义上的一镜到底，向用户如实说明。

### 两条路线共同的验收纪律

- 参考片帧只用于读文案、取色、核对产品特征，不作主画面。把成片锚点与参考片对应帧算感知哈希或颜色直方图距离，过小即判定撞车。
- 除 `verify_promo.py` 外，必须算 6 fps 抽帧的光流中位数与 p90、做相邻帧结构相似度突变检查，并从成片 mp4 抽帧核对落版读字窗口确实像素静止。
- `stills.py` 的 `--width/--height` 是视口尺寸不是截图缩放；预览静帧保持合成原生尺寸出图，再用外部工具拼图缩小。

## 踩过的坑

- 一个被平移到画面外数万像素、又带 `filter: blur()` 的元素，会把整帧画成**全黑**。离开画面的东西一律 `display:none`。
- 字体：做子集并内联（motion-web 的 `subset_fonts.py`）；`file://` 页面与远程字体不能混用，晚到的字体会让所有实测位置错位。
- 在 `document.fonts.ready` **之后**、在 `__ready` 里测量文字位置（`getBoundingClientRect`）。
- 把词语节拍写成 `opacity` 淡化会读成 PowerPoint；写成带 translateY 和一点缩放的弹簧，让它们*落下来*（`OM.wordRise`）。
- **暗色渐变编码后会出现色带。** unbroken 的径向底色经 8-bit `yuv420p` 出来是一圈圈可见的环。在底色上以设备像素画一张固定的 256² 噪点图（alpha ≤ 7/255，半白半黑）。它是固定的，所以静止帧仍然静止。
- **缓慢推近不是停顿。** 在 320 px 下，网格上 1 → 1.05 的推近绝不死静：clearing 第一版因每个停顿都在推近，静止项以 0.178 失败；停顿真正静止后以 0.294 通过。
- **seek 中换 `<img>` src 必须等待它解码。** 把 `img.decode()` 推入 `__seek` 返回的 promise（infra 的 12 次硬切闪现），否则截到的是上一张图。在 `__ready` 里 await 每张图的 `decode()`。
- 某个 t 下抛异常的 `__seek` 在成片里很容易漏掉。Pocket Weather v2 从 12.8 s 起抛出 `EncodingError: The source image cannot be decoded`；probe.py 与 verify 会打印 `__seek threw at N samples`。
