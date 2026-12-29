# AGENTS.md

## LibTV 视频参考创作流程调整与 skill 迭代纪律

本项目的 LibTV 视频参考创作技能在技能栏显示为「**LibTV 视频参考创作**」，用户级安装位置 `~/.workbuddy/skills/LibTV视频参考创作/`，仓库跟踪副本为 `LibTV视频参考skill/`，两处正文须一致；qclaw-skill-creator 规范要求技术名 kebab-case，故分发源位于 `~/.qclaw/skills/libtv-video-reference-workflow/`，可分发包为仓库根目录 `libtv-video-reference-workflow.skill`。

**每次流程调整时，都必须迭代该 skill；每次迭代 skill 之前，都必须先执行一次 `git commit`。**

具体要求：

1. **触发条件**：只要 LibTV 参考流程、方法选择口径、素材职责划分、提示词骨架、验收标准或文件边界发生调整（无论用户明确提出还是讨论确认），就必须迭代 `SKILL.md` 及其 `references/` / `scripts/`。
2. **迭代前必须提交**：在修改 skill 文件之前，先执行 `git add -A && git commit -m "..."` 把调整前状态固化为可回滚节点；若工作区干净，执行 `git commit --allow-empty -m "迭代前快照：..."`。
3. **顺序不可颠倒**：`git commit`（调整前快照）→ 用 skill creator 流程迭代（`init_skill.py`、`quick_validate.py`、`package_skill.py`）→ 同步用户级安装目录、qclaw 分发源、仓库副本与 `.skill` 包 → 再执行 `git commit` + `git push` 到 `zane753/stuff`。禁止跳过提交直接改 skill。
4. **来源与版权边界**：本 skill 只写原创方法论与参数化操作规范，不复制外部课程资料的版权声明、推广段落、联系方式或原文提示词全文。
5. **适用范围**：同一纪律适用于 `AGENTS.md` 自身与 `.workbuddy/memory/MEMORY.md` 中本流程口径的变更。
