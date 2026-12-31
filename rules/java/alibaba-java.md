# CodeBeauty Java: 阿里巴巴 Java 开发手册（黄山版）核心精炼

> 权威依据：`standards/java/alibaba-java-coding-guidelines.md`（《阿里巴巴 Java 开发手册（黄山版）》v1.7.1）。

## 1. 命名风格与分层规约
- **统一驼峰**：类名使用 `UpperCamelCase`（DO / BO / DTO / VO / AO / POJO / UID 等领域模型缩写保留全大写）；方法名、参数名、局部变量使用 `lowerCamelCase`；常量全大写下划线分隔（`MAX_STOCK_COUNT`）。
- **语义前缀一致**：
  - 抽象类以 `Abstract` 或 `Base` 开头；异常类以 `Exception` 结尾；测试类以被测类名加 `Test` 结尾。
  - POJO 类中的任何布尔类型变量**禁止加 `is` 前缀**（避免部分框架序列化解析异常）。
  - Service / DAO 层方法前缀：`get`（单对象）、`list`（多对象）、`count`（统计）、`save`/`insert`、`remove`/`delete`、`update`。
- **禁止拼音英文混拼与生僻缩写**：用标准英文完整词（如 `OrderCondition`，拒绝 `DingDanCond`）。
- **杜绝魔法值**：任何未经预先定义的常量不允许直接出现在业务判断中；常量按功能归类维护（缓存、业务枚举、系统配置）。

## 2. OOP 与空指针（NPE）防护
- **重写方法必加 `@Override`**：显式标明覆写关系，防止签名拼错变成重载。
- **包装类与字符串比较**：所有整型包装类对象比较一律用 `equals`（禁止 `==`）；判等时优先 `Objects.equals(a, b)` 或把非空常量放左侧。
- **浮点数精确计算**：涉及金额、汇率等精确数值必须用 `BigDecimal`，且优先用 `BigDecimal.valueOf(...)` 或 `new BigDecimal(String)`，禁止 `new BigDecimal(double)`；判等用 `compareTo` 而非 `equals`。
- **防御 NPE**：严禁使用 `Optional` 作为类字段或方法参数；调用可能返回 `null` 的外部接口或集合拆箱前必须显式判空；集合返回尽量返回空集合（`Collections.emptyList()` / `List.of()`）而非 `null`。
- **日期时间**：优先使用 `java.time`（`LocalDateTime`、`Instant`、`DateTimeFormatter`），禁止在多线程间共享 `SimpleDateFormat` 实例。

## 3. 集合处理红线
- **初始化容量**：已知规模时为 `HashMap` / `ArrayList` 指定合理初始容量，减少扩容开销。
- **Map 遍历用 `entrySet` / `forEach`**：需要同时访问键值时禁止用 `keySet` 二次 `get`。
- **安全删除**：禁止在 `foreach` 循环中直接调用集合的 `remove` / `add`，应使用 `Iterator.remove()` 或 `Collection.removeIf(...)`。
- **警惕视图集合**：`Arrays.asList()`、`List.subList()` 返回的是视图集合，对其修改会抛 `UnsupportedOperationException` 或影响原列表；需要独立集合时显式拷贝。
- **Stream `toMap` 防碰撞**：使用 `Collectors.toMap` 时必须提供合并函数 `(existing, replacement) -> replacement`，且注意 value 不能为 `null`。

## 4. 并发与线程安全
- **禁止使用 `Executors` 创建线程池**：必须通过 `ThreadPoolExecutor` 显式指定核心/最大线程数、有界队列、命名线程工厂和拒绝策略，防止 OOM。
- **线程命名**：创建线程或线程池时必须赋予有业务意义的名称（如 `order-sync-pool-%d`），方便排查线上堆栈。
- **`ThreadLocal` 必清理**：使用 `ThreadLocal` 后必须在 `finally` 块中调用 `remove()`，防止线程池复用导致内存泄漏与数据串号。
- **锁粒度最小化**：只在真正需要同步的临界区加锁；高并发场景优先考虑无锁结构、不可变对象或 `ConcurrentHashMap` / 原子类。

## 5. 异常、日志与数据库红线
- **不要用异常控制正常业务流程**：业务校验失败使用显式结果对象或状态码；捕获异常后**禁止空 catch**，且不可在 `finally` 块中使用 `return`。
- **日志规约**：
  - 使用 SLF4J 门面 + 占位符 `{}`（禁止字符串拼接），禁止在生产代码中使用 `System.out.println` 或 `e.printStackTrace()`。
  - 异常日志必须同时输出业务上下文参数与完整异常堆栈：`log.error("Failed to create order, orderId={}", orderId, ex);`。
- **数据库与 SQL**：禁止 `SELECT *`；MyBatis 动态参数统一使用 `#{}` 防止 SQL 注入；事务方法尽量短小，避免在 `@Transactional` 内执行远程 RPC 或耗时 IO。
- **注释**：类、类属性、类方法使用规范 Javadoc（`/** ... */`），枚举值必须注释说明含义；方法内部复杂逻辑使用单行注释解释业务意图。

## 6. 验证闭环
- 本地构建与测试：`mvn test` 或 `./gradlew test`
- 静态检查：运行 Checkstyle / Spotless 与 IDE Alibaba P3C 插件，确保无 Blocker / Critical 级告警。
