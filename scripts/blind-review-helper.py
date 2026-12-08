# -*- coding: utf-8 -*-
"""
blind-review-helper.py — 开流（OpenFlow）跨家族送审辅助工具

依赖：Python 3.10+；compress 子命令另需 Pillow（pip install pillow）。
功能：compress 等比压缩截图并按需拼图防 413；pack 生成 ≤ 3000 字符脱敏送审包。
说明：--files 默认输出相对当前目录或 Git 项目根的路径，必要时脱敏家目录前缀；
      写入前会替换常见高危令牌（sk- / ghp_ / AKIA / Bearer），并硬性截断到 3000 字符。
用法示例：
    python scripts/blind-review-helper.py compress --inputs shot1.png shot2.png --grid out/grid.jpg
    python scripts/blind-review-helper.py pack --stage verify --summary "深浅主题改版" --git-diff --output .openflow-review.md
"""
import argparse
import glob
import math
import os
import re
import subprocess
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

MAX_PACKET_CHARS = 3000
MAX_GRID_CELLS = 4

TOKEN_PATTERNS = (
    re.compile(r"\bsk-[A-Za-z0-9_\-]{8,}"),
    re.compile(r"\bghp_[A-Za-z0-9]{8,}"),
    re.compile(r"\bAKIA[0-9A-Z]{12,}"),
    re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/=-]{8,}"),
)


def project_root(start: str) -> str:
    current = os.path.abspath(start)
    while True:
        if os.path.exists(os.path.join(current, ".git")):
            return current
        parent = os.path.dirname(current)
        if parent == current:
            return os.path.abspath(start)
        current = parent


def is_inside(path: str, base: str) -> bool:
    try:
        return os.path.commonpath([path, base]) == base
    except ValueError:
        return False


def display_path(path: str, base: str) -> str:
    """优先相对当前目录，其次相对项目根；都不适用时脱敏家目录前缀。"""
    absolute = os.path.abspath(path)
    for candidate in (os.getcwd(), base):
        if is_inside(absolute, candidate):
            return os.path.relpath(absolute, candidate).replace("\\", "/")
    home = os.path.expanduser("~")
    if is_inside(absolute, home):
        return "~" + absolute[len(home):].replace("\\", "/")
    return absolute.replace("\\", "/")


def redact(text: str) -> tuple[str, int, int]:
    """脱敏家目录绝对路径（原生/正斜杠/JSON双反斜杠）与常见高危令牌，返回 (文本, 路径处数, 令牌处数)。"""
    home_hits = 0
    token_hits = 0
    home = os.path.expanduser("~")
    if home and home not in ("~", "/"):
        norm_home = os.path.normpath(home)
        variants = sorted(
            {
                norm_home,
                norm_home.replace("\\", "/"),
                norm_home.replace("\\", "\\\\"),
            },
            key=len,
            reverse=True,
        )
        for variant in variants:
            if not variant:
                continue
            pattern = re.compile(re.escape(variant), re.IGNORECASE)
            text, hits = pattern.subn("~", text)
            home_hits += hits
    for pattern in TOKEN_PATTERNS:
        text, count = pattern.subn("[REDACTED]", text)
        token_hits += count
    return text, home_hits, token_hits


def enforce_limit(content: str, limit: int = MAX_PACKET_CHARS) -> str:
    if len(content) <= limit:
        return content
    marker = "\n\n... [送审包超过 3000 字符硬上限，已截断；完整内容请看本地 diff 与文件] ..."
    keep = max(0, limit - len(marker))
    return content[:keep] + marker


def clip(text: str, cap: int) -> str:
    text = text.strip()
    if cap <= 0:
        return ""
    if len(text) <= cap:
        return text
    return text[:max(0, cap - 16)].rstrip() + "…[已压缩]"


def grid_output_path(grid_path: str, batch_index: int, batch_total: int) -> str:
    if batch_total <= 1:
        return grid_path
    root, ext = os.path.splitext(grid_path)
    return f"{root}-{batch_index}{ext or '.jpg'}"


def build_grid(images: list[tuple[str, object]], grid_path: str) -> None:
    from PIL import Image, ImageDraw

    cols = 2 if len(images) > 1 else 1
    rows = math.ceil(len(images) / cols)
    cell_w = min(720, max(im.width for _, im in images))
    cell_h = min(480, max(im.height for _, im in images))
    pad = 20
    header = 34
    canvas = Image.new(
        "RGB",
        (cols * cell_w + (cols + 1) * pad, rows * (cell_h + header) + (rows + 1) * pad),
        (245, 246, 248),
    )
    draw = ImageDraw.Draw(canvas)
    for i, (label, im) in enumerate(images):
        row, col = divmod(i, cols)
        x0 = pad + col * (cell_w + pad)
        y0 = pad + row * (cell_h + header + pad)
        draw.text((x0, y0 + 6), f"#{i + 1} {label}", fill=(30, 36, 48))
        thumb = im.copy()
        thumb.thumbnail((cell_w, cell_h), Image.Resampling.LANCZOS)
        canvas.paste(thumb, (x0, y0 + header))

    os.makedirs(os.path.dirname(os.path.abspath(grid_path)), exist_ok=True)
    canvas.save(grid_path, format="JPEG", quality=86, optimize=True)
    print(
        f"[拼图] {grid_path}（{canvas.width}x{canvas.height}, "
        f"{os.path.getsize(grid_path) / 1024:.1f} KB，{len(images)} 张）"
    )


