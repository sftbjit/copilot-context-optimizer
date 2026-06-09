#!/usr/bin/env python3
"""
compress_context.py — Extract code signatures for Copilot token optimization.
Reduces file token cost by 60-94% by sending only signatures, not full implementations.

Usage:
    python compress_context.py <file>
    python compress_context.py <file> --format json
    python compress_context.py <file> --max-lines 50
    python compress_context.py <file> --lang ts
"""

import ast
import argparse
import json
import re
import sys
from pathlib import Path

# ── Language detection ────────────────────────────────────────────────────────

LANG_MAP = {
    ".py": "python",
    ".js": "javascript", ".jsx": "javascript",
    ".ts": "typescript", ".tsx": "typescript",
    ".java": "java",
    ".go": "go",
    ".rb": "ruby",
    ".cs": "csharp",
    ".cpp": "cpp", ".cc": "cpp", ".cxx": "cpp",
    ".c": "c",
    ".rs": "rust",
    ".php": "php",
    ".kt": "kotlin",
    ".swift": "swift",
}

# ── Extractors ────────────────────────────────────────────────────────────────

def extract_python(source: str) -> list[str]:
    """AST-based: extracts all def/class signatures with docstring summaries."""
    try:
        tree = ast.parse(source)
    except SyntaxError as e:
        return [f"# SyntaxError: {e}"]

    lines = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            # Build signature
            args = [a.arg for a in node.args.args]
            prefix = "async def" if isinstance(node, ast.AsyncFunctionDef) else "def"
            ret = ""
            if node.returns:
                ret = f" -> {ast.unparse(node.returns)}"
            sig = f"{prefix} {node.name}({', '.join(args)}){ret}"
            # Grab first docstring line
            doc = ast.get_docstring(node)
            if doc:
                sig += f"  # {doc.splitlines()[0][:60]}"
            lines.append(sig)
        elif isinstance(node, ast.ClassDef):
            bases = [ast.unparse(b) for b in node.bases]
            base_str = f"({', '.join(bases)})" if bases else ""
            lines.append(f"\nclass {node.name}{base_str}:")
    return lines


def extract_regex(source: str, lang: str) -> list[str]:
    """
    Regex-based extractor for JS/TS/Java/Go/Rust/etc.
    Captures function/method/class declarations without bodies.
    """
    patterns = {
        "javascript": [
            r"^(?:export\s+)?(?:async\s+)?function\s+\w+\s*\([^)]*\)",
            r"^(?:export\s+)?const\s+\w+\s*=\s*(?:async\s+)?\([^)]*\)\s*=>",
            r"^\s*(?:async\s+)?\w+\s*\([^)]*\)\s*\{",  # method shorthand
            r"^(?:export\s+)?class\s+\w+",
        ],
        "typescript": [
            r"^(?:export\s+)?(?:async\s+)?function\s+\w+\s*(?:<[^>]+>)?\s*\([^)]*\)(?:\s*:\s*\S+)?",
            r"^(?:export\s+)?const\s+\w+\s*(?::\s*\S+\s*)?=\s*(?:async\s+)?\([^)]*\)\s*(?::\s*\S+\s*)?=>",
            r"^\s*(?:public|private|protected|static|async)[\s\w]+\s*\([^)]*\)(?:\s*:\s*\S+)?",
            r"^(?:export\s+)?(?:abstract\s+)?class\s+\w+",
            r"^(?:export\s+)?interface\s+\w+",
            r"^(?:export\s+)?type\s+\w+\s*=",
        ],
        "java": [
            r"^\s*(?:public|private|protected|static|final|abstract|synchronized)[\s\w<>\[\],]+\s+\w+\s*\([^)]*\)",
            r"^\s*(?:public|private|protected)?\s*(?:abstract\s+)?class\s+\w+",
            r"^\s*(?:public\s+)?interface\s+\w+",
        ],
        "go": [
            r"^func\s+(?:\(\w+\s+\*?\w+\)\s+)?\w+\s*\([^)]*\)(?:\s*[\w\s,*\[\]{}]+)?",
            r"^type\s+\w+\s+(?:struct|interface)",
        ],
        "rust": [
            r"^(?:pub\s+)?(?:async\s+)?fn\s+\w+(?:<[^>]+>)?\s*\([^)]*\)(?:\s*->\s*\S+)?",
            r"^(?:pub\s+)?(?:struct|enum|trait|impl)\s+\w+",
        ],
        "csharp": [
            r"^\s*(?:public|private|protected|internal|static|virtual|override|abstract)[\s\w<>\[\],?]+\s+\w+\s*\([^)]*\)",
            r"^\s*(?:public|private|protected|internal)?\s*(?:abstract\s+)?class\s+\w+",
            r"^\s*(?:public\s+)?interface\s+\w+",
        ],
        "ruby": [
            r"^\s*def\s+\w+(?:\([^)]*\))?",
            r"^\s*class\s+\w+",
            r"^\s*module\s+\w+",
        ],
        "php": [
            r"^\s*(?:public|private|protected|static|abstract)?\s*function\s+\w+\s*\([^)]*\)",
            r"^\s*(?:abstract\s+)?class\s+\w+",
            r"^\s*interface\s+\w+",
        ],
        "kotlin": [
            r"^\s*(?:fun|class|interface|object|data class|sealed class)\s+\w+",
        ],
        "swift": [
            r"^\s*(?:func|class|struct|enum|protocol|extension)\s+\w+",
        ],
        "cpp": [
            r"^\s*(?:\w[\w\s*&<>,]+)\s+\w+\s*\([^)]*\)\s*(?:const|override|final)?(?:\s*;|\s*\{)?",
            r"^\s*class\s+\w+",
        ],
        "c": [
            r"^\s*(?:\w[\w\s*]+)\s+\w+\s*\([^)]*\)\s*;",
        ],
    }

    results = []
    for line in source.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith(("//", "#", "/*", "*", ";")):
            continue
        for pat in patterns.get(lang, []):
            if re.match(pat, line):
                results.append(stripped)
                break
    return results


