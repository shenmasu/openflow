# -*- coding: utf-8 -*-
"""
blind-review-helper.py — 开流（OpenFlow）轻量跨家族送审辅助工具

功能（零外部模型 API 调用、零密钥读取）：
1. compress: 将多张高清截图按长边 <= 1280 等比压缩为轻量 JPG/PNG，
             可选自动拼成“对照网格图”，防止触发网关 413 Payload Too Large。
2. pack:     生成标准化 ≤ 3000 字的跨家族「开审 / 开验」脱敏送审包，
             供 WorkBuddy (Mode W2/W3)、Codex CLI 或手工贴窗盲审使用。

用法示例：
    python scripts/blind-review-helper.py compress --inputs shot1.png shot2.png --grid out/grid.jpg
    python scripts/blind-review-helper.py pack --stage verify --summary "深浅主题与手机端改版" --diff-cmd --output .openflow-review.md
"""
import argparse
import math
import os
import subprocess
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def compress_images(inputs: list[str], out_dir: str, max_edge: int, grid_path: str | None) -> int:
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        print("缺少 Pillow 库，请先安装：pip install pillow", file=sys.stderr)
        return 1

    os.makedirs(out_dir, exist_ok=True)
    processed = []

    for idx, src in enumerate(inputs, 1):
        if not os.path.isfile(src):
            print(f"[跳过] 文件不存在：{src}", file=sys.stderr)
            continue
        with Image.open(src) as img:
            rgb = img.convert("RGB")
            w, h = rgb.size
            scale = min(1.0, max_edge / max(w, h))
            new_size = (max(1, int(w * scale)), max(1, int(h * scale)))
            resized = rgb.resize(new_size, Image.Resampling.LANCZOS) if scale < 1.0 else rgb

            base = os.path.splitext(os.path.basename(src))[0]
            out_path = os.path.join(out_dir, f"{idx:02d}-{base}.jpg")
            resized.save(out_path, format="JPEG", quality=86, optimize=True)
            size_kb = os.path.getsize(out_path) / 1024
            print(f"[压缩] {src} ({w}x{h}) -> {out_path} ({new_size[0]}x{new_size[1]}, {size_kb:.1f} KB)")
            processed.append((os.path.basename(src), resized.copy()))

    if grid_path and processed:
        cols = 2 if len(processed) > 1 else 1
        rows = math.ceil(len(processed) / cols)
        cell_w = min(960, max(im.width for _, im in processed))
        cell_h = min(640, max(im.height for _, im in processed))
        pad = 20
        header = 34
        canvas_w = cols * cell_w + (cols + 1) * pad
        canvas_h = rows * (cell_h + header) + (rows + 1) * pad
        canvas = Image.new("RGB", (canvas_w, canvas_h), (245, 246, 248))
        draw = ImageDraw.Draw(canvas)

        for i, (label, im) in enumerate(processed):
            r, c = divmod(i, cols)
            x0 = pad + c * (cell_w + pad)
            y0 = pad + r * (cell_h + header + pad)
            draw.text((x0, y0 + 6), f"#{i + 1} {label}", fill=(30, 36, 48))
            thumb = im.copy()
            thumb.thumbnail((cell_w, cell_h), Image.Resampling.LANCZOS)
            canvas.paste(thumb, (x0, y0 + header))

        os.makedirs(os.path.dirname(os.path.abspath(grid_path)), exist_ok=True)
        canvas.save(grid_path, format="JPEG", quality=86, optimize=True)
        print(f"[拼图] 已生成对照图：{grid_path} ({os.path.getsize(grid_path) / 1024:.1f} KB)")

    return 0


