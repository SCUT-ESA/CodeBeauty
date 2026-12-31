# CodeBeauty Frontend: TypeScript / JavaScript / React 核心精炼

> 权威依据：`standards/frontend/google/typescript-style-guide.md`、`standards/frontend/airbnb/javascript-style-guide.md`、`standards/frontend/airbnb/react-style-guide.md`、`standards/frontend/alibaba/typescript.md`、`standards/frontend/alibaba/react.md`。

## 1. 变量、不可变性与现代 JS（Airbnb + Google）
- **默认 `const`，必要时 `let`，严禁 `var`**：最小化变量可变范围，降低阅读时的状态追踪心智负担。
- **偏好不可变更新**：数组与对象更新优先使用扩展运算符、`map`/`filter` 等纯操作，避免原地修改入参或 React State。
- **严格相等与显式布尔**：一律使用 `===` / `!==`；禁止隐式类型强转与 `eval`、`with`、`new Function`。
- **模块导出统一**：优先使用**具名导出（Named Exports）**，方便重构、自动补全与静态检索；避免桶文件（`index.ts`）导致循环依赖。
- **仅类型导入**：导入纯类型时显式使用 `import type { ... }`，保持编译产物干净。

## 2. TypeScript 严格类型体系（Google TS + 阿里 F2E）
- **严禁滥用 `any` 与 `@ts-ignore`**：未知外部输入使用 `unknown` + 类型守卫或 Schema 校验（如 Zod）收窄类型；万不得已绕过检查时用 `@ts-expect-error` 并写明原因。
- **对象模型优先 `interface`，联合/工具类型用 `type`**：公共 API 的入参与返回值显式声明清晰接口，禁止大段匿名嵌套对象字面量类型。
- **数组类型统一写法**（阿里 TS + Google TS）：
  - 简单类型使用 `T[]` / `readonly T[]`（如 `string[]`、`readonly User[]`）；
  - 复杂联合/函数/对象类型使用 `Array<T>` / `ReadonlyArray<T>`，避免 `(() => void)[]` 等括号噪音。
- **善用判别联合（Discriminated Unions）**：异步状态与业务分支用 `{ status: 'loading' } | { status: 'success'; data: T } | { status: 'error'; message: string }` 替代一堆相互冲突的可选布尔标志（`isLoading`, `isError`, `hasData`）。
- **克制类型体操**：复杂泛型与条件类型若无法在 10 秒内看懂，应拆出命名清晰的辅助类型并附简短注释。

## 3. React 组件与 Hooks 可读性（Airbnb React + 阿里 React）
- **单一职责与组件拆分**：单个组件文件尽量控制在 **150–200 行**以内；当 JSX 出现深层嵌套条件渲染或同时混杂数据获取、复杂计算与展示布局时，拆分为「容器/Custom Hook + 展示子组件」。
- **清晰的 Props 契约**：
  - 每个组件显式定义 `interface XxxProps`，解构取值并给出合理默认值；
  - 事件回调属性以 `on` 开头（`onSubmit`），组件内部处理函数以 `handle` 开头（`handleSubmit`）；
  - 避免层层透传无类型 `{...props}`。
- **Hooks 纪律**：
  - 严格遵守 Hooks 顶层调用规则与完整依赖数组，不手工注释屏蔽 `exhaustive-deps` 告警；
  - 能通过现有 state/props 直接派生的数值**不要存进 `useState` + `useEffect` 同步**，直接计算或按需 `useMemo`；
  - 将可复用的副作用、请求与状态逻辑抽离到 `useXxx` Custom Hook，保持组件 JSX 像目录一样易读。
- **渲染与列表规范**：列表 `key` 必须使用稳定业务 ID（非静态列表禁用数组 `index`）；条件渲染中避免 `{items.length && <List />}` 意外渲染数字 `0`，改写为 `{items.length > 0 && <List />}`。

## 4. 异步、错误处理与 Node / API 边界
- **优先 `async/await`**：避免多层 `.then()` 回调嵌套；独立并行请求使用 `Promise.all` / `Promise.allSettled`。
- **边界校验与错误状态**：请求失败必须向用户或调用方反馈明确状态，禁止空的 `.catch(() => {})`；请求取消或组件卸载时妥善处理 `AbortController`。

## 5. 命名与验证闭环
- 文件与组件：React 组件文件与组件名统一 `PascalCase`（`OrderSummaryCard.tsx`），普通工具模块与 Hook 用 `camelCase` 或 `kebab-case`（项目内保持唯一约定，Hook 以 `use` 开头）。
- 每次改动后运行：`tsc --noEmit` + `biome check`（或 `eslint . && prettier --check .`）+ 单元测试。
