---
name: code-beauty
description: >-
  Enforce big-tech coding standards (Alibaba Java Huangshan Edition, Google Python Style Guide,
  Google TypeScript, Airbnb JS/React, and Alibaba F2E Spec) during Vibe Coding. Use whenever
  planning new modules, writing clean production code, performing a readability refactoring pass,
  untangling long messy files, or running a tiered P0/P1/P2 code review audit.
---

# CodeBeauty: High-Readability Vibe Coding Workflow

Use this skill to keep AI-assisted code clean, idiomatic, and readable across Java, Python, and Frontend (TypeScript/JavaScript/React/HTML/CSS) projects without bloating context.

## Operating Modes

Pick the mode that matches the user's current stage:

1. **Plan First (`plan`)**: Before coding a medium or large feature, propose file boundaries, public data structures/types, function signatures, edge cases, and a test plan. Wait for confirmation when design choices are non-trivial.
2. **Implement Clean (`implement`)**: Write code adhering to universal readability rules plus the active language rules below, add focused unit tests, and run the project's formatter, linter, type checker, and test suite.
3. **Readability Refactor Pass (`refactor`)**: After functionality works, perform a dedicated **behavior-preserving** cleanup pass: split >60-line functions or >200-line components, flatten >3-level nesting with guard clauses, improve vague names, extract magic values, remove obvious "what" comments and dead code, complete type annotations and public docs, then re-run all checks.
4. **Tiered Code Review (`review`)**: Produce a read-only audit sorted by `P0` (bugs, concurrency/null/security/mandatory guideline violations), `P1` (readability, coupling, naming, missing public types/docs), and `P2` (minor style polish), citing file paths, line numbers, rule rationale, and minimal fixes.
5. **Untangle Legacy (`untangle`)**: Diagnose dependencies first, lock current behavior with characterization tests second, and refactor in small verified steps third — never mixing behavior changes with structural cleanup.

## Universal Readability Guardrails

- **Flat Control Flow**: Use guard clauses and early returns; avoid nesting deeper than 3 levels.
- **Small Focused Units**: Keep functions <= 40–60 lines with one clear responsibility; bundle >3 positional arguments into a typed object, dataclass, or DTO.
- **Clear Naming & Constants**: Reject `data`, `temp`, `res2`, `flag`; extract magic numbers, timeouts, and status codes into named constants or enums.
- **Why-Not-What Comments**: Never narrate obvious code. Document non-obvious constraints/trade-offs inline and write concise Javadoc / Google Docstring / JSDoc on public APIs.
- **Explicit Errors**: Never swallow exceptions (no empty `catch`, no bare `except:`). Validate inputs at boundaries and log structured context.
- **Delegate Formatting to Tools**: Let formatters/linters handle indentation, quotes, and import ordering; focus review effort on architecture, clarity, and safety.

## Language Checklists

### Java (Alibaba Java Coding Guidelines — Huangshan Edition)
- `UpperCamelCase` classes (keep DO/BO/DTO/VO uppercase), `lowerCamelCase` methods/vars, `UPPER_SNAKE_CASE` constants; never prefix POJO booleans with `is`.
- `@Override` on overrides; `Objects.equals` for wrappers/strings; `BigDecimal.valueOf`/`String` + `compareTo` for exact math; `java.time` for dates; return empty collections instead of `null`; no `Optional` fields/parameters.
- Traverse maps via `entrySet()`/`forEach`; use `Iterator.remove()` or `removeIf` when deleting; avoid mutating `Arrays.asList`/`subList` views; provide merge functions in `Collectors.toMap`.
- Never use `Executors` for thread pools — instantiate `ThreadPoolExecutor` with bounded queue and named threads; always call `ThreadLocal.remove()` in `finally`.
- Never return inside `finally`; use SLF4J `{}` placeholders with exception stack trace (no `System.out` or `printStackTrace`); avoid `SELECT *` and remote RPCs inside `@Transactional`.

### Python (Google Python Style Guide)
- Absolute imports of modules/packages (except `typing`, `collections.abc`, `dataclasses`); never `from x import *`; guard scripts with `if __name__ == "__main__":`.
- Full modern type annotations (`list[str]`, `str | None`, `Sequence`, `Mapping`) on public APIs; keep `Any` confined to untyped boundaries.
- Never use mutable default arguments; never use bare `except:`; keep `try` narrow; manage resources with `with`; check `is None` / `is not None`.
- Restrict comprehensions and generators to one clear loop/filter; keep `lambda` to trivial one-liners; avoid nested ternaries.
- Write concise Google-style docstrings (`Summary`, `Args`, `Returns`, `Raises`) for public APIs; use `logging.getLogger(__name__)` with `%s` lazy formatting instead of `print` in libraries/services.

### Frontend (Google TypeScript + Airbnb JS/React + Alibaba F2E Spec)
- Default `const`, never `var`, always `===`/`!==`, immutable updates, named exports, and `import type` for type-only imports.
- Strict TypeScript: avoid `any` and `@ts-ignore`; narrow `unknown` at boundaries; prefer `interface` for objects and discriminated unions for async/UI states; `T[]` for simple array types and `Array<T>` for complex ones.
- React: keep components <= 150–200 lines; extract reusable stateful logic to `useXxx` hooks; callback props `onXxx` and handlers `handleXxx`; derive values during render instead of syncing via `useState` + `useEffect`; stable IDs for list `key`; guard numeric checks (`items.length > 0`).
- Semantic HTML (`<nav>`, `<main>`, `<button type="button">`), flat CSS (<= 3 nesting levels, design tokens, no `!important`), extract repeated long Tailwind utility chains into components, and cover loading/empty/error states.

## Verification Before Finishing

Run the relevant toolchain commands for the modified workspace and resolve all new failures:
- **Python**: `ruff format --check . && ruff check .` + `pyright`/`mypy` + `pytest`/`unittest`
- **Frontend**: `tsc --noEmit` + `biome check .` (or `eslint` + `prettier`) + test runner
- **Java**: `mvn test` / `./gradlew test` + Checkstyle / Spotless / Alibaba P3C checks
