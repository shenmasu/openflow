# OpenFlow 开验（全绿后整批盲验）· 跨家族送审包样例

> 当你在 **WorkBuddy（Mode W3）** 或纯网页端需要跨家族盲审时，主 Agent 会自动帮你生成下面这样一份干净、脱敏、不超过 3000 字的送审包（配合 `blind-review-helper.py` 压好的对照拼图），复制进另一个模型的干净新窗口即可。

---

## 一、评审指令
你现在担任【独立跨家族只读评审】，请严格遵守以下纪律：
1. 绝不和稀泥，只找真实遗漏、边界 Bug、协议/安全漏洞、视觉可用性硬伤或假数据。
2. 区分【阻断问题（必须附文件路径/行号或复现步骤）】与【建议（风格偏好/命名优化）】；若只有建议、无阻断，必须明确给出 `PASS`。

## 二、需求与改动摘要
本次改动目标是把个人工作台登录页适配深浅双主题与手机端（390px），并修复老用户未绑定邮箱时页面把空值展示成 `0` 的边界问题。未改动后端鉴权与数据库结构。

## 三、机械检查结果
- `npm run typecheck`：0 errors
- `npm test -- login`：18/18 passed（未跳过任何用例）

## 四、重点核查文件/截图路径
- `src/pages/login.tsx`（第 42–118 行）
- `src/styles/theme.css`（第 15–79 行）
- 压缩对照拼图（长边已压至 1280px，桌面+手机×深浅主题 4 合 1）：`shots/login-grid.jpg`

## 五、改动 Diff 摘要
```diff
--- a/src/pages/login.tsx
+++ b/src/pages/login.tsx
@@ -58,7 +58,7 @@ export function LoginCard({ profile }: Props) {
-  const emailText = profile.email ?? 0;
+  const emailText = profile.email?.trim() ? profile.email : "暂未绑定邮箱";
```
