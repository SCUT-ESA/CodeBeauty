# CodeBeauty Vibe Coding 提示词工作流

规则文件（`rules/`）定义“好代码长什么样”，提示词工作流（`prompts/`）驱动 AI 在开发每个阶段落地这些标准。

## 推荐的 5 阶段闭环

```text
01-plan-architecture  ->  02-implement-clean  ->  03-readability-refactor  ->  04-code-review-audit
   （先定边界与接口）          （写清第一版+测试）         （独立可读性重构）              （大厂分级审计）
                                                              ↑
                                                （改造已有混乱代码先走：05-legacy-untangle）
```

## 提示词清单

| 编号 | 文件 | 适用时机 | 快捷输出命令 |
| :--- | :--- | :--- | :--- |
| 01 | `01-plan-architecture.md` | 新功能动工前，避免边写边堆补丁导致模块耦合 | `python cli/codebeauty.py prompt plan --lang python` |
| 02 | `02-implement-clean.md` | 计划确认后，按大厂规范编写高可读性首版代码与测试 | `python cli/codebeauty.py prompt implement --lang frontend` |
| 03 | `03-readability-refactor.md` | 功能跑通后单独执行一轮行为不变的可读性重构（收益最高） | `python cli/codebeauty.py prompt refactor --lang java` |
| 04 | `04-code-review-audit.md` | 提 PR 前或复查 AI 大段改动，按 P0 / P1 / P2 输出分级审查报告 | `python cli/codebeauty.py prompt review --lang python` |
| 05 | `05-legacy-untangle.md` | 面对已有的超长文件、高耦合“屎山”代码时安全拆解 | `python cli/codebeauty.py prompt untangle --lang frontend` |

> 提示：在 `prompt` 命令后加上 `--copy`（Windows / macOS / Linux 均支持），可直接将渲染好的提示词复制到剪贴板，粘贴到任意 AI 编程工具即可使用。
