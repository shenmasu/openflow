# -*- coding: utf-8 -*-
"""
sync-check.py — OpenFlow 多宿主 Skill 一致性巡检与自动补链脚本（跨平台开源版）

用途：
    以 ~/.agents/skills 作为唯一真身，检查 claude / codex / workbuddy / antigravity / dsh
    中的 openflow 与 review-teacher 是否存在断链或内容漂移，并可选自动修复。

用法：
    python scripts/sync-check.py            # 只巡检、不修改
    python scripts/sync-check.py --fix      # 巡检并自动补齐缺失链接
"""
import argparse
import hashlib
import os
import platform
import subprocess
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HOME = os.path.expanduser("~")
SRC = os.path.join(HOME, ".agents", "skills")
TARGET_SKILLS = ("openflow", "review-teacher")
REQUIRED_FILES = (
    "openflow/SKILL.md",
    "openflow/DISPATCH.md",
    "openflow/models.example.md",
    "openflow/adapters/workbuddy.md",
    "openflow/scripts/blind-review-helper.py",
    "openflow/examples/review-packet-example.md",
    "review-teacher/SKILL.md",
)

APPS = {
    "claude": os.path.join(HOME, ".claude", "skills"),
    "codex": os.path.join(HOME, ".codex", "skills"),
    "workbuddy": os.path.join(HOME, ".workbuddy", "skills"),
    "antigravity": os.path.join(HOME, ".gemini", "antigravity", "skills"),
    "dsh": os.path.join(HOME, ".dsh", "skills"),
}


def tree_digest(root: str) -> str:
    digest = hashlib.sha256()
    for current, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in {".git", "__pycache__"})
        rel_dir = os.path.relpath(current, root).replace("\\", "/")
        digest.update(f"D:{rel_dir}\n".encode("utf-8"))
        for name in sorted(files):
            if name.endswith(".pyc") or name == "models.local.md":
                continue
            path = os.path.join(current, name)
            rel_file = os.path.relpath(path, root).replace("\\", "/")
            digest.update(f"F:{rel_file}\n".encode("utf-8"))
            with open(path, "rb") as handle:
                while True:
                    chunk = handle.read(1024 * 1024)
                    if not chunk:
                        break
                    digest.update(chunk)
    return digest.hexdigest()


def link_skill(link_path: str, target_path: str) -> tuple[bool, str]:
    if platform.system() == "Windows":
        r = subprocess.run(
            ["cmd", "/c", "mklink", "/J", link_path, target_path],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        return r.returncode == 0, (r.stdout or "") + (r.stderr or "")
    try:
        os.symlink(target_path, link_path, target_is_directory=True)
        return True, "symlink created"
    except OSError as exc:
        return False, str(exc)


def main() -> int:
    parser = argparse.ArgumentParser(description="OpenFlow 多宿主 Skill 一致性检查")
    parser.add_argument("--fix", action="store_true", help="自动补齐缺失的目录联接/软链")
    args = parser.parse_args()

    if not os.path.isdir(SRC):
        print(f"未找到真身目录：{SRC}\n请先运行 scripts/install.ps1 或 scripts/install.sh 安装。")
        return 1

    missing_skills = [s for s in TARGET_SKILLS if not os.path.isdir(os.path.join(SRC, s))]
    missing_files = [f for f in REQUIRED_FILES if not os.path.isfile(os.path.join(SRC, f))]
    print(f"真身目录：{SRC}")
    print(f"核心技能：{', '.join(TARGET_SKILLS)}")
    if missing_skills or missing_files:
        for skill in missing_skills:
            print(f"[错误] 真身缺少 Skill 目录：{os.path.join(SRC, skill)}")
        for name in missing_files:
            print(f"[错误] 真身缺少关键文件：{os.path.join(SRC, name.replace('/', os.sep))}")
        print("\n安装不完整，请重跑 scripts/install.ps1 或 scripts/install.sh。")
        return 1
    print(f"真身文件：{len(REQUIRED_FILES)}/{len(REQUIRED_FILES)} OK\n")

    issues = 0
    for app, skills_dir in APPS.items():
        if not os.path.isdir(os.path.dirname(skills_dir)):
            print(f"[{app}] 未检测到宿主目录，跳过")
            continue

        app_issues = []
        if not os.path.isdir(skills_dir):
            if args.fix:
                os.makedirs(skills_dir, exist_ok=True)
                print(f"[{app}] 已创建技能目录：{skills_dir}")
            else:
                app_issues.extend(f"缺失 {skill}（技能目录不存在）" for skill in TARGET_SKILLS)
                issues += len(app_issues)
                print(f"[{app}] 异常：{'; '.join(app_issues)}")
                continue

        for skill in TARGET_SKILLS:
            src_skill = os.path.join(SRC, skill)
            dst_skill = os.path.join(skills_dir, skill)
            if not os.path.exists(dst_skill):
                if args.fix:
                    ok, msg = link_skill(dst_skill, src_skill)
                    if ok:
                        print(f"[{app}] + 已自动补链 {skill}")
                    else:
                        app_issues.append(f"{skill} 补链失败: {msg.strip()}")
                else:
                    app_issues.append(f"缺失 {skill}")
            elif os.path.realpath(src_skill) != os.path.realpath(dst_skill):
                if tree_digest(src_skill) != tree_digest(dst_skill):
                    app_issues.append(f"{skill} 内容与真身不一致")
        if app_issues:
            issues += len(app_issues)
            print(f"[{app}] 异常：{'; '.join(app_issues)}")
        else:
            print(f"[{app}] {len(TARGET_SKILLS)}/{len(TARGET_SKILLS)} OK")

    print("\n" + "=" * 48)
    print("全部一致 ✅" if issues == 0 else f"发现 {issues} 处待处理（可尝试加 --fix）")
    return 0 if issues == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())
