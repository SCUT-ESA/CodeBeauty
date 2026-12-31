"""Unit and integrity tests for the CodeBeauty CLI and repository assets."""

from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from cli import codebeauty


class CodeBeautyRepositoryIntegrityTest(unittest.TestCase):
    """Ensures all bundled standards, rules, prompts, adapters, and configs are valid."""

    def test_repository_validation_passes(self) -> None:
        errors = codebeauty.validate_repository()
        self.assertEqual(errors, [])


class LanguageDetectionTest(unittest.TestCase):
    """Verifies manifest-based and source-extension language detection."""

    def test_detects_manifests_for_all_languages(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "pom.xml").write_text("<project/>", encoding="utf-8")
            (root / "pyproject.toml").write_text("[project]\nname='demo'\n", encoding="utf-8")
            (root / "package.json").write_text('{"name":"demo"}', encoding="utf-8")

            self.assertEqual(codebeauty.detect_languages(root), ["java", "python", "frontend"])

    def test_detects_from_nested_source_files_ignoring_vendor_dirs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src").mkdir()
            (root / "src/app.py").write_text("print('ok')\n", encoding="utf-8")
            (root / "node_modules/pkg").mkdir(parents=True)
            (root / "node_modules/pkg/index.js").write_text("export {};\n", encoding="utf-8")

            self.assertEqual(codebeauty.detect_languages(root), ["python"])


class InitAndIdempotencyTest(unittest.TestCase):
    """Tests `init` rule assembly, marker-safe updates, adapters, and toolchains."""

    def test_agents_md_upsert_preserves_custom_content_and_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            agents_path = root / "AGENTS.md"
            custom_header = "# My Project\n\nKeep custom architecture notes here.\n"
            agents_path.write_text(custom_header, encoding="utf-8")

            options = codebeauty.InitOptions(
                target_dir=root,
                languages=("python",),
                tools=("agents",),
                include_toolchain=False,
                dry_run=False,
                force=False,
            )

            first_run = codebeauty.run_init(options)
            self.assertEqual(first_run[0].status, "append")
            content_after_first = agents_path.read_text(encoding="utf-8")
            self.assertIn("Keep custom architecture notes here.", content_after_first)
            self.assertIn(codebeauty.START_MARKER, content_after_first)
            self.assertIn("Google Python Style Guide", content_after_first)

            second_run = codebeauty.run_init(options)
            self.assertEqual(second_run[0].status, "unchanged")

            updated_options = codebeauty.InitOptions(
                target_dir=root,
                languages=("java", "python"),
                tools=("agents",),
                include_toolchain=False,
                dry_run=False,
                force=False,
            )
            third_run = codebeauty.run_init(updated_options)
            self.assertEqual(third_run[0].status, "update")
            content_after_third = agents_path.read_text(encoding="utf-8")
            self.assertIn("Keep custom architecture notes here.", content_after_third)
            self.assertIn("阿里巴巴 Java 开发手册", content_after_third)
            self.assertEqual(content_after_third.count(codebeauty.START_MARKER), 1)

    def test_dry_run_writes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            options = codebeauty.InitOptions(
                target_dir=root,
                languages=("python", "frontend"),
                tools=("agents", "cursor", "copilot", "skill"),
                include_toolchain=True,
                dry_run=True,
                force=False,
            )
            actions = codebeauty.run_init(options)
            self.assertTrue(len(actions) > 5)
            self.assertEqual(list(root.iterdir()), [])

    def test_installs_all_adapters_and_toolchains_safely(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            options = codebeauty.InitOptions(
                target_dir=root,
                languages=("java", "python", "frontend"),
                tools=("agents", "claude", "cursor", "copilot", "skill"),
                include_toolchain=True,
                dry_run=False,
                force=False,
            )
            codebeauty.run_init(options)

            expected_paths = [
                "AGENTS.md",
                "CLAUDE.md",
                ".cursor/rules/00-codebeauty-core.mdc",
                ".cursor/rules/10-codebeauty-java.mdc",
                ".cursor/rules/20-codebeauty-python.mdc",
                ".cursor/rules/30-codebeauty-frontend.mdc",
                ".github/copilot-instructions.md",
                ".agents/skills/code-beauty/SKILL.md",
                "ruff.toml",
                "biome.json",
                "tsconfig.strict.json",
                "config/checkstyle/checkstyle.xml",
            ]
            for rel in expected_paths:
                self.assertTrue((root / rel).is_file(), f"Expected file missing: {rel}")

            # Running again without --force should skip existing static files.
            repeat_actions = codebeauty.run_init(options)
            statuses = {action.destination.name: action.status for action in repeat_actions}
            self.assertEqual(statuses["biome.json"], "skip")
            self.assertEqual(statuses["AGENTS.md"], "unchanged")


class PromptAndAuditTest(unittest.TestCase):
    """Verifies prompt rendering and project readiness auditing."""

    def test_render_prompt_substitutes_language_and_scope(self) -> None:
        rendered = codebeauty.render_prompt(
            stage="refactor",
            language="python",
            scope="src/service.py",
        )
        self.assertIn("Google Python Style Guide", rendered)
        self.assertIn("src/service.py", rendered)
        self.assertNotIn("{{LANGUAGE_AND_STANDARD}}", rendered)
        self.assertNotIn("{{TARGET_SCOPE}}", rendered)

    def test_audit_passes_after_full_init(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "pyproject.toml").write_text("[project]\nname='demo'\n", encoding="utf-8")
            (root / "package.json").write_text('{"name":"demo"}', encoding="utf-8")

            _, before_items = codebeauty.audit_project(root)
            self.assertTrue(any(not item.passed for item in before_items))

            options = codebeauty.InitOptions(
                target_dir=root,
                languages=("python", "frontend"),
                tools=("agents",),
                include_toolchain=True,
                dry_run=False,
                force=False,
            )
            codebeauty.run_init(options)

            _, after_items = codebeauty.audit_project(root)
            self.assertTrue(all(item.passed for item in after_items))


if __name__ == "__main__":
    unittest.main()
