# AGENTS.md

## onetake skill 迭代纪律（强制）

- 本目录对应技能栏中的 **onetake**，本地安装位置 `~/.workbuddy/skills/onetake`，远端跟踪位置为 `zane753/stuff` 仓库的 `onetake动效skill/` 目录（`main` 分支）。
- **每次流程调整时，必须调用 `skill creator`（`skill-creator`）迭代对应 skill**，将调整固化回 skill 本身，不得只修改临时脚本或绕过 skill 流程。
- **每次迭代前，必须先执行一次 `git-commit`**，把当前状态保存为可回退的基线；未完成提交不得开始修改 skill。
- 顺序不可颠倒：`git commit`（调整前快照）→ 调用 `skill creator` 迭代 skill → 运行校验 → `git commit`（记录迭代结果）→ 同步到本目录并推送到 `zane753/stuff` 的 `onetake动效skill/`。

## 本分支的定制口径

- `SKILL.md` 从「什么时候用这个 skill，什么时候不用」开始，前置铺垫已删除（YAML frontmatter 为 WorkBuddy 识别必需，保留）。
- 概念规则（§2 硬规则）：一条片子**至少随机组合 3 种不同的核心画面创意**，用带种子的 PRNG 排定段落顺序，相邻段落不得连续使用同一概念；概念切换仍需由同一个屏幕对象承接。
- 概念池中的「一整块连续表面」「一套文字系统」条目过简，待实际用到时再按 §2 要求补全。
