# CodeBeauty Python: Google Python Style Guide 核心精炼

> 权威依据：`standards/python/google-python-style-guide.md`（Google Python Style Guide 官方最新版）。

## 1. 导入与模块组织（Section 2.2）
- **仅导入模块或包**：优先 `import package.module` 或 `from package import module`，避免直接导入零散函数/变量导致命名来源不明（`typing`、`collections.abc`、`dataclasses` 及常见标准库类型除外）。
- **绝对导入与禁止通配符**：使用完整绝对路径导入，**严禁 `from x import *`**。
- **分组排序**：按「标准库 -> 第三方库 -> 本地项目模块」分组，由 `ruff` / `isort` 自动排序。
- **模块内无副作用**：模块导入时不做网络请求、磁盘写操作或可变全局状态初始化；脚本入口统一放在 `if __name__ == "__main__": main()` 中。

## 2. 类型注解与现代 Python（Section 2.21）
- **公开函数与方法必写完整类型注解**：所有参数与返回值都应标注类型（包括 `-> None`）；内部复杂变量在类型不直观时显式标注。
- **使用现代内置泛型（Python 3.10+）**：优先写 `list[str]`、`dict[str, int]`、`str | None`，接口参数优先接受抽象协议（`Sequence[str]`、`Mapping[str, Any]`、`Iterable[Path]`）而非死绑具体容器。
- **减少 `Any` 扩散**：只有在动态反序列化边界处才允许 `object` / `Any`，进入业务逻辑前应尽快收敛为强类型 `dataclass` / `TypedDict` / `Pydantic` 模型。

## 3. 语言陷阱红线（Section 2.4 / 2.7 / 2.12 / 2.14）
- **严禁可变默认参数**：绝不写 `def f(items: list[str] = []):`，统一改用 `items: list[str] | None = None` 并在函数体内初始化。
- **精准捕获异常**：禁止裸 `except:`，避免无理由吞掉 `Exception`；`try` 代码块保持最小范围，只包裹真正会抛异常的语句；资源（文件、锁、连接）必须用 `with` 上下文管理器管理。
- **克制推导式与 Lambda**：
  - 列表/字典推导式与生成器表达式**仅限单层清晰映射/过滤**；涉及多层循环或复杂条件时直接写显式 `for` 循环。
  - `lambda` 仅用于极短的单行回调（如 `key=lambda item: item.score`），需要起名或跨行时写 `def`。
- **条件表达式克制**：三元表达式 `a if cond else b` 必须可在一行内清晰读懂，禁止嵌套三元。
- **显式 `None` 判断与隐式真值**：判断是否为空对象一律使用 `is None` / `is not None`（不用 `== None`）；判断空序列/空字典优先用 `if not items:` 而非 `if len(items) == 0:`（注意区分 `0` 与 `None`）。

## 4. 命名与代码结构（Section 3.16）
- **命名规约**：
  - `module_name`、`package_name`、`function_name`、`variable_name` -> `snake_case`
  - `ClassName`、`ExceptionName` -> `CapWords`
  - `GLOBAL_CONSTANT_NAME` -> `UPPER_SNAKE_CASE`
  - 内部辅助函数/属性以单下划线开头 `_helper_name`（避免滥用双下划线 `__name` 触发名称改写）。
- **日志替代 `print`**：库与服务代码统一使用 `logging.getLogger(__name__)`，并采用延迟格式化（`logger.info("Loaded %d rules from %s", count, path)`）；CLI 面向用户的标准输出才使用 `print`。

## 5. Google 风格 Docstring 与注释（Section 3.8）
- **公开模块、类与函数必须具备 Google 风格 Docstring**：首行一句话摘要（祈使句），空一行后按需写 `Args:`、`Returns:`、`Raises:`。
- **简洁不啰嗦**：如果类型注解已经写清类型，Docstring 的 `Args` 聚焦**业务含义与约束**，不机械重复变量名。

```python
def load_rule_pack(root_dir: Path, language: str) -> str:
    """Loads and concatenates the core and language-specific rule files.

    Args:
        root_dir: Repository root containing the `rules/` directory.
        language: Normalized language identifier (e.g., "python", "java").

    Returns:
        Combined Markdown text ready for injection into an agent config.

    Raises:
        ValueError: If `language` is not supported.
    """
```

## 6. 验证闭环
- 格式化与静态检查：`ruff format --check . && ruff check .`
- 类型检查：`pyright` 或 `mypy`
- 单元测试：`pytest` 或 `python -m unittest discover -s tests -v`
