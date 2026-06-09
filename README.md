# VS Code Copilot Token Optimizer

> One slash command. 60–80% fewer tokens. Every Copilot Chat session.

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![VS Code 1.80+](https://img.shields.io/badge/VS%20Code-1.80+-blue.svg)](https://code.visualstudio.com)
[![GitHub Copilot](https://img.shields.io/badge/GitHub%20Copilot-Supported-brightgreen.svg)](https://github.com/features/copilot)

---

## What It Does

A native [Copilot skill](https://code.visualstudio.com/docs/copilot/copilot-skills) that makes Copilot read **signatures** instead of full files. Type `/optimize` once at the start of each session — every file question for the rest of the session auto-compresses.

| Without `/optimize` | With `/optimize` |
|---|---|
| Reads 500 lines → 2,000 tokens | Reads 8 signatures → 200 tokens |
| Re-explains context every query | References session history |
| Full file on every follow-up | Expands only the function you ask about |

---

## Install

**Windows (PowerShell):**
```powershell
iwr -useb https://raw.githubusercontent.com/sftbjit/copilot-context-optimizer/main/install.ps1 | iex
```

**Linux / Mac:**
```bash
curl -fsSL https://raw.githubusercontent.com/sftbjit/copilot-context-optimizer/main/install.sh | bash
```

**Or clone locally:**
```bash
git clone https://github.com/sftbjit/copilot-context-optimizer.git
cd vscode-copilot-token-optimizer
bash install.sh        # Linux / Mac
.\install.ps1          # Windows
```

---

## Quick Start

1. Restart VS Code after install
2. Open Copilot Chat (`Ctrl+Shift+I`)
3. Type `/optimize` → Enter
4. Ask about any file as normal

```
You:     /optimize
Copilot: ✅ Optimization mode enabled.

You:     What does src/auth.py do?
Copilot: [reads 8 signatures instead of 500 lines — same quality answer]

You:     How does validate_token work internally?
Copilot: [reads only that function — not the full file]
```

> Run `/optimize` once per session. New Copilot Chat window = new session.

---

## How It Works

### 1. `/optimize` Skill — 3 rules activated on command

**COMPRESS** — Before any file answer, runs `compress_context.py` to extract function/class signatures. Answers from the skeleton. Only expands to full implementation when you explicitly ask.

**CACHE-ALIGN** — Structures responses with static context (project shape, conventions) first and dynamic content (your actual answer) last, improving API cache hit rates on repeated queries.

**CCR (Compress-Cache-Retrieve)** — Compress → answer from signatures → retrieve full code only on demand. Reversible: any function can be expanded at any time.

### 2. Karpathy's Coding Guidelines — always active

Installed globally to VS Code's prompts folder. Applies to all projects automatically. Teaches Copilot clean coding principles: simplicity, readable names, minimal dependencies, no unnecessary abstractions.

---

## What Gets Installed

```
~/.copilot/skills/optimize/
  SKILL.md               ← /optimize slash command definition
  compress_context.py    ← signature extractor (Python 3.8+)

$VSCODE_USER/prompts/
  global.instructions.md ← Karpathy's guidelines (all projects)
```

---

## Supported Languages

| Language | Extraction method |
|---|---|
| Python | AST-based — signatures + docstring summaries |
| TypeScript | Function/class/interface declarations |
| JavaScript | Function/const arrow declarations |
| Java | Method/class signatures |
| Go | `func`/`type` declarations |
| Rust | `fn`/`struct`/`trait` declarations |
| C# | Method/class signatures |
| Ruby | `def`/`class`/`module` |
| PHP | `function`/`class` declarations |
| Others | First N non-blank lines |

---

## Compression Script (standalone)

```bash
# Basic usage
python ~/.copilot/skills/optimize/compress_context.py myfile.py

# JSON output with stats
python ~/.copilot/skills/optimize/compress_context.py myfile.py --format json

# Limit output lines
python ~/.copilot/skills/optimize/compress_context.py myfile.py --max-lines 30

# Force language (for ambiguous extensions)
python ~/.copilot/skills/optimize/compress_context.py myfile.py --lang typescript
```

**Example output:**
```
def authenticate(user_id, password) -> bool  # Validates credentials against DB
def generate_token(user_id) -> str           # Returns signed JWT
def validate_token(token) -> dict | None

class AuthService:
    def __init__(self)
    def login(self)
    def logout(self)

────────────────────────────────────────
Original :    312 lines
Compressed:     8 lines
Reduction :  97.4%
Language  : python
```

---

## Token Savings Reference

| Technique | Savings | Mechanism |
|---|---|---|
| Context compression | 60–80% | Signatures instead of full files |
| Cache-align | 20–40% | Static-first response structure |
| CCR pattern | 60–80% | Compress → retrieve on demand |
| Session referencing | 30–50% | No re-explaining previous answers |

---

## FAQ

**Does this affect inline suggestions?**
No. Only Copilot Chat is affected.

**Does it work with all Copilot models (GPT-4o, Claude, etc.)?**
Yes. The skill is model-agnostic — it instructs the model via prompt, not API.

**Do I need Python installed?**
Yes, Python 3.8+ is required for `compress_context.py`. The compression uses Python's built-in `ast` module (no extra packages needed).

**Can I stop optimizing mid-session?**
Yes — type "stop optimizing" in chat.

**Is the Karpathy guideline file mine to edit?**
Absolutely. It lives at `$VSCODE_USER/prompts/global.instructions.md` — edit it to match your team's conventions.

---

## Contributing

1. Fork the repo
2. Create a feature branch (`git checkout -b feature/add-kotlin-extractor`)
3. Commit your changes
4. Open a Pull Request

Ideas welcome: more language support, token usage dashboard, VS Code extension wrapper.

---

## Acknowledgements

- [headroom-ai](https://github.com/chopratejas/headroom) — compression technique inspiration
- [Andrej Karpathy](https://github.com/karpathy) — coding philosophy
- [GitHub Copilot Skills](https://code.visualstudio.com/docs/copilot/copilot-skills) — native slash command system

---

MIT License — free to use, modify, and distribute.
