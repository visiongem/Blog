# 合集规则：Android / Kotlin 技术分享

> 对应公众号 Android 技术合集。覆盖所有 Android / Kotlin 相关技术分享（基础概念、Kotlin 语言与协程/Flow、Jetpack Compose、架构与性能调优、面试题与真实面试复盘），不只局限于面试题。

## 1. 元数据与平台约定
- **对应 frontmatter**：`series: "Android 技术分享"`（可按公众号实际合集名同步调整），`categories: ["Android"]`
- **公众号导出主题**：`blueMountain`（前端之巅同款，适合代码与技术排版）
- **常用标签池**：`Android`、`Kotlin`、`协程`、`Flow`、`Jetpack Compose`、`MVVM`、`性能优化`、`面试`、`adb`

## 2. 定位与读者边界
- **覆盖范围**：
  - Android 日常开发基础与调试工具（如 `adb`、构建/性能排查）；
  - Kotlin 语言特性、类型系统、协程作用域、异常处理与 Flow；
  - Jetpack Compose 状态管理与副作用、Android 架构选型（MVVM / MVI / UseCase）；
  - Android 高频原理面试题与真实面试复盘。
- **目标读者**：1–5 年 Android / Kotlin 开发者，或正在查漏补缺、准备面试的客户端工程师。
- **表达边界**：
  - 代码示例优先用简洁可运行的 Kotlin（必要时标注对应 API / 协程版本），不写冗长模板代码；
  - 讲原理时先给「业务里会遇到什么坑 / 现象」，再下钻源码机制，避免一上来堆源码行号；
  - 技术结论需核对官方文档或真实行为，不臆测底层实现。

## 3. 标题、结构与风格约定
- **标题策略**：优先从「具体困惑 / 反直觉坑点 / 真实场景」切入（如 *async() 的异常到底什么时候抛？*、*你的 Android 项目真的需要 UseCase 吗？*），面试汇总类清楚标明问题数与核心关键词。
- **正文结构**：
  - 原理/实战篇：具体场景或踩坑现象 → 常见误区 → 底层原因与正确写法 → 一句话选型/避坑清单；
  - 面试篇：按高频追问链路组织，每题先给「面试官想听的结论」，再展开机制与落地案例。
- **配图规范**：结构图、时序图或状态流转图优先清晰简洁，图床路径遵循 `BlogImages` 规则。

## 4. 已发篇目与衔接表（17 篇）

| # | 文件 | 子脉络 | 标题 |
| --- | --- | --- | --- |
| 1 | `content/posts/adb-daily.md` | 日常工具与基础 | Android 开发最常用的 10 个 adb 命令 |
| 2 | `content/posts/Unit_and_Nothing_in_Kotlin.md` | Kotlin 语言与协程 | 记录 Kotlin 里 Unit 和 Nothing 的区别 |
| 3 | `content/posts/Type_Erasure.md` | Kotlin 语言与协程 | Java/Kotlin 中什么是类型擦除？为什么它会导致类型不安全？ |
| 4 | `content/posts/kotlin-coroutine-async-exception.md` | Kotlin 语言与协程 | Kotlin 协程里 async() 的异常，到底什么时候抛？ |
| 5 | `content/posts/kotlin-coroutine-scope.md` | Kotlin 语言与协程 | Android 中 viewModelScope、lifecycleScope、GlobalScope：协程作用域怎么选？ |
| 6 | `content/posts/flow-drop-take.md` | Kotlin 语言与协程 | Kotlin Flow 截断四兄弟：drop、dropWhile、take、takeWhile |
| 7 | `content/posts/ViewModel_and_MVVM.md` | 架构与 Compose | Android 开发里如何理解 ViewModel？ |
| 8 | `content/posts/Android-UseCase-error_use.md` | 架构与 Compose | 你的 Android 项目，真的需要 UseCase 吗？ |
| 9 | `content/posts/compose-side-effects.md` | 架构与 Compose | Jetpack Compose 副作用详解 |
| 10 | `content/posts/android_interview12.md` | 面试与复盘 | Android 开发面经 12 问 |
| 11 | `content/posts/android_interview10.md` | 面试与复盘 | Android 面试高频十问：从组件、协程到 Compose |
| 12 | `content/posts/kotlin-coroutines-interview.md` | 面试与复盘 | Kotlin 与协程面试 15 问：从 launch、async 到 StateFlow |
| 13 | `content/posts/android-flow-mvvm-mvi-interview.md` | 面试与复盘 | Android 事件通信与架构面试 12 问：从 EventBus、Flow 到 MVVM 与 MVI |
| 14 | `content/posts/android-message-mechanism-interview.md` | 面试与复盘 | Android 消息机制面试 12 问：从 Handler 到 epoll 与同步屏障 |
| 15 | `content/posts/android-scenario-interview.md` | 面试与复盘 | Android 场景面试 8 问：列表卡顿、ANR、内存与生命周期 |
| 16 | `content/posts/java-collections-concurrency-interview.md` | 面试与复盘 | Java 集合与并发面试 16 问：从 HashMap 扩容到 CAS 与 ABA |
| 17 | `content/posts/automotive-android-interview.md` | 面试与复盘 | 车企 Android 面试复盘｜从 WebSocket 保活问到 AIDL ANR |
