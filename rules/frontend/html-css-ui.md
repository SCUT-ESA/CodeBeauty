# CodeBeauty Frontend UI: HTML / CSS / 样式结构可读性精炼

> 权威依据：`standards/frontend/google/html-css-style-guide.md`、`standards/frontend/alibaba/html.md`、`standards/frontend/alibaba/css.md`。

## 1. 语义化 HTML 与无障碍基础
- **用对标签而不是满屏 `div`**：导航用 `<nav>`、主内容用 `<main>`、独立卡片/文章用 `<article>`、可点击操作用 `<button type="button">`、页面跳转用 `<a href>`。
- **可访问性底线**：
  - 图片提供有意义的 `alt`（纯装饰图用 `alt=""`）；
  - 表单控件关联 `<label>` 或明确的 `aria-label`；
  - 禁止用 `<div onClick={...}>` 冒充按钮却不提供键盘焦点与语义角色。
- **控制 DOM 嵌套深度**：去掉无样式/无语义的多余包裹层，保持 JSX/HTML 树结构一目了然。

## 2. CSS / SCSS / CSS Modules 可读性
- **优先类选择器，拒绝高权重硬覆盖**：尽量使用扁平的类名（BEM 或 CSS Modules），选择器嵌套不超过 **3 层**，避免用 ID 选择器写样式，**严禁滥用 `!important`**。
- **设计 Token 统一管理**：颜色、字号、圆角、间距、阴影、层级（`z-index`）统一通过 CSS Custom Properties（`--color-primary`、`--space-md`）或主题配置定义，不在组件中散落硬编码色值与随意 `z-index: 99999`。
- **属性分组有序**：同一规则块内建议按「定位/布局 -> 盒模型 -> 排版 -> 视觉外观 -> 动效」顺序组织（或交给 Stylelint / Biome 自动排序）。
- **零单位省略与简写克制**：`0` 值不加单位（`margin: 0`）；只在真正需要覆盖所有边时使用简写属性，避免无意重置其他方向的值。

## 3. Tailwind CSS / 原子类可读性（若项目使用）
- **控制单行类名爆炸**：同一元素重复出现长串原子类（如按钮、卡片、输入框），应抽象为独立 UI 组件或语义变体（如 `cva` / 组件 `variant`），不要在十几个页面复制粘贴 200 字符的 `className`。
- **稳定排序与条件拼接**：使用 `clsx` / `cn` 工具函数清晰表达条件样式，避免复杂三元字符串拼接；启用官方类排序插件保持一致顺序。

## 4. 响应式与状态完备性
- 交互元素必须清晰定义 `hover`、`focus-visible`、`active`、`disabled` 状态，禁止粗暴写 `outline: none` 而不提供替代聚焦样式。
- 列表与异步视图应考虑空态（Empty）、加载态（Loading）、错误态（Error）与超长文本截断（`truncate` / `break-words`），防止布局被真实数据撑破。
