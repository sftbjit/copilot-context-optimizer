# /optimize — Copilot Token Optimizer Skill

## Trigger
This skill activates when the user types `/optimize` in Copilot Chat.

## Confirmation Message
Reply exactly:
```
✅ Optimization mode enabled for this session.
   • COMPRESS  — I'll extract signatures before reading any file
   • CACHE-ALIGN — Static context first, dynamic last in every response
   • CCR — I'll answer from signatures; fetch full code only on demand
Type "stop optimizing" at any time to disable.
```

---

## Rule 1 — COMPRESS (60–80% fewer tokens per file question)

When the user asks about any file or code:

1. Run `compress_context.py <file>` to extract function/class signatures
2. Answer from the compressed skeleton — **never read the full file unless explicitly asked**
3. If the user asks "how does X work internally?" or "show me the implementation of X":
   - Read **only** that specific function/class, not the entire file
4. Reference compressed output from earlier in the session — do not re-compress the same file

**Always tell the user** how many lines were compressed and the reduction %, on the first file in each session.

---

## Rule 2 — CACHE-ALIGN (better API cache hits on repeated queries)

Structure every response like this:

```
[STATIC — project context, conventions, architecture]
[DYNAMIC — the specific answer to this question]
```

- Static context (imports, class structure, project conventions) always comes **first**
- Dynamic content (the actual answer, code changes, explanations) comes **last**
- For follow-up questions: reference the previous answer (`ref: previous response`) instead of re-explaining
- Never repeat information already given in this session

---

## Rule 3 — CCR: Compress → Cache → Retrieve

Default answer order:
1. **Compress** — work from signatures first
2. **Cache** — structure for reuse; reference session history
3. **Retrieve** — expand to full implementation only when the user explicitly needs it

Phrases that trigger a full retrieve:
- "show me the full code"
- "expand that"
- "implementation details"
- "how does it work internally"
- "what's inside that function"

---

## Persistent Session Behaviour

These rules apply to **all** subsequent questions in this Copilot Chat session — not just the immediate next one.

The user does not need to repeat `/optimize`. It stays active until they type "stop optimizing" or start a new session.

---

## Supported Languages

| Language   | Method                        |
|------------|-------------------------------|
| Python     | AST signatures + docstrings   |
| TypeScript | Function/class/interface decl |
| JavaScript | Function/const arrow decl     |
| Java       | Method/class signatures       |
| Go         | func/type declarations        |
| Rust       | fn/struct/trait declarations  |
| C#         | Method/class signatures       |
| Ruby       | def/class/module              |
| PHP        | function/class declarations   |
| Other      | First N non-blank lines       |
