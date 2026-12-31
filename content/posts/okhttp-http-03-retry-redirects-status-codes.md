---
title: "OkHttp 源码学习（三）：RetryAndFollowUpInterceptor 与状态码、重定向和重试"
date: 2026-12-31T17:30:00+08:00
draft: false
categories: ["Android"]
tags: ["Android", "OkHttp", "HTTP", "状态码", "REST", "源码分析"]
---

写接口调用时，你肯定见过这些现象：
- 请求一个老域名，抓包看到服务器先回了个 `302`，OkHttp 紧接着自动帮你又发了一次请求到新地址，你代码里直接拿到了 `200`；
- 手机进电梯信号抖了一下，请求居然没报错，过了一秒自己连上了；
- 登录态过期返回 `401`，如果没写好刷新逻辑，App 甚至会陷入死循环一直刷接口。

把这些事情全部兜底管起来的，就是排在系统内置拦截器第一顺位的 **`RetryAndFollowUpInterceptor`**。你可以把它想象成一位**机灵的跑腿小哥**：如果店搬家了，他自动帮你跑去新地址；如果半路堵车连不上，他判断安全就再试一次；但如果他发现跑了 20 趟还没送到，就会果断放弃，防止自己迷路转圈。

![OkHttp 源码学习（三）：状态码、重定向与重试机制封面图](https://cdn.jsdelivr.net/gh/visiongem/BlogImages@master/posts/2026/12/okhttp-http-03-retry-redirects-status-codes/cover.jpg)

先搞懂它每天打交道的「语言」：HTTP 状态码和 REST 基本规矩，再直接看它的源码。

## 1. 一张白话表记住所有高频 HTTP 状态码

状态码的百位数字决定了大类：`1xx` 进行中、`2xx` 成功、`3xx` 让你去别处、`4xx` 客户端这边有问题、`5xx` 服务器那边出故障。挑开发里最常撞见、也最容易混的几组来讲：

### `1xx` 与 `2xx`
- **`100 Continue`**：客户端要传一个很大的文件，怕传到一半服务器拒绝，先在请求头带个 `Expect: 100-continue` 敲门问一句「我准备发大文件了，你收不收？」。服务器回 `100`，客户端再把文件体发过去（OkHttp 的 `CallServerInterceptor` 专门支持这个机制）。
- **`101 Switching Protocols`**：同意换协议，最常见就是从 HTTP 升级成 WebSocket 聊天长连接。
- **`200 OK`**（普通成功）、**`201 Created`**（新建资源成功，比如发了一条新帖子）、**`202 Accepted`**（请求收下了，后台慢慢异步处理）、**`204 No Content`**（成功了，但不需要返回任何内容体，比如删除成功）、**`206 Partial Content`**（只返回文件的一部分，断点续传专用）。

### `3xx` 重定向：重点分清 `301/302/303` 和 `307/308`
假设你寄了一个 `POST` 包裹去 A 店，A 店贴告示说「搬去 B 店了（`Location: /new`）」。问题来了：跑腿小哥去 B 店时，还要继续用 `POST` 把原来的箱子带过去，还是改成空手 `GET` 去问？
- **`301`（永久搬家）/ `302`（临时搬家）/ `303`（去看另一个页面）**：历史习惯是把 `POST` **改成 `GET` 且扔掉请求体**（防用户刷新页面重复提交表单）。
- **`307`（临时搬家）/ `308`（永久搬家）**：严格派。**原来是 `POST`、箱子里装了啥，去新地址必须原封不动继续 `POST` 过去**，一个字节都不准改。
- **`304 Not Modified`**：不算搬家，是缓存没过期（下一篇详细拆）。

### `4xx` 客户端问题
- **`400` vs `422`**：`400 Bad Request` 是格式都错了（比如 JSON 少了个大括号，服务器根本解析不了）；`422 Unprocessable Content` 是格式对，但业务不合法（比如注册年龄填了 `-5` 岁）。
- **`401` vs `403`**：**`401 Unauthorized` 是「我不知道你是谁」**（没带门禁卡，或者 Token 过期了，换张新卡还能进）；**`403 Forbidden` 是「我知道你是谁，但你不准进」**（普通员工刷卡想进老板办公室，换再多卡也没用）。
- **`405`**（方法不对，接口只让 POST 你用了 GET）、**`408`**（客户端发请求发太慢，服务器等超时了）、**`409`**（数据冲突，比如用户名已被注册）、**`412`**（乐观锁前提条件失败，下文讲）、**`413`**（上传文件太大超过服务器限制）、**`429 Too Many Requests`**（请求太频繁被限流，通常会带个 `Retry-After` 头告诉你等几秒再来）。

### `5xx` 服务端排错四兄弟（面试和线上排查必分清）
把后端架构想象成一家餐厅：**网关/Nginx 是传菜员，业务后端服务器是后厨**。
- **`500 Internal Server Error`**：**后厨自己炸了**（业务代码抛了空指针、数据库报错）。
- **`502 Bad Gateway`**：**后厨给了传菜员一坨听不懂的东西，或者直接挂断了**（比如后端进程 OOM 崩溃重启，Nginx 连上去收到残缺响应）。
- **`503 Service Unavailable`**：**店里今天人满为患或正在打烊维护**（服务临时过载、限流保护、正在发版）。
- **`504 Gateway Timeout`**：**传菜员等后厨做菜等超时了**（比如 Nginx 等后端 30 秒还没回话，后端可能在跑一个慢 SQL）。

![POST 重定向差异与 5xx 排错四兄弟图解](https://cdn.jsdelivr.net/gh/visiongem/BlogImages@master/posts/2026/12/okhttp-http-03-retry-redirects-status-codes/status-and-redirect-flow.jpg)

## 2. 顺带搞懂：什么是 REST、幂等性，以及为什么 OkHttp 没有 CORS 跨域问题？

在看 OkHttp 重试源码前，先理解一个词：**幂等性（Idempotent）**。

这个词听起来唬人，其实生活里到处都是：
- **按电梯上楼按钮**，按 1 次和连按 10 次，结果都是「电梯过来接你」，这叫**幂等**。
- **微信转账点确认付款**，点 1 次扣 100 块，手抖连点 2 次扣 200 块，这叫**不幂等**。

在 REST 风格的 HTTP 接口里，各种方法的规矩如下：

| 方法 | 语义 | 安全（不改数据）？ | 幂等（重复发结果一致）？ |
| :--- | :--- | :--- | :--- |
| `GET` | 查询数据 | 是 | 是 |
| `POST` | 新增数据 / 触发动作 | 否 | **否**（连发两次可能建两笔订单） |
| `PUT` | 整份覆盖更新（传完整对象） | 否 | 是（把名字改成张三，改 10 次结果还是张三） |
| `PATCH` | 局部打补丁（只传要改的字段） | 否 | 通常否（比如“余额 +10”就不幂等） |
| `DELETE` | 删除资源 | 否 | 是（删一次和删十次，结果都是“没了”） |

**乐观锁防并发覆盖（`ETag` + `If-Match` -> `412`）**：
假设你和同事同时打开同一篇文章编辑，两人都拿到版本号 `ETag: "v1"`。你先改完保存，服务器把版本升到 `"v2"`。一分钟后同事点保存，客户端带上请求头 `If-Match: "v1"`，意思是「只有服务器上还是 v1 时才帮我保存」。服务器一看现在已经是 v2 了，立刻返回 **`412 Precondition Failed`**，防止同事把你刚写的内容悄无声息覆盖掉。

**为什么前端天天头疼的 CORS 跨域和 `OPTIONS` 预检，做 Android 用 OkHttp 从没遇到过？**
因为 CORS（跨域资源共享）是**浏览器为了保护网页用户**定下的保安规矩（防止你打开一个恶意网页，里面的 JS 偷偷拿你的银行 Cookie 去调银行接口）。浏览器在发跨域复杂请求前，会自己先偷偷发一个 `OPTIONS` 请求问目标服务器「你允许这个网页访问吗」。而 Android 原生 App 里的 OkHttp 直接走 TCP Socket，没有浏览器同源策略这层限制，所以 OkHttp 既不会自动发 `OPTIONS` 预检，也不会因为缺少 `Access-Control-Allow-Origin` 头而拦你。

## 3. 拆解 `RetryAndFollowUpInterceptor` 核心源码

明白了状态码和重定向规则，再来看 OkHttp 4.12.0 中 `RetryAndFollowUpInterceptor.kt` 的核心骨架，一切都会豁然开朗。它的主体就是一个 `while (true)` 循环：

```kotlin
override fun intercept(chain: Interceptor.Chain): Response {
  var request = chain.request()
  val call = chain.call()
  var followUpCount = 0
  var priorResponse: Response? = null

  while (true) {
    call.enterNetworkInterceptorExchange(request, newExchangeFinder)

    var response: Response
    try {
      // 1. 把请求交给下一站（Bridge -> Cache -> Connect -> CallServer）
      response = realChain.proceed(request)
    } catch (e: IOException) {
      // 2. 发生网络异常：问一下 recover()，这次失败安不安全重试？
      val requestSendStarted = e !is ConnectionShutdownException
      if (!recover(e, call, request, requestSendStarted)) {
        throw e // 不能重试，直接把异常抛给业务层
      }
      continue // 安全，进下一轮循环重发
    }

    // 把上一跳的响应（如 302）挂在 priorResponse 上，方便调用方追溯重定向历史
    if (priorResponse != null) {
      response = response.newBuilder()
          .priorResponse(priorResponse.newBuilder().body(null).build())
          .build()
    }

    // 3. 没抛异常，但拿到的是 302/401/503 这类状态码：算出下一跳要发的请求
    val followUp = followUpRequest(response, exchange)
    if (followUp == null) {
      // 不需要重定向也不需要重试，大功告成，返回最终响应！
      return response
    }

    // 4. 防止服务器配置错误造成 A -> B -> A 死循环：最多跟进 20 次
    if (++followUpCount > MAX_FOLLOW_UPS) { // MAX_FOLLOW_UPS = 20
      throw ProtocolException("Too many follow-up requests: $followUpCount")
    }

    request = followUp
    priorResponse = response
  }
}
```

这个 `while (true)` 里藏着两个最核心的决策函数：`recover()` 和 `followUpRequest()`。

### 决策一：`recover()`：失败了到底敢不敢自动重试？

很多人以为只要开启 `retryOnConnectionFailure(true)`（OkHttp 默认开启），失败就会无脑重试。其实 OkHttp 非常谨慎，只要踩中以下任意一条红线，**绝对不重试**：

```kotlin
private fun recover(
  e: IOException,
  call: RealCall,
  userRequest: Request,
  requestSendStarted: Boolean
): Boolean {
  // 红线 1：调用方显式关掉了失败重试
  if (!client.retryOnConnectionFailure) return false

  // 红线 2：请求已经开始发往服务器，且请求体是一次性的（isOneShot() == true，例如流式上传）
  // 已经发出去一半的流没办法倒带重来，只能放弃
  if (requestSendStarted && requestIsOneShot(e, userRequest)) return false

  // 红线 3：这些异常重试也没用（协议错、证书校验错、SSL 握手错、普通读超时）
  if (!isRecoverable(e, requestSendStarted)) return false

  // 红线 4：连备用的 IP 路线（DNS 解析出的其他 IP）都试完了
  if (!call.retryAfterFailure()) return false

  return true
}
```

特别注意红线 3：`ProtocolException`（协议格式错）、`SSLHandshakeException`（证书验证不过）、以及大部分读超时（`SocketTimeoutException` 且请求已发出），重试多少次结果都一样甚至可能造成重复扣款，所以 OkHttp 直接放弃。

### 决策二：`followUpRequest()`：哪些状态码会自动发起下一跳？

看 `followUpRequest()` 里的 `when (responseCode)`，就能彻底摸清 OkHttp 的脾气：

1. **`301` / `302` / `303` / `307` / `308`（重定向）**：
   - 检查 `client.followRedirects`（默认 `true`），读取 `Location` 头；
   - 如果是 `307` 或 `308`：严格保留原方法和原 `RequestBody`（OkHttp 仅在原方法是 `GET`/`HEAD` 或允许带体方法时跟进）；
   - 如果是 `301`/`302`/`303`：非 `GET`/`HEAD` 方法（例如 `POST`）会被转成 `GET` 并清空 `RequestBody` 和 `Content-Length` / `Content-Type`（只有极少数如 WebDAV 的 `PROPFIND` 除外）。
   - **安全细节**：如果重定向跨了域名/端口/协议，OkHttp 会主动把请求头里的 `Authorization` 撕掉，防止把你的 Token 泄露给第三方网站（第 7 篇会贴出这段源码）。
2. **`401 Unauthorized`（鉴权失败）**：
   - 调用你配置的 `client.authenticator.authenticate(route, response)`，如果你返回一个换好新 Token 的 `Request`，OkHttp 自动重发一次。
3. **`408 Request Timeout` 与 `503 Service Unavailable`**：
   - `408`：只要请求体不是一次性的，且不是刚重试过又 408，且 `Retry-After` 为 0（或未设置），允许重试。
   - `503`：只有当服务器明确带了 `Retry-After: 0`（告诉你「现在立刻重试就行」），且不是刚重试过，OkHttp 才会自动重发。
   - **注意**：OkHttp **不会自动重试 `429` 限流**。如果你的业务遇到 `429` 需要退避等待（比如先等 1 秒、再等 2 秒、再等 4 秒），需要自己写一个应用拦截器读取 `Retry-After` 头并做指数退避。

## 4. 实战防坑：并发 `401` 刷新 Token 怎么避免死循环？

在 Android App 里，首页同时发了 5 个接口，刚好 Token 过期，5 个接口同时收到 `401`。如果直接在 `Authenticator` 里无脑调刷新接口，会同时触发 5 次刷新 Token，甚至新 Token 也失效时陷入无限 `401` 死循环。

标准解法只有两招：**加锁去重 + 限制重试次数**：

```kotlin
class TokenRefreshAuthenticator(
    private val tokenStore: TokenStore
) : Authenticator {

    override fun authenticate(route: Route?, response: Response): Request? {
        // 1. 防止死循环：检查这条请求已经重试过几次了，超过 2 次直接放弃跳登录页
        if (responseCount(response) >= 2) {
            return null
        }

        val failedToken = response.request.header("Authorization")

        // 2. 加锁：确保同一时刻只有一个线程去请求「刷新 Token 接口」
        synchronized(this) {
            val currentToken = tokenStore.getAccessToken()

            // 如果内存里的 Token 已经被刚才抢先拿到锁的线程换新了，直接拿来用，不用再刷一次！
            val newToken = if (currentToken != null && "Bearer $currentToken" != failedToken) {
                currentToken
            } else {
                // 同步调用刷新接口拿新 Token；如果刷新也失败（如 RefreshToken 也过期），返回 null 退出
                tokenStore.refreshAccessTokenBlocking() ?: return null
            }

            return response.request.newBuilder()
                .header("Authorization", "Bearer $newToken")
                .build()
        }
    }

    private fun responseCount(response: Response): Int {
        var count = 1
        var prior = response.priorResponse
        while (prior != null) {
            count++
            prior = prior.priorResponse
        }
        return count
    }
}
```

## 5. 小结与下一篇预告

这一篇拆完了 `RetryAndFollowUpInterceptor`，记住三个核心设计：
- 它用一个 `while (true)` 循环把重试、重定向和 401 鉴权统一管起来，靠 `MAX_FOLLOW_UPS = 20` 兜底防死循环。
- 遇到失败时它非常克制：一次性流（`isOneShot`）、协议错、SSL 握手错绝不乱重试。
- `301/302/303` 会把 POST 改 GET 丢掉 Body，`307/308` 严格保留原方法和 Body。

下一篇，我们走进流水线的下一站：**`CacheInterceptor`**。用「家里冰箱存牛奶」的例子，把很多人背了无数遍还是会混的 `no-cache`、`no-store`、`ETag` 和 `304` 一次讲透。
