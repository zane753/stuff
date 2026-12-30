# AGENTS.md

## 流程调整与 skill 迭代纪律（本仓库全局）

本仓库绑定用户 GitHub 仓库 **`zane753/stuff`**，本地克隆位于 `Documents/GitHub/stuff`，远端 `https://github.com/zane753/stuff.git`。当前收纳「改简历」「作品集建站」「onetake 动效」「LibTV 视频参考创作」四套流程技能。

**每次流程调整的时候，都必须调用 skill creator（`skill-creator`）迭代对应 skill，并且连接我的 GitHub 仓库，并且每次迭代前都要执行一次 `git-commit`。**

具体要求：

1. **触发条件**：只要任何流程、方法论、判断口径、模块划分、标签体系、提示词骨架、命名规范、验收标准或文件边界发生调整（无论是用户明确提出的新规则，还是讨论中确认的新结论），就必须迭代对应的 `SKILL.md` 及其 `references/` / `scripts/`。
2. **迭代前必须提交**：在修改 skill 文件之前，先执行一次 `git add -A && git commit -m "..."` 固化调整前状态；若工作区干净，执行 `git commit --allow-empty -m "迭代前快照：..."` 生成显式可回滚节点。提交信息须说明本次调整内容，例如 `迭代作品集建站 skill 前：调整前快照`。
3. **顺序不可颠倒**：`git commit`（调整前快照）→ 按 skill creator 流程迭代（`init_skill.py` 初始化、`quick_validate.py` 校验、`package_skill.py` 打包 `.skill`）→ 同步各端副本 → `git commit` + `git push` 到 `zane753/stuff`。**禁止跳过提交直接改 skill**。
4. **连接 GitHub 仓库**：每次迭代前后均确认远端 `zane753/stuff` 连接状态，迭代结果必须提交并推送到该仓库；需要登录或授权时明确告知用户自行完成，AI 不代登录、不换号、不绕过。
5. **同步范围**：按各 skill 的 `AGENTS.md` 同步用户级安装目录、qclaw 分发源、仓库跟踪副本、`.skill` 分发包及 `.workbuddy/memory/MEMORY.md` 与当日日志；正文逐字一致，仅 frontmatter 按命名规范适配。
6. **适用范围**：本纪律同样适用于 `AGENTS.md` 自身、各 skill 目录内 `AGENTS.md` 以及记忆文件中的流程口径变更。
7. **来源与版权边界**：从外部学习资料提炼流程时，只写原创方法论与参数化操作规范，不复制原资料的版权声明、课程推广、联系方式或原文提示词全文。

## 仓库内技能索引

| 技能（技能栏名称） | 仓库目录 | qclaw 分发源 | 纪律文件 |
|---|---|---|---|
| 改简历 | `改简历skill/` | `~/.qclaw/skills/resume-writing-workflow/` | `改简历skill/AGENTS.md` |
| 作品集建站 | `作品集建站skill/` | `~/.qclaw/skills/portfolio-website-workflow/` | `作品集建站skill/AGENTS.md` |
| onetake 动效 | `onetake动效skill/` | — | `onetake动效skill/AGENTS.md` |
| LibTV 视频参考创作 | `LibTV视频参考skill/` | `~/.qclaw/skills/libtv-video-reference-workflow/` | `LibTV视频参考skill/AGENTS.md` |
| 产品营销文案 | `产品营销文案skill/` | — | `产品营销文案skill/references/selling_point_priority.md`、`产品营销文案skill/references/hook_cta_bank.md` |