def compress_images(inputs: list[str], out_dir: str, max_edge: int, grid_path: str | None) -> int:
    try:
        from PIL import Image
    except ImportError:
        print("缺少 Pillow 库，请先安装：pip install pillow", file=sys.stderr)
        return 1

    os.makedirs(out_dir, exist_ok=True)
    expanded_inputs: list[str] = []
    for raw in inputs:
        if any(ch in raw for ch in ("*", "?", "[")):
            matches = sorted(glob.glob(raw))
            expanded_inputs.extend(matches if matches else [raw])
        else:
            expanded_inputs.append(raw)

    processed: list[tuple[str, object]] = []

    for idx, src in enumerate(expanded_inputs, 1):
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
            print(
                f"[压缩] {src} ({w}x{h}) -> {out_path} "
                f"({new_size[0]}x{new_size[1]}, {os.path.getsize(out_path) / 1024:.1f} KB)"
            )
            processed.append((os.path.basename(src), resized.copy()))

    if not processed:
        print(
            "错误：所有 --inputs 都不存在或无法读取，没有生成任何压缩图。",
            file=sys.stderr,
        )
        return 1

    if grid_path:
        batches = [
            processed[i:i + MAX_GRID_CELLS]
            for i in range(0, len(processed), MAX_GRID_CELLS)
        ]
        for index, batch in enumerate(batches, 1):
            build_grid(batch, grid_output_path(grid_path, index, len(batches)))

    return 0


