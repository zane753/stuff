# AGENTS.md

## 简历流程调整与 skill 迭代纪律

本项目的简历技能在技能栏显示为「**改简历**」，用户级安装位置 `~/.workbuddy/skills/改简历/`（技能栏扫描此目录），项目级 git 跟踪副本为 `.workbuddy/skills/改简历/`，两处内容须一致。
qclaw-skill-creator 规范要求技术名 kebab-case，故分发源位于 `~/.qclaw/skills/resume-writing-workflow/`（由 `init_skill.py` 初始化），可分发包为工作区根目录 `改简历.skill`（由 `package_skill.py` 生成）。

**每次流程调整时，都必须迭代该 skill；每次迭代 skill 之前，都必须先执行一次 `git commit`。**

具体要求：

1. **触发条件**：只要简历写作流程、方法论、判断口径、标签体系、成长拆解维度或文件边界发生任何调整（无论是用户明确提出的新规则，还是讨论中确认的新结论），就必须同步迭代 `.workbuddy/skills/改简历/SKILL.md` 及其 `references/` 下的相关文档。
2. **迭代前必须提交**：在修改 skill 文件之前，先执行 `git add -A && git commit -m "..."` 把调整前的状态固化为一个可回滚节点。提交信息须说明这次调整的内容，例如 `git commit -am "迭代简历 skill 前：执行层六维度口径调整前快照"`。
3. **顺序不可颠倒**：`git commit`（调整前快照）→ 用 qclaw-skill-creator 流程迭代 skill（`init_skill.py` 初始化、`quick_validate.py` 校验、`package_skill.py` 打包 `.skill`）→ 同步 `~/.workbuddy/skills/改简历/`、项目 `.workbuddy/skills/改简历/`、`~/.qclaw/skills/resume-writing-workflow/` 三处副本及 `.workbuddy/memory/MEMORY.md` → 再执行一次 `git commit`（记录迭代结果）。禁止跳过提交直接改 skill。
4. **仓库前提**：若当前目录尚未初始化 git，先 `git init` 并完成首次提交，再执行上述流程。
5. **适用范围**：同一纪律适用于 `AGENTS.md` 本身与 `.workbuddy/memory/MEMORY.md` 中流程口径的变更。

## 简历操作边界

- 讨论阶段只输出对话，不改动任何文件；只有用户明确要求"放桌面 / 改文档 / 落盘"时才动手。
- `桌面/调研参考简历/电商跨境线.docx` 严禁修改。
- 每次改简历前先读 `.workbuddy/skills/改简历/SKILL.md` 与 `references/pitfalls.md`。
