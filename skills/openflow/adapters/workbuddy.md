# WorkBuddy 深度兼容指南（无 T3 环境全功能运行方案）

很多朋友日常使用的是 **WorkBuddy**（或没有接入 T3 Code 的多模型编排层），这并不妨碍你完整享受「开流（OpenFlow）」与「轻量调度体系」带来的省额度、提速与质量守门收益。

WorkBuddy 原生支持标准的 `SKILL.md` 目录发现（默认位于 `~/.workbuddy/skills/`，Windows 下为 `%USERPROFILE%\.workbuddy\skills\`）。我们的核心思路是：**保留 100% 相同的口令、三道门禁、双向换挡与 7 秒双闸门，仅在“如何叫出另一个模型”这一步提供三级平滑适配（W1 → W2 → W3）。**

---

## 一、WorkBuddy 下的三级调度适配策略

当你喊出 **「开审」** 或 **「开验」** 时，WorkBuddy 内的主 Agent 按以下优先级自动选择执行路径：

### Mode W1 · 同宿主内置多模型 / 子任务分身（零外部依赖，最省事）
- **适用条件**：你的 WorkBuddy 已配置多个模型渠道（例如同时挂了 DeepSeek、GLM、Gemini 或 GPT 等），且当前版本支持子任务/切换模型。
- **必须先核实（不能假设）**：发起「开审 / 开验」前，实测该子任务是否真能**独立切换模型家族**（而不是只继承父会话模型）；能切换时，要求子任务回报**实际执行的模型名与渠道**，并与目标核对。若只能继承同一模型，W1 只能用于并行施工，**不得冒充跨家族评审**，改用 W2 或 W3。
- **怎么跑**：
  1. **日常施工切便宜主力**：在 WorkBuddy 中平时把默认对话模型切到 **T4（如 DeepSeek / GLM）**，只有需要 0→1 定调、复杂前端原型或架构救火时再临时切到高配 **T1**。
  2. **双向换挡靠人机配合**：一旦 T1 定完四样底子，Agent 会主动提醒你：“底子已齐，请把右上角模型切到 T4 开干”；遇到大改或连返 2 轮不对味，Agent 会停手提醒切回 T1。
  3. **同宿主分身注意**：如果 WorkBuddy 当前子任务只能继承**同一个模型**，它只可用于 **L1 并行施工（切分杂活）**，**不得**冒充「跨家族盲审/盲验」（必须继续走 W2 或 W3）。

### Mode W2 · 本机轻量 CLI 一次性盲审桥（真·跨家族，零常驻进程）
- **适用条件**：本机装有任意另一个家族的命令行工具（例如 `codex exec`、`claude -p`、`gemini` CLI，或任何配置了环境变量的轻量评审脚本）。
- **核心思路**：吸取我们之前重型派活翻车的教训——**绝不在 WorkBuddy 外面再养一套常驻守护进程或值班室**！仅在需要「开审」或「开验」的那一刻，由 WorkBuddy 调一次一次性只读 CLI 命令，拿完 3 段式报告立刻退出，平时 **0 消耗、0 进程**。
- **典型调用方式**（先用配套脚本打包喂料，再一次性只读调用；脚本路径按安装后的 Skill 目录）：
  ```bash
  # 第 1 步：打包 Diff 与文件清单（≤ 3000 字符，自动脱敏）
  python "$HOME/.agents/skills/openflow/scripts/blind-review-helper.py" \
    pack --stage verify --scope local --files src/a.ts src/b.css \
    --git-diff --output .openflow-review.md

  # 视觉场景：先把截图压到长边 ≤ 1280 并拼图（超过 4 张自动分批 grid-1/grid-2）
  python "$HOME/.agents/skills/openflow/scripts/blind-review-helper.py" \
    compress --inputs shots/*.png --grid shots/grid.jpg
  ```

  **Windows PowerShell 5.1**（不支持 `<` 重定向、不自动展开通配符，且管道默认 ASCII 会乱码中文，须按下面写法）：
  ```powershell
  python "$HOME\.agents\skills\openflow\scripts\blind-review-helper.py" pack --stage verify --scope local --files src/a.ts --git-diff --output .openflow-review.md
  $shots = Get-ChildItem shots\*.png | ForEach-Object FullName
  python "$HOME\.agents\skills\openflow\scripts\blind-review-helper.py" compress --inputs $shots --grid shots\grid.jpg

  $OutputEncoding = [Text.Encoding]::UTF8
  Get-Content -Raw -Encoding UTF8 .openflow-review.md | codex exec --sandbox read-only -
  # 视觉场景附带压缩图（超过 4 张时会分批生成 shots\grid-1.jpg 等）
  Get-Content -Raw -Encoding UTF8 .openflow-review.md | codex exec --sandbox read-only --image shots\grid.jpg -
  ```

  **macOS / Linux Bash**：
  ```bash
  python "$HOME/.agents/skills/openflow/scripts/blind-review-helper.py" pack --stage verify --scope local --files src/a.ts --git-diff --output .openflow-review.md
  codex exec --sandbox read-only - < .openflow-review.md
  # 视觉场景附带压缩图
  codex exec --sandbox read-only --image shots/grid.jpg - < .openflow-review.md
  ```

  视觉场景的送审包要**附带压缩图**（`shots/grid.jpg` 或分批的 `grid-1.jpg` / `grid-2.jpg`），不能只发文字。
- **安全与边界**：CLI 密钥走你本机原有的工具登录态或环境变量，**本仓库脚本绝不触碰、不存储、不打印任何密钥**。

### Mode W3 · 脱敏送审包手工贴窗兜底（零工具门槛，100% 通用）
- **适用条件**：你的 WorkBuddy 只连了单一模型，本机也没有装其他 CLI 工具。
- **怎么跑**：
  1. 你对 WorkBuddy 说「开审」或「开验」；
  2. Agent 不会自审放水，而是调用 Skill 目录内的 `scripts/blind-review-helper.py`（或按 `examples/review-packet-example.md` 模板）生成一份 **≤ 3000 字符的「跨家族脱敏送审包」**（如果改了界面，脚本会把多张截屏压缩并按每批最多 4 张拼成 `grid-1.jpg` / `grid-2.jpg`）；
  3. **新开异家模型窗口**（如 Gemini / GPT / Claude 网页版，必须是不同家族的新会话）→ **贴入脱敏包正文 + 上传压缩图** → 等对方回裁决（`PASS` 或阻断清单）；
  4. **把裁决原样贴回 WorkBuddy**，Agent 据此修完实证阻断问题、复跑测试全绿；若第 2 轮仍有阻断，停止自动复验并交用户裁决，然后交出「5 分钟人工验货清单」。
  5. 模板见 Skill 内的 `examples/review-packet-example.md`（安装后为 `~/.agents/skills/openflow/examples/review-packet-example.md`）。

---

## 二、WorkBuddy 下踩过的坑与避坑清单（实测总结）

1. **防大包断流拒收（`~2.4 MB` 警戒线）**：在实测多轮长对话时，曾遇到过整包重发超过 `~2.4 MB` 被上游直接返回 `400 Invalid request parameters` 拒收的问题。因此 WorkBuddy 下更要坚持 **L0 短回合 + 单阶段及时总结开新窗**，以及**看图前必用脚本等比压缩至长边 ≤ 1280**。
2. **禁止让同一模型“左右互搏”**：在 WorkBuddy 里如果只有一个模型可用，开个新窗口让同一个模型“换个人设复查”也比同窗口自审好，但**依然存在同源盲区**——强烈建议优先用 W2 或 W3 真正换一个不同模型家族过一遍眼。
3. **脚本路径与编码习惯（Windows）**：如果在 Windows 下用 WorkBuddy 跑 Python 校验脚本，建议统一加上 `-X utf8 -B`（如 `python -X utf8 -B scripts/sync-check.py`），避免中文文件名或终端编码报错。
4. **不要在 WorkBuddy 内部模拟“值班室循环”**：WorkBuddy 适合在你在场时按「开审 → 开干 → 开验」推进日常 85%–95% 的开发与创作任务；千万不要用聊天窗口挂死循环轮询等外部状态。

---

## 三、在 WorkBuddy 中安装与验证

在项目根目录运行安装脚本后，检查 `~/.workbuddy/skills/openflow/SKILL.md` 与 `DISPATCH.md` 是否已就位（Windows 用户可通过 `python scripts/sync-check.py` 一键验证多宿主同步状态）。

安装完成后，在 WorkBuddy 对话框直接输入：
> **「走开流，先开审：我想把登录页改造成深浅双主题并适配手机端，先出方案别写代码。」**
即可立刻体验完整流程。
