# 改简历skill

简历写作与修改的完整流程技能包（WorkBuddy 技能栏显示名：**改简历**），版本 **v1.2.0**。

## 目录结构（按类分好，不要混放）

```
改简历skill/
├── README.md            本说明
├── SKILL.md             技能主文件（九步流程、最高位判定、T 度分层、执行层成长六维度、红线）
├── AGENTS.md            流程调整与版本纪律（迭代前先 git commit）
├── references/
│   ├── methodology.md   方法论详版：最高位五维判定、分叉高位表、ATS 六类 × T 梯队词库、成长维度、合同差距尺
│   ├── pitfalls.md      已犯过的错误与红线（改简历前必读）
│   └── sources.md       关键文件路径、一手每日工作来源、HTML→DOCX 转换脚本
└── scripts/
    └── verify_docx.py   docx 校验脚本（--tier T0/T1/T2/all，禁用词、七类标签计数、二次转义）
```

## 安装与使用

- 技能栏扫描目录：`~/.workbuddy/skills/改简历/`，把本文件夹内 `SKILL.md`、`references/`、`scripts/` 原样放进去即可。
- qclaw 分发源需 kebab-case 技术名：`~/.qclaw/skills/resume-writing-workflow/`；用 `package_skill.py` 打包为 `改简历.skill`。
- 项目级 git 副本：`.workbuddy/skills/改简历/`。三处副本正文必须逐字一致，仅 frontmatter 按各自命名规范适配。
- 改简历前先读 `SKILL.md` 与 `references/pitfalls.md`。

## 核心口径速查

- 「卖货增长线」为已确认的投递方向标签，不是简历叙事主语。
- 最高位 = 社会意义的岗位顶配，主维度为「岗位最高位」，权力作校验，公司仅作样本来源；与应届生岗位不可通用。
- ATS 模型按 **T 度（T0/T1/T2/T3 梯队）** 分层构建，用 JD 原话的「职责动词 + 授权边界 + 背的指标」三件套定档；对标样本主体取 T1、T0 单列差距，可投简历主体取 T2、T3 剔除。
- 策略层到不了，成长用执行层六维度，从经历证据读出来，不在能力概述里喊结论。
- 讨论阶段不动文件；桌面 `调研参考简历/电商跨境线.docx` 严禁修改。

## 版本纪律

每次流程调整都必须迭代 skill，且**迭代前先执行一次 `git commit`** 固化前态，再迭代并同步三处副本，最后再 commit。详见 `AGENTS.md`。
