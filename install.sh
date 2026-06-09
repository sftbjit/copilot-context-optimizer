#!/usr/bin/env bash
# VS Code Copilot Token Optimizer — install.sh
# Usage: curl -fsSL <raw-url>/install.sh | bash
set -euo pipefail

REPO="sftbjit/copilot-context-optimizer"
BRANCH="main"
BASE_URL="https://raw.githubusercontent.com/${REPO}/${BRANCH}"

# ── Colour helpers ────────────────────────────────────────────────────────────
green()  { printf "\033[32m%s\033[0m\n" "$*"; }
yellow() { printf "\033[33m%s\033[0m\n" "$*"; }
cyan()   { printf "\033[36m%s\033[0m\n" "$*"; }
red()    { printf "\033[31m%s\033[0m\n" "$*"; }

# ── Detect VS Code user-data path ─────────────────────────────────────────────
case "$OSTYPE" in
  darwin*)      VSCODE_USER="$HOME/Library/Application Support/Code/User" ;;
  linux-gnu*)   VSCODE_USER="$HOME/.config/Code/User" ;;
  msys*|cygwin*|win32*) VSCODE_USER="$APPDATA/Code/User" ;;
  *)            VSCODE_USER="$HOME/.config/Code/User" ;;
esac

PROMPTS_DIR="${VSCODE_USER}/prompts"
SKILLS_DIR="${HOME}/.copilot/skills/optimize"

# ── Header ────────────────────────────────────────────────────────────────────
echo ""
cyan "════════════════════════════════════════════════"
cyan "  VS Code Copilot Token Optimizer"
cyan "════════════════════════════════════════════════"
green "  ✦ 60–80% fewer tokens per Copilot file query"
green "  ✦ Karpathy coding guidelines — always active"
cyan "════════════════════════════════════════════════"
echo ""

# ── Step 1: Karpathy guidelines ───────────────────────────────────────────────
yellow "[1/3] Installing Karpathy's coding guidelines…"
mkdir -p "$PROMPTS_DIR"

if curl -fsSL "${BASE_URL}/KARPATHY_SKILL.md" -o "${PROMPTS_DIR}/global.instructions.md"; then
  green "      ✓ Saved → ${PROMPTS_DIR}/global.instructions.md"
else
  red "      ✗ Failed to download KARPATHY_SKILL.md — check your internet connection"
  exit 1
fi

# ── Step 2: /optimize skill ───────────────────────────────────────────────────
yellow "[2/3] Installing /optimize skill…"
mkdir -p "$SKILLS_DIR"

for file in SKILL.md compress_context.py; do
  if curl -fsSL "${BASE_URL}/skills/optimize/${file}" -o "${SKILLS_DIR}/${file}"; then
    green "      ✓ ${file}"
  else
    red "      ✗ Failed to download ${file}"
    exit 1
  fi
done

# ── Step 3: Summary ───────────────────────────────────────────────────────────
echo ""
cyan "════════════════════════════════════════════════"
cyan "  Installation complete!"
cyan "════════════════════════════════════════════════"
echo ""
echo "  Installed:"
echo "    ${SKILLS_DIR}/SKILL.md"
echo "    ${SKILLS_DIR}/compress_context.py"
echo "    ${PROMPTS_DIR}/global.instructions.md"
echo ""
green "  Quick start:"
echo "    1. Restart VS Code"
echo "    2. Open Copilot Chat (Ctrl+Shift+I)"
echo "    3. Type /optimize → press Enter"
echo "    4. Ask about any file — 60–80% fewer tokens"
echo ""
cyan "════════════════════════════════════════════════"
echo ""
