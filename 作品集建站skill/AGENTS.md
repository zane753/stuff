# AGENTS.md

## 作品集建站流程调整与 skill 迭代纪律

本技能在技能栏显示为「**作品集建站**」，用户级安装位置 `~/.workbuddy/skills/作品集建站/`（技能栏扫描此目录），项目级 git 跟踪副本为 `Documents/GitHub/stuff/作品集建站skill/`，两处正文须一致。
qclaw-skill-creator 规范要求技术名 kebab-case，故分发源位于 `~/.qclaw/skills/portfolio-website-workflow/`（由 `init_skill.py` 初始化），可分发包为工作区根目录 `作品集建站.skill`（由 `package_skill.py` 生成并改名）。

**每次流程调整时，都必须调用 skill creator 迭代该 skill；每次迭代 skill 之前，都必须先执行一次 `git commit`；迭代须与 GitHub 仓库 `zane753/stuff` 保持同步。**

具体要求：

1. **触发条件**：网站建站流程、模块划分、提示词骨架、素材命名规范、验收标准或文件边界发生任何调整，必须同步迭代 `SKILL.md` 与 `references/` / `scripts/`。
2. **迭代前必须提交**：修改 skill 文件之前，先执行 `git add -A && git commit -m "迭代作品集建站 skill 前：..."` 固化前态；工作区干净时可用 `git commit --allow-empty` 生成显式快照。
3. **顺序不可颠倒**：`git commit`（前态）→ 用 skill creator 流程迭代 → 同步 `~/.qclaw/skills/portfolio-website-workflow/`、`~/.workbuddy/skills/作品集建站/`、`Documents/GitHub/stuff/作品集建站skill/` 与 `.skill` 分发包 → `git commit` 并 `git push` 到 `zane753/stuff`。禁止跳过提交直接改 skill。
4. **全局纪律**：仓库根目录 `AGENTS.md` 载有适用于所有 skill 的同一纪律；本纪律亦适用于 `AGENTS.md` 自身与 `.workbuddy/memory/MEMORY.md` 的口径变更。
5. **版权边界**：不把来源学习资料的版权声明、课程推广、联系方式或原文提示词副本写入本 skill。

## 操作边界

- 讨论阶段只输出对话，不改动任何文件；只有用户明确要求执行时才动手。
- 不删除、不覆盖用户原始素材；重命名或移动前先说明操作逻辑。
- 需要登录或第三方授权时明确告知用户自行完成。
