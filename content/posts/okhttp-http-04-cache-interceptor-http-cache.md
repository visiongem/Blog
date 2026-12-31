---
title: "OkHttp 源码学习（四）：CacheInterceptor 与 HTTP 强缓存、协商缓存"
date: 2026-12-31T17:35:00+08:00
draft: false
categories: ["Android"]
tags: ["Android", "OkHttp", "HTTP", "缓存", "源码分析"]
---

调试接口时，你可能会碰到两种省流量的现象：
- 抓包工具里看到服务器返回了 `304 Not Modified`，响应体是空的（0 字节），但 App 页面照样把数据画出来了；
- 更神奇的是，你明明调用了请求代码，抓包工具里却**压根没看到任何网络请求发出去**，页面瞬间就加载完了。

背后干活的就是流水线上的管家：**`CacheInterceptor`**。这一篇我们用一个生活里的比喻，把 HTTP 缓存的整套规则和 OkHttp 源码彻底讲明白。

![OkHttp 源码学习（四）：HTTP 强缓存与协商缓存封面图](https://cdn.jsdelivr.net/gh/visiongem/BlogImages@master/posts/2026/12/okhttp-http-04-cache-interceptor-http-cache/cover.jpg)

## 1. 用「家里冰箱存牛奶」看懂 HTTP 缓存

把你的手机本地磁盘缓存想象成**家里的冰箱**，把后端服务器想象成**楼下超市**，你要请求的数据就是**一盒牛奶**。

每次你想喝牛奶（发一次 `GET` 请求），都会按下面这套规矩决定要不要下楼去超市：

### 情况一：强缓存（看保质期，没过期直接喝）
上次你从超市买回牛奶时，老板在盒子上贴了一张标签：`Cache-Control: max-age=60`（60 秒内绝对新鲜）。

30 秒后你又想喝，打开冰箱一看：还在 60 秒保质期内！于是你**连门都不出，电话也不打**，直接拿起来喝。
- **对应 HTTP**：强缓存命中。**0 次网络请求**，速度最快。

### 情况二：协商缓存（打电话问老板，货架上还是同一批吗？）
过了 60 秒，牛奶过期了（或者老板当初贴的标签是 `Cache-Control: no-cache`，意思是「放冰箱可以，但每次喝之前必须先问我一声」）。

这时你不能直接喝，得给超市打个电话，顺便报出你手里这盒牛奶的**生产批号**（`ETag`，比如 `"v1"`）或者**生产日期**（`Last-Modified`）：
- 你在请求头里带：`If-None-Match: "v1"`（问老板：你那边现在是不是还是 `"v1"`？）。
- **如果超市货架上还是 `"v1"`**：老板懒得再送一盒新牛奶过来，直接在电话里回你一句 **`304 Not Modified`**（没变，放心喝你冰箱里的那盒吧！）。你省下了重新运牛奶的流量，直接用本地缓存，并更新保质期。
- **如果超市已经上了新货 `"v2"`**：老板直接给你送一盒新牛奶过来，返回 **`200 OK`** + 新数据 + 新批号 `"v2"`，你把新牛奶放进冰箱覆盖掉旧的。

### 情况三：严禁缓存（`no-store`）
如果超市在瓶子上贴的是 `Cache-Control: no-store`（比如银行卡余额、验证码这种敏感或实时数据），规矩是：**喝完立刻扔，绝对不准放进冰箱**。下次想喝必须老老实实下楼现买。

![HTTP 缓存决策流程图：强缓存、304 协商与 no-store](https://cdn.jsdelivr.net/gh/visiongem/BlogImages@master/posts/2026/12/okhttp-http-04-cache-interceptor-http-cache/http-cache-state-machine.jpg)

## 2. 面试和开发里最容易搞混的两个词

很多人看到英文单词就望文生义，这里单独拎出来敲黑板：

- **`Cache-Control: no-cache`**：**它不是「不缓存」！** 它的真实意思是「可以存进本地缓存，但下次复用前**必须先发请求问一下服务器**（走协商缓存，带 `If-None-Match`）」。
- **`Cache-Control: no-store`**：这才是真正的「**彻底不准存**」，内存和磁盘都不许留底。

另外顺带区分两对常见概念：
- **`public` vs `private`**：`public` 表示你家冰箱（手机缓存）和小区冷库（CDN/代理服务器）都能存；`private` 表示只有你家冰箱能存，公共 CDN 不准存（防止把你的私人订单缓存后发给别人）。
- **`ETag` vs `Last-Modified`**：`Last-Modified` 靠文件修改时间判断，精度只到秒，而且有时候文件重新保存了一下但内容一字没改，时间却变了，会导致白白重传；`ETag` 是内容指纹/版本号，更精准，所以两者同时存在时，**`ETag` 优先级高于 `Last-Modified`**。

## 3. 拆解 OkHttp `CacheInterceptor` 核心源码

先说两个 OkHttp 的默认前提：
1. **OkHttp 默认不开启缓存**！必须自己给 `OkHttpClient` 配一个磁盘目录和大小上限：
   ```kotlin
   val cacheDir = File(context.cacheDir, "http_cache")
   val client = OkHttpClient.Builder()
       .cache(Cache(cacheDir, 10L * 1024 * 1024)) // 最大 10 MB
       .build()
   ```
2. **OkHttp 只缓存 `GET` 请求**。如果你对同一个 URL 发了 `POST`、`PUT`、`PATCH`、`DELETE` 等写请求，OkHttp 会认为服务器上的数据被你改掉了，顺手把本地这个 URL 的旧缓存删掉。

下面直接看 OkHttp 4.12.0 中 `CacheInterceptor.kt` 的核心源码，逻辑非常像上面讲的「冰箱规则」：

```kotlin
override fun intercept(chain: Interceptor.Chain): Response {
  // 1. 先按请求 URL 去本地 DiskLruCache 翻一翻，有没有存过旧响应
  val cacheCandidate = cache?.get(chain.request())
  val now = System.currentTimeMillis()

  // 2. 把请求和旧缓存交给策略大脑 CacheStrategy，算出两个东西：
  //    networkRequest（要不要发网络请求，null 代表不用发）
  //    cacheResponse（本地旧缓存能不能用，null 代表不能用）
  val strategy = CacheStrategy.Factory(now, chain.request(), cacheCandidate).compute()
  val networkRequest = strategy.networkRequest
  val cacheResponse = strategy.cacheResponse

  // 情况 A：既禁止走网络（例如你强行加了 only-if-cached），本地又没可用缓存 -> 直接回 504
  if (networkRequest == null && cacheResponse == null) {
    return Response.Builder()
        .request(chain.request())
        .protocol(Protocol.HTTP_1_1)
        .code(HTTP_GATEWAY_TIMEOUT) // 504
        .message("Unsatisfiable Request (only-if-cached)")
        .body(EMPTY_RESPONSE)
        .build()
  }

  // 情况 B：强缓存命中！networkRequest 为 null，压根不调 chain.proceed()，直接返回本地缓存
  if (networkRequest == null) {
    return cacheResponse!!.newBuilder()
        .cacheResponse(stripBody(cacheResponse))
        .build()
  }

  // 走到这里说明必须发网络请求（首次请求，或者需要发条件请求做 304 协商）
  val networkResponse = chain.proceed(networkRequest)

  // 情况 C：协商缓存命中！本地有旧缓存，且服务器回了 304 Not Modified
  if (cacheResponse != null) {
    if (networkResponse.code == HTTP_NOT_MODIFIED) { // 304
      val response = cacheResponse.newBuilder()
          // 合并响应头（用服务器最新的 Date/Cache-Control 覆盖旧头）
          .headers(combine(cacheResponse.headers, networkResponse.headers))
          .cacheResponse(stripBody(cacheResponse))
          .networkResponse(stripBody(networkResponse))
          .build()
      networkResponse.body!!.close() // 关掉 304 的空响应体，释放连接

      // 更新磁盘上的缓存元数据（比如刷新过期时间）
      cache!!.update(cacheResponse, response)
      return response
    } else {
      // 服务器回了 200 新数据，把旧缓存体关掉
      cacheResponse.body?.closeQuietly()
    }
  }

  // 情况 D：拿到服务器最新响应，组装返回结果
  val response = networkResponse.newBuilder()
      .cacheResponse(stripBody(cacheResponse))
      .networkResponse(stripBody(networkResponse))
      .build()

  if (cache != null) {
    // 如果是可缓存的 GET 响应，一边把数据给业务层，一边顺手写进磁盘缓存
    if (response.promisesBody() && CacheStrategy.isCacheable(response, networkRequest)) {
      val cacheRequest = cache.put(response)
      return cacheWritingResponse(cacheRequest, response)
    }
    // 如果是 POST/PUT/DELETE 等修改数据的方法，把旧缓存失效掉
    if (HttpMethod.invalidatesCache(networkRequest.method)) {
      cache.remove(networkRequest)
    }
  }

  return response
}
```

## 4. 怎么一眼看出一次请求到底走了缓存还是走了网？

看上面源码里 `response.cacheResponse` 和 `response.networkResponse` 的赋值方式，OkHttp 给你留了非常直观的「体检指标」。你在代码里打印这两个字段，就能 100% 确定刚才发生了什么：

| 实际发生了什么 | `response.code` | `response.cacheResponse` | `response.networkResponse` |
| :--- | :--- | :--- | :--- |
| **首次请求（没缓存）** | `200` | `null` | 非 `null`（`code == 200`） |
| **强缓存命中（没发网）** | `200` | 非 `null`（`code == 200`） | **`null`** |
| **协商缓存命中（走了 304）** | `200`（合并后的结果） | 非 `null`（`code == 200`） | 非 `null`（**`code == 304`**） |
| **协商未命中（服务器更新了）** | `200` | `null`（弃用旧体） | 非 `null`（`code == 200`） |

另外看源码末尾那句 `cacheWritingResponse(cacheRequest, response)`，也是 OkHttp 的一个设计巧思：它并没有把服务器返回的数据全部读进内存、写完磁盘后再交给你，而是用 Okio 包装了一个「分叉水管」，业务代码每读走一部分数据，OkHttp 就顺手把这部分数据同步抄写一份到磁盘的 `DiskLruCache` 里。**只有当你把响应体完整读完时，这条缓存才算真正落盘成功**；如果读到一半取消了，这份残缺缓存会被自动丢弃。

`DiskLruCache` 则是基于最近最少使用（LRU）算法管理磁盘文件夹：每次请求用 URL 的 MD5 做文件名，空间快满 10 MB 时，自动把最久没用过的旧文件删掉腾地方。

## 5. 小结与下一篇预告

这一篇用「冰箱存牛奶」讲清了 HTTP 缓存状态机和 `CacheInterceptor`：
- 强缓存靠 `max-age`，没过期根本不发网络请求（`networkResponse == null`）。
- 协商缓存靠 `ETag`/`If-None-Match`，问服务器没变就回 `304` 省流量复用本地体。
- `no-cache` 是「存但用前必校验」，`no-store` 才是「彻底不存」。
- OkHttp 默认不开启缓存，配了 `Cache` 也只缓存 `GET` 请求。

如果缓存没命中，请求就必须真正建立网络连接发往服务器了。下一篇我们拆解流水线最后两站：**`ConnectInterceptor` 和 `CallServerInterceptor`**，看看连接池怎么省时间、四大超时为什么老让人踩坑、以及 TCP 水管里的字节流是怎么切分的。
