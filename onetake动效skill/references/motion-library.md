# 动作库——`lib/motion.js`

给数字，不给风格。每个动作都是绝对影片时间的纯函数，返回纯数值——偏移量、缩放、不透明度、半径、矩阵——由你写进 DOM transform 或 canvas 调用。不访问 DOM、无依赖、无需构建：`<script src="motion.js">` 提供 `window.OM`；在 node 里 `require('./motion.js')` 也可用。`node scripts/test_motion.js` 校验本页所有数字。

**挑之前先看。** `gallery/sheets/<move>.png` 是动作的六帧，上方是它所移动对象的速度（60 fps 下 px/帧，每次动作的 t80）。几个动作共用一张表：`liftOut` 在 popIn 的表上，`impact` 在 hop 与 impactSplit 的表上，`cursor` 在 press 的表上，`sim.*` 在 sims 的表上，`view` 与 `dof` 在 camera 的表上。`gallery/gallery.html?demo=<move>&play` 可实时循环；改过动作库后用 `python3 scripts/gallery.py` 重渲接触表。

两条片子是源头。**motion-web**（案例 1）给出入场与实时机制。**Pocket Weather Club**（案例 2）给出承接——把被否的幻灯片变成通过片子的那些动作。

## 套用一个动作

```js
const w = OM.wordRise(t, 0.15);
// DOM
el.style.opacity = w.op;
el.style.transform = `translateY(${w.y}px) scale(${w.s})`;
// canvas
g.save(); g.globalAlpha = w.op; g.translate(x, y + w.y); g.scale(w.s, w.s); g.fillText(word, 0, 0); g.restore();

const z = OM.zoomThrough(t, 6.3, 7.3, card);               // 矩阵类动作：两种写法拿到同一组数字
g.setTransform(...z.matrix);                                // canvas
layer.style.transform = `matrix(${z.matrix.join(',')})`;    // DOM，配合 transform-origin: 0 0
```

时间是绝对秒数，所以时间线就是合成顶部的一组数字，任意帧都可 seek。需要手部历史轨迹的模拟在 `__ready` 里构建一次（`OM.sim.jelly(card, hand)`），再用 `.at(t)` 采样。工具函数：`clamp`、`lerp`、`seg(t, t0, t1)`、`sstep` / `ssstep`、`spline(knots, t)`（穿过 `{t, x, y}` 的 Hermite 样条 → `[x, y]`）、`rng(seed)` 用于一切随机。

## enter——某物到场

| 动作 | 返回 | 是什么 | 来源 |
|---|---|---|---|
| `wordRise(t, t0, {zeta, omega, dist, s0, fade})` | `{op, y, s}` | 一个词落定：弹簧升起并缩放；不透明度领先弹簧，所以绝不读成淡化 | motion-web |
| `letterDrop(t, t0, i, {stagger, dist, squash})` | `{op, y, sx, sy}` | 字标字母落下；速度把每个字母压扁，弹簧再恢复 | motion-web |
| `popIn(t, t0, {rise, s0})` · `liftOut(t, t1, {dur, dist, blur})` | `{op, s, dy}` · `{op, dy, blur, s}` | 卡片弹簧弹起 · 抬起、略微放大并模糊消失 | motion-web |
| `maskRise(t, t0, i, {stagger, dist})` | `{y, visible}` | 行从裁切框后升入就位 | Pocket Weather |
| `typeOn(t, t0, text, {cps, blink})` | `{n, str, done, caret}` | 匀速打字，打字时光标常亮 | motion-web |
| `tick(t, tl)` | `{on, s}` | 到达某一行时，复选框从 .8 弹起 | motion-web |
| `flyThrough(t, t0, hold, {from, exit, rotY0, blurIn})` | `{visible, x, rotY, rotX, s, op, blur}` | 一屏倾斜飞入、停留、飞出（CSS 3D） | motion-web |

## carry——下一个画面从这个画面里长出来

这些动作能让一个边界在 probe.py 里被判为*承接*：有东西活下来，并明显地移动或缩放成下一个画面。

| 动作 | 返回 | 是什么 | 什么时候用 |
|---|---|---|---|
| `morphRect(t, t0, t1, A, B, {curve})` | `{x, y, w, h, r, cx, cy}` | 容器变形：一个矩形变成另一个 | 被按下的东西变成结果（按钮 → 窗口、卡片 → 页面） |
| `iris(t, t0, t1, cx, cy)` | `{r, covered}` | 一个圆从某点打开直到铺满画面 | 主体打开自己的世界（Pocket Weather 6.95 s） |
| `zoomThrough(t, t0, t1, target, {curve, fit})` | `{s, tx, ty, matrix}` | 对数空间推进，直到目标铺满画面 | 众多卡片中的一张就是下一个场景 |
| `hop(t, t0, t1, from, to, {height})` | `{x, y}` | 从一个位置到下一个位置的弧线；用 `impact` 落定 | 主体去拿起下一个东西（Pocket Weather 1.8 s） |
| `gather(t, t0, t1, i, n, from, to, {stagger, arc, spin})` | `{x, y, rot}` | 群像沿扇形弧线聚成一簇 | 多个变成一个群体（10.05 s） |
| `ribbon(t, switches, {amp, lag})` | `{shift, index, wobble, rot, sx, sy, textDx}` | 有弹性的轨道：面板带振铃切换，文字滞后 | 手下面的选项在切换（8.05、8.95 s） |
| `seal(t, t0, t1, {r, turns})` | `{r, rot}` | 在收拢的群像下长出一个旋转圆盘 | 群像变成品牌标记（11.5 s） |
| `staccato(t, list)` | `{word, i}` | 硬切词语 | 撞击爆发段——唯一适合裸切的地方 |

