# Android 开发面经 12 题：官方资料核查笔记

用途：为 `content/posts/android_interview12.md` 的答案做事实校验。只列出容易答错、或需要限定条件的结论；链接均为 Android、Java、OkHttp/Retrofit 官方资料或 IETF 标准。

## 1. UI 主线程与线程切换

- Android 默认在应用主线程分发组件回调、事件和绘制；网络、数据库等长任务阻塞它会导致卡顿，数秒后可能触发 ANR。UI toolkit 也不是线程安全的，因此 View 更新必须回到 UI 线程。[Android 官方](https://developer.android.com/guide/components/processes-and-threads)
- 不要把“子线程不能更新 UI”表述为语言层面的绝对禁止；准确说法是 Android UI toolkit 非线程安全，应由 UI 线程操作。可用 `View.post`、`Activity.runOnUiThread`，或协程从 `Dispatchers.IO` 回到主线程。[官方示例](https://developer.android.com/guide/components/processes-and-threads)

## 2. Java/Kotlin 创建线程与线程池参数

- Java 可用 `Thread`、`Executor/ExecutorService`；Kotlin 协程不是“线程”，是由 `Dispatcher` 调度的协作式任务，阻塞 IO 应切到 `Dispatchers.IO`。[Android 官方线程示例](https://developer.android.com/guide/components/processes-and-threads)
- `ThreadPoolExecutor` 的七项构造参数是：`corePoolSize`、`maximumPoolSize`、`keepAliveTime`、`unit`、`workQueue`、`threadFactory`、`handler`。`threadFactory` 不是“核心参数”时可以使用有默认值的重载，但完整配置中确实存在。[Java API](https://docs.oracle.com/javase/8/docs/api/java/util/concurrent/ThreadPoolExecutor.html)
- 执行顺序不能只背“先核心线程、再队列、再最大线程”：当运行线程少于 core 时优先建线程；超过 core 后，仅在**队列满**且未到 maximum 时才扩容。无界队列会使 maximumPoolSize 基本失效，并可能无限堆积任务。[Java API](https://docs.oracle.com/javase/8/docs/api/java/util/concurrent/ThreadPoolExecutor.html)

## 3. 多进程、Binder 与 AIDL

- 默认同一应用组件在同一 Linux 进程和主线程；可在 manifest 用 `android:process` 指定独立进程。独立进程成本包括额外内存、初始化与跨进程通信，并且系统可在资源紧张时结束进程。[Android 官方](https://developer.android.com/guide/components/processes-and-threads)
- IPC 不是共享对象内存：Android 将调用和数据编组后跨进程传输，再在远端还原执行。[Android 官方](https://developer.android.com/guide/components/processes-and-threads)
- AIDL 的核心是以 `.aidl` 定义双方约定的接口，工具生成 `IBinder`/`Stub` 桥接代码，参数通过 `Parcel` 编组。它适合跨应用且服务端需要并发处理的 IPC；若不需要并发，官方建议优先考虑 `Messenger`，仅本进程则直接 Binder。[AIDL 官方](https://developer.android.com/develop/background-work/services/aidl) / [Bound Service 官方](https://developer.android.com/develop/background-work/services/bound-services)
- 远程 AIDL 调用在服务端 Binder 线程池执行，可能并发，服务实现必须线程安全；不能承诺它一定在主线程或某个调用方线程运行。[AIDL 官方](https://developer.android.com/develop/background-work/services/aidl)

## 4. 图片加载、内存与 LruCache

- Bitmap 常是应用中最大的内存消耗；解码和缩放会影响帧渲染。正确策略是按目标尺寸采样/解码、后台加载、内存与磁盘缓存，并控制生命周期；官方也建议一般业务用 Glide/Coil 之类库处理线程、缓存和高效解码。[Android 官方](https://developer.android.com/topic/performance/issues/bitmap-memory-usage)
- `LruCache` 以强引用保存最近使用对象，超出设定大小时淘汰最久未使用项；缓存的“大小”应按 bitmap 字节数通过 `sizeOf()` 计算，而不是只按张数。[Android 官方](https://developer.android.com/topic/performance/graphics/cache-bitmap)
- 不应把 SoftReference/WeakReference 当作可靠图片缓存；Android 官方明确不推荐，因为 GC 对其回收更激进。[Android 官方](https://developer.android.com/topic/performance/graphics/cache-bitmap)

## 5. WebView 跳转与资源控制

- `shouldOverrideUrlLoading` 主要用于对特定 URL 启动 Intent 或自定义处理；要让 WebView 自己加载的 URL 必须返回 `false`。不要在此回调中再次 `loadUrl`/`reload`，官方称会造成低效。[Android 官方](https://developer.android.com/develop/ui/views/layout/webapps/webview)
- “拦截跳转”还应说明安全边界：只对白名单 scheme/host 执行外跳，处理 `intent:` 等协议时校验可解析目标，避免把任意 URL 直接交给外部应用。此为根据官方回调用途作出的工程安全推论。

## 6. SQLite、Room、Cursor 与媒体数据

- Cursor 代表查询结果；应在使用结束后关闭。Android 文档的 Kotlin 示例使用 `use {}` 自动关闭 Cursor，Java 示例在 `finally` 中关闭。[查询数据库官方](https://developer.android.com/training/data-storage/sqlite)
- Room 是 SQLite 上的对象映射层，DAO 可以返回实体、`Flow`/`LiveData` 等；写操作不应在主线程进行。不要将“用了 Room 就完全不用关 Cursor”说成普遍规则：通常由 Room 生成代码管理其内部 Cursor；自己直接拿到的 Cursor 仍须按其 API 负责关闭。[Room 官方](https://developer.android.com/training/data-storage/room/accessing-data)
- 查询图片/视频等共享媒体使用 `MediaStore` 及 `ContentResolver`；Android 13+ 可用系统 Photo Picker，用户只授予所选媒体访问权，未必需要宽泛媒体读权限。[Photo Picker 官方](https://developer.android.com/training/data-storage/shared/photopicker) / [MediaStore 官方](https://developer.android.com/training/data-storage/shared/media)

## 7. ContentProvider

- ContentProvider 是以 URI 暴露/访问数据的组件；`ContentResolver` 屏蔽 IPC 细节。它的 `query/insert/delete/update/getType` 在 Provider 进程的线程池被调用，可能并发，因此 Provider 实现也要线程安全。[Android 官方](https://developer.android.com/guide/components/processes-and-threads)
- “查询媒体库”可概括为：客户端以 `MediaStore` URI 通过 `ContentResolver.query()` 发起查询，系统媒体 Provider 返回 Cursor；字段选择、筛选、排序由 query 参数给出。不要把它误说成应用直接读媒体库数据库文件。[MediaStore 官方](https://developer.android.com/training/data-storage/shared/media)

## 8. HTTP / HTTPS、GET / POST、404 / 500 / 503

- HTTPS 不是另一套 HTTP 语义，而是 HTTP 运行在 TLS 等安全传输之上；HTTP 方法和状态码语义仍依 RFC 9110。应回答 TLS 带来的身份认证、机密性和完整性，同时避免承诺“HTTPS 一定绝对安全”。[RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110)
- GET 的语义是获取目标资源；其内容通常可缓存。GET request body 没有通用定义的语义，可能被实现拒绝。POST 是让目标资源按自身语义处理携带的表示，常用于提交表单、创建或追加数据；不能简单等同为“GET 只能读、POST 只能写”。[RFC 9110 §9.3](https://datatracker.ietf.org/doc/html/rfc9110#section-9.3)
- 404 表示源服务器未找到当前表示；500 表示服务器遇到未预期状况、无法完成请求；503 表示服务器暂时无法处理请求（过载或维护），可携带 `Retry-After`。[RFC 9110 §15.5.5](https://datatracker.ietf.org/doc/html/rfc9110#section-15.5.5) / [§15.6.1](https://datatracker.ietf.org/doc/html/rfc9110#section-15.6.1) / [§15.6.4](https://datatracker.ietf.org/doc/html/rfc9110#section-15.6.4)

## 9. OkHttp / Retrofit、Header、Cookie 与报文日志

- Retrofit 是声明式、类型安全的 HTTP 客户端，实际网络请求通常交给配置好的 OkHttpClient；公共 Header 适合由 OkHttp interceptor 统一添加，业务可在 Retrofit 注解/参数层按接口补充。避免在每个接口重复写认证或版本 Header。[Retrofit 官方](https://square.github.io/retrofit/) / [OkHttp interceptors 官方](https://square.github.io/okhttp/features/interceptors/)
- Cookie 不是“加一个 Header 就自动持久化”：OkHttp 由 `CookieJar` 负责从响应接收、为请求提供 Cookie；默认 `NO_COOKIES`，若需要会话持久化，必须实现/注入合适 CookieJar，并处理域、路径、过期与安全属性。[OkHttp CookieJar API](https://square.github.io/okhttp/5.x/okhttp/okhttp3/-cookie-jar/)
- 获取 HTTP 通信报文可用 `HttpLoggingInterceptor`；生产环境应避免记录 Authorization、Cookie、隐私数据或完整 body，并按构建类型控制日志级别。这是基于日志组件用途与敏感数据风险的工程实践，不应说“线上直接 BODY 日志”。[OkHttp Logging Interceptor 官方](https://square.github.io/okhttp/3.x/logging-interceptor/okhttp3/logging/HttpLoggingInterceptor.html)

## 面试时最重要的纠错清单

1. 不要说“子线程绝对不能更新 UI”，应解释 UI toolkit 的线程安全与主线程职责。
2. 不要说线程池必然“先队列再扩容”；正确顺序依 core、队列类型与 maximum 共同决定。
3. 不要说 AIDL 调用都在主线程；远程调用进 Binder 线程池，服务端要并发安全。
4. 不要说 LruCache 会阻止 OOM 或弱引用缓存更省内存；容量、字节计量和淘汰策略仍需设计。
5. 不要说 Room/ContentProvider 自动解决线程或 Cursor 生命周期；分别明确生成代码的边界与调用者责任。
6. 不要把 GET/POST、HTTP/HTTPS、404/500/503 简化为绝对规则，按协议语义和服务器行为回答。
