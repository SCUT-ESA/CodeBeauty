#!/usr/bin/env python3
"""CodeBeauty CLI: Assemble big-tech coding rules, prompts, and toolchains.

This zero-dependency CLI applies CodeBeauty's distilled coding standards
(Alibaba Java Huangshan Edition, Google Python Style Guide, Google TypeScript,
Airbnb JS/React, and Alibaba F2E Spec) to any local repository.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from dataclasses import dataclass
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tomllib
import xml.etree.ElementTree as ET

START_MARKER = "<!-- CODEBEAUTY:START -->"
END_MARKER = "<!-- CODEBEAUTY:END -->"
MARKER_PATTERN = re.compile(
    rf"{re.escape(START_MARKER)}.*?{re.escape(END_MARKER)}",
    re.DOTALL,
)

REPO_ROOT = Path(__file__).resolve().parent.parent

SUPPORTED_LANGUAGES: tuple[str, ...] = ("java", "python", "frontend")
SUPPORTED_TOOLS: tuple[str, ...] = ("agents", "claude", "cursor", "copilot", "skill")

LANGUAGE_STANDARDS: dict[str, str] = {
    "java": "Java / 阿里巴巴 Java 开发手册（黄山版）",
    "python": "Python / Google Python Style Guide",
    "frontend": "Frontend (TS/JS/React/HTML/CSS) / Google TS + Airbnb + 阿里前端规约",
}

LANGUAGE_RULE_FILES: dict[str, tuple[str, ...]] = {
    "java": ("rules/java/alibaba-java.md",),
    "python": ("rules/python/google-python.md",),
    "frontend": (
        "rules/frontend/typescript-react.md",
        "rules/frontend/html-css-ui.md",
    ),
}

CURSOR_RULE_FILES: dict[str, str] = {
    "core": "adapters/cursor/00-codebeauty-core.mdc",
    "java": "adapters/cursor/10-codebeauty-java.mdc",
    "python": "adapters/cursor/20-codebeauty-python.mdc",
    "frontend": "adapters/cursor/30-codebeauty-frontend.mdc",
}

TOOLCHAIN_MAPPINGS: dict[str, tuple[tuple[str, str], ...]] = {
    "python": (("toolchains/python/ruff.toml", "ruff.toml"),),
    "frontend": (
        ("toolchains/frontend/biome.json", "biome.json"),
        ("toolchains/frontend/tsconfig.strict.json", "tsconfig.strict.json"),
    ),
    "java": (("toolchains/java/checkstyle-alibaba.xml", "config/checkstyle/checkstyle.xml"),),
}

PROMPT_STAGE_FILES: dict[str, str] = {
    "plan": "prompts/01-plan-architecture.md",
    "implement": "prompts/02-implement-clean.md",
    "refactor": "prompts/03-readability-refactor.md",
    "review": "prompts/04-code-review-audit.md",
    "untangle": "prompts/05-legacy-untangle.md",
}

LANGUAGE_DETECTION_MARKERS: dict[str, tuple[str, ...]] = {
    "java": ("pom.xml", "build.gradle", "build.gradle.kts", "mvnw", "gradlew"),
    "python": ("pyproject.toml", "requirements.txt", "setup.py", "Pipfile", "uv.lock"),
    "frontend": (
        "package.json",
        "tsconfig.json",
        "vite.config.ts",
        "vite.config.js",
        "next.config.js",
        "next.config.mjs",
    ),
}

LANGUAGE_EXTENSIONS: dict[str, tuple[str, ...]] = {
    "java": (".java",),
    "python": (".py",),
    "frontend": (".ts", ".tsx", ".js", ".jsx", ".vue", ".html", ".css"),
}

IGNORED_SCAN_DIRS: frozenset[str] = frozenset(
    {
        ".git",
        "node_modules",
        "__pycache__",
        ".venv",
        "venv",
        "dist",
        "build",
        "target",
        ".gradle",
        ".idea",
    }
)

MAX_SOURCE_SCAN_FILES = 400


@dataclass(frozen=True)
class SyncAction:
    """Represents a planned or executed file synchronization action."""

    status: str
    destination: Path
    detail: str


@dataclass(frozen=True)
class AuditItem:
    """Represents one check result from auditing a target repository."""

    category: str
    passed: bool
    message: str


@dataclass(frozen=True)
class InitOptions:
    """Parsed options for the `init` subcommand."""

    target_dir: Path
    languages: tuple[str, ...]
    tools: tuple[str, ...]
    include_toolchain: bool
    dry_run: bool
    force: bool


def detect_languages(target_dir: Path) -> list[str]:
    """Detects supported languages present in `target_dir`.

    Checks top-level build manifests first, then falls back to scanning a bounded
    number of source files outside ignored directories.

    Args:
        target_dir: Directory to inspect.

    Returns:
        Sorted list of detected language keys in canonical order.
    """
    detected: set[str] = set()
    for language, markers in LANGUAGE_DETECTION_MARKERS.items():
        if any((target_dir / marker).exists() for marker in markers):
            detected.add(language)

    if len(detected) < len(SUPPORTED_LANGUAGES):
        _scan_source_extensions(target_dir, detected)

    return [lang for lang in SUPPORTED_LANGUAGES if lang in detected]


def _scan_source_extensions(target_dir: Path, detected: set[str]) -> None:
    """Scans source file extensions within `target_dir` up to a safe cap."""
    scanned = 0
    stack = [target_dir]
    while stack and scanned < MAX_SOURCE_SCAN_FILES:
        current = stack.pop()
        try:
            entries = sorted(current.iterdir(), key=lambda item: item.name)
        except OSError:
            continue

        for entry in entries:
            if entry.is_dir():
                if entry.name not in IGNORED_SCAN_DIRS:
                    stack.append(entry)
                continue

            scanned += 1
            suffix = entry.suffix.lower()
            for language, extensions in LANGUAGE_EXTENSIONS.items():
                if suffix in extensions:
                    detected.add(language)
            if scanned >= MAX_SOURCE_SCAN_FILES or len(detected) == len(SUPPORTED_LANGUAGES):
                return


def parse_csv_choices(
    raw_value: str,
    allowed: Sequence[str],
    allow_all: bool = False,
) -> list[str]:
    """Parses and validates a comma-separated list of CLI option values.

    Args:
        raw_value: Comma-separated user input string.
        allowed: Permitted canonical option values.
        allow_all: Whether `"all"` expands to every value in `allowed`.

    Returns:
        Deduplicated list preserving canonical order.

    Raises:
        ValueError: If any token is not in `allowed`.
    """
    tokens = [part.strip().lower() for part in raw_value.split(",") if part.strip()]
    if not tokens:
        raise ValueError("Value cannot be empty.")

    if allow_all and "all" in tokens:
        return list(allowed)

    invalid = [token for token in tokens if token not in allowed]
    if invalid:
        allowed_text = ", ".join(allowed)
        raise ValueError(f"Unsupported value(s): {', '.join(invalid)}. Allowed: {allowed_text}")

    return [item for item in allowed if item in tokens]


def assemble_agent_rules(repo_root: Path, languages: Sequence[str]) -> str:
    """Builds the marker-wrapped CodeBeauty Markdown block for `AGENTS.md`/`CLAUDE.md`.

    Args:
        repo_root: Root path of the CodeBeauty repository.
        languages: Selected language keys (e.g., `["python", "frontend"]`).

    Returns:
        Complete marker-wrapped Markdown string.
    """
    sections: list[str] = [
        START_MARKER,
        "<!-- Generated by CodeBeauty (https://github.com/SCUT-ESA/CodeBeauty). -->",
        "<!-- Re-run `codebeauty.py init` to refresh this section safely. -->",
        "",
        (repo_root / "rules/core/readability-core.md").read_text(encoding="utf-8").strip(),
    ]

    for language in languages:
        for rel_path in LANGUAGE_RULE_FILES[language]:
            content = (repo_root / rel_path).read_text(encoding="utf-8").strip()
            sections.extend(["", "---", "", content])

    sections.extend(["", END_MARKER])
    return "\n".join(sections) + "\n"


def upsert_marked_document(
    destination: Path,
    marked_block: str,
    title: str,
    dry_run: bool,
) -> SyncAction:
    """Creates or updates only the CodeBeauty marked block inside a Markdown file.

    Args:
        destination: Target file path (e.g., `AGENTS.md` or `CLAUDE.md`).
        marked_block: Content wrapped with `START_MARKER` and `END_MARKER`.
        title: Top-level heading used only when creating a brand-new file.
        dry_run: When True, computes the action without touching disk.

    Returns:
        SyncAction describing what was created, updated, or left unchanged.
    """
    if not destination.exists():
        new_content = (
            f"# {title}\n\n"
            "Project-specific instructions can be written outside the CodeBeauty markers.\n\n"
            f"{marked_block}"
        )
        if not dry_run:
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(new_content, encoding="utf-8")
        return SyncAction("create", destination, "Created with CodeBeauty rules block")

    existing = destination.read_text(encoding="utf-8")
    if START_MARKER in existing and END_MARKER in existing:
        updated = MARKER_PATTERN.sub(lambda _: marked_block.strip(), existing, count=1)
        if updated == existing:
            return SyncAction("unchanged", destination, "CodeBeauty block already up to date")
        if not dry_run:
            destination.write_text(updated, encoding="utf-8")
        return SyncAction("update", destination, "Updated CodeBeauty block in place")

    separator = "\n\n" if existing.endswith("\n") else "\n\n"
    updated = existing.rstrip() + separator + marked_block
    if not dry_run:
        destination.write_text(updated, encoding="utf-8")
    return SyncAction("append", destination, "Appended CodeBeauty block preserving existing rules")


def copy_static_asset(
    source: Path,
    destination: Path,
    dry_run: bool,
    force: bool,
) -> SyncAction:
    """Copies a static adapter or toolchain file safely into a target project."""
    if destination.exists() and not force:
        return SyncAction("skip", destination, "Already exists (use --force to overwrite)")

    status = "overwrite" if destination.exists() else "create"
    if not dry_run:
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
    rel_source = source.relative_to(REPO_ROOT).as_posix()
    return SyncAction(status, destination, f"Copied from {rel_source}")


def run_init(options: InitOptions, repo_root: Path = REPO_ROOT) -> list[SyncAction]:
    """Executes the `init` workflow and returns all file actions performed."""
    actions: list[SyncAction] = []
    block = assemble_agent_rules(repo_root, options.languages)

    if "agents" in options.tools:
        actions.append(
            upsert_marked_document(
                options.target_dir / "AGENTS.md",
                block,
                "Project Agent Guidelines",
                options.dry_run,
            )
        )

    if "claude" in options.tools:
        actions.append(
            upsert_marked_document(
                options.target_dir / "CLAUDE.md",
                block,
                "Claude Project Guidelines",
                options.dry_run,
            )
        )

    if "cursor" in options.tools:
        cursor_keys = ["core", *options.languages]
        for key in cursor_keys:
            src = repo_root / CURSOR_RULE_FILES[key]
            dst = options.target_dir / ".cursor/rules" / src.name
            actions.append(copy_static_asset(src, dst, options.dry_run, options.force))

    if "copilot" in options.tools:
        src = repo_root / "adapters/copilot/copilot-instructions.md"
        dst = options.target_dir / ".github/copilot-instructions.md"
        actions.append(copy_static_asset(src, dst, options.dry_run, options.force))

    if "skill" in options.tools:
        src = repo_root / "adapters/skills/code-beauty/SKILL.md"
        dst = options.target_dir / ".agents/skills/code-beauty/SKILL.md"
        actions.append(copy_static_asset(src, dst, options.dry_run, options.force))

    if options.include_toolchain:
        for language in options.languages:
            for src_rel, dst_rel in TOOLCHAIN_MAPPINGS[language]:
                src = repo_root / src_rel
                dst = options.target_dir / dst_rel
                actions.append(copy_static_asset(src, dst, options.dry_run, options.force))

    return actions


def render_prompt(
    stage: str,
    language: str | None = None,
    scope: str | None = None,
    repo_root: Path = REPO_ROOT,
) -> str:
    """Renders a workflow prompt template with optional language and scope substitutions.

    Args:
        stage: Prompt stage key (`plan`, `implement`, `refactor`, `review`, `untangle`).
        language: Optional language key or `"all"`.
        scope: Optional target file or diff scope text.
        repo_root: Root directory of CodeBeauty.

    Returns:
        Ready-to-paste prompt text extracted from the Markdown code block.
    """
    prompt_path = repo_root / PROMPT_STAGE_FILES[stage]
    raw_doc = prompt_path.read_text(encoding="utf-8")

    code_block_match = re.search(r"```markdown\s*\n(.*?)\n```", raw_doc, re.DOTALL)
    body = code_block_match.group(1) if code_block_match else raw_doc

    if language:
        if language == "all":
            standard_text = "；".join(LANGUAGE_STANDARDS.values())
        else:
            standard_text = LANGUAGE_STANDARDS[language]
        body = body.replace("{{LANGUAGE_AND_STANDARD}}", standard_text)

    if scope:
        body = body.replace("{{TARGET_SCOPE}}", scope)
        body = body.replace("{{TARGET_PATHS}}", scope)

    return body.strip() + "\n"


def copy_to_clipboard(text: str) -> bool:
    """Copies text to the system clipboard when a platform utility is available."""
    commands: list[list[str]]
    if sys.platform == "win32":
        commands = [["clip"]]
    elif sys.platform == "darwin":
        commands = [["pbcopy"]]
    else:
        commands = [["wl-copy"], ["xclip", "-selection", "clipboard"], ["xsel", "--clipboard"]]

    for command in commands:
        if shutil.which(command[0]) is None:
            continue
        encoding = "utf-16le" if sys.platform == "win32" else "utf-8"
        result = subprocess.run(
            command,
            input=text.encode(encoding),
            check=False,
            capture_output=True,
        )
        if result.returncode == 0:
            return True
    return False


def audit_project(target_dir: Path) -> tuple[list[str], list[AuditItem]]:
    """Audits a target repository for AI readability rules and deterministic toolchains."""
    languages = detect_languages(target_dir)
    items: list[AuditItem] = []

    ai_rule_paths = [
        target_dir / "AGENTS.md",
        target_dir / "CLAUDE.md",
        target_dir / ".github/copilot-instructions.md",
    ]
    cursor_rules_dir = target_dir / ".cursor/rules"
    has_cursor_rules = cursor_rules_dir.is_dir() and any(cursor_rules_dir.glob("*.mdc"))
    found_ai = [path.name for path in ai_rule_paths if path.exists()]
    if has_cursor_rules:
        found_ai.append(".cursor/rules/*.mdc")

    items.append(
        AuditItem(
            category="AI Rules",
            passed=bool(found_ai),
            message=(
                f"Detected: {', '.join(found_ai)}"
                if found_ai
                else "No AGENTS.md / CLAUDE.md / .cursor/rules found. Run `codebeauty.py init`."
            ),
        )
    )

    if "python" in languages:
        has_ruff = (
            _file_contains(target_dir / "pyproject.toml", "[tool.ruff]")
            or (target_dir / "ruff.toml").exists()
            or (target_dir / "pyproject.ruff.toml").exists()
        )
        items.append(
            AuditItem(
                category="Python Toolchain",
                passed=has_ruff,
                message=(
                    "Ruff configuration detected."
                    if has_ruff
                    else "Missing Ruff config. Add `toolchains/python/pyproject.ruff.toml`."
                ),
            )
        )

    if "frontend" in languages:
        has_fe_lint = any(
            (target_dir / name).exists()
            for name in (
                "biome.json",
                "biome.jsonc",
                "eslint.config.mjs",
                "eslint.config.js",
                ".eslintrc.json",
                ".eslintrc.js",
            )
        )
        items.append(
            AuditItem(
                category="Frontend Lint/Format",
                passed=has_fe_lint,
                message=(
                    "Biome or ESLint configuration detected."
                    if has_fe_lint
                    else "Missing Biome/ESLint config. Add `toolchains/frontend/biome.json`."
                ),
            )
        )

        has_strict_ts = (
            _file_contains(target_dir / "tsconfig.json", '"strict": true')
            or (target_dir / "tsconfig.strict.json").exists()
        )
        items.append(
            AuditItem(
                category="TypeScript Strictness",
                passed=has_strict_ts,
                message=(
                    "Strict TypeScript config detected."
                    if has_strict_ts
                    else "Enable `strict: true` in `tsconfig.json` (see `tsconfig.strict.json`)."
                ),
            )
        )

    if "java" in languages:
        has_checkstyle = any(
            (target_dir / rel).exists()
            for rel in (
                "checkstyle.xml",
                "config/checkstyle/checkstyle.xml",
            )
        )
        items.append(
            AuditItem(
                category="Java Checkstyle",
                passed=has_checkstyle,
                message=(
                    "Checkstyle XML configuration detected."
                    if has_checkstyle
                    else "Missing Checkstyle config. Add `toolchains/java/checkstyle-alibaba.xml`."
                ),
            )
        )

    return languages, items


def _file_contains(path: Path, needle: str) -> bool:
    """Returns True if `path` exists and contains `needle`."""
    if not path.is_file():
        return False
    try:
        return needle in path.read_text(encoding="utf-8")
    except OSError:
        return False


def validate_repository(repo_root: Path = REPO_ROOT) -> list[str]:
    """Validates internal integrity of CodeBeauty rules, prompts, adapters, and toolchains.

    Args:
        repo_root: Root path of the CodeBeauty repository.

    Returns:
        List of error messages. Empty list indicates a healthy repository.
    """
    errors: list[str] = []

    required_files = [
        "README.md",
        "AGENTS.md",
        "LICENSE",
        "standards/SOURCES.md",
        "standards/java/alibaba-java-coding-guidelines.pdf",
        "standards/java/alibaba-java-coding-guidelines.md",
        "standards/python/google-python-style-guide.md",
        "standards/frontend/airbnb/javascript-style-guide.md",
        "standards/frontend/airbnb/react-style-guide.md",
        "standards/frontend/google/typescript-style-guide.md",
        "standards/frontend/alibaba/typescript.md",
        "standards/frontend/alibaba/react.md",
        "rules/core/readability-core.md",
        "adapters/copilot/copilot-instructions.md",
        "adapters/skills/code-beauty/SKILL.md",
        *CURSOR_RULE_FILES.values(),
        *PROMPT_STAGE_FILES.values(),
    ]
    for rule_tuple in LANGUAGE_RULE_FILES.values():
        required_files.extend(rule_tuple)
    for mapping_tuple in TOOLCHAIN_MAPPINGS.values():
        required_files.extend(src for src, _ in mapping_tuple)

    for rel in sorted(set(required_files)):
        target = repo_root / rel
        if not target.is_file() or target.stat().st_size == 0:
            errors.append(f"Missing or empty required file: {rel}")

    _validate_structured_configs(repo_root, errors)
    _validate_frontmatter(repo_root, errors)
    return errors


def _validate_structured_configs(repo_root: Path, errors: list[str]) -> None:
    """Parses TOML, JSON, and XML toolchain presets to guarantee valid syntax."""
    for rel in (
        "pyproject.toml",
        "toolchains/python/ruff.toml",
        "toolchains/python/pyproject.ruff.toml",
    ):
        toml_path = repo_root / rel
        if toml_path.is_file():
            try:
                tomllib.loads(toml_path.read_text(encoding="utf-8"))
            except tomllib.TOMLDecodeError as exc:
                errors.append(f"Invalid TOML in {rel}: {exc}")

    for rel in (
        "toolchains/frontend/biome.json",
        "toolchains/frontend/tsconfig.strict.json",
    ):
        json_path = repo_root / rel
        if json_path.is_file():
            try:
                json.loads(json_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                errors.append(f"Invalid JSON in {rel}: {exc}")

    xml_path = repo_root / "toolchains/java/checkstyle-alibaba.xml"
    if xml_path.is_file():
        try:
            ET.fromstring(xml_path.read_text(encoding="utf-8"))
        except ET.ParseError as exc:
            errors.append(f"Invalid XML in {xml_path.name}: {exc}")


def _validate_frontmatter(repo_root: Path, errors: list[str]) -> None:
    """Checks YAML frontmatter headers on Cursor `.mdc` rules and `SKILL.md`."""
    frontmatter_files = [
        *CURSOR_RULE_FILES.values(),
        "adapters/skills/code-beauty/SKILL.md",
    ]
    for rel in frontmatter_files:
        path = repo_root / rel
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        if not text.startswith("---\n") or "\n---\n" not in text[4:]:
            errors.append(f"Missing valid YAML frontmatter delimiter in {rel}")


def _build_parser() -> argparse.ArgumentParser:
    """Constructs the argument parser for all CodeBeauty subcommands."""
    parser = argparse.ArgumentParser(
        prog="codebeauty",
        description="CodeBeauty: Big-tech coding standards & Vibe Coding readability system.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_parser = subparsers.add_parser(
        "init",
        help="Install or update CodeBeauty rules, adapters, and toolchains in a project.",
    )
    init_parser.add_argument(
        "--target",
        type=Path,
        default=Path("."),
        help="Target project directory (default: current directory).",
    )
    init_parser.add_argument(
        "--lang",
        default="auto",
        help="Comma-separated languages (java,python,frontend), 'all', or 'auto' (default).",
    )
    init_parser.add_argument(
        "--tools",
        default="agents",
        help="Comma-separated targets: agents,claude,cursor,copilot,skill,all (default: agents).",
    )
    init_parser.add_argument(
        "--toolchain",
        action="store_true",
        help="Also copy deterministic formatter/linter config presets.",
    )
    init_parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview planned file operations without modifying disk.",
    )
    init_parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing static adapter or toolchain files.",
    )

    prompt_parser = subparsers.add_parser(
        "prompt",
        help="Render a stage-specific Vibe Coding workflow prompt.",
    )
    prompt_parser.add_argument(
        "stage",
        choices=tuple(PROMPT_STAGE_FILES.keys()),
        help="Workflow stage prompt to render.",
    )
    prompt_parser.add_argument(
        "--lang",
        choices=(*SUPPORTED_LANGUAGES, "all"),
        default=None,
        help="Optional language standard to fill into the prompt.",
    )
    prompt_parser.add_argument(
        "--scope",
        default=None,
        help="Optional target file path or git diff range.",
    )
    prompt_parser.add_argument(
        "--copy",
        action="store_true",
        help="Copy the rendered prompt directly to the clipboard.",
    )

    check_parser = subparsers.add_parser(
        "check",
        help="Audit a target project for AI rules and deterministic linter/type configs.",
    )
    check_parser.add_argument(
        "--target",
        type=Path,
        default=Path("."),
        help="Target project directory (default: current directory).",
    )

    subparsers.add_parser("list", help="List bundled standards, rules, prompts, and toolchains.")
    subparsers.add_parser("validate", help="Validate CodeBeauty repository integrity.")
    return parser


def _handle_init(args: argparse.Namespace) -> int:
    """Runs the `init` CLI command and prints a summary table."""
    target_dir = args.target.resolve()
    if not target_dir.exists():
        print(f"Error: target directory does not exist: {target_dir}", file=sys.stderr)
        return 1

    if args.lang.strip().lower() == "auto":
        languages = detect_languages(target_dir)
        if not languages:
            print("No language manifests detected; applying core readability rules only.")
    else:
        languages = parse_csv_choices(args.lang, SUPPORTED_LANGUAGES, allow_all=True)

    tools = parse_csv_choices(args.tools, SUPPORTED_TOOLS, allow_all=True)
    options = InitOptions(
        target_dir=target_dir,
        languages=tuple(languages),
        tools=tuple(tools),
        include_toolchain=args.toolchain,
        dry_run=args.dry_run,
        force=args.force,
    )

    actions = run_init(options)
    mode = "[DRY-RUN] " if options.dry_run else ""
    lang_summary = ", ".join(options.languages) if options.languages else "core-only"
    print(f"{mode}CodeBeauty init -> {target_dir} (languages: {lang_summary})")
    for action in actions:
        rel_dest = action.destination.relative_to(target_dir).as_posix()
        print(f"  [{action.status.upper():9}] {rel_dest} — {action.detail}")
    return 0


def _handle_prompt(args: argparse.Namespace) -> int:
    """Runs the `prompt` CLI command."""
    rendered = render_prompt(args.stage, language=args.lang, scope=args.scope)
    print(rendered)
    if args.copy:
        if copy_to_clipboard(rendered):
            print("[Copied prompt to clipboard]", file=sys.stderr)
        else:
            print("[Warning] Clipboard utility not available; printed to stdout.", file=sys.stderr)
    return 0


def _handle_check(args: argparse.Namespace) -> int:
    """Runs the `check` CLI command."""
    target_dir = args.target.resolve()
    if not target_dir.exists():
        print(f"Error: target directory does not exist: {target_dir}", file=sys.stderr)
        return 1

    languages, items = audit_project(target_dir)
    lang_text = ", ".join(languages) if languages else "none detected"
    print(f"CodeBeauty Audit -> {target_dir} (detected languages: {lang_text})")
    passed_count = 0
    for item in items:
        mark = "PASS" if item.passed else "WARN"
        if item.passed:
            passed_count += 1
        print(f"  [{mark}] {item.category}: {item.message}")

    print(f"Readiness score: {passed_count}/{len(items)}")
    return 0


def _handle_list() -> int:
    """Prints all modules bundled in CodeBeauty."""
    print("CodeBeauty Modules")
    print("------------------")
    print("Languages :", ", ".join(SUPPORTED_LANGUAGES))
    print("Tools     :", ", ".join(SUPPORTED_TOOLS))
    print("Prompts   :", ", ".join(PROMPT_STAGE_FILES.keys()))
    print("\nStandards :")
    for key, label in LANGUAGE_STANDARDS.items():
        print(f"  - {key:8}: {label}")
    return 0


def _handle_validate() -> int:
    """Validates repository files and exits non-zero if any error is found."""
    errors = validate_repository()
    if errors:
        print("CodeBeauty validation FAILED:", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 1
    print(
        "CodeBeauty validation PASSED: "
        "all standards, rules, prompts, adapters, and configs are valid."
    )
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """Entry point for the CodeBeauty command-line interface."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "init":
            return _handle_init(args)
        if args.command == "prompt":
            return _handle_prompt(args)
        if args.command == "check":
            return _handle_check(args)
        if args.command == "list":
            return _handle_list()
        if args.command == "validate":
            return _handle_validate()
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
