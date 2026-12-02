# Jetpack AppState Transform 官方资料核查

核查日期为 2026 年 11 月 26 日。范围是视频介绍的任务列表状态管理模式和它使用的 AndroidX API。

## API 与发布状态

- Jetpack AppState 是一组 AndroidX 库。视频使用的 `transform` 来自 Transform 库，Maven 坐标为 `androidx.appstate.transform:transform`，Kotlin 导入为 `androidx.appstate.transform.transform`。同组的 StateStore 是另一套 API，用于在多个组件间共享带类型的应用状态。 [AppState 官方介绍](https://developer.android.com/topic/libraries/architecture/appstate) · [Transform API 参考](https://developer.android.com/reference/kotlin/androidx/appstate/transform/package-summary)
- 首个 `1.0.0-alpha01` 发布于 2026 年 10 月 28 日。官方发布页当前列出的最新版本为 2026 年 11 月 18 日发布的 `1.0.0-alpha03`，稳定版、RC 和 Beta 栏为空。使用 `@Composable` 内容块的模块需要应用 Compose 编译器插件。 [官方发布说明](https://developer.android.com/jetpack/androidx/releases/appstate-transform) · [Gradle 配置说明](https://developer.android.com/topic/libraries/architecture/appstate/transform#api-overview)

## 工作机制

- `transform(initialValue, scope) { … }` 在指定协程作用域里运行一套无界面的 Composition，返回只读的 `State<R>`。输出起初为 `initialValue`，`onUpdate` 可接收上一次输出。读取某个 Compose 状态的 `.value` 或委托属性会登记对应依赖。依赖随实际执行分支变化。状态提交后，Compose 异步重新计算结果。 [Transform API 参考](https://developer.android.com/reference/kotlin/androidx/appstate/transform/package-summary) · [Compose 状态读追踪](https://developer.android.com/topic/libraries/architecture/appstate/state-beyond-ui#why-use-compose-state-beyond-the-ui)
- 传入 `viewModelScope` 会让变换及其中的上游订阅随 ViewModel 存活，在界面进入后台时仍可能继续运行。该重载默认采用 `Dispatchers.Default`。 `@Composable` 重载则随调用它的 UI Composition 存活。 [ViewModel 用法](https://developer.android.com/topic/libraries/architecture/appstate/transform#use-transform-in-a-viewmodel)
- 如果只是同步地从现有 `State<T>` 推导结果且无需 Compose effect，`derivedStateOf` 可以在读取 `.value` 时直接得到同一快照里的结果。需要 `LaunchedEffect`、`remember`、`collectAsState` 等组合能力时，`transform` 可以在非 UI 层搭建 Composition。 [官方选型对照](https://developer.android.com/topic/libraries/architecture/appstate/transform#choose-between-transform-derivedstateof-and-flow)
- `transform` 表达当前值。多次快速写入可以合并为一次重新计算，相等的连续结果可以跳过。需要逐条处理的事件、日志、累计运算或背压，仍适合用 `Flow`。`StateFlow` 本身也是合并最新值的状态容器。 [Transform 的 Flow 选择指南](https://developer.android.com/topic/libraries/architecture/appstate/transform#when-to-use-flow-instead-of-transform) · [Kotlin StateFlow 官方参考](https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/-state-flow/)

## 任务列表怎样接起来

1. ViewModel 保存两个独立的 Compose 状态 `query` 和 `hideCompleted`。用户可立即看到输入内容。用 `LaunchedEffect(query)` 等待 300 毫秒并更新实际查询词，输入改变时取消原先等待。 [官方防抖示例](https://developer.android.com/topic/libraries/architecture/appstate/transform#create-a-transform) · [LaunchedEffect 的取消规则](https://developer.android.com/develop/ui/compose/side-effects#launchedeffect)
2. 用 `remember(debouncedQuery)` 按实际查询词创建 Room 或 Repository 的 `Flow<List<Task>>`，再用 `collectAsState` 将查询结果读入 `transform`。筛选开关变化时，可直接过滤已有结果。它与 `remember` 的 key 无关，因此这一变化不必重新创建查询 Flow。 [官方任务列表 ViewModel 示例](https://developer.android.com/topic/libraries/architecture/appstate/state-beyond-ui#use-compose-state-in-a-viewmodel)
3. 将输入值、筛选开关、结果和加载状态组装成一个 `UiState`。界面层读取 `State<UiState>`，展示组件可以只接收普通 `UiState` 和事件回调，Preview 直接构造样例。 [单向数据流与 ViewModel 建议](https://developer.android.com/topic/architecture/recommendations#ui-layer) · [Transform ViewModel 示例](https://developer.android.com/topic/libraries/architecture/appstate/transform#use-transform-in-a-viewmodel)

## 视频里需要限定的说法

- 标准 `combine` 提供最多 5 个输入分别保留类型的重载。更多输入仍可走 `vararg` 或 `Iterable` 重载，转换块收到 `Array<T>`。同类型输入仍有类型信息，异构输入用共同类型时会失去每个位置的具体类型。 [Kotlin combine 官方参考](https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/combine.html)
- 分拆字段后，单个字段的写入与多个字段一起提交是两回事。`MutableStateFlow.update` 对单个状态执行原子更新。Compose 需要将相关字段一起写入时，可用 `Snapshot.withMutableSnapshot` 原子提交，例如修改查询词时一并清空选中项。 [Kotlin update 官方参考](https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/update.html) · [Compose 原子状态更新示例](https://developer.android.com/topic/libraries/architecture/appstate/state-beyond-ui#use-compose-state-in-a-viewmodel)
- 项目选型上，仍处于 Alpha 的 Transform 适合在确实需要混合多个 Compose 状态、Flow 与 effect 的屏幕试用。已有成熟 Flow 架构或者普通同步派生时，分别可以沿用 `StateFlow` 或使用 `derivedStateOf`。此项为基于发布状态和官方用法作出的工程判断。 [官方发布说明](https://developer.android.com/jetpack/androidx/releases/appstate-transform) · [Android 架构建议](https://developer.android.com/topic/architecture/recommendations#viewmodel) · [官方选型对照](https://developer.android.com/topic/libraries/architecture/appstate/transform#choose-between-transform-derivedstateof-and-flow)
