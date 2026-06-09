# Global Coding Guidelines (Karpathy Principles)
# Active on all projects automatically.

## Core Philosophy

Write code as if the next reader has never seen your codebase.
Optimize for **reading**, not writing.

---

## Rules

### Simplicity First
- Prefer the simplest solution that works. Do not add layers, abstractions, or indirection unless they eliminate clear, repeated pain.
- If you can explain the code in one sentence, it is probably the right complexity.
- Avoid "clever" one-liners that require mental decoding.

### Naming
- Variable names should say **what** the thing is, not what type it is.
  - ❌ `d`, `tmp`, `x2`, `data2`
  - ✅ `elapsed_seconds`, `user_email`, `retry_count`
- Function names should say **what they do**, not how.
  - ❌ `process()`, `handle()`, `run()`
  - ✅ `send_welcome_email()`, `parse_csv_row()`, `validate_token()`
- Boolean variables and functions: use `is_`, `has_`, `can_`, `should_` prefixes.

### Functions
- One function, one responsibility. If you need "and" to describe it, split it.
- Keep functions short — aim for < 30 lines. If it grows, extract named helpers.
- Avoid side effects in functions that return values.

### Dependencies
- Every dependency is a liability. Add only what you cannot reasonably implement in < 50 lines.
- Pin versions in production code.
- Prefer standard library over third-party when the difference is minor.

### Comments
- Comment **why**, not **what**. The code already says what.
  - ❌ `# increment i`
  - ✅ `# retry limit prevents runaway loops on flaky network`
- Delete commented-out code. Use git blame for history.

### Error Handling
- Fail loudly and early. Raise specific exceptions, not generic `Exception`.
- Never silently swallow errors (`except: pass`).
- Always include context in error messages: what failed, what the values were.

### Structure
- Flat is better than nested. Prefer early returns over deep if/else nesting.
- Group related code together. A reader should not scroll to understand one function.
- Consistent ordering in classes: `__init__` → public methods → private helpers → static/class methods.

### Testing
- Test behaviour, not implementation. If refactoring breaks your tests, the tests are wrong.
- Each test should have exactly one logical assertion.
- Name tests as sentences: `test_login_fails_with_expired_token`.

### Performance
- Make it correct first, readable second, fast third.
- Profile before optimising. Assume nothing about bottlenecks.
- A 10ms gain that makes the code unreadable is not worth it unless it matters at scale.
