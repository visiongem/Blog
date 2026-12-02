# Android 开发面经：官方资料核对笔记

> 范围：为 `content/posts/android_interview12.md` 提供可追溯的技术依据；只采用 Android、Java、Kotlin、OkHttp/Retrofit 与 IETF 的一手资料。链接均为官方文档。本文是研究笔记，不是面试正文。

## 1. UI 主线程

- Android UI toolkit **不是线程安全的**；View 的创建、使用、销毁应在主线程，耗时网络或数据库操作不能阻塞该线程。[Android：进程和线程概览](https://developer.android.com/guide/components/processes-and-threads)
- 子线程完成工作后，可用 `Activity.runOnUiThread()`、`View.post()`，或在协程中切回 `Dispatchers.Main` 更新 UI。[Android：线程概览](https://developer.android.com/guide/components/processes-and-threads)
- “只能在主线程改 View”不只是约定：官方明确指出跨线程访问 View 可能造成异常、静默失败、崩溃或未定义行为。[Android：线程性能](https://developer.android.com/topic/performance/threads)

## 2. 线程、线程池与协程

- `ThreadPoolExecutor` 的构造参数包含核心线程数、最大线程数、空闲超时、时间单位、工作队列；另一个重载还接受线程工厂与拒绝策略。[Java：ThreadPoolExecutor](https://docs.oracle.com/en/java/javase/26/docs/api/java.base/java/util/concurrent/ThreadPoolExecutor.html)
- `corePoolSize` 是通常保留的线程数，`maximumPoolSize` 是允许的上限；超过核心数的空闲线程按 `keepAliveTime` 结束。[Java：ThreadPoolExecutor](https://docs.oracle.com/en/java/javase/26/docs/api/java.base/java/util/concurrent/ThreadPoolExecutor.html)
- 协程不是线程：它可以挂起而不阻塞底层线程，调度器决定使用哪一个线程或线程池；`launch`/`async` 都需要在 `CoroutineScope` 中创建。[Kotlin：协程基础](https://kotlinlang.org/docs/coroutines-basics.html)
- `Dispatchers.Default` 是共享后台线程池，适合 CPU 密集工作；Android UI 场景应在 `Dispatchers.Main` 更新界面。[Kotlin：协程基础](https://kotlinlang.org/docs/coroutines-basics.html)、[Kotlin：协程与 channels](https://kotlinlang.org/docs/coroutines-and-channels.html)

## 3. 多进程、IPC 与 AIDL

- 同一进程的组件默认在 UI 线程实例化；Android 的 IPC 会把调用和数据跨进程边界传递并在远端重新组装。[Android：进程、线程与 IPC](https://developer.android.com/guide/components/processes-and-threads)
- AIDL 用于定义客户端和服务端共同遵守的 IPC 接口；跨进程无法直接访问彼此内存，参数需要被拆解/编组后传递。[Android：AIDL](https://developer.android.com/develop/background-work/services/aidl)
- AIDL 适合不同应用的客户端访问服务、且服务需要处理并发 IPC 的场景；不需要并发 IPC 时，官方建议直接实现 `Binder`。[Android：AIDL](https://developer.android.com/develop/background-work/services/aidl)
- 远程 `IBinder` 调用在服务端线程池执行，可能并发，因此服务端实现必须线程安全。[Android：进程和线程概览](https://developer.android.com/guide/components/processes-and-threads)

## 4. 图片与内存缓存

- `LruCache` 默认按条目数计量；缓存 Bitmap 时应覆写 `sizeOf()`，以 `Bitmap.getByteCount()` 之类的字节数作为容量单位。官方示例正是 4 MiB 的 Bitmap 缓存。[Android：LruCache](https://developer.android.com/reference/android/util/LruCache)
- `LruCache` 自身线程安全；若要把多步缓存操作作为一个原子操作，官方建议同步整个缓存对象。[Android：LruCache](https://developer.android.com/reference/android/util/LruCache)
- 对 ARGB_8888 Bitmap，常用估算是宽 × 高 × 4 字节；这是像素格式的工程估算，不应把压缩文件大小当作运行时 Bitmap 占用。

## 5. WebView：跳转、拦截与资源

- `shouldOverrideUrlLoading()` 让宿主接管页面发起、用户点击或 HTTP 重定向造成的跳转；返回 `false` 表示由 WebView 正常继续加载，返回 `true` 会中止当前加载。[Android：WebViewClient](https://developer.android.com/reference/android/webkit/WebViewClient)
- 在该回调中**不要**对同一 URL 再调用 `loadUrl()` 后返回 `true`，会无谓取消并重新发起加载；POST 请求不会触发这一回调。[Android：WebViewClient](https://developer.android.com/reference/android/webkit/WebViewClient)
- `shouldInterceptRequest()` 可返回自定义 `WebResourceResponse`，返回 `null` 则仍由 WebView 加载；它不在 UI 线程回调，读写 View 或私有状态要谨慎。[Android：WebViewClient](https://developer.android.com/reference/android/webkit/WebViewClient)
- 本地静态资源可用 `WebViewAssetLoader` 通过受控 HTTP(S) URL 提供，避免 `file://` 的同源策略问题。[AndroidX：WebViewAssetLoader](https://developer.android.com/reference/androidx/webkit/WebViewAssetLoader)

## 6. SQLite、Room 与 Cursor

- Room 的 `@Insert`、`@Update`、`@Delete` 以及执行写操作的 `@Query` 会自动在事务中运行；多条高层 DAO 操作可用 `withWriteTransaction` 组成一个事务。[Android：访问 Room DAO](https://developer.android.com/training/data-storage/room/accessing-data)
- 多步“读—计算—写”若要避免竞争，应让更新条件和计算尽可能由一条 SQL 或同一事务保证；例如 `UPDATE ... SET count = count + 1 WHERE ...`，而不是先读到应用层再写回。这是 SQLite 事务语义在业务上的直接应用。
- 官方 MediaStore 查询示例将 `Cursor` 包在 Kotlin `use {}` 中，以确保完成后关闭。[Android：访问共享存储媒体](https://developer.android.com/training/data-storage/shared/media)
- 对大结果集或带 `@Relation` 的 Room 查询，官方建议 `@Transaction` 保持多个 CursorWindow/多次查询之间的一致性。[AndroidX：Transaction](https://developer.android.com/reference/androidx/room/Transaction)

## 7. ContentProvider、MediaStore 与 Photo Picker

- `ContentProvider` 的 `query`、`insert`、`update`、`delete` 等可能从线程池并发调用，实现端必须线程安全；`ContentResolver`/`ContentProvider` 隐藏 IPC 细节。[Android：进程和线程概览](https://developer.android.com/guide/components/processes-and-threads)
- 查询媒体的标准路径是通过 `ContentResolver.query()` 查询 `MediaStore` collection URI、只投影所需字段、遍历 Cursor，再使用 ID 对应的 `content://` URI。[Android：访问共享存储媒体](https://developer.android.com/training/data-storage/shared/media)
- Photo Picker 让用户仅授权选中的图片/视频，避免应用申请整库读取权限；官方推荐在适用场景优先使用它。[Android：Photo picker](https://developer.android.com/training/data-storage/shared/photo-picker)

## 8. HTTP、HTTPS 与状态码

- HTTP 方法语义以 RFC 9110 为准：GET 用于取得资源的当前表示，且是 safe/幂等方法；POST 请求由目标资源按自身语义处理，不保证幂等。[RFC 9110 §9](https://datatracker.ietf.org/doc/html/rfc9110#section-9)
- HTTPS 不是新的 HTTP 语义，而是 HTTP 运行在 TLS 提供的加密和完整性保护之上；接口敏感信息不能因使用 POST 就被认为安全。
- `404 Not Found` 表示源服务器没有找到目标资源；`500 Internal Server Error` 表示服务器遇到未预期情况；`503 Service Unavailable` 表示临时过载或维护。[RFC 9110 §15.5.5、§15.6.1、§15.6.4](https://datatracker.ietf.org/doc/html/rfc9110#section-15)
- 503 可携带 `Retry-After`，给出预期不可用时长；只应对适合重试的请求采用有上限的退避策略。[RFC 9110 §10.2.3](https://datatracker.ietf.org/doc/html/rfc9110#section-10.2.3)

## 9. OkHttp、Retrofit、Header/Cookie 与报文日志

- OkHttp 的 interceptor 可观察、改写请求和响应；application interceptor 总会执行一次，network interceptor 会观察网络交互（包括重定向和重试）。[OkHttp：Interceptors](https://square.github.io/okhttp/features/interceptors/)
- 公共 Header 应由 interceptor 统一添加；`header(name, value)` 替换同名 header，`addHeader(name, value)` 增加一项。[OkHttp：Requests](https://square.github.io/okhttp/5.x/okhttp/okhttp3/-request/-builder/header.html)
- Cookie 应通过 `CookieJar` 的 `saveFromResponse()` 与 `loadForRequest()` 在响应和请求之间管理，而不是把永不过期的字符串硬编码进 Header。[OkHttp：CookieJar API](https://square.github.io/okhttp/5.x/okhttp/okhttp3/-cookie-jar/)
- `HttpLoggingInterceptor` 可记录 HTTP 请求/响应，级别包括 `NONE`、`BASIC`、`HEADERS`、`BODY`；官方明确警告 `HEADERS`/`BODY` 可能泄露敏感信息。[OkHttp：HttpLoggingInterceptor API](https://square.github.io/okhttp/5.x/logging-interceptor/okhttp3.logging/-http-logging-interceptor/)
- Retrofit 用接口注解描述 HTTP 请求，并可把 `OkHttpClient` 注入其 builder；它是接口到网络调用的声明式适配层，不替代 OkHttp 的连接、缓存与拦截能力。[Retrofit：官网](https://square.github.io/retrofit/)

## 写作时需要避免的过度表述

- 不要说“每个进程各自创建 Application”而不加限定：更准确是每个应用进程都会执行该进程的 `Application` 初始化路径，因而静态单例不跨进程共享。
- 不要把 `shouldOverrideUrlLoading()` 描述成“能拦截所有请求/跳转”：POST 和 app 自己调用 `loadUrl()` 等存在明确例外。
- 不要把“Cookie 一定按域名、路径、过期时间管理”说成 `CookieJar` 自动完成：接口只规定加载/保存回调，持久化、匹配和淘汰规则取决于具体实现。
- 不要把 503 等同于“必然可以重试”：RFC 仅说明临时不可用和可选的 `Retry-After`；客户端仍需结合幂等性与业务约束决定。
