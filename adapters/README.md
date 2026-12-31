# 多工具适配层（Adapters）

不同 AI 编程工具加载规则的文件路径与格式各不相同。本目录提供主流工具的开箱即用适配模板，也可以通过 `cli/codebeauty.py init` 按目标项目技术栈一键装配。

| AI 编程工具 | 目标路径 | 适配方式 | 说明 |
| :--- | :--- | :--- | :--- |
| **Codex / Antigravity / OpenCode / T3 Code** | `<project>/AGENTS.md` | CLI 自动组装（支持增量更新） | 按项目语言拼装 Core + 对应语言规则，使用 `CODEBEAUTY` 标记块保护项目自有规则 |
| **Claude Code** | `<project>/CLAUDE.md` | CLI 自动组装（`--tools claude`） | 同上，独立维护或与 `AGENTS.md` 同步 |
| **Cursor** | `<project>/.cursor/rules/*.mdc` | `adapters/cursor/*.mdc` | 核心规则全局生效，语言规则按 `globs` 仅在打开对应后缀文件时按需加载，极省上下文 |
| **GitHub Copilot** | `<project>/.github/copilot-instructions.md` | `adapters/copilot/copilot-instructions.md` | 精简可读性总规则，直接对 Copilot Chat / Agent 生效 |
| **支持 Agent Skills 的代理**（Antigravity / Claude Code / Codex / Cursor 等） | `<skills-dir>/code-beauty/SKILL.md` | `adapters/skills/code-beauty/SKILL.md` | 按需触发的跨项目技能：自动执行规划、编写、可读性重构与分级审计 |