作用在一个连续世界上的 `camera` 动作（见下）也有承接：边界上一切都活了下来。

## contact——一物引发另一物

| 动作 | 返回 | 是什么 | 来源 |
|---|---|---|---|
| `impact(t, tHit, {decay, omega, sqx, sqy})` | `{r, sx, sy}` | 落定：撞击瞬间挤压，然后振铃扩散 | 两条片子 |
| `impactSplit(t, tHit, x, cx, {width, spread, bounce})` | `{dx, dy, rot}` | 字形按到撞击点的距离裂开、弹跳、重新合拢 | Pocket Weather |
| `press(t, tc, {depth, flash})` | `{s, sq, down, active}` | 一次点击：下沉、振铃、状态翻转 | motion-web |
| `cursor(t, knots, clicks)` | `{x, y, s}` | 指针沿手部样条移动，每次点击缩小 | motion-web |
| `squash(vx, vy, {k, max})` | `{ang, sx, sy}` | 沿速度方向拉伸、垂直方向变细 | motion-web |
| `sim.magnet` · `follow` · `jelly` · `verlet` `(card, hand, opts)` | `{at(t), …}` | 磁性按钮、弹簧跟随、果冻环、Verlet 弦——以 240 Hz 预计算 | motion-web |

## camera

| 动作 | 返回 | 是什么 |
|---|---|---|
| `camera(t, keys)` | `{x, y, zoom, rot}` | 关键帧镜头 `{t, x, y, zoom, rot, curve}`，zoom 在对数空间插值 |
| `view(cam, {depth})` | `[a, b, c, d, e, f]` | 位于 `depth` 的层的矩阵（0 = 焦平面，+ 更远，− 更近）：同一镜头产生视差 |
| `dof(depth, focus, {k, max})` | px | 距焦平面的模糊量 |
| `whip(t, t0, dur, dist)` | `{k, d}` | 甩镜 |
| `shake(t, tHit, {amp, decay, freq, seed})` | `{x, y, rot}` | 衰减且确定的震动，撞击前为零 |
| `drift(t, t0, t1, amount)` | scale | 停顿时的缓慢推近，1 → 1 + amount——verify 的静止项把它算作运动，所以别放在停顿里 |
| `lattice(cam, {depth, spacing, px})` | `{matrix, r, spacing, x0, x1, y0, y1}` | OD · 透过 `cam` 看到的远处网格点，在屏幕上恒为 `px` 大小——给动作一个可相对滑动的参照 |
| `project(M, x, y)` · `unproject(M, x, y)` · `projectBox(M, box)` | `[x, y]` · box | 经 `view()` 矩阵做世界 ↔ 屏幕换算；`__track` 用屏幕坐标框 |
| `screenTravel(c0, c1, cMid)` | px | 两个镜头之间画面四角移动多远——镜头对 `__motion` 的贡献 |

**关键帧镜头，但要像人操作。** 静止镜头时，one-dot 被评「就缺灵动的跟踪运镜」；换成追赶每个画面所框内容的镜头后，被评「运镜、镜头和物理都没问题」。关键帧这么摆：用 `sineInOut` 把关键帧放在主体前方约 0.1 秒做跟随；用 `expoInOut` 把落点关键帧提前放好甩过去；加一点手持（缓慢双正弦浮动，在停顿处归零），并在每次落点加 `shake`（composition.md → *A camera*）。ebb 与 onetake 发布片都是这么做。空底上的动作看不出来：在更远处画一层 `lattice`（depth 1.2）。镜头的位移会叠加到每个元素上：one-dot 的镜头版在 30 fps 下峰值达 935 px/帧。

## fluid——光场、丝绸、传送带（ebb）

从 `cases/ebb-15s`（2026-09-24 通过）提炼，实测自 David Ch 的 Shipper 发布片与 Nazday 的 Elera 轮播。那份合成就是范例：光场是时间本身，漫光一圈圈退进下一场景，丝绸填满每张卡片，传送带按自己的钟慢下来。

