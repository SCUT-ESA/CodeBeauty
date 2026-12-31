# 确定性工具链预设（Toolchains）

在 Vibe Coding 中，**最容易犯的错误是用自然语言提示词去约束缩进、引号和 import 排序**。CodeBeauty 推荐清晰分工：

- **交给工具（100% 确定性）**：代码格式化、导入排序、未使用变量、语法坑、类型检查、圈复杂度告警。
- **交给 AI（结构与语义判断）**：模块拆分、函数粒度、意图命名、业务注释、错误处理设计。

## 预设清单

| 技术栈 | 文件 | 推荐组合 | 说明 |
| :--- | :--- | :--- | :--- |
| **Python** | `python/ruff.toml` 与 `python/pyproject.ruff.toml` | `ruff` + `pyright` | `ruff.toml` 可直接放项目根目录即插即用；`pyproject.ruff.toml` 适合合并进已有 `pyproject.toml` |
| **前端（极速方案）** | `frontend/biome.json` + `frontend/tsconfig.strict.json` | `Biome` + `tsc --noEmit` | 单个二进制工具同时完成格式化与 Lint，极适合 AI 高频自动校验 |
| **前端（ESLint 方案）** | `frontend/eslint.config.mjs` + `frontend/tsconfig.strict.json` | `ESLint 9` + `typescript-eslint` + `Prettier` | 对齐 Google TS、Airbnb 与阿里前端规约的 Flat Config 起点 |
| **Java** | `java/checkstyle-alibaba.xml` + `java/spotless-snippet.gradle` | `Checkstyle` + `Spotless` + IDEA `P3C` 插件 | CI 门禁与本地自动格式化双保险 |

> 提示：使用 `python cli/codebeauty.py init --target <你的项目> --lang auto --toolchain` 会自动把对应技术栈的配置预设安全复制到目标项目（不会覆盖已有同名配置文件）。