def run_git_diff(max_chars: int = 4500) -> str:
    try:
        stat = subprocess.run(
            ["git", "diff", "--stat"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        diff = subprocess.run(
            ["git", "diff", "--unified=3"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        text = (stat.stdout or "").strip() + "\n\n" + (diff.stdout or "").strip()
        if len(text) > max_chars:
            return text[:max_chars] + "\n\n... [Diff 已截断，请重点核对关键文件与行号] ..."
        return text.strip() or "(当前工作区无未提交 git diff)"
    except Exception as exc:
        return f"(无法读取 git diff: {exc})"


def pack_review(stage: str, scope: str, summary: str, checks: str, files: list[str], use_git_diff: bool, output: str) -> int:
    stage_title = "开审（方案盲审）" if stage == "plan" else "开验（全绿后整批盲验）"
    scope_note = (
        "0. 场景定性（单机工具/创作管线）：**不防本机用户自篡改、不要求签名/加密/并发锁**；只查主流程跑不通、0/null 丢数据、真实报错与视觉硬伤，**严禁要求新增重型防御代码**。\n"
        if scope == "local"
        else
        "0. 场景定性（公网/登录支付/存量迁移）：请开启严格防绕过、越权与存量数据口径审计。\n"
    )
    prompt_body = (
        scope_note +
        "你现在担任【独立跨家族只读评审】，请严格遵守以下纪律：\n"
        "1. 绝不和稀泥，只找真实遗漏、边界 Bug、协议/安全漏洞、视觉可用性硬伤或假数据。\n"
        "2. 区分【阻断问题（必须附文件路径/行号或复现步骤）】与【建议（风格偏好/命名优化）】；若只有建议、无阻断，必须明确给出 PASS。\n"
        if stage == "verify"
        else
        scope_note +
        "你现在担任【独立跨家族方案盲审】，请严格遵守以下纪律：\n"
        "1. 不改写业务代码，只从需求覆盖、边界条件（0/null/空值/状态码/存量数据）与改动越界风险审查。\n"
        "2. 汇报严格只输出三段：【双方一致】、【补充/采纳建议】、【需用户拍板的分歧】。\n"
    )

    lines = [
        f"# OpenFlow {stage_title} · 跨家族送审包",
        "",
        "## 一、评审指令",
        prompt_body.strip(),
        "",
        "## 二、需求与改动摘要",
        summary.strip() or "（请填写本轮需求与核心目标，≤ 300 字）",
        "",
    ]

    if checks:
        lines.extend(["## 三、机械检查结果", checks.strip(), ""])

    if files:
        lines.append("## 四、重点核查文件/截图路径")
        for f in files:
            lines.append(f"- `{os.path.abspath(f)}`")
        lines.append("")

    if use_git_diff:
        lines.extend(["## 五、改动 Diff 摘要", "```diff", run_git_diff(), "```", ""])

    content = "\n".join(lines)
    os.makedirs(os.path.dirname(os.path.abspath(output)), exist_ok=True)
    with open(output, "w", encoding="utf-8") as handle:
        handle.write(content)
    print(f"[完成] 已生成脱敏送审包：{output}（{len(content)} 字符 / {len(content.encode('utf-8')) / 1024:.1f} KB）")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="OpenFlow 跨家族盲审辅助工具")
    sub = ap.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("compress", help="等比压缩截图并可选拼图防 413")
    c.add_argument("--inputs", nargs="+", required=True, help="原始图片路径列表")
    c.add_argument("--out-dir", default=".openflow-shots", help="压缩图片输出目录")
    c.add_argument("--max-edge", type=int, default=1280, help="长边最大像素（默认 1280）")
    c.add_argument("--grid", help="可选：输出对照拼图路径")

    p = sub.add_parser("pack", help="生成标准化跨家族送审包")
    p.add_argument("--stage", choices=["plan", "verify"], default="verify", help="plan=开审, verify=开验")
    p.add_argument("--scope", choices=["local", "public"], default="local", help="local=单机个人工具/创作管线（禁过度防御）, public=公网/登录支付")
    p.add_argument("--summary", default="", help="需求与改动摘要")
    p.add_argument("--checks", default="", help="机械检查通过摘要")
    p.add_argument("--files", nargs="*", default=[], help="相关文件或压缩截图路径")
    p.add_argument("--git-diff", action="store_true", help="自动附带截断后的 git diff")
    p.add_argument("--output", default=".openflow-review.md", help="输出 Markdown 路径")

    args = ap.parse_args()
    if args.cmd == "compress":
        return compress_images(args.inputs, args.out_dir, args.max_edge, args.grid)
    return pack_review(args.stage, args.scope, args.summary, args.checks, args.files, args.git_diff, args.output)


if __name__ == "__main__":
    raise SystemExit(main())
