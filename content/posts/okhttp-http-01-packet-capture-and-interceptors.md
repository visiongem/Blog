---
title: "OkHttp 源码学习（一）：从抓包看懂一次请求和拦截器链"
date: 2026-12-31T17:20:00+08:00
draft: false
categories: ["Android"]
tags: ["Android", "OkHttp", "HTTP", "网络协议", "源码分析"]
---

以前做 Android 开发调试接口时，很多项目都会在 Debug 包里接一个调试库，电脑打开浏览器输入一个本地地址（或者在手机通知栏点一下），就能清清楚楚看到 App 发出去的每一个请求、带了哪些 Header、后端返回了什么 JSON。

你当年用过的那种「在浏览器里打开就能看网络请求」的工具，大概率是 Facebook 开源的 **Stetho**（在 Chrome 里输入 `chrome://inspect` 看 Network 面板），或者是 **Flipper**、**Android Studio Network Inspector**；如果是在手机上直接看，则常见 **Chucker**；如果是在电脑上装独立软件拦截手机流量，就是 **Charles** 或 **Proxyman**。

不管界面长什么样，它们干的都是同一件事：把你代码里那句 `client.newCall(request).execute()` 背后真正发出去的数据，原封不动地摊开给你看。

![OkHttp 源码学习（一）：从抓包看懂一次请求和拦截器链封面图](https://cdn.jsdelivr.net/gh/visiongem/BlogImages@master/posts/2026/12/okhttp-http-01-packet-capture-and-interceptors/cover.jpg)

这个系列共 7 篇，我们顺着 OkHttp 4.12.0 的源码，从你最熟悉的抓包画面出发，一步一步把底层的 HTTP 协议和 OkHttp 的设计原理全部拆明白。第一篇先解决两个基础问题：抓包工具里看到的一堆文本到底是什么结构？OkHttp 是怎么把一次请求送出去、再把结果带回来的？

## 1. 抓包看到的报文：其实就像寄快递

如果你在抓包工具里点开一条普通的 HTTP/1.1 请求，切到 Raw（原始报文）视图，看到的是一段纯文本：

```http
POST /api/login HTTP/1.1
Host: api.example.com
Content-Type: application/json
Content-Length: 31

{"user":"xiaoming","pwd":"123"}
```

后端返回给你的响应，也是一段纯文本：

```http
HTTP/1.1 200 OK
Content-Type: application/json
Content-Length: 27

{"code":0,"token":"abc999"}
```

不用被这些英文吓到。你可以把一次 HTTP 请求直接想象成**寄一个快递包裹**，它永远分成三块，中间用一行空白隔开：

1. **第一行（请求行 / 状态行）**：相当于快递面单最上面的核心指令。请求行写着「干什么（`POST`）、寄去哪个门牌（`/api/login`）、按哪套规矩寄（`HTTP/1.1`）」。响应第一行写着「结果怎么样（`200 OK`）」。
2. **中间几行（请求头 / 响应头，Header）**：相当于贴在箱子外面的各种标签贴纸。比如 `Host` 写清楚收件大楼名字，`Content-Type` 告诉对方箱子里装的是 JSON 文本，`Content-Length` 标明箱子一共有 31 个字节重。
3. **空行下面的内容（请求体 / 响应体，Body）**：就是纸箱里面真正装的货物（登录账号密码，或者服务端返回的业务数据）。

HTTP 协议还有一个很重要的特点，叫**无状态**。用人话说就是：服务端是个「金鱼脑」，处理完你这一次快递，转身就忘了你是谁。下一次你再来拿用户资料，它不记得你一秒前刚登录过。所以客户端每次发请求，都得自己在快递贴纸（Header）里贴上通行证（比如 `Cookie` 或 `Authorization` Token）。

## 2. 发起请求的第一站：`RealCall` 和调度员 `Dispatcher`

在代码里，我们用 OkHttp 发请求通常只有三步：

```kotlin
val client = OkHttpClient()
val request = Request.Builder()
    .url("https://api.example.com/profile")
    .build()

// 同步请求（会卡住当前线程，不能在 Android 主线程直接调）
val response = client.newCall(request).execute()

// 或者异步请求（丢给后台线程池去跑，跑完回调给你）
client.newCall(request).enqueue(object : Callback {
    override fun onFailure(call: Call, e: IOException) { /* 失败处理 */ }
    override fun onResponse(call: Call, response: Response) { /* 成功处理 */ }
})
```

你调用 `client.newCall(request)` 时，OkHttp 创建的是一个 `RealCall` 对象。你可以把 `RealCall` 理解成一张**快递单**，每张单子只能寄一次（重复调用 `execute()` 会直接抛 `IllegalStateException("Already Executed")`）。

真正决定「这张单子什么时候发车、同时能发几辆车」的，是 `OkHttpClient` 内部的 **`Dispatcher`（调度员）**。

如果把 OkHttp 想象成一个快递网点，`Dispatcher` 手里握着三个队列和一个线程池：

- `runningSyncCalls`：正在跑的同步请求列表。
- `runningAsyncCalls`：正在后台线程池里跑的异步请求列表。
- `readyAsyncCalls`：排队等空位的异步请求列表。

看看 `Dispatcher` 在 OkHttp 4.12.0 中的核心限流规则（源码位于 `okhttp3/Dispatcher.kt`）：

```kotlin
// 默认全局最多同时跑 64 个异步请求
@get:Synchronized var maxRequests = 64

// 默认对同一个域名（Host）最多同时跑 5 个异步请求
@get:Synchronized var maxRequestsPerHost = 5

// 底层是一个无核心线程、最大 Int.MAX_VALUE、闲置 60 秒回收的线程池
// 靠上面的 maxRequests = 64 控住真实并发数，避免线程无限暴涨
@get:Synchronized
@get:JvmName("executorService") val executorService: ExecutorService
  get() {
    if (executorServiceOrNull == null) {
      executorServiceOrNull = ThreadPoolExecutor(
          0, Int.MAX_VALUE, 60, TimeUnit.SECONDS,
          // SynchronousQueue 是零容量队列，不囤积任务，来一个就立刻交线程执行
          SynchronousQueue(), threadFactory("$okHttpName Dispatcher", false)
      )
    }
    return executorServiceOrNull!!
  }
```

这个设计很巧妙。假设你的 App 首页同时发了 20 个接口请求，它们全打向 `api.example.com`。`Dispatcher` 不会傻傻地一口气全挤过去把手机带宽和服务器打爆，而是先放行 5 个进 `runningAsyncCalls`，剩下 15 个在 `readyAsyncCalls` 里排队；只要前面有任何一个请求结束了（不管成功还是失败），`Dispatcher.finished()` 就会马上从排队队列里挑下一个补位。

## 3. OkHttp 最核心的骨架：拦截器责任链

不管你是走同步 `execute()` 还是异步 `enqueue()`，最终都会走到 `RealCall` 里同一个方法：`getResponseWithInterceptorChain()`。

这是整个 OkHttp 设计最漂亮的地方。它没有把「重试、补请求头、查缓存、建 TCP 连接、发数据」全揉在一个几千行的大函数里，而是做成了**一条工厂流水线（责任链模式）**。

直接看 OkHttp 4.12.0 `RealCall.kt` 的真实源码（加上白话注释）：

```kotlin
@Throws(IOException::class)
internal fun getResponseWithInterceptorChain(): Response {
  // 把所有工位按固定顺序排进一个列表
  val interceptors = mutableListOf<Interceptor>()

  // 1. 你自己通过 addInterceptor 加的「应用拦截器」
  interceptors += client.interceptors

  // 2. 负责失败重试、302 重定向、401 刷新 Token
  interceptors += RetryAndFollowUpInterceptor(client)

  // 3. 负责把业务请求包装成标准 HTTP 请求（补头、管 Cookie、自动解压 Gzip）
  interceptors += BridgeInterceptor(client.cookieJar)

  // 4. 负责查本地缓存、决定要不要真发网络请求
  interceptors += CacheInterceptor(client.cache)

  // 5. 负责从连接池借一条现成的 TCP 连接，借不到就新建一条
  interceptors += ConnectInterceptor

  if (!forWebSocket) {
    // 6. 你自己通过 addNetworkInterceptor 加的「网络拦截器」
    interceptors += client.networkInterceptors
  }

  // 7. 流水线终点：真正把字节写进 Socket 发给服务器，并把服务器回复读回来
  interceptors += CallServerInterceptor(forWebSocket)

  val chain = RealInterceptorChain(
      call = this,
      interceptors = interceptors,
      index = 0,
      exchange = null,
      request = originalRequest,
      connectTimeoutMillis = client.connectTimeoutMillis,
      readTimeoutMillis = client.readTimeoutMillis,
      writeTimeoutMillis = client.writeTimeoutMillis
  )

  return chain.proceed(originalRequest)
}
```

这条流水线到底是怎么运转的？记住一个画面：**剥洋葱**，或者**一排人传接力棒**。

![OkHttp 一次请求的 7 站拦截器流水线全景图](https://cdn.jsdelivr.net/gh/visiongem/BlogImages@master/posts/2026/12/okhttp-http-01-packet-capture-and-interceptors/interceptor-chain.jpg)

```text
Request 发出 ──▶ [应用拦截器] ──▶ [Retry] ──▶ [Bridge] ──▶ [Cache] ──▶ [Connect] ──▶ [网络拦截器] ──▶ [CallServer]
                                                                                                         │
                                                                                                    (发给服务器)
                                                                                                         │
Response 返回 ◀── [应用拦截器] ◀── [Retry] ◀── [Bridge] ◀── [Cache] ◀── [Connect] ◀── [网络拦截器] ◀── [CallServer]
```

每个拦截器只做三步动作：
1. 拿到上一站传来的 `request`，按自己的职责加工一下（或者直接查缓存拦截掉）；
2. 调用 `chain.proceed(newRequest)`，把接力棒交给下一站（`index + 1`），然后原地等着；
3. 等后面的站点把 `response` 传回来后，再对 `response` 做收尾处理（比如解压 Gzip、存缓存），最后交回给上一站。

`RealInterceptorChain.proceed()` 的核心逻辑就是把 `index` 加 1，新建一个指向下一站的 `chain`，调用下一个拦截器的 `intercept(next)`。每一站各干各的，互不干扰。你要加日志、加统一 Token、加本地 Mock，只要往流水线上插一个工位就行，完全不用改 OkHttp 内部代码。

## 4. 为什么会有两类自定义拦截器？

很多人在用 OkHttp 时，分不清 `addInterceptor`（应用拦截器）和 `addNetworkInterceptor`（网络拦截器），甚至不知道抓包库该插在哪里。

对照上面的流程图，看它们**站的位置**，所有区别一眼就能明白：

| 对比项 | `addInterceptor`（应用拦截器） | `addNetworkInterceptor`（网络拦截器） |
| :--- | :--- | :--- |
| **站在流水线哪头** | 最外层（第 1 站，在 Retry/Bridge/Cache 之前） | 最内层（倒数第 2 站，紧贴 CallServer，在 Connect 之后） |
| **一次请求跑几次** | 永远只跑 **1 次**（哪怕中间重试了 3 次、重定向了 2 次） | 每次真正发网都跑 1 次；如果命中本地强缓存，**0 次** |
| **看到的请求头** | 只有你代码里自己写的那几个头 | 能看到 OkHttp 帮你补全的 `Host`、`Accept-Encoding: gzip`、`Cookie` 等完整线上请求头 |
| **看到的响应** | 最终结果（比如重定向后的 `200`，且 Gzip 已自动解压成明文） | 每一跳的原始响应（如 `302`、`304`，Gzip 还没解压） |
| **适合干什么** | 统一加业务公共参数/Token、全局错误码处理、本地造假数据（短路不发网） | **抓包工具插件**（如 Stetho/Chucker 拦截器）、统计真实网络流量和单次耗时 |

现在你就彻底明白，为什么以前项目里接 Stetho 抓包时，文档总会专门叮嘱你写：

```kotlin
OkHttpClient.Builder()
    .addNetworkInterceptor(StethoInterceptor())
    .build()
```

因为它必须站在 `BridgeInterceptor` 和 `CacheInterceptor` 后面，紧挨着 `CallServerInterceptor`，才能抓到「真正发到网线上的完整请求头、302 重定向过程、以及有没有被缓存拦住」。如果错插成了 `addInterceptor`，你就看不到 OkHttp 背后偷偷帮你加上的那些头了。

## 5. 小结与下一篇预告

这一篇我们把 OkHttp 的整体地图画出来了：
- HTTP 报文就像寄快递，分为第一行指令、中间 Header 贴纸、空行后的 Body 货物。
- `Dispatcher` 是调度员，靠「总并发 64、单域名并发 5」护住客户端和服务端。
- `RealCall` 通过一条 7 站流水线把请求层层加工发出去，再把响应原路带回来。

下一篇，我们正式走进流水线的核心工位之一：**`BridgeInterceptor`**。看看你在代码里明明只传了一个 URL，抓包工具里为什么会多出一堆请求头，以及那个让无数人踩坑的「手动加 Gzip 头导致返回乱码」到底是怎么回事。
