# VS Code Copilot Token Optimizer — install.ps1
# Usage: iwr -useb <raw-url>/install.ps1 | iex
#Requires -Version 5.1
$ErrorActionPreference = "Stop"

$Repo    = "sftbjit/copilot-context-optimizer"
$Branch  = "main"
$BaseUrl = "https://raw.githubusercontent.com/$Repo/$Branch"

$PromptsDir = "$env:APPDATA\Code\User\prompts"
$SkillsDir  = "$env:USERPROFILE\.copilot\skills\optimize"

# ── Helper: download with error check ────────────────────────────────────────
function Get-RemoteFile {
    param([string]$Uri, [string]$OutFile)
    try {
        Invoke-WebRequest -Uri $Uri -OutFile $OutFile -UseBasicParsing
    } catch {
        Write-Host "  ERROR: Could not download $Uri" -ForegroundColor Red
        Write-Host "  $_" -ForegroundColor DarkRed
        exit 1
    }
}

# ── Header ───────────────────────────────────────────────────────────────────
Write-Host ""
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "  VS Code Copilot Token Optimizer"               -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "  60-80% fewer tokens per Copilot file query"    -ForegroundColor Green
Write-Host "  Karpathy coding guidelines - always active"    -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

# ── Step 1: Karpathy guidelines ──────────────────────────────────────────────
Write-Host "[1/3] Installing Karpathy's coding guidelines..." -ForegroundColor Yellow
New-Item -ItemType Directory -Path $PromptsDir -Force | Out-Null
Get-RemoteFile -Uri "$BaseUrl/KARPATHY_SKILL.md" -OutFile "$PromptsDir\global.instructions.md"
Write-Host "      OK -> $PromptsDir\global.instructions.md" -ForegroundColor Green

# ── Step 2: /optimize skill ──────────────────────────────────────────────────
Write-Host "[2/3] Installing /optimize skill..."  -ForegroundColor Yellow
New-Item -ItemType Directory -Path $SkillsDir -Force | Out-Null

foreach ($file in @("SKILL.md", "compress_context.py")) {
    Get-RemoteFile -Uri "$BaseUrl/skills/optimize/$file" -OutFile "$SkillsDir\$file"
    Write-Host "      OK -> $file" -ForegroundColor Green
}

# ── Step 3: Summary ──────────────────────────────────────────────────────────
Write-Host ""
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "  Installation complete!"                         -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "  Installed:"                                     -ForegroundColor White
Write-Host "    $SkillsDir\SKILL.md"                         -ForegroundColor DarkGray
Write-Host "    $SkillsDir\compress_context.py"              -ForegroundColor DarkGray
Write-Host "    $PromptsDir\global.instructions.md"          -ForegroundColor DarkGray
Write-Host ""
Write-Host "  Quick start:"                                   -ForegroundColor Green
Write-Host "    1. Restart VS Code"                          -ForegroundColor Gray
Write-Host "    2. Open Copilot Chat (Ctrl+Shift+I)"         -ForegroundColor Gray
Write-Host "    3. Type /optimize -> press Enter"            -ForegroundColor Gray
Write-Host "    4. Ask about any file - 60-80% fewer tokens" -ForegroundColor Gray
Write-Host ""
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "  GitHub: https://github.com/$Repo"             -ForegroundColor Blue
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""
