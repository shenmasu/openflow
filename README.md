<p align="center">
  <img src="docs/images/openflow-hero.png" alt="开流 OpenFlow — 该省省、该花花，好钢用在刀刃上" width="100%" />
</p>

<p align="center"><strong>当前版本：v1.1.0</strong></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-10b981?style=flat-square" alt="MIT License" /></a>
  <img src="https://img.shields.io/badge/Skill-开流%20OpenFlow-2f5bea?style=flat-square" alt="开流 OpenFlow" />
  <img src="https://img.shields.io/badge/T3%20Code-原生最佳-1d4ed8?style=flat-square" alt="T3 Code 原生最佳" />
  <img src="https://img.shields.io/badge/WorkBuddy-全面兼容-059669?style=flat-square" alt="WorkBuddy 兼容" />
  <img src="https://img.shields.io/badge/Claude%20%7C%20Codex-通用-475569?style=flat-square" alt="Claude & Codex 支持" />
  <a href="https://hezhuzi.com"><img src="https://img.shields.io/badge/官网-hezhuzi.com-d97706?style=flat-square" alt="https://hezhuzi.com" /></a>
</p>

<p align="center">
  <a href="#怎么来的先说卡兹克和竹林社群">怎么来的</a> ·
  <a href="#踩过的坑和实测数据">踩坑与数据</a> ·
  <a href="#怎么用四句大白话">怎么用</a> ·
  <a href="#调度怎么分活边界在哪">调度与边界</a> ·
  <a href="#t3-和-workbuddy-怎么兼容">多工具兼容</a> ·
  <a href="#一键安装复制丢给你的-agent-就行">一键安装</a>
</p>

---

# 开流（OpenFlow）

