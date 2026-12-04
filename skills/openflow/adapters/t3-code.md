# T3 Code 原生最佳适配指南

> **为什么开流在 T3 Code 上兼容性最好？**
> T3 Code 原生提供了三大编排原语——`orchestrator_capabilities`（实时探测可用供应商与模型）、`delegate_task`（真正的跨供应商/跨模型异步委派与非阻塞唤醒）、以及原生 `worktree` 隔离——让「T1 定调 → T4 并行施工 → T2/T3 跨家族盲审盲验」无需任何外部守护进程即可丝滑闭环。

---

## 一、推荐配置步骤

1. 运行仓库根目录下的一键安装脚本，将 `openflow` 与 `review-teacher` 装入你的统一技能目录（例如 `~/.agents/skills/`）并自动映射给各宿主。
2. 在主会话对 T3 Code 说一句：
   > 「查一下当前 `orchestrator_capabilities`，参照 `models.example.md` 帮我生成一份 `models.local.md`。」
3. 核对生成的 `models.local.md`，确认高价模型默认禁用红线已写入。

---

## 二、T3 Code 专属调用纪律

1. **首次探测即可**：每个线程只在第一次 `delegate_task` 前调用一次 `orchestrator_capabilities`，不要每轮重复探测。
2. **严禁传 `runtimeMode: "approval-required"`**：发起只读「开审 / 开验」委派时，**必须省略 `runtimeMode` 参数**（继承父线程模式），只读约束通过 `role: "review"` 与提示词边界完成。传入 `approval-required` 会让子代理在后台等待人工审批而卡死或无结论空退。
3. **验明正身与线程链接**：派发后核对返回体里的 `providerInstanceId` 与 `model` 是否与目标一致；向用户汇报时贴出子线程的可点击 `link` 与实际执行模型。
4. **每轮新开不复用**：复验禁止对上一轮盲验子线程发消息续聊（`t3_thread_send`），必须新开 `delegate_task`，避免因历史上下文产生“放水”倾向。
5. **非阻塞等待**：派发异步子代理后直接结束本轮或处理主线程可并行事项，等待 T3 系统自动唤醒，**禁止轮询 `task_status` 或 `sleep`**。
6. **高风险隔离用 `worktree`**：仅当 2–4 个子任务需要大改且存在文件/构建干扰风险时，再开启 `isolation: "worktree"`；单仓咬合小活坚持 L0 热上下文直做，避免 `2.61×` 物理税。
