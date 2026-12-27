# 作品集建站skill

个人作品网站搭建流程技能包（WorkBuddy 技能栏显示名：**作品集建站**），版本 **v1.2.0**。

## 目录结构（按类分好，不要混放）

```
作品集建站skill/
├── README.md              本说明
├── SKILL.md               技能主文件（五节结构：定位边界／流程总览／九步执行／规则与禁止／版本纪律）
├── AGENTS.md              流程调整与版本纪律（迭代前先 git commit，绑定 GitHub 仓库）
├── references/
│   ├── playbook.md        模块清单、参数化提示词骨架、命名规范、验收表与四类变体映射
│   ├── troubleshooting.md 增量修订清单与故障排查
│   └── design-benchmarks.md 真实站点设计基准库
└── scripts/
    └── audit_materials.py 素材只读审计与语义化命名建议（不修改文件）
```

## 安装与使用

- 技能栏扫描目录：`~/.workbuddy/skills/作品集建站/`。
- qclaw 分发源需 kebab-case 技术名：`~/.qclaw/skills/portfolio-website-workflow/`；用 `package_skill.py` 打包并改名为 `作品集建站.skill`。
- GitHub 跟踪副本：`Documents/GitHub/stuff/作品集建站skill/`；远端 `zane753/stuff`。四处正文必须逐字一致，仅 frontmatter 按命名规范适配。

## 核心口径速查

- **顺序不可颠倒**：第 1 步先定结构（不写代码）→ 第 2 步配置 Codex → 第 3 步素材治理 → 第 4 步七要素提示词生成 → 第 5 步按模块增量修改 → 第 6 步部署上线 → 第 7 步通用模板 → 第 8 步变体套用 → 第 9 步验收复盘。
- **七要素公式**：网站类型 + 目标用户 + 核心模块 + 视觉风格 + 交互效果 + 参考素材 + 输出要求。
- **命名规则**：`作品类型_项目名称_画面风格_版本编号`，整理时先说明操作逻辑、不删原件、输出分类清单。
- **默认模块**：Home / Work / Project Detail / About / Contact；视觉克制高级，黑白银灰为主，电影感封面，移动端适配。

## 版本纪律

每次流程调整都必须迭代 skill，且**迭代前先执行一次 `git commit`** 固化前态，再迭代并同步四处副本，最后提交并推送到 `zane753/stuff`。详见本目录 `AGENTS.md` 与仓库根目录 `AGENTS.md`。

## v1.2.0 新增口径

- 作品体系三条能力线（AIGC 叙事 / 商业广告与品牌影像 / 带货转化）与实证诚实原则。
- 数据层与视图层分离：`data/works.json` 字段规范与增量更新三步流程，支持持续更新。
- 多风格 demo 比选规范（影院极简 / 冷光实验室 / 导演作品册），用户定调后再正式建站。

## v1.2.0 新增口径

- 「设计调研先行」：用户反馈 design 偏通用时，先用 agent-reach 实读同类型/导演/审美相邻三类站点并截图核对，再出改版。
- 新增 `references/design-benchmarks.md`：苹果设计系统参数、AI 影视创作者与 Filmfolio 案例索引、反模式清单与三阶段落地顺序。
