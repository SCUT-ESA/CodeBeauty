# CodeBeauty Repository Agent Guidelines

This repository builds and maintains **CodeBeauty** itself. All contributions must dogfood our own standards.

## Repository Boundaries
- `standards/` holds upstream authoritative style guides as read-only reference snapshots. Do not edit upstream wording inside `standards/`.
- `rules/` holds distilled, token-efficient AI rule modules derived from `standards/`. Keep each file concise, concrete, and under ~120 lines.
- `prompts/` holds stage-based Vibe Coding workflow templates. Keep placeholders explicit (`{{LANGUAGE_AND_STANDARD}}`, `{{TARGET_SCOPE}}`).
- `adapters/` holds tool-specific drops (Cursor `.mdc`, Copilot instructions, Agent Skill `SKILL.md`).
- `toolchains/` holds valid, syntax-checked formatter/linter presets (TOML, JSON, ESM JS, XML).
- `cli/` and `tests/` must follow the **Google Python Style Guide** with zero third-party runtime dependencies.

## Verification Before Finishing
Always run both checks after modifying CodeBeauty:
```bash
python cli/codebeauty.py validate
python -m unittest discover -s tests -v
```
