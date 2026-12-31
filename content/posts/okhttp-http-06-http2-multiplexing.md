---
title: "OkHttp 源码学习（六）：从 HTTP/1.1 到 HTTP/2 多路复用"
date: 2026-12-31T17:45:00+08:00
draft: false
categories: ["Android"]
tags: ["Android", "OkHttp", "HTTP/2", "网络协议", "源码分析"]
---

如果你在抓包工具或者 OkHttp 日志里留意过 `response.protocol`，可能会发现以前很多接口显示的是 `http/1.1`，而现在大部分主流 App 的接口已经变成了 **`h2`**（HTTP/2）。

代码里你一行配置都没改，OkHttp 怎么就自动升级成了 HTTP/2？升级之后，到底比 HTTP/1.1 快在哪里？这一篇用最直白的比喻把 HTTP/2 的核心机制和 OkHttp 源码里的 `ExchangeCodec` 设计讲清楚。

![OkHttp 源码学习（六）：从 HTTP/1.1 到 HTTP/2 多路复用封面图](https://cdn.jsdelivr.net/gh/visiongem/BlogImages@master/posts/2026/12/okhttp-http-06-http2-multiplexing/cover.jpg)

## 1. HTTP/1.1 的硬伤：单车道排队（队头阻塞）

上一篇我们讲了，HTTP/1.1 靠持久连接（Keep-Alive）省去了反复拨号的麻烦。但它依然有一个绕不开的毛病：**在一条 TCP 连接上，必须「发一个请求 → 等回复完全回来 → 再发下一个请求」**。

你可以把它想象成**单车道收费站**：前面有一辆大货车（一个查数据库特别慢的接口，要等 3 秒），后面跟着 5 辆小轿车（几个只要 20 毫秒的小接口），即使后面那 5 辆车再快，也只能老老实实堵在大货车屁股后面干等。这就是著名的 **HTTP/1.1 应用层队头阻塞（Head-of-Line Blocking）**。

为了缓解这个问题，浏览器和 OkHttp 在 HTTP/1.1 时代只能采取笨办法：**对同一个域名多开几条 TCP 连接**（比如同时开 5 条车道并行过车）。但连接开多了，每次建连的握手成本、手机和服务器的内存开销都会成倍上涨。

## 2. HTTP/2 怎么破局？把「快递整箱」拆成「带编号的小积木」

HTTP/2 的核心思路非常聪明：**既然一条 TCP 连接已经打通了，为什么不能让 10 个请求同时在这条路上跑？**

它靠四招彻底改写了传输方式：

### 第一招：二进制分帧（Frame）
HTTP/1.1 传的是纯文本，靠 `\r\n` 换行找边界，解析慢还容易出走私漏洞。HTTP/2 彻底告别纯文本，把所有数据都切成固定格式的**二进制小包（Frame，帧）**：
- 请求头装进 `HEADERS` 帧；
- 请求体装进 `DATA` 帧。

### 第二招：单连接多路复用（Stream）
既然每个请求都切成了小积木，HTTP/2 给每个并发请求分配一个独一无二的门牌号，叫 **`Stream ID`**（客户端发起的请求用奇数：1、3、5、7……）。

现在，1 号大货车（慢接口）、3 号和 5 号小轿车（快接口）的小积木，可以**混在一起塞进同一条 TCP 连接里同时飞向服务器**！到了对面后，接收方只看每块积木上贴的 `Stream ID`，把 1 号的拼回 1 号响应、把 3 号的拼回 3 号响应。3 号小接口 20 毫秒就能先拼完交差，完全不用等 1 号大货车！

![HTTP/1.1 单车道排队 vs HTTP/2 单连接多路复用对比图](https://cdn.jsdelivr.net/gh/visiongem/BlogImages@master/posts/2026/12/okhttp-http-06-http2-multiplexing/http1-vs-http2-multiplexing.jpg)

```text
HTTP/1.1（单条连接串行）：
[请求1 =======> 响应1] ──等完才能发──▶ [请求2 => 响应2]

HTTP/2（单条连接并发多路复用）：
[Stream 1 帧] [Stream 3 帧] [Stream 5 帧] [Stream 3 结束] [Stream 1 帧] ...
```

### 第三招：HPACK 头部压缩
在 HTTP/1.1 里，哪怕你只查一个 10 字节的状态，每次请求头里都要重复发送几百甚至上千字节的 `User-Agent`、`Cookie`、`Authorization`。

HTTP/2 引入了 **HPACK 压缩**：客户端和服务器各自维护一本「常用词缩写字典」（静态表 + 动态表）。第一次发 `Authorization: Bearer eyJhbG...` 时把完整内容记进字典第 62 号位；后面再发请求，不用再传那一长串字符串了，直接传一个数字 `62`，服务器翻开自己的字典就知道原话是什么，省下大量头部流量。

### 第四招：ALPN 顺路协商升级
你怎么知道服务器支不支持 HTTP/2？难道要先发一次 HTTP/1.1 问一句吗？那样又多浪费一趟来回。

HTTP/2 在加密的 **TLS 握手阶段** 顺便搭了个便车，叫 **ALPN（应用层协议协商，就像电话接通第一秒先说「咱们讲普通话还是英语」）**：客户端在 TLS 握手打招呼（`ClientHello`）时顺带附上一张纸条「我支持 `h2` 和 `http/1.1`」；服务器回复时盖章确认「那就用 `h2`」。握手结束的瞬间，双方直接进入 HTTP/2 模式，零额外耗时。（注：虽然规范理论上支持明文 HTTP/2 即 `h2c`，但实际互联网和主流浏览器几乎都只在 HTTPS 上跑 HTTP/2。）

## 3. 看 OkHttp 源码：一套 `ExchangeCodec` 如何优雅兼容两代协议？

最值得学习的，是 OkHttp 在架构层面怎么同时支持 HTTP/1.1 和 HTTP/2，而不用在业务和拦截器里写满 `if (isHttp2) ... else ...`。

OkHttp 在 `CallServerInterceptor` 下面抽象了一个接口：**`ExchangeCodec`**（位于 `okhttp3/internal/http/ExchangeCodec.kt`）：

```kotlin
interface ExchangeCodec {
  val connection: RealConnection

  // 1. 写入请求头
  fun writeRequestHeaders(request: Request)
  // 2. 创建一个用来写请求体的输出流
  fun createRequestBody(request: Request, contentLength: Long): Sink
  // 3. 读取响应头
  fun readResponseHeaders(expectContinue: Boolean): Response.Builder?
  // 4. 打开用来读响应体的输入流
  fun openResponseBodySource(response: Response): Source
  // ...
}
```

对于上层的 `CallServerInterceptor` 来说，它根本不关心底层走的是 HTTP/1.1 还是 HTTP/2，它只管按顺序调用 `writeRequestHeaders()` → 写 body → `readResponseHeaders()` → 读 body。

而在底层，OkHttp 为它准备了两个实现类：
- **`Http1ExchangeCodec`**：把上面 4 个动作翻译成纯文本行（`GET /path HTTP/1.1\r\n...`），独占整条 Socket 读写。
- **`Http2ExchangeCodec`**：把上面 4 个动作翻译成二进制帧，交给背后的大管家 **`Http2Connection`**。

`Http2Connection` 内部维护着一个 `streams: MutableMap<Int, Http2Stream>` 映射表和一个独立读线程 `ReaderRunnable`：
- 当你并发发起 5 个请求打向同一个域名时，`ConnectInterceptor` 会发现连接池里已经有一条该域名的 HTTP/2 连接，并且 **`RealConnection.isEligible()` 允许 HTTP/2 连接同时承载多个请求**（只要没超过服务端宣告的 `maxConcurrentStreams` 上限）。
- 于是这 5 个请求全部复用**同一条 TCP 连接**，各自在 `Http2Connection` 里领一个 `Http2Stream`（比如 Stream 1、3、5、7、9）。
- 后台的 `ReaderRunnable` 死循环从 Socket 读二进制帧，每读到一帧就看它的 `streamId`，然后精准投递到 `streams[streamId]` 对应的那个 `Http2Stream` 缓冲区里，唤醒正在等数据的那个请求线程。

除此之外，HTTP/2 在 OkHttp 里还有一个隐藏福利：**连接合并（Coalescing）**。如果 `a.example.com` 和 `b.example.com` 解析到同一个 IP，且服务器的 HTTPS 证书同时覆盖这两个域名（比如泛域名 `*.example.com`），OkHttp 甚至会把发往这两个不同域名的请求合并到同一条 HTTP/2 连接里！

## 4. 既然 HTTP/2 这么强，为什么还要发明 HTTP/3？

理解了刚才「所有请求挤在同一条 TCP 连接里」的设计，你一眼就能看出 HTTP/2 遗留的最后一个痛点：

HTTP/2 解决了**应用层**的排队堵塞，但它底层依然只有**一条 TCP 连接**。TCP 协议为了保证数据绝对按顺序到达，有个死规矩：只要网络抖动丢了某一个数据包，操作系统内核就会把后面已经到达的所有数据包全部扣在缓冲区里不交应用层，死等那个丢掉的包重传回来。

在弱网环境（比如地铁、电梯）下，这会导致一个尴尬现象：**只要 1 号请求丢了一个包，同在一条 TCP 连接上的 3 号、5 号、7 号请求全都被操作系统卡住动弹不得**。这叫 **TCP 传输层队头阻塞**。

**HTTP/3 的解决思路非常彻底**：既然 TCP 天生改不了这个规矩，那就干脆**抛弃 TCP**，换到基于 UDP 的新传输协议 **QUIC** 上。QUIC 自己在传输层原生实现了独立的流（Stream）和重传机制：1 号流丢包只重传 1 号流，3 号和 5 号流的数据照样立刻交付给 App，互不牵连；同时 QUIC 把 TLS 1.3 加密直接融进了建连过程，进一步砍掉了握手延迟。（注：截至 OkHttp 4.12.0，OkHttp 官方默认支持 HTTP/1.1 与 HTTP/2，尚未内置正式的 HTTP/3 传输实现。）

## 5. 小结与下一篇预告

这一篇讲清了 HTTP/2 的升级与 OkHttp 的底层抽象：
- HTTP/1.1 一条连接同时只能跑一个请求，存在应用层队头阻塞；HTTP/2 用二进制分帧 + `Stream ID` 实现了单连接多路复用，用 HPACK 压缩重复头，靠 TLS ALPN 顺路协商升级。
- OkHttp 通过 `ExchangeCodec` 接口把协议差异屏蔽在底层，`Http2Connection` 负责在单条 Socket 上按 `Stream ID` 分发并发请求。
- HTTP/2 在弱网下仍受制于底层 TCP 丢包重传阻塞，这也是 HTTP/3（QUIC over UDP）诞生的直接原因。

到这里，我们已经把明文协议和传输层全都打通了。最后一篇（第 7 篇），我们直面最神秘也最实用的一块：**HTTPS / TLS 加密握手、抓包工具到底是怎么偷看到你 HTTPS 明文的，以及线上 App 该如何用 OkHttp 做防抓包和鉴权安全**。
