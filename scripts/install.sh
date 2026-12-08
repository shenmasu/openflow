#!/usr/bin/env bash
# OpenFlow（开流）macOS / Linux 一键安装与多宿主同步脚本
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
AGENTS_SKILLS="$HOME/.agents/skills"

FORCE=0
ALL_HOSTS=0
for arg in "$@"; do
  case "$arg" in
    --force) FORCE=1 ;;
    --all) ALL_HOSTS=1 ;;
  esac
done

mkdir -p "$AGENTS_SKILLS"

for name in openflow review-teacher; do
  src="$REPO_ROOT/skills/$name"
  dst="$AGENTS_SKILLS/$name"
  [ -d "$src" ] || continue

  saved_local=""
  has_local=0
  if [ -f "$dst/models.local.md" ]; then
    saved_local="$(cat "$dst/models.local.md")"
    has_local=1
  fi

  mkdir -p "$dst"
  cp -R "$src/"* "$dst/"

  if [ "$has_local" -eq 1 ]; then
    printf "%s" "$saved_local" > "$dst/models.local.md"
    echo "[保留] 已保留私有配置: $dst/models.local.md"
  fi
  echo "[OK] 已安装真身 Skill: $dst"
done

link_host() {
  local label="$1"
  local host_root="$2"
  local skills_dir="$host_root/skills"

  if [ ! -d "$host_root" ] && [ "$ALL_HOSTS" -eq 0 ]; then
    return
  fi

  mkdir -p "$skills_dir"
  for name in openflow review-teacher; do
    local real_path="$AGENTS_SKILLS/$name"
    local link_path="$skills_dir/$name"
    if [ -L "$link_path" ]; then
      continue
    elif [ -e "$link_path" ]; then
      if [ "$FORCE" -eq 1 ]; then
        rm -rf "$link_path"
      else
        echo "[SKIP] $label 已存在实体目录 $link_path（加 --force 可替换为软链）"
        continue
      fi
    fi
    ln -s "$real_path" "$link_path"
    echo "[LINK] $label -> $link_path"
  done
}

link_host "Claude Code" "$HOME/.claude"
link_host "Codex CLI"   "$HOME/.codex"
link_host "WorkBuddy"   "$HOME/.workbuddy"
link_host "Antigravity" "$HOME/.gemini/antigravity"
link_host "DSH"         "$HOME/.dsh"

echo ""
echo "安装完成！现在可以在 T3 Code / WorkBuddy / Claude Code / Codex CLI 中直接说「走开流」或「开审」开始使用。"
echo "验货（任意目录可运行）：python \"$HOME/.agents/skills/openflow/scripts/blind-review-helper.py\" pack --help"