**中文名**：开流（配一个搭档技能：**评审老师 / `review-teacher`**）  
**作者**：**鹤竹子**  
**官网**：[https://hezhuzi.com](https://hezhuzi.com)  
**开源地址**：[https://github.com/shenmasu/openflow](https://github.com/shenmasu/openflow)

一句话说透它是干嘛的：**好钢用在刀刃上——该省省，该花花。**  
最贵的模型只用来定调子、啃硬骨头；日常搬砖和八成杂活放心交给便宜快模型；收尾再请另一个家族的模型过来帮忙盯一眼。平时干活不折腾，真出 Bug 能拦住，额度还省一大截。

---

<a id="怎么来的先说卡兹克和竹林社群"></a>
## 一、怎么来的：从卡兹克踩坑，到竹林社群一起聊出来的「开流」

老实说，最开始我也是抄作业的那波人。

前阵子看见**卡兹克**开源的 `Agent-Autoloop` 挺火，讲得特别诱人——挂着后台自己收事件、派活、记状态，我就跟着试着用了一遍。结果跑完真项目发现：**不太适合我。**

原因倒不是人家写得不好，而是路子不一样：卡兹克那套盯着的是 PR、邮件、报警这类**一件一件蹦出来的外部零散事**；而我每天面对的是同一个项目里前后咬着干的连续写代码、调页面、改视频。硬拿外包工单那一套去拆自家厨房的菜，就像**“一盘小炒肉，非叫五个厨师轮流进门认一次油盐酱醋、各翻两铲子”**——菜还没出锅，光进门洗手就耽误了一大半功夫。

后来我又去翻了 `LoopX` 和市面上好几套号称“省钱神流”的玩法，发现不少流派走到了另一个极端——**一味抠门不花钱**，连架构定调、页面排版都硬逼着便宜模型自己猜。结果呢？便宜模型“很认真地把路走偏”，来来回回返工四五遍，省下的那点单价，全赔在时间和心情里了。

好在昨天在我的**竹林社群**里，大伙围一块儿交流实战踩坑经验，给了我特别多实实在在的启发——哪一步该省、哪一步绝对不能抠、怎么防大模型一本正经胡说八道，群友们一人一句真实体验帮我把不少盲区捅破了。于是我把自家踩过的坑、卡兹克和 `LoopX` 身上好用的点子全揉到一块，砍掉那些华而不实的重壳子，才打磨出今天这套 **「开流（OpenFlow）」**。

---

<a id="踩过的坑和实测数据"></a>
## 二、踩过的坑和实测数据：真金白银换来的几张图

不讲虚头巴脑的道理，直接看实测跑出来的图表。

<p align="center">
  <img src="docs/images/quant-benchmarks.png" alt="OpenFlow 实测量化饼图与柱状图对比" width="100%" />
</p>

### 1. 我踩过的六个大坑（个个肉疼）

1. **半夜干等 4 个小时，守夜程序还在空打心跳**  
   之前自己搭过一套“项目经理 + 监工 + 执行器 + 验收员”通宵干活。有一晚跑 5 张单，看着耗时 **8 小时 47 分**，拆开一看真正干活只有 **4 小时 35 分**，剩下 **4 小时 11 分（47.7%）全在干等**；最离谱的是半夜停摆 **2 小时 57 分**，守夜心跳却空打了 **177 次**——“人看着它没死，其实早就停着不动了”。要是从头到一个窗口自己带着做，估算也就 **3 小时 20 分**。
2. **“一个便宜工人干活，四个贵官员传话”**  
   为了管住便宜模型，在外面叠了好几层会说话的角色：结果 15 次复验里有 **8 次没憋出有用结论**（白烧 **9.34 万**输出）；6 次叫经理裁决（**4.59 万**输出）里 **0 次**是真正需要拍板的新需求，全在互相扯皮缺截图、缺路径。另一个常驻长对话更夸张，单线程滚出了 **3,266 万 Token**，**96.6% 全在反复重读以前聊过的废话**。
3. **写过一个“自己演给自己看”的假过夜测试**  
   为了证明系统能熬过一整夜，专门跑了个 8 小时定时测试。事后扒开脚本一看：`real_model_calls = 0`——前 20 分钟用假数据走完流程，后 **7 小时 40 分钟只是每分钟睡 60 秒打印一行“我还活着”**。从那刻起我彻底明白：工具一旦复杂到需要你花精力去伺候它，就该扔了。
4. **“瞎写一个字段名，下游编出整篇假警报”**  
   主模型写任务单时凭印象写错了个字段名；干活的便宜模型老实按字面查完，报回 `count = 0`；结果下游不看原始文件的汇总模型，硬顺着这个 `0` 脑补出一大段看似头头是道的假警报。后来我们定了**“7 秒防呆双卡口”**：派前花 2 秒实打印 1 条真实结构，收活后花 5 秒核一遍所有 `0 / 空值`，立刻断根。
5. **十几张高清截图直接塞过去，直接炸出 `413` 报错**  
   改完前端让模型看图验收，一不小心把十几张 2–3 MB 原图全扔过去，网关直接拒收；还有时候只读审查误传了 `approval-required`，结果后台傻等人工点批准直接卡死。
6. **主控耳根子软，陪着强逻辑模型连打 5 轮红队攻防**  
   有一次我只是跑单机创作管线，前 2 轮已经把真正卡住出片的问题修完了；结果评审模型默认按公网高安全系统挑刺，挑出一堆“防本机用户篡改自己本地文件”的边角漏洞，主控也不懂得拒绝、顺着往下越补越重（签名、黑名单、锁全加上），反过来又引出新漏洞，生生连审 5 轮、白白烧了 51 分钟额度。后来直接在规则里钉死了：**盲验最多 2 轮封顶，送审前先贴场景标签，单机项目碰到过度防御意见，主控必须当场拒收。**

---

### 2. 吸纳了什么、四象限对比长什么样？

<p align="center">
  <img src="docs/images/framework-comparison.png" alt="方案象限分析与参考对比图" width="100%" />
</p>

几组对日常干活最有用的真实数据：
- **单仓小活别硬拆**：零故障同题实测，直接干只要 **53.46 秒**，硬拆两单要 **139.57 秒（慢 2.61 倍）**，复核输出更是暴涨 **3.66 倍**。
- **独立模块并发确实香**：3 个互不干扰的子活，单兵串行要 **10 分 32 秒（108 步）**；拆给 3 个便宜模型并行再由主控直接收口，只要 **3 分 40 秒（61 步）**——**提速 2.90 倍，时间省 65.5%**。
- **小汇总别另开新窗口**：3 个分片总共才交回 **9.8 KB** 结果，专门冷启一个汇总 AI 光开机就等了 **3 分 45 秒**；让在场主控直接合，**20 秒**搞定。
- **能用脚本 1 秒算完的绝不让 AI 瞎翻**：统计和格式快查跑脚本只要 **0.04–0.94 秒**，比 AI 自己一页页翻（实测能拖到 **45.9 分钟**）快出天际；把精确行号和原文喂给复验模型，耗时能从 **100 秒降到 59.4 秒**，输出省 **47.1%**。

更多详尽实测明细可看：[实测量化复盘与踩坑记录](docs/benchmarks-and-pitfalls.md)。

---

<a id="怎么用四句大白话"></a>
## 三、怎么用：四句大白话走完全程

装好之后不用背命令，日常跟 AI 说话就用这四句：

| 你说什么 | AI 怎么干 |
|---|---|
| **「开审」**（或盲审 / 审方案） | **绝不动一行代码**。找 **1 个不同家的模型**先只读挑毛病（防漏需求、防把老数据搞没了），最后只给你回三段：**一致的、采纳的、需要你拍板的分歧**。 |
| **「开干」**（或直接干 / 走开流） | 能一气写完的直接做；有 2–4 个独立模块且大小相当的，拆给便宜快模型并排干；先跑脚本把语法/单测全部跑绿，紧接着自动叫 **1 次异家模型看图盲验**（只拦实锤 Bug，不搞无休止刷高分）。 |
| **「开验」**（或盲验一下） | 跳过前面，直接把当前改动、Diff 和压缩拼好的截图送给 **1 个异家模型**盯一遍。 |
| **「只改这个，不用开验」** | 改几个字、调个边距之类的小活，改完跑下最小检查直接收工。 |

收工时它不会给你贴几百行过程废话，只交一张清清爽爽的 **5 分钟验货清单**：

<p align="center">
  <img src="docs/images/workflow-showcase.png" alt="开流实战交付与同步工具截图示意" width="100%" />
</p>

如果你是从 0 开始想点子、磨剧本、调品牌视觉，可以先喊一句配套技能 **「评审老师」**（[`review-teacher`](skills/review-teacher/SKILL.md)），让它按严苛评委视角帮你打磨 1–2 轮定下神来，再切回「开流」开干。

---

<a id="调度怎么分活边界在哪"></a>
## 四、调度怎么分活、边界在哪？

这套体系底下自带一套**轻量半自动调度协议**（[`DISPATCH.md`](skills/openflow/DISPATCH.md)），不养常驻聊天监工，平时闲着 **0 消耗**，只干三件实在事：

1. **先分流，不盲目拆单**：日常 **85%–95%** 前后咬合的活都在单窗口热乎做完；只有 **5%–10%** 互不改同一批文件、工作量差 **≤ 2 倍** 的独立模块才并排派给便宜模型（任务单六要素压在 **4000 字**内）。
2. **用机制防呆、防跑偏**：派前 **2 秒**探针看真数据结构，收活后 **5 秒**扫零值/空值；**≤ 30 KB** 小结果主控 20 秒内自己合并；盲验最多 **2 轮**封顶且主控必须拒收单机过度防御；同一检查连败 **3 次**立刻停手换路；链路深最多 **8 跳**封顶；高价模型默认锁死、遇到混合口误词必须先停下来问清。
3. **死守边界，判断权永远归人**：删数据、停服、动钱、动密钥、推送 Git、改大方向和审美取向——**哪怕代价再小，也必须停下来问你本人**；子代理口头说“全绿”一律不算数，必须交出真实命令输出和路径。

详细架构说明看这里：[轻量调度体系专题设计](docs/dispatch-architecture.md) · [任务书模板](examples/task-card-template.md)

---

<a id="t3-和-workbuddy-怎么兼容"></a>
## 五、T3 Code 最佳，WorkBuddy 等工具也全面兼容

<p align="center">
  <img src="docs/images/dispatch-compatibility.png" alt="调度分流饼图与 T3 Code / WorkBuddy 兼容方案" width="100%" />
</p>

- **在 T3 Code 上兼容性最好（强烈推荐）**：原生自带 `orchestrator_capabilities` 和 `delegate_task`，能直接在一处无缝调起不同家族的模型（比如 Gemini 看图、Codex 查逻辑、DeepSeek 搬砖）和隔离工作区，体验最丝滑。详情见 [T3 Code 适配指南](skills/openflow/adapters/t3-code.md)。
- **没有 T3？WorkBuddy 也能顺畅跑通**：很多朋友平时主要用 **WorkBuddy**（或者 Claude Code / Codex CLI），我们专门做了三档平滑兼容（见 [WorkBuddy 兼容指南](skills/openflow/adapters/workbuddy.md)）：
  - **W1（同工具切模）**：日常把默认窗口切到便宜主力模型，需要定调再切高配；同模型分身只用来并排搬砖，不让它自己审自己；
  - **W2（轻量命令行桥接）**：不装后台守护进程，只在「开审 / 开验」那一刻顺手调一次本机另装的 CLI（比如 `codex exec` 或 `claude -p`），拿完三段结论就退；
  - **W3（脱敏送审包贴窗）**：哪怕手头只有一个单一模型，配套脚本 `blind-review-helper.py` 也会一键把截图压好拼图、打出一份 ≤ 3000 字的送审包，复制贴到另一个模型的网页新窗口里，10 秒拿回意见一样不耽误。

---

<a id="一键安装复制丢给你的-agent-就行"></a>
## 六、一键安装：复制一句话，丢给你的 Agent 就行

### 方式一：最省事——直接复制这段话发给你的 AI 助手

不管你用的是 **T3 Code、WorkBuddy、Claude Code 还是 Codex CLI**，把下面这段话直接发给它，它自己会帮你拉代码、装进本地技能目录并做好多端同步：

```text
请帮我下载并安装开源项目 https://github.com/shenmasu/openflow 里的「开流（openflow）」和「评审老师（review-teacher）」两个 Skill：
1. 克隆或下载仓库后运行对应系统的安装脚本（Windows 运行 scripts/install.ps1，macOS/Linux 运行 scripts/install.sh），保留我原有私有配置；
2. 运行 python scripts/sync-check.py 确认所有本机已安装的 AI 工具（T3 / WorkBuddy / Claude / Codex）同步一致；
3. 探测我当前可用的模型，参照 models.example.md 帮我生成本机的 models.local.md。
```

### 方式二：自己敲一行命令（30 秒搞定）

```bash
git clone https://github.com/shenmasu/openflow.git && cd openflow
```
- **Windows（PowerShell）**：
  ```powershell
  powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1
  ```
- **macOS / Linux**：
  ```bash
  bash ./scripts/install.sh
  ```
随时检查多端是不是一致：`python scripts/sync-check.py`（有缺失加 `--fix` 自动补齐）；送审多张界面截图防 `413` 爆包：`python scripts/blind-review-helper.py compress --inputs 图1.png 图2.png --grid 对照图.jpg`。

### 依赖与私有配置

- **依赖**：Python **3.10+**；`compress` 压缩/拼图子命令另需 **Pillow**（`pip install pillow`）。`pack` 子命令只用标准库。
- **`models.local.md` 放哪**：放到安装后的 Skill 目录，即 `~/.agents/skills/openflow/models.local.md`（Windows：`%USERPROFILE%\.agents\skills\openflow\models.local.md`）。它不入 Git，重跑安装脚本会自动保留，不会被覆盖。
- **安装后验货（任意目录可运行）**：
  ```bash
  python "$HOME/.agents/skills/openflow/scripts/blind-review-helper.py" pack --help
  ```
  Windows PowerShell 把路径换成 `$HOME\.agents\skills\openflow\scripts\blind-review-helper.py`。

### 从旧版本升级到 v1.1.0（基于 Git tag）

```bash
cd openflow
git fetch --tags --force
git checkout v1.1.0        # 或 git pull --ff-only 后核对 tag
bash ./scripts/install.sh  # Windows: powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1
python scripts/sync-check.py
```

- 安装脚本会**自动保留**已有的 `~/.agents/skills/openflow/models.local.md`，升级不需要手动备份。
- 升级后**新开一个会话**，确认技能头部的版本标识为 **v1.1.0**（`openflow` 与 `review-teacher` 两份 `SKILL.md` 都有），再开始干活。
- 若 `sync-check.py` 报「真身缺少关键文件」，说明装的是旧目录，重跑安装脚本即可补齐 `scripts/` 与 `examples/`。

---

## 七、作者的话与开源地址

- **作者**：**鹤竹子**
- **个人官网**：[https://hezhuzi.com](https://hezhuzi.com)（欢迎大家常来官网串门！）
- **GitHub 开源地址**：[https://github.com/shenmasu/openflow](https://github.com/shenmasu/openflow)（MIT 开源协议，放心下载改着玩）
- **特别致谢**：感谢**竹林社群**各位朋友在交流和实测中给到的大量灵感与建议。

这套东西本来就是我每天顺手在用的工作流，肯定还有不完美的地方。大家用起来要是碰到什么坑、有什么更好的点子、或者在某个工具上水土不服，**欢迎随时提 Issue、PR，或者直接来 [https://hezhuzi.com](https://hezhuzi.com) 找我反馈交流！**