def extract_generic(source: str, max_lines: int) -> list[str]:
    """Fallback: first N non-blank lines as a rough summary."""
    lines = [l for l in source.splitlines() if l.strip()]
    return lines[:max_lines] + (["..."] if len(lines) > max_lines else [])


# ── Core compress function ────────────────────────────────────────────────────

def compress(path: Path, lang_override: str | None = None, max_lines: int = 60) -> dict:
    source = path.read_text(encoding="utf-8", errors="replace")
    lang = lang_override or LANG_MAP.get(path.suffix.lower(), "generic")

    if lang == "python":
        signatures = extract_python(source)
    elif lang in ("javascript", "typescript", "java", "go", "rust",
                   "csharp", "ruby", "php", "kotlin", "swift", "cpp", "c"):
        signatures = extract_regex(source, lang)
    else:
        signatures = extract_generic(source, max_lines)

    # Apply max_lines cap
    signatures = signatures[:max_lines]

    original_lines = len(source.splitlines())
    compressed_lines = len(signatures)
    reduction = round((1 - compressed_lines / max(original_lines, 1)) * 100, 1)

    return {
        "file": str(path),
        "language": lang,
        "original_lines": original_lines,
        "compressed_lines": compressed_lines,
        "reduction_pct": reduction,
        "signatures": signatures,
    }


# ── CLI ───────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Extract code signatures for Copilot token optimization."
    )
    parser.add_argument("file", help="Source file to compress")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--max-lines", type=int, default=60,
                        help="Max signature lines to emit (default: 60)")
    parser.add_argument("--lang", default=None,
                        help="Force language (python/typescript/java/go/rust/…)")
    args = parser.parse_args()

    path = Path(args.file)
    if not path.exists():
        print(f"Error: file not found — {path}", file=sys.stderr)
        sys.exit(1)

    result = compress(path, lang_override=args.lang, max_lines=args.max_lines)

    if args.format == "json":
        print(json.dumps(result, indent=2))
    else:
        print("\n".join(result["signatures"]))
        print(f"\n{'─' * 40}")
        print(f"Original : {result['original_lines']:>6} lines")
        print(f"Compressed: {result['compressed_lines']:>5} lines")
        print(f"Reduction : {result['reduction_pct']:>5}%")
        print(f"Language  : {result['language']}")


if __name__ == "__main__":
    main()