def run_git_diff(max_chars: int = 2400) -> tuple[bool, str]:
    try:
        head_check = subprocess.run(
            ["git", "rev-parse", "--verify", "HEAD"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        if head_check.returncode == 0:
            stat = subprocess.run(
                ["git", "diff", "HEAD", "--stat"],
                capture_output=True, text=True, encoding="utf-8", errors="replace",
            )
            diff = subprocess.run(
                ["git", "diff", "HEAD", "--unified=3"],
                capture_output=True, text=True, encoding="utf-8", errors="replace",
            )
        else:
            stat = subprocess.run(
                ["git", "diff", "--cached", "--stat"],
                capture_output=True, text=True, encoding="utf-8", errors="replace",
            )
            diff = subprocess.run(
                ["git", "diff", "--cached", "--unified=3"],
                capture_output=True, text=True, encoding="utf-8", errors="replace",
            )
    except Exception as exc:
        return False, f"无法执行 git：{exc}"

    if stat.returncode != 0 or diff.returncode != 0:
        failed = stat if stat.returncode != 0 else diff
        detail = (failed.stderr or failed.stdout or "").strip().splitlines()
        detail = (detail[0] if detail else "git 命令失败")[:300]
        return False, f"git diff 失败（exit {failed.returncode}）：{detail}"

    text = (stat.stdout or "").strip() + "\n\n" + (diff.stdout or "").strip()
    text = text.strip()
    if not text:
        return True, "(当前工作区无未提交 git diff)"
    if len(text) > max_chars:
        return True, text[:max_chars] + "\n\n... [Diff 已截断，请重点核对关键文件与行号] ..."
    return True, text


def pack_review(
    stage: str,
    scope: str,
    summary: str,
    checks: str,
    files: list[str],
    use_git_diff: bool,
    output: str,
    base: str | None = None,
) -> int:
    stage_title = "开审（方案盲审）" if stage == "plan" else "开验（全绿后整批盲验）"
    scope_note = (
        "0. 场景定性（单机工具/创作管线）：**不防本机用户自篡改、不要求签名/加密/并发锁**；"
        "只查主流程跑不通、0/null 丢数据、真实报错与视觉硬伤，**严禁要求新增重型防御代码**。\n"
        if scope == "local"
        else "0. 场景定性（公网/登录支付/存量迁移）：请开启严格防绕过、越权与存量数据口径审计。\n"
    )
    prompt_body = (
        scope_note
        + "你现在担任【独立跨家族只读评审】，请严格遵守以下纪律：\n"
        "1. 绝不和稀泥，只找真实遗漏、边界 Bug、协议/安全漏洞、视觉可用性硬伤或假数据。\n"
        "2. 区分【阻断问题（必须附文件路径/行号或复现步骤）】与【建议（风格偏好/命名优化）】；"
        "若只有建议、无阻断，必须明确给出 PASS。\n"
        if stage == "verify"
        else scope_note
        + "你现在担任【独立跨家族方案盲审】，请严格遵守以下纪律：\n"
        "1. 不改写业务代码，只从需求覆盖、边界条件（0/null/空值/状态码/存量数据）与改动越界风险审查。\n"
        "2. 汇报严格只输出三段：【双方一致】、【补充/采纳建议】、【需用户拍板的分歧】。\n"
    )

    head = [
        f"# OpenFlow {stage_title} · 跨家族送审包",
        "",
        "## 一、评审指令",
        prompt_body.strip(),
        "",
    ]
    summary_text = clip(summary, 600) or "（请填写本轮需求与核心目标，≤ 300 字）"
    checks_text = clip(checks, 500)

    diff_text = ""
    if use_git_diff:
        ok, result = run_git_diff()
        if not ok:
            print(f"错误：{result}", file=sys.stderr)
            print("未生成送审包：请确认当前目录是 Git 仓库，或去掉 --git-diff。", file=sys.stderr)
            return 1
        diff_text = result

    fixed = "\n".join(
        head
        + ["## 二、需求与改动摘要", summary_text, ""]
        + (["## 三、机械检查结果", checks_text, ""] if checks_text else [])
    )

    base = base or project_root(os.getcwd())
    if files:
        header = "## 四、重点核查文件/截图路径\n"
        entries = []
        budget = MAX_PACKET_CHARS - len(fixed) - len(header) - 80
        for path in files:
            if not os.path.exists(path):
                print(f"[警告] 路径不存在，请核实后再送审：{path}", file=sys.stderr)
            entry = f"- `{clip(display_path(path, base), 160)}`\n"
            if budget - len(entry) < 0:
                entries.append("- …（文件较多，其余路径已省略）\n")
                break
            entries.append(entry)
            budget -= len(entry)
        fixed += header + "".join(entries)

    diff_wrapper = len("## 五、改动 Diff 摘要\n```diff\n\n```\n")
    diff_budget = MAX_PACKET_CHARS - len(fixed) - diff_wrapper
    parts = [fixed]
    if diff_text:
        if diff_budget < 80:
            parts.append("## 五、改动 Diff 摘要\n... [diff 因 3000 字符上限已省略，请本地核对] ...\n")
        else:
            parts.append("## 五、改动 Diff 摘要\n```diff\n" + clip(diff_text, diff_budget) + "\n```\n")

    content, home_hits, token_hits = redact("\n".join(parts))
    content = enforce_limit(content)
    if home_hits or token_hits:
        print(
            f"[脱敏] 家目录路径 {home_hits} 处、敏感令牌 {token_hits} 处已替换为 ~ / [REDACTED]",
            file=sys.stderr,
        )

    os.makedirs(os.path.dirname(os.path.abspath(output)), exist_ok=True)
    with open(output, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(content)
    print(
        f"[完成] 已生成脱敏送审包：{output}"
        f"（{len(content)} 字符 / {len(content.encode('utf-8')) / 1024:.1f} KB）"
    )
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="OpenFlow 跨家族盲审辅助工具（Python 3.10+）")
    sub = ap.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("compress", help="等比压缩截图并可选拼图防 413（需 Pillow）")
    c.add_argument("--inputs", nargs="+", required=True, help="原始图片路径列表")
    c.add_argument("--out-dir", default=".openflow-shots", help="压缩图片输出目录")
    c.add_argument("--max-edge", type=int, default=1280, help="长边最大像素（默认 1280）")
    c.add_argument("--grid", help="可选：输出对照拼图路径（超过 4 张自动分批）")

    p = sub.add_parser("pack", help="生成标准化跨家族送审包（≤ 3000 字符）")
    p.add_argument("--stage", choices=["plan", "verify"], default="verify", help="plan=开审, verify=开验")
    p.add_argument("--scope", choices=["local", "public"], default="local", help="local=单机个人工具/创作管线（禁过度防御）, public=公网/登录支付")
    p.add_argument("--summary", default="", help="需求与改动摘要")
    p.add_argument("--checks", default="", help="机械检查通过摘要")
    p.add_argument("--files", nargs="*", default=[], help="相关文件或压缩截图路径")
    p.add_argument("--git-diff", action="store_true", help="自动附带截断后的 git diff（非 Git 目录会报错）")
    p.add_argument("--output", default=".openflow-review.md", help="输出 Markdown 路径")
    p.add_argument("--base", help="计算相对路径的基准目录（默认：当前目录，否则最近的 Git 项目根）")

    args = ap.parse_args()
    if args.cmd == "compress":
        return compress_images(args.inputs, args.out_dir, args.max_edge, args.grid)
    return pack_review(
        args.stage, args.scope, args.summary, args.checks,
        args.files, args.git_diff, args.output, args.base,
    )


if __name__ == "__main__":
    raise SystemExit(main())
