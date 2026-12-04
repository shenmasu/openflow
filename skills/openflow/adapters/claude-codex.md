# Claude Code / Codex CLI / Antigravity 适配指南

无论你习惯在终端里用 **Claude Code**、**Codex CLI**，还是使用 **Antigravity / Cursor / Windsurf** 等通用环境，都可以共用同一份 `SKILL.md` 与 `DISPATCH.md` 真身，并通过 `sync-check.py` 保持多端一字不差。

---

## 一、Claude Code 适配要点

- **安装位置**：`~/.claude/skills/openflow/` 与 `~/.claude/skills/review-teacher/`
- **天生定位**：Claude 属于 **T1（顶层定调档）**，审美与框架能力极强，但额度通常最宝贵。
- **最省钱用法**：
  1. 用 Claude 聊清需求、定死视觉原型（HTML / 关键静帧）、写出验收命令与任务书六要素；
  2. 一旦底子定死，立刻按「高档 → 降档」雷达停手，**把剩下的批量编写、数据清洗、跑脚本交棒给 Codex CLI（搭配 DeepSeek / GLM 等 T4 便宜主力）或 WorkBuddy**；
  3. 若在 Claude Code 内需要并行处理 2–4 个独立调研/子模块，可使用原生 `Agent` 工具，但注意**不要用最贵主模型批量写低难度体力活**；
  4. 跨家族盲审/盲验可通过 `codex exec --sandbox read-only` 一次性调用，或由 `blind-review-helper.py` 生成脱敏送审包。

---

## 二、Codex CLI 适配要点

- **安装位置**：`~/.codex/skills/openflow/` 与 `~/.codex/skills/review-teacher/`
- **天生定位**：按你配置的模型不同，通常担任 **T3（硬逻辑 / 代码审查）** 或 **T4（高性价比批量施工主力）**。
- **并发与隔离**：
  - 同家族并行任务可用原生 `spawn_agent` 并行执行（工作量尽量切均 ≤ 2×，互不改同一文件）；
  - 当需要跨家族（如视觉看图盲验）时，通过轻量脚本调用视觉强模型（如 Gemini）或生成压缩拼图走 W3 贴窗盲验。

---

## 三、多宿主共享同一份真身（推荐做法）

如果你电脑上同时装了 **T3 Code、WorkBuddy、Claude Code、Codex CLI** 多个工具，千万不要复制 4 份 `SKILL.md` 到处改，否则过两天就会版本分裂。

推荐做法（仓库内置一键脚本已帮你自动化）：
1. 把 `~/.agents/skills/` 作为**唯一真身目录**；
2. 其他工具的技能目录（`~/.claude/skills/`、`~/.codex/skills/`、`~/.workbuddy/skills/`）全部通过 **目录联接（Windows Junction / macOS & Linux Symlink）** 指过去；
3. 每次微调规则后跑一次 `python scripts/sync-check.py --fix`，确认所有宿主的校验哈希完全一致。
