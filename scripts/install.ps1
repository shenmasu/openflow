<#
.SYNOPSIS
    OpenFlow（开流）Windows 一键安装与多宿主同步脚本
.DESCRIPTION
    将 skills/openflow 与 skills/review-teacher 安装到 %USERPROFILE%\.agents\skills\ 作为唯一真身，
    并自动同步连接到本机已安装的 Claude Code / Codex CLI / WorkBuddy / Antigravity / DSH 等宿主目录。
    若目标目录已有 models.local.md，会自动保留，绝不覆盖你的私有模型映射。
#>
param(
    [switch]$ForceOverwrite,
    [switch]$IncludeAllHosts
)

$ErrorActionPreference = "Stop"

$RepoRoot = Split-Path -Parent $PSScriptRoot
$UserHome = [Environment]::GetFolderPath("UserProfile")
$AgentsSkills = Join-Path $UserHome ".agents\skills"

New-Item -ItemType Directory -Force -Path $AgentsSkills | Out-Null

$SkillNames = @("openflow", "review-teacher")

foreach ($name in $SkillNames) {
    $src = Join-Path $RepoRoot "skills\$name"
    $dst = Join-Path $AgentsSkills $name

    if (-not (Test-Path $src)) {
        Write-Warning "未找到源目录: $src"
        continue
    }

    # 保留用户已有的私有 models.local.md
    $localCfg = Join-Path $dst "models.local.md"
    $savedLocalCfg = $null
    if (Test-Path $localCfg) {
        $savedLocalCfg = Get-Content -Raw -Encoding UTF8 $localCfg
    }

    if (Test-Path $dst) {
        if ($ForceOverwrite) {
            Remove-Item -Recurse -Force $dst
        }
    }

    New-Item -ItemType Directory -Force -Path $dst | Out-Null
    Copy-Item -Path (Join-Path $src "*") -Destination $dst -Recurse -Force

    if ($null -ne $savedLocalCfg) {
        Set-Content -Path $localCfg -Value $savedLocalCfg -Encoding UTF8 -NoNewline
        Write-Host "已保留原有私有配置: $localCfg" -ForegroundColor Cyan
    }

    Write-Host "[OK] 已安装真身 Skill: $dst" -ForegroundColor Green
}

# 多宿主同步目录映射
$HostTargets = @{
    "Claude Code" = Join-Path $UserHome ".claude\skills"
    "Codex CLI"   = Join-Path $UserHome ".codex\skills"
    "WorkBuddy"   = Join-Path $UserHome ".workbuddy\skills"
    "Antigravity" = Join-Path $UserHome ".gemini\antigravity\skills"
    "DSH"         = Join-Path $UserHome ".dsh\skills"
}

foreach ($entry in $HostTargets.GetEnumerator()) {
    $hostName = $entry.Key
    $hostSkillsDir = $entry.Value
    $hostParent = Split-Path -Parent $hostSkillsDir

    if (-not (Test-Path $hostParent) -and -not $IncludeAllHosts) {
        continue
    }

    New-Item -ItemType Directory -Force -Path $hostSkillsDir | Out-Null

    foreach ($name in $SkillNames) {
        $realPath = Join-Path $AgentsSkills $name
        $linkPath = Join-Path $hostSkillsDir $name

        if (Test-Path $linkPath) {
            $item = Get-Item $linkPath -Force
            if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
                continue
            }
            if ($ForceOverwrite) {
                Remove-Item -Recurse -Force $linkPath
            } else {
                Write-Host "[SKIP] $hostName 已存在非链接目录 $linkPath（加 -ForceOverwrite 可替换为联接）" -ForegroundColor Yellow
                continue
            }
        }

        cmd /c mklink /J "`"$linkPath`"" "`"$realPath`"" | Out-Null
        Write-Host "[LINK] $hostName -> $linkPath" -ForegroundColor Green
    }
}

Write-Host "`n安装完成！现在可以在 T3 Code / WorkBuddy / Claude Code / Codex CLI 中直接说「走开流」或「开审」开始使用。" -ForegroundColor Cyan
$helper = Join-Path $AgentsSkills "openflow\scripts\blind-review-helper.py"
Write-Host "验货（任意目录可运行）：python `"$helper`" pack --help" -ForegroundColor Yellow
