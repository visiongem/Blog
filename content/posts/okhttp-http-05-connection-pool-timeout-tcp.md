---
title: "OkHttp 源码学习（五）：连接池、超时、TCP 报文边界与流式读写"
date: 2026-12-31T17:40:00+08:00
draft: false
categories: ["Android"]
tags: ["Android", "OkHttp", "TCP", "连接池", "Okio", "源码分析"]
---

如果缓存没命中，请求就会来到 OkHttp 流水线的最后两站：**`ConnectInterceptor`**（搞定一条能通话的 TCP 线路）和 **`CallServerInterceptor`**（真正把数据写进网线、再把服务器的回复读出来）。

日常开发里最让人摸不着头脑的四个问题，全都在这一层：
1. 为什么 OkHttp 连续发请求比自己用原生 Socket 快很多？
2. 为什么配了 `readTimeout(10秒)`，下载一个慢接口卡了 5 分钟居然没超时？
3. 为什么总有人提醒「用完 `ResponseBody` 一定要 `close()`」？
4. 为什么下载几百 MB 的安装包不能直接调用 `response.body.string()`？

这一篇把这四个问题连同底层原理一次讲清。

![OkHttp 源码学习（五）：连接池、超时与流式读写封面图](https://cdn.jsdelivr.net/gh/visiongem/BlogImages@master/posts/2026/12/okhttp-http-05-connection-pool-timeout-tcp/cover.jpg)

## 1. 连接池（`RealConnectionPool`）：打电话聊完先别挂

每次客户端和服务器建立一条 HTTPS 连接，都要先查 DNS、再做 TCP 三次握手、再做 TLS 加密握手，动不动就要花掉几百毫秒。如果每刷一条朋友圈都要重新「拨号 → 握手 → 说一句话 → 挂断」，App 会卡得没法用。

HTTP/1.1 默认采用**持久连接（Keep-Alive）**：打通电话说完第一件事，双方约定先不挂断，留着这条线，几秒后有第二件事直接顺着同一条线接着说。

OkHttp 在 `ConnectInterceptor` 里维护了一个**电话接线室** `RealConnectionPool`（默认参数在 `ConnectionPool.kt` 里写死了）：
- **`maxIdleConnections = 5`**：最多同时保留 **5 条**空闲不用的电话线。
- **`keepAliveDuration = 5` 分钟**：一条线如果干晾着超过 5 分钟没人用，后台清理线程就会把它挂断释放。

看 `RealConnectionPool.kt` 的核心清理逻辑（简化了锁细节）：

```kotlin
fun cleanup(now: Long): Long {
  var inUseConnectionCount = 0
  var idleConnectionCount = 0
  var longestIdleConnection: RealConnection? = null
  var longestIdleDurationNs = Long.MIN_VALUE

  for (connection in connections) {
    // 1. 检查这条连接上还有没有正在跑的请求（靠弱引用列表 calls 判断）
    //    如果某个调用方忘了 close()，它的引用会被 GC 发现并打印泄漏警告
    if (pruneAndGetAllocationCount(connection, now) > 0) {
      inUseConnectionCount++
      continue
    }

    // 2. 统计空闲连接数量，找出闲置时间最久的那一条
    idleConnectionCount++
    val idleDurationNs = now - connection.idleAtNs
    if (idleDurationNs > longestIdleDurationNs) {
      longestIdleDurationNs = idleDurationNs
      longestIdleConnection = connection
    }
  }

  when {
    // 超过 5 分钟没人用，或者空闲总数超过 5 条 -> 淘汰最老的那一条
    longestIdleDurationNs >= this.keepAliveDurationNs ||
        idleConnectionCount > this.maxIdleConnections -> {
      connections.remove(longestIdleConnection)
      longestIdleConnection!!.socket().closeQuietly()
      return 0L // 立刻再检查一次
    }
    idleConnectionCount > 0 -> {
      // 还没超时，算出离到期还剩多久，等那时候再来清理
      return keepAliveDurationNs - longestIdleDurationNs
    }
    inUseConnectionCount > 0 -> return keepAliveDurationNs
    else -> return -1L // 池子空了，清理任务休眠
  }
}
```

### 为什么忘了关闭 `ResponseBody` 会出事？

HTTP/1.1 的一条连接在同一时刻只能承载一个请求。只有当你把响应体读完并关闭（Kotlin 里最推荐直接写 `client.newCall(req).execute().use { resp -> ... }`），OkHttp 才会认为「这通电话说完了」，把连接安全归还给 `RealConnectionPool` 供下一次复用。

如果你忘了关：
- 这条连接会一直被标记为「正在使用」，下一个请求借不到，只能重新建一条新 TCP 连接；
- 如果你只读了一半就调用 `close()`，`Http1ExchangeCodec` 会尝试在 **100 毫秒**内把水管里剩下的残余字节排空；100 毫秒排不完，OkHttp 会直接把底层 Socket 砍断扔掉（防止上一次的脏数据混进下一次响应）。

## 2. OkHttp 四大超时：别再搞错 `readTimeout` 了

`OkHttpClient` 提供了 4 个超时配置，默认值和真实管辖范围完全不同：

| 超时配置 | 默认值 | 真实管的是哪一段？ | 最常见的误解 |
| :--- | :--- | :--- | :--- |
| `connectTimeout` | 10 秒 | 仅管 TCP 三次握手（`Socket.connect()`） | **不管 DNS 解析**！如果手机 DNS 抽风卡了 15 秒，还没走到 `connectTimeout`。 |
| `readTimeout` | 10 秒 | 底层 `Socket.soTimeout`，管**两次相邻读操作之间的最大冷场间隔** | **不是整个响应的下载总时间**！只要服务器每隔 5 秒给你发 1 个字节，下载 1 小时也不会触发 `readTimeout`。 |
| `writeTimeout` | 10 秒 | 单次向 Socket 写数据时的最大阻塞间隔 | **不是上传大文件的总时间**。 |
| `callTimeout` | 0（不限） | **整通请求从头到尾的总耗时**（含 DNS + 建连 + 重试/重定向 + 响应体全部读完） | 想要兜底「不管发生什么，超过 15 秒就给我取消报错」，必须配 `callTimeout`！ |

打个比方：`connectTimeout` 是**拨号等对方接听的限时**（注意：随后 TLS 加密握手阶段的读写超时用的也是 `readTimeout`）；`readTimeout` 是**接通后对方沉默不说话的冷场限时**（只要他每隔几秒嗯一声就不超时）；`callTimeout` 才是**这通电话最多只能打 10 分钟，到点强制挂断**。

![OkHttp 四大超时作用范围全景时间轴](https://cdn.jsdelivr.net/gh/visiongem/BlogImages@master/posts/2026/12/okhttp-http-05-connection-pool-timeout-tcp/timeout-and-pool-diagram.jpg)

## 3. TCP 是自来水管：怎么知道一份 HTTP 响应在哪里结束？

很多人学网络时会听到「TCP 粘包/拆包」这个词。其实本质很简单：**TCP 就像一根自来水管，里面流的是连续不断的水流（字节流），它根本没有「第一份快递结束、第二份快递开始」的天然分隔线**。

既然一条持久连接上会连续流过好几份 HTTP 响应，OkHttp 的 `Http1ExchangeCodec` 怎么知道第 1 份响应在第几个字节结束？

HTTP/1.1 标准（RFC 9112 §6.3）定了一套严格的**判定优先级**，按顺序从上往下套：

1. **天生没东西的响应**：`HEAD` 请求的响应、所有 `1xx`、`204 No Content`、`304 Not Modified`，不管头里怎么写，正文长度一律是 `0`。
2. **看有没有 `Transfer-Encoding: chunked`（分块传输）**：当服务器动态生成内容、提前不知道总长度时，它会像把货分装进几个小塑料袋一样，每袋前面写上这一袋的十六进制字节数，最后放一个 **`0\r\n\r\n` 空袋子**代表「发完了」。
3. **看有没有 `Content-Length`**：服务器提前称好重，比如 `Content-Length: 1024`，客户端就死死数够 1024 个字节立刻停手。
4. **上面都没有**：那就一直读到服务器把连接挂断（EOF，即对方彻底关闭连接发来的结束信号）为止（这种连接用完就作废，无法复用）。

**顺带看懂一个经典安全漏洞：HTTP 请求走私（Request Smuggling）**
规范明确要求，同一个报文**不能同时带 `Content-Length` 和 `Transfer-Encoding`**。为什么？因为实际线上请求通常要经过「Nginx/CDN 代理 → 后端源站」。如果攻击者故意把这两个头一起塞进请求里，前端代理按 `Content-Length` 切包裹，后端源站按 `chunked` 切包裹，两头对「包裹在哪结束」理解不一致，多出来的后半截恶意字节就会留在复用连接里，直接拼接到**下一个正常用户的请求头上**，造成越权或窃取数据。

## 4. 下载大文件怎么防止 OOM？Okio 流式读写与断点续传

在 Android 里，如果你下载一个 200 MB 的视频或 APK，千万不能这样写：

```kotlin
// 危险写法！bytes() / string() 会把 200 MB 一次性全塞进一个内存数组，直接 OOM 崩溃
val allBytes = response.body!!.bytes()
```

正确做法是**流式读写**：调用 `response.body!!.byteStream()` 或 Okio 的 `response.body!!.source()`，像**拿一个小水桶一瓢一瓢把水管里的水倒进磁盘文件里**。

OkHttp 底层用的 I/O 库叫 **Okio**。Okio 把所有读写数据切成一个个固定 **8 KiB** 的小水桶（`Segment`），而且用完的空水桶不扔掉，放进一个 `SegmentPool` 池子里反复循环利用，既不会把手机内存撑爆，也大幅减少了 GC 垃圾回收卡顿。

```kotlin
// 安全的流式下载写法（配合 8 KiB 缓冲区）
client.newCall(request).execute().use { response ->
    val body = response.body ?: return
    val totalBytes = body.contentLength() // 注意：如果走了透明 Gzip 或 chunked，这里可能是 -1L

    body.source().use { source ->
        targetFile.sink().buffer().use { sink ->
            var downloaded = 0L
            val buffer = okio.Buffer()
            while (true) {
                val read = source.read(buffer, 8192L) // 每次最多舀 8 KiB
                if (read == -1L) break
                sink.write(buffer, read)
                downloaded += read
                // 在这里回调下载进度 (downloaded / totalBytes)
            }
            sink.flush()
        }
    }
}
```

如果下载到 50% 断网了，不想重头再下，HTTP 协议原生支持**分片与断点续传**：
1. 服务器先在响应头宣告 `Accept-Ranges: bytes`（支持按字节切块）；
2. 客户端重连时带请求头 `Range: bytes=1024-2047`（只要第 1024 到 2047 字节），并带上 `If-Range: "etag-v1"`（确保服务器上的原文件没被偷偷换新）；
3. 如果文件没变，服务器返回 **`206 Partial Content`** 和 `Content-Range: bytes 1024-2047/4096`，客户端接着往本地文件末尾追加即可；如果文件已经换新，服务器会忽略 `Range` 直接回 `200 OK` 让你重下完整新版；如果请求的偏移越界了，服务器回 **`416 Range Not Satisfiable`**。

## 5. 小结与下一篇预告

这一篇拆解了连接池、超时、TCP 边界与大文件流式传输：
- `RealConnectionPool` 默认保留 5 条空闲连接、保活 5 分钟；必须用 `.use {}` 关闭响应体，连接才能归还复用。
- `connectTimeout` 不管 DNS，`readTimeout` 管的是两次读之间的冷场间隔，全链路兜底请配 `callTimeout`。
- HTTP/1.1 靠 `chunked` 和 `Content-Length` 在 TCP 字节流里切分报文边界。
- 下大文件用 `source()` / `byteStream()` 配合 8 KiB 缓冲区流式写盘，绝不调用 `bytes()` / `string()`。

到这里，HTTP/1.1 的整套原理已经全部打通。但 HTTP/1.1 有一个天生硬伤：同一条连接上，前一个请求没回来，后面的请求只能干等。下一篇我们看 **HTTP/2** 是如何用「单连接多路复用」打破这个瓶颈的，以及 OkHttp 的 `ExchangeCodec` 是怎么优雅兼容两套协议的。
