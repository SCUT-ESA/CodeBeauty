# 权威编程规范原文溯源表

本目录收录的文档是 **CodeBeauty** 精炼规则库（`rules/`）与工具链预设（`toolchains/`）的权威基准（Single Source of Truth）。日常 Vibe Coding 请优先加载 `rules/` 中的精炼规则，仅在遇到边界争议或需要查阅完整反例时检索本目录原文。

| 领域 | 本地文件 | 上游权威来源 | 说明 |
| :--- | :--- | :--- | :--- |
| **Java** | `java/alibaba-java-coding-guidelines.pdf` | [alibaba/p3c](https://github.com/alibaba/p3c) | 《阿里巴巴 Java 开发手册（黄山版）》官方 PDF |
| **Java** | `java/alibaba-java-coding-guidelines.md` | [Castlebin/alibaba-java-coding-guidelines](https://github.com/Castlebin/alibaba-java-coding-guidelines) | 基于官方黄山版 v1.7.1 转录的结构化 Markdown，方便 AI 按章检索 |
| **Python** | `python/google-python-style-guide.md` | [google/styleguide (`pyguide.md`)](https://github.com/google/styleguide/blob/gh-pages/pyguide.md) | Google Python Style Guide 官方持续维护版（Python 3） |
| **前端 · 阿里** | `frontend/alibaba/*.md` | [alibaba/f2e-spec](https://github.com/alibaba/f2e-spec) | 阿里巴巴前端规约中文版，含通用、HTML、CSS、JS、TS、React、Node 共 7 篇 |
| **前端 · Airbnb** | `frontend/airbnb/javascript-style-guide.md` | [airbnb/javascript](https://github.com/airbnb/javascript) | 全球 JavaScript 社区事实标准 |
| **前端 · Airbnb** | `frontend/airbnb/react-style-guide.md` | [airbnb/javascript/react](https://github.com/airbnb/javascript/tree/master/react) | Airbnb React 与 JSX 编写规范 |
| **前端 · Google** | `frontend/google/typescript-style-guide.md` | [google/styleguide (`tsguide.md`)](https://github.com/google/styleguide/blob/gh-pages/tsguide.md) | Google TS/JS 合并规范（官方现行主文档，类型系统约束严谨） |
| **前端 · Google** | `frontend/google/javascript-style-guide.md` | [google/styleguide (`jsguide.md`)](https://github.com/google/styleguide/blob/gh-pages/jsguide.md) | Google JS 历史规范（官方已归档并入 `tsguide.md`） |
| **前端 · Google** | `frontend/google/html-css-style-guide.md` | [google/styleguide (`htmlcssguide.md`)](https://github.com/google/styleguide/blob/gh-pages/htmlcssguide.md) | Google HTML 与 CSS 编写规范 |

## 版权与使用说明

本目录下各原文的知识产权均归原作者及对应开源项目所有（Alibaba、Google、Airbnb 等）。CodeBeauty 仓库自身原创的精炼规则、工作流提示词、多工具适配器、工具链预设与 CLI 代码采用根目录 `LICENSE`（MIT）发布。
