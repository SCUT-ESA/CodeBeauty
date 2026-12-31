# GitHub Copilot Coding Standards (CodeBeauty)

Follow these high-readability engineering standards across all edits. Format mechanically via project linters/formatters; focus code design on structure, clarity, and safety.

## Universal Readability
- Use guard clauses (early returns); keep conditional nesting <= 3 levels.
- Keep functions small and single-purpose (<= 40–60 lines); group > 3 parameters into a named object/DTO/dataclass.
- Use intention-revealing names; extract magic numbers, status codes, and timeouts into named constants or enums.
- Comment *why* (business constraints, trade-offs), never *what* the code literally does. Add clean public API docs.
- Never swallow exceptions silently (no empty `catch`, no bare `except:`). Fail fast at boundaries.

## Language Highlights
- **Java (Alibaba Huangshan Edition)**: Use `Objects.equals`, `BigDecimal.valueOf`/`String`, `java.time`, `entrySet()`, explicit `ThreadPoolExecutor` (never `Executors`), `ThreadLocal.remove()` in `finally`, SLF4J `{}` placeholders, and `@Override`. Never prefix POJO booleans with `is`.
- **Python (Google Python Style Guide)**: Absolute module imports (no `*`), complete modern type hints (`list[str]`, `str | None`), no mutable default args, narrow `try` blocks with `with` managers, simple comprehensions only, Google-style docstrings for public APIs, `logging` over `print`.
- **Frontend (Google TS + Airbnb + Alibaba F2E)**: `const` by default, `===`, `import type`, strict TS without `any`, discriminated unions for async states, `T[]` for simple arrays and `Array<T>` for complex ones, small React components + custom hooks, no redundant `useEffect` derived state, semantic HTML, flat CSS with design tokens.

## Verification
- After edits, run the project's formatter, linter, type checker, and test suite until clean.
