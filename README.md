<div align="center">

# CodeBeauty

**面向 Vibe Coding 的大厂编程规范与代码可读性工程系统**

[![CI](https://img.shields.io/github/actions/workflow/status/SCUT-ESA/CodeBeauty/ci.yml?style=flat-square&label=CI&color=2563EB)](https://github.com/SCUT-ESA/CodeBeauty/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.11%2B-2563EB?style=flat-square)](https://www.python.org/)
[![Standards](https://img.shields.io/badge/Standards-Java%20%7C%20Python%20%7C%20Frontend-1E40AF?style=flat-square)](./standards/SOURCES.md)
[![License](https://img.shields.io/badge/License-MIT-0F172A?style=flat-square)](./LICENSE)

把阿里巴巴 Java 开发手册、Google Python 规范、Google TypeScript 规范、Airbnb 与阿里巴巴前端规约，<br/>
转化为 AI 读得懂的精炼规则、可执行的提示词闭环、多工具适配器与确定性 Lint 预设。

</div>

---

## 为什么做

在高频 Vibe Coding 中，代码常常运行正常却迅速失控：动辄两百行的长函数、四五层缩进的条件分支、随处可见的模糊变量名和废话注释，隔两天连作者本人都难以接手。直接把上百 KB 的大厂原文整篇塞进对话框，又会挤占上下文窗口，让关键约束被淹没。

**CodeBeauty** 把大厂规范拆解成一套轻量、可装配的工程体系：让 AI 专注结构清晰与语义表达，把机械格式化交给确定性工具链，通过一条命令就能把规范注入任意新旧仓库。

---

## 做了什么

| 层级 | 目录 | 核心内容 | 你能得到什么 |
| :--- | :--- | :--- | :--- |
| **权威原文库** | [`standards/`](./standards/SOURCES.md) | 收录阿里 Java 黄山版 PDF 与 Markdown、Google Python、Google TS 与 HTML CSS、Airbnb JS 与 React、阿里前端规约共 15 份官方文档 | 随时核对大厂原版条款与反例，确保每条精炼规则有据可查 |
| **高密度 AI 规则库** | [`rules/`](./rules/core/readability-core.md) | 提炼通用可读性总纲与 Java、Python、前端 5 份短规则模块，每份控制在百行以内 | 兼顾极低上下文开销与极高遵循度，专治 AI 常见脏代码毛病 |
| **五阶段提示词流** | [`prompts/`](./prompts/README.md) | 覆盖先规划、高质量实现、独立可读性重构、分级 Code Review 审计、历史长文件安全拆解 | 把零散对话升级为可复用的工程节奏，代码越改越清爽 |
| **多工具适配层** | [`adapters/`](./adapters/README.md) | 原生支持 `AGENTS.md`、`CLAUDE.md`、Cursor `.cursor/rules/*.mdc`、GitHub Copilot 与开放 Agent Skill | 一次沉淀，跨 Codex、Claude Code、Cursor、Antigravity 与 Copilot 通用 |
| **确定性工具链预设** | [`toolchains/`](./toolchains/README.md) | 内置 Ruff 与 Pyright、Biome 与严格 TSConfig、ESLint Flat Config、Java Checkstyle 与 Spotless 配置 | 让格式化、导入排序与基础缺陷检查实现百分之百自动化闭环 |
| **零依赖装配 CLI** | [`cli/codebeauty.py`](./cli/codebeauty.py) | 基于 Python 标准库，支持自动识别语言栈、标记块增量更新、提示词一键渲染复制与项目健康度体检 | 一条命令把整套系统接入目标项目，同时完整保留项目自有规范 |

---

## 怎么做的

1. **原文档与 AI 规则分离**：大厂原文完整保存在 `standards/` 作为唯一权威基准，日常注入 AI 上下文的则是 `rules/` 中按语言拆分的精炼清单，在节省上下文的同时精准覆盖卫语句、函数粒度、意图命名、类型收敛、显式错误处理与大厂红线。
2. **规则与工具链清晰分工**：缩进、引号、分号和导入排序全部交由 Ruff、Biome、ESLint、Checkstyle 与 Spotless 自动处理，AI 规则与提示词把注意力集中在模块边界、抽象层次与代码意图上。
3. **标记块幂等更新**：执行 `init` 生成 `AGENTS.md` 或 `CLAUDE.md` 时，CLI 仅维护 `<!-- CODEBEAUTY:START -->` 至 `<!-- CODEBEAUTY:END -->` 之间的区段，项目自身已有的架构说明与业务约定原样保留，后续升级规则也能一键无痛刷新。
4. **五阶段 Vibe Coding 闭环**：推荐按照「先定边界与接口 -> 写清首版与测试 -> 单独跑一轮行为不变的可读性重构 -> 分级审计」的节奏推进，把可读性打磨拆成独立步骤，避免首轮生成兼顾过多目标导致顾此失彼。

---

## 快速上手

### 1. 克隆仓库

```bash
git clone git@github.com:SCUT-ESA/CodeBeauty.git
cd CodeBeauty
```

### 2. 一键接入任意目标项目

自动识别目标项目的语言栈，并将精炼规则写入 `AGENTS.md`：

```bash
python cli/codebeauty.py init --target /path/to/your-project --lang auto --tools agents
```

同时装配 `AGENTS.md`、Cursor 按文件后缀加载的 `.mdc` 规则、Agent Skill 以及对应语言的 Lint 与格式化预设：

```bash
python cli/codebeauty.py init \
  --target /path/to/your-project \
  --lang auto \
  --tools agents,cursor,skill \
  --toolchain
```

想先看将要写入哪些文件，加上 `--dry-run` 即可安全预览。Windows PowerShell 用户也可以直接调用快捷脚本：

```powershell
.\cli\install.ps1 -Target E:\code\YourProject -Lang auto -Tools agents,cursor -Toolchain
```

### 3. 一键渲染并复制工作流提示词

```bash
# 功能跑通后，一键复制“独立可读性重构”提示词到剪贴板
python cli/codebeauty.py prompt refactor --lang python --scope "git diff main" --copy

# 新功能动工前，渲染“架构与接口规划”提示词
python cli/codebeauty.py prompt plan --lang frontend

# 提 PR 前，渲染“大厂规范分级审计”提示词
python cli/codebeauty.py prompt review --lang java --scope "src/main/java"
```

### 4. 为项目做可读性工程体检

```bash
python cli/codebeauty.py check --target /path/to/your-project
```

### 5. 自检本仓库与运行单元测试

```bash
python cli/codebeauty.py validate
python -m unittest discover -s tests -v
```

---

## 目录全景

```text
CodeBeauty/
├── standards/          # 15 份大厂官方规范原文与溯源表
├── rules/              # 高密度精炼 AI 规则：core、java、python、frontend
├── prompts/            # 五阶段 Vibe Coding 提示词工作流
├── adapters/           # Cursor .mdc、GitHub Copilot 与 code-beauty Agent Skill
├── toolchains/         # Ruff、Biome、ESLint、TSConfig、Checkstyle 与 Spotless 预设
├── cli/                # 零依赖 Python 装配引擎与 PowerShell、Bash 包装脚本
├── tests/              # 单元测试与全仓完整性自动校验
└── .github/workflows/  # GitHub Actions 持续验证工作流
```

---

## 维护者

<table>
  <tr>
    <td align="center">
      <a href="https://github.com/tianma-afk">
        <img src="https://avatars.githubusercontent.com/u/183824852?v=4" width="68" alt="tianma-afk" /><br />
        <b>Xiangbo Sun</b>
      </a><br />
      <a href="https://github.com/tianma-afk">@tianma-afk</a><br />
      <sub>SCUT-ESA · 系统设计与规则工程化</sub>
    </td>
  </tr>
</table>