| 动作 | 返回 | 是什么 | 什么时候用 |
|---|---|---|---|
| `swiftSpring(tau, kind, {duration, bounce})` | `number` | SwiftUI 的 `Spring(duration d, bounce b)` = `OM.spring`，ζ 1 − b、ω 2π/d；`.smooth` b 0、`.snappy` .15、`.bouncy` .3 | UI 应显得原生（Apple），而不是「被动画过」 |
| `lightField(level, {rest, top, r0, r1})` | `{cx, cy, rx, ry, tilt, horizon, core, stops}` | 锚定在画面下方的持续光晕：level 0 静止（horizon 0.84 H），1 漫溢。用 `stops` 的径向渐变填这个椭圆；`core`（半半径）是文字转白处。漫溢 ≤ 0.4 s，退潮约 1 s | 让地面本身成为标点：它升起、漫溢，下一场景随着退潮出现 |
| `ripple(t, t0, {n, stagger, dur, rMax})` | `{r: [radii], done}` | n 个环从一点出发，间隔 `stagger`；r[0] 外填漫光，环间交替两色，最后一环内露出世界 | 漫光不用擦除就结束在新场景上 |
| `silk(tau, seed, stops, {gx, gy, contrast, out})` · `silk.ramps` · `silk.ramp` | RGBA `gx × gy` | 域扭曲噪声，两个八度，16×20，×3.4；putImageData 后放大并加 blur（每 520 宽 28 px）和一道淡色 screen 光丝。渐变 `ember` `peach` `dusk` 承载两处亮部之间的暗折 | 卡片、壁纸或锁屏需要活气而不需要内容 |
| `carouselLoop({dur, start, speed, rampDur, stop})` | `{at(t) → {x, tau}}` | 经 `.smooth` 起步后匀速的传送带，积分一次；`tau` 是随之变慢的时钟——用它驱动每张卡片自己的循环 | 许多条目一起流过并一起落定（Elera：0.106 W/s） |

## heat——热字、点亮按键、括号字（infra）

从 `cases/infra-25s`（2026-10-12 通过）提炼：来自 rajz 的 AE 发布片（x.com/rajzmotion/status/2109273645654888831）的 HF 候选 `heatType`、`glowPress`、`bracketSwap`，以及它们所依赖的闭式解 `chase`。`scripts/test_motion.js` 对照合成自身代码校验 `chase` 与热字颜色（完全一致）。三者的颜色逻辑相同：新到场时滚烫，冷却成墨色。

| 动作 | 返回 | 是什么 | 什么时候用 |
|---|---|---|---|
| `chase(t, keys, {zeta, omega, delay})` | `number` | 在目标序列 `[[t0, v], …]` 之间跳变的值，每次跳变各用一个弹簧，闭式解求和因此可 seek；每个轴一个 | 某物需要带滞后地追随一串目标并落定（宽度、盒子边缘、镜头瞄准），且不做积分 |
| `heatType(t, t0, text, {cps, cool, floor, rise})` · `heatType.ramp` · `heatType.color(glyph, ink, ramp)` | `{n, glyphs: [{i, age, ramp, ink, dy}], done}` | 打字（同 `typeOn`），但每个字形诞生在热渐变顶端，在 `cool`（0.45 s）内冷却成墨色，并弹簧上升 7 px；`heatType.ramp` 是 infra 的热成像渐变 | 提示词、状态行或标语需要活气，且片子的颜色意指热或新 |
| `glowPress(t, t0, {attack, hold, release, scale, halo0, halo1, residue})` | `{lit, s, halo, haloOp, spec, done}` | 从内部被点亮的按键——第一帧就亮，+0.17 s 最亮，0.15 s 内沉到 0.8，光晕为宽度的 2.3× → 2.7×，停留期间沿斜边有高光，0.67 s 释放时略浅一档 | 点击本身就是事件（不要光标），或让光晕展开成下一场景（infra 的 iris） |
| `bracketSwap(t, keys, {zeta, omega})` | `{i, w}` | `{ word }` 硬切换：`i` 是当前词，`w` 是括号之间被追到各个宽度的空隙（ζ .6、ω 24） | 短词在一个随它们呼吸的框里每拍落一个 |
| `cornerChase(t, boxes, {omegas, delays, zeta, pad})` | `[[x, y] × 4]` | 四个角标追赶一个跳动的盒子，各自不同的 ω（15/19/13/21）与延迟（0–60 ms），向外留边 | 选区要拖尾追随主体，再作为承接飞向下一个对象的四角 |

## 速度与快门

峰值速度决定一个动作要不要运动模糊。gallery 在 60 fps 下实测：`whip` 540 px/帧、`iris` 206、`flyThrough` 189、`morphRect` 156、`ribbon` 118、`shake` 115、跟随模拟 102、`zoomThrough` 72；入场与其他承接都在 50 以下。**30 fps 下每个数字翻倍**，所以草稿里大多数承接都会越过 verify 的 80。用 render.py 默认快门渲染，它们就会按位移拖出残影。`liftOut` 与 `flyThrough` 返回的 `blur` 是景深用的 CSS 滤镜，不能替代快门。
