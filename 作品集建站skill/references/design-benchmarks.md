# 作品网站设计基准库（实读调研提炼）

> 本文件为多站点实读与视觉核对后提炼的原创设计判据，仅记录可复用的方法与参数，不复制任何网站的代码、文案或视觉资产。
> 调研通道：agent-reach web（检索＋实读）＋ 浏览器视觉核对。

## 1. 反模式清单（先排雷）

| 反模式 | 真实样本对照 | 修正 |
|---|---|---|
| 首屏堆职业标签与自我介绍 | Itay Shay `Advertising without limits.`、bozzx `I direct AI agents like a film crew.` | 改写为**带立场的宣言句** + 单一主 CTA |
| 通用卡片网格 + CSS 渐变占位 | 苹果、Filmfolio、Maya Bastian 均强调「UI 隐形、作品承担表达」 | 大幅无框展示；无真实帧时先明示占位，不得当作最终视觉 |
| 字体与层级无性格 | Itay Shay 巨型衬线斜体混排、Tao Tajima 宽字距大写、László Gaál 日英混排 | 建立明确字体性格与编号目录体系 |
| 全站单一底色 | 苹果 `#000000` / `#f5f5f7` 交替；Adam Hootnick 暗开场→白内页 | 用明暗章节制造呼吸节奏 |
| 无分区展示尚无实证的能力 | Itay Shay `Concept work · UNCOMMISSIONED` | 设「概念/能力样片」区，不虚构客户案例与剧情简介 |

## 2. 苹果官网设计系统（飞书明确点名的参照）

- **视觉**：UI 近乎隐形；无边框、装饰渐变、标题阴影；单一行动色 `#0071e3`；`#000000` 与 `#f5f5f7` 场景交替。
- **排版**：Hero 56px/600、行高 1.07、字距 -0.28px；正文 17px/400、行高 1.47；字重阶梯 300/400/600/700（刻意跳过 500）。
- **留白**：章节标题上 ≥64px、下 48–64px；图像与最近文字 ≥40px；页脚允许变密集。
- **叙事弧**：`HOOK → OVERVIEW → DEEP DIVE → ECOSYSTEM → TRUST → CONVERT`，首屏 3 秒抓人，中段 40–50% 给深度内容。

## 3. 同类 AI 影视创作者样本索引

| 站点 | 核心可借鉴点 |
|---|---|
| `itayshay.com` | 宣言式巨型衬线标题；`450M Views` 等可核验数字；作品元数据 `Direction / Format / Pipeline`；五步 AI 制作流程；`Concept work` 未委托能力区 |
| `bennywangstudio.com` | 暗房光轨极简首屏；`01–06` 编号媒介分类；奖项与播放数据前置 |
| `erikluo.com` | 时间码 `00:00:00:00` 开场；同一批作品多视图（按时间 / 百帧 / 热度 / 静帧） |
| `laszlogaal.com` | 日英混排编辑标注；工艺主张「去除 AI 数字塑料感」；能力三段式；Visual Journal 更新入口 |
| `bozzxyz.vercel.app` | 仪式感入口（语言 / 声音 / 加载光）；`2.39 · 24 FPS · ISO 800` 影院参数；「拖光对比三种 look」交互；真实后台数据 |

## 4. 导演网站与 Filmfolio 案例索引

Filmfolio（`filmfolio.design`）收录 1,400+ 影视网站，每条含 Look / Layout / Tone / Typefaces / Colours / The idea to borrow，是持续调研的第一入口。

| 案例 | 可借的一点 |
|---|---|
| Oliver Bernotat | 菜单显示作品总数，进站前告知片库深度 |
| Ilya Khrzhanovskiy | 导航按「实践领域」而非媒介分组 |
| Arrad | 左侧全作品编号列表 + 右侧错落缩略图拼贴 |
| Tao Tajima | `#001–#019` 目录编号，让作品体系有秩序 |
| Miranda July | 筛选 + 一键展开全部长列表 |
| Werner Herzog | 本人作品与「关于他的文字」分区 |
| Hugo Richel | 开场只放姓名，用字体先定调 |
| Mike Mills | 多技能并置但分板块 |
| Seyma Dag / Maya Bastian | dark-room aesthetic、全出血视频、作者可自助更新 |
| Adam Hootnick / Ali Ali / Nadia Fares | 暗进白出节奏；极简字体权威感；模块化架构与导演自述式 About |

## 5. 审美相邻样本

- `adamhawil.art`：The Works / Reels（配 poster）/ Arsenal / Disciplines（编号能力）/ 明确响应时间、交付物与 6 类委托类型。
- ArtStation 场景概念艺术家（Joakim Ericsson、Juhani Jokinen、Patryk Stefaniak、Daniel Novillo）：大型项目按统一前缀分组，同系列成组呈现。
- `wojtekkapusta.com/projects`：同一场景按 sunset / daylight / night / overcast 光照方案并列展示。
- Mirelle（Awwwards 编辑模板）：带数量统计的分类索引 + `/add-work` 式新增命令；People's Pixels：六种画廊布局 + Vault 一次上传多处复用。

## 6. 落地顺序（无素材 → 有素材 → 长期）

1. **无素材先改结构**：主张句首屏、黑白章节、编号目录、影院参数、元数据规范、制作流程与合作条款、概念作品区。
2. **有真实帧再改视觉**：替换全部占位封面；Work 升级为全出血大幅 + 编号列表并列；增加「拖光/多风格对比」交互亮点。
3. **长期维护**：`data/works.json` 多视图复用、视觉日志（Visual Journal）持续更新。

## 7. 调研执行口径

当用户反馈 demo「偏通用 / 不够有设计感」时，先做真实样本调研再改版：用 agent-reach web 通道检索并**实读**同类型、导演/影视公司、审美相邻三类站点，配合浏览器截图核对视觉；每站提炼「最重要的一处设计」与「可借鉴的一点」，写入 `references/design-benchmarks.md` 后再进入改版，禁止凭印象套模板。
