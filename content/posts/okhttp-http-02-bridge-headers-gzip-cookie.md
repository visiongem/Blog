---
title: "OkHttp 源码学习（二）：BridgeInterceptor 如何补全请求头、解压 Gzip 和管 Cookie"
date: 2026-12-31T17:25:00+08:00
draft: false
categories: ["Android"]
tags: ["Android", "OkHttp", "HTTP", "Gzip", "Cookie", "源码分析"]
---

你在代码里写一个最简单的 GET 请求，可能只传了一个网址：

```kotlin
val request = Request.Builder()
    .url("https://api.example.com/books")
    .build()
```

但你打开抓包工具一看，实际发出去的请求头里凭空多出来好几行：

```http
GET /books HTTP/1.1
Host: api.example.com
Connection: Keep-Alive
Accept-Encoding: gzip
User-Agent: okhttp/4.12.0
```

这些头是谁偷偷帮你加的？答案就是流水线上的打包员：**`BridgeInterceptor`**。

![OkHttp 源码学习（二）：BridgeInterceptor 补全请求头、Gzip 与 Cookie 封面图](https://cdn.jsdelivr.net/gh/visiongem/BlogImages@master/posts/2026/12/okhttp-http-02-bridge-headers-gzip-cookie/cover.jpg)

它的名字叫 Bridge（桥梁），干的活非常直白：把**面向业务开发者**的精简 `Request`，翻译成**符合 HTTP 协议规范**的完整网络请求；等服务器把原始响应送回来后，再把它翻译成业务代码好直接读的 `Response`（比如自动解压 Gzip、自动保存服务器下发的 Cookie）。

## 1. 先看懂 `BridgeInterceptor` 的核心源码

OkHttp 4.12.0 中 `BridgeInterceptor.kt` 的代码总共只有 100 来行，非常干净。下面把核心逻辑按顺序拆开，直接看每一段在做什么：

```kotlin
override fun intercept(chain: Interceptor.Chain): Response {
  val userRequest = chain.request()
  val requestBuilder = userRequest.newBuilder()

  // 第一步：如果这次请求有请求体（如 POST），自动补全 Content-Type 和长度信息
  val body = userRequest.body
  if (body != null) {
    val contentType = body.contentType()
    if (contentType != null) {
      requestBuilder.header("Content-Type", contentType.toString())
    }

    val contentLength = body.contentLength()
    if (contentLength != -1L) {
      requestBuilder.header("Content-Length", contentLength.toString())
      requestBuilder.removeHeader("Transfer-Encoding")
    } else {
      // 长度提前算不出来（比如一边读文件流一边上传），改用分块传输
      requestBuilder.header("Transfer-Encoding", "chunked")
      requestBuilder.removeHeader("Content-Length")
    }
  }

  // 第二步：补全 HTTP/1.1 必填的 Host 头
  if (userRequest.header("Host") == null) {
    requestBuilder.header("Host", userRequest.url.toHostHeader())
  }

  // 第三步：默认声明保持长连接，省去每次重新拨号
  if (userRequest.header("Connection") == null) {
    requestBuilder.header("Connection", "Keep-Alive")
  }

  // 第四步：核心细节！决定是否开启「透明 Gzip」
  var transparentGzip = false
  if (userRequest.header("Accept-Encoding") == null && userRequest.header("Range") == null) {
    transparentGzip = true
    requestBuilder.header("Accept-Encoding", "gzip")
  }

  // 第五步：向 CookieJar 要这一站该带的 Cookie
  val cookies = cookieJar.loadForRequest(userRequest.url)
  if (cookies.isNotEmpty()) {
    requestBuilder.header("Cookie", cookieHeader(cookies))
  }

  // 第六步：补一个默认客户端标识，如 okhttp/4.12.0
  if (userRequest.header("User-Agent") == null) {
    requestBuilder.header("User-Agent", userAgent)
  }

  // 把打包好的请求交给下一站，拿到服务器返回的原始响应
  val networkResponse = chain.proceed(requestBuilder.build())

  // 第七步：如果服务器响应头里带了 Set-Cookie，交给 CookieJar 存起来
  cookieJar.receiveHeaders(userRequest.url, networkResponse.headers)

  val responseBuilder = networkResponse.newBuilder()
      .request(userRequest)

  // 第八步：如果刚才开启了透明 Gzip，且服务器真的返回了 gzip 压缩数据，就自动解压
  if (transparentGzip &&
      "gzip".equals(networkResponse.header("Content-Encoding"), ignoreCase = true) &&
      networkResponse.promisesBody()) {
    val responseBody = networkResponse.body
    if (responseBody != null) {
      // 给原始压缩水流套上一层自动解压滤网，读出来直接是明文
      val gzipSource = GzipSource(responseBody.source())
      val strippedHeaders = networkResponse.headers.newBuilder()
          .removeAll("Content-Encoding")
          .removeAll("Content-Length")
          .build()
      responseBuilder.headers(strippedHeaders)
      val contentType = networkResponse.header("Content-Type")
      responseBuilder.body(RealResponseBody(contentType, -1L, gzipSource.buffer()))
    }
  }

  return responseBuilder.build()
}
```

看完这段源码，你几乎就看透了 HTTP 请求头里最常用的 80% 机制。我们挑出四个最容易让人迷糊的知识点，用生活里的话讲透。

## 2. 透明 Gzip：为什么自己加了 `Accept-Encoding: gzip` 反而乱码？

网上传输几百 KB 的 JSON 文本很费流量，也很慢。Gzip 就像**真空压缩袋**：服务器把一大堆 JSON 文本抽成真空压缩包再寄给你（体积通常能缩小到原来的 1/5 到 1/3），你收到后再拆袋恢复原样。

OkHttp 的 `BridgeInterceptor` 非常贴心，默认替你全权包办这件事，叫**透明 Gzip**（业务代码完全感受不到压缩的存在）：

![透明 Gzip 自动解压与手动加头乱码陷阱对比图](https://cdn.jsdelivr.net/gh/visiongem/BlogImages@master/posts/2026/12/okhttp-http-02-bridge-headers-gzip-cookie/transparent-gzip-flow.jpg)

1. 只要你**没有自己写 `Accept-Encoding` 头**，也没有写 `Range` 头（分片下载时不能随便压缩，否则字节位置全乱了），OkHttp 就偷偷把 `transparentGzip` 设为 `true`，并帮你在请求头加上 `Accept-Encoding: gzip`，告诉服务器「我能收真空压缩包」。
2. 服务器如果也支持，就会返回压缩后的二进制数据，并在响应头贴上 `Content-Encoding: gzip`。
3. 响应回到 `BridgeInterceptor` 时，它一看 `transparentGzip == true` 且响应确实是 gzip，就用 `GzipSource` 把流包一层，自动帮你解压成明文。

这里有两个经常考、也经常踩的坑：

**坑 1：为什么解压后 OkHttp 要删掉 `Content-Encoding` 和 `Content-Length`？**
因为服务器原本写的是 `Content-Length: 500`（压缩袋的体积是 500 字节），但你拆开压缩袋后，里面的 JSON 明文可能有 2000 字节。如果不删掉 `Content-Length`，后面的代码（或者下载进度条）以为总共只有 500 字节，读到一半就会出错。所以 OkHttp 干脆把这两个头都撕掉，并把 `RealResponseBody` 的长度设为 `-1L`（表示长度未知，一直读完为止）。

**坑 2：为什么有人手动加了 `.header("Accept-Encoding", "gzip")`，结果读出来全是乱码？**
回头看上面第四步的 `if` 条件：

```kotlin
if (userRequest.header("Accept-Encoding") == null && userRequest.header("Range") == null) {
  transparentGzip = true
```

一旦你自己手写了 `Accept-Encoding: gzip`，`transparentGzip` 就会保持 `false`！OkHttp 会以为：「哦，你自己接管了压缩逻辑，打算自己手动解压，那我就别多管闲事了。」于是它把服务器发回来的 Gzip 二进制压缩包原封不动交给你，你直接调 `response.body.string()` 把二进制当文字读，屏幕自然全是乱码。

记住一条铁律：**用 OkHttp 时，不要手动加 `Accept-Encoding: gzip`**，交给它自己处理就行。

## 3. 请求体怎么装？三大常见编码格式对比

发 `POST` 请求时，快递箱（Body）里的东西怎么摆，得靠 `Content-Type` 提前跟服务端约好。日常开发 99% 遇到的就是这三种：

### ① `application/json`（最常见）
直接把 JSON 字符串放进箱子，适合有嵌套层级的数据（比如订单里套着商品列表）：

```kotlin
val json = """{"name":"小明","tags":["android","http"]}"""
val body = json.toRequestBody("application/json; charset=utf-8".toMediaType())
```

### ② `application/x-www-form-urlencoded`（传统表单）
像 URL 后面的查询参数一样，用 `&` 拼键值对，中文和特殊符号会自动转成 `%XX`（比如空格变 `+`），常见于登录、OAuth 拿 Token：

```kotlin
val body = FormBody.Builder()
    .add("username", "xiaoming")
    .add("city", "北京")
    .build()
// 实际发出去的报文体：username=xiaoming&city=%E5%8C%97%E4%BA%AC
```

### ③ `multipart/form-data`（传文件必备）
如果你要同时传一个标题文字 + 一张头像图片，不能把文本和图片二进制直接糊在一起，否则服务器分不清哪里是文字结束、哪里是图片开始。

HTTP 的解决办法像**带隔板的行李箱**：在 `Content-Type` 里先约好一块隔板暗号（`boundary`），箱子里每放一样东西，就拿隔板隔开。

```kotlin
val body = MultipartBody.Builder()
    .setType(MultipartBody.FORM)
    .addFormDataPart("title", "我的头像")
    .addFormDataPart(
        "avatar",
        "me.png",
        imageFile.asRequestBody("image/png".toMediaType())
    )
    .build()
```

抓包看到的真实报文体长这样：

```http
Content-Type: multipart/form-data; boundary=abc12345

--abc12345
Content-Disposition: form-data; name="title"

我的头像
--abc12345
Content-Disposition: form-data; name="avatar"; filename="me.png"
Content-Type: image/png

(这里是 me.png 的二进制字节)
--abc12345--
```

每个小格子以 `--隔板名` 开头，整个大箱子以 `--隔板名--` 收尾。以后在抓包工具里看到满屏横杠，一眼就能认出这是在上传文件。

## 4. Cookie 机制与 OkHttp 默认「不管 Cookie」的设计

前面说过 HTTP 是无状态的，服务器记不住你是谁。早期 Web 解决这个问题靠的就是 **Cookie（小甜饼 / 会员卡）**：
1. 你第一次登录成功，服务器在响应头里发一张卡：`Set-Cookie: session_id=xyz123; Path=/; HttpOnly; Secure`。
2. 浏览器收到后把卡存进钱包。
3. 下次你再访问同一家店，浏览器自动从钱包翻出匹配的卡，贴在请求头里：`Cookie: session_id=xyz123`。

一张 Cookie 卡片上通常印着几条使用规则：
- **`Domain` 和 `Path`**：这张卡能在哪几家分店（域名）和哪几个柜台（路径）刷。不写 `Domain` 时，只限当前这一个域名自己用，子域名不能蹭。
- **`Max-Age` / `Expires`**：卡片有效期（`Max-Age` 是剩多少秒，优先级更高；都不写就是临时卡，关掉 App 或浏览器就作废）。
- **`Secure`**：只能在加密的 HTTPS 通道里出示，走明文 HTTP 不给带。
- **`HttpOnly`**：浏览器里的 JavaScript 脚本（`document.cookie`）不准偷看这张卡，专门防网页被注入恶意脚本（XSS）把登录态偷走。
- **`SameSite`**（`Strict` / `Lax` / `None`）：控制你从别的网站点链接跳过来时，浏览器要不要顺手把这张卡带过去，用来防跨站伪造请求（CSRF）。

**在 OkHttp 里要注意一个默认行为**：`OkHttpClient` 默认配的是 `CookieJar.NO_COOKIES`。也就是说，**OkHttp 默认既不存服务器发来的 `Set-Cookie`，也不会自动帮你带 `Cookie`**。

如果你的 Android 接口依赖 Cookie 维持登录态，必须自己实现 `CookieJar`（或者引入 `PersistentCookieJar`）塞进 `OkHttpClient.Builder().cookieJar(...)`：

```kotlin
class SimpleMemoryCookieJar : CookieJar {
    private val store = mutableListOf<Cookie>()

    override fun saveFromResponse(url: HttpUrl, cookies: List<Cookie>) {
        // 按 name + domain + path 覆盖同名旧卡片，避免重复堆叠（持久化可再写入本地数据库）
        for (cookie in cookies) {
            store.removeAll { it.name == cookie.name && it.domain == cookie.domain && it.path == cookie.path }
            store.add(cookie)
        }
    }

    override fun loadForRequest(url: HttpUrl): List<Cookie> {
        val now = System.currentTimeMillis()
        // 顺手清理过期 Cookie，只返回匹配当前 URL 的卡片
        store.removeAll { it.expiresAt < now }
        return store.filter { it.matches(url) }
    }
}
```

## 5. 内容协商：`Accept` 与 `Vary` 顺带提一句

除了上面几个高频头，抓包里还常看到两个和「版本匹配」相关的头：
- **`Accept`**：客户端点菜时说「我偏好 JSON（`application/json`），实在没有给纯文本也行」。
- **`Vary`**：服务器告诉中间的缓存（比如 CDN 或本地缓存），「同一个网址，我会根据客户端不同的请求头给不同版本」。比如 `Vary: Accept-Encoding` 意思就是：带 gzip 的给一份压缩版，不带的给一份原版，缓存千万别把压缩版错发给不认识 gzip 的老客户端。

## 6. 小结与下一篇预告

这一篇拆完了 `BridgeInterceptor`，核心记住四点：
1. 它负责把极简的业务 `Request` 补全成合规的 HTTP 报文（`Host`、`Connection`、`Content-Type`、`Content-Length`/`chunked`、`User-Agent`）。
2. OkHttp 默认开启透明 Gzip 并自动解压、移除压缩长度；**千万别手动加 `Accept-Encoding: gzip`**，否则会关掉自动解压拿到乱码。
3. 传结构化数据用 JSON，传普通键值对用 `FormBody`，传文件用带 `boundary` 隔板的 `MultipartBody`。
4. OkHttp 默认不存也不发 Cookie，需要时自己配 `CookieJar`。

下一篇，我们往回看一步，拆解排在流水线最前面、最像「不知疲倦的跑腿小哥」的 **`RetryAndFollowUpInterceptor`**。看看状态码 `301/302/307/308` 到底有什么区别，为什么有些失败 OkHttp 敢帮你自动重试、有些绝对不敢，以及遇到 `401` Token 过期该怎么优雅刷新。
