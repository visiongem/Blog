# Android 面试系列后三篇写作计划

接续 Kotlin 与协程、Java 集合与并发两篇，分别完成消息机制、实时列表场景、事件通信与架构。沿用现有 Hugo 文章格式，每题包含解释、适用条件和口述答案，结尾保留公众号署名。

## 第三篇 Android 消息机制

文件：`content/posts/android-message-mechanism-interview.md`

12 问：组件关系与线程切换、消息分发、epoll 等待与唤醒、延时消息、ThreadLocal 与 Looper、ThreadLocal 其他用途、同步屏障、优先执行、IdleHandler、Looper 与 ANR、任务清理与退出、Android 17 实现变化。

源码讲解固定到 AOSP android-14.0.0_r1；Android 17 的 DeliQueue 另作版本说明，不把旧实现当作永久契约。

## 第四篇 Android 场景面试

文件：`content/posts/android-scenario-interview.md`

终稿改为 8 问：列表卡顿、Bitmap OOM、内存泄漏、ANR、启动优化、滑动冲突、DiffUtil 与 payload、Flow 生命周期。场景与追问为基于公开面经考点的改编，附官方参考资料；保留旧文件名对应 URL 的 alias。

## 第五篇 事件通信与架构

文件：`content/posts/android-flow-mvvm-mvi-interview.md`

12 问：EventBus 选型、StateFlow／SharedFlow／Channel、回调桥接 Flow、SharedFlow 丢事件、生命周期收集、MVVM／MVI 场景、数据倒灌、MVI 刷新、并发意图、一次性事件、StateFlow 不刷新、架构测试。

MVVM 与 MVI 不写成互斥框架；数据倒灌分成 UI 回写环路、旧结果覆盖新状态、旧缓存重放三种问题。刷新示例说明并发策略、取消传播和状态提交条件。

## 执行与验收

1. 核对 AOSP、Android Developers、Kotlin API、EventBus 和 RxJava 官方资料。
2. 新建三篇正文，补充示例与官方链接，不添加虚构配图地址。
3. 复查技术条件、问题覆盖、代码和跨篇重复内容。
4. 检查 frontmatter、题号、代码围栏、链接、公众号结尾，执行 Hugo 构建。
5. 检查生成页的手机与桌面布局；文章示例不冒充经过真实 Android 项目集成测试的完整实现。

## 完成记录

- 三篇正文已完成，每篇 12 问，共 36 问，均保留公众号结尾。
- 官方资料与关键源码已核对；Android 14 的 MessageQueue、Handler、Looper 与 native Looper 按固定 tag 阅读，Android 17 另列 target SDK 条件。
- 原始回忆中的不确定术语已注明，没有将 single 的某一种解释冒充原题。
- 题号、口述答案、代码围栏、目录锚点和 38 个不同的外部资料链接已检查。
- Hugo 构建通过；主题有两条原有 LanguageDirection／LanguageCode 弃用提示。
- 390 像素手机与 1280 像素桌面布局已检查；表格已压缩，手机端无页面横向溢出，长代码块在块内滚动。
- 新文章启用中文计数，避免字数和阅读时长按英文分词低估。
- 示例按接口语义和代码逻辑复核，未在真实 Android 项目中编译或执行集成测试；文中的性能测试与故障回放是实施建议，不是已获得的实测结果。

当前状态：完成。
