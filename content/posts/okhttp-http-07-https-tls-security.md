---
title: "OkHttp 源码学习（七）：HTTPS 抓包解密原理与客户端安全攻防"
date: 2026-12-31T17:50:00+08:00
draft: false
categories: ["Android"]
tags: ["Android", "OkHttp", "HTTPS", "TLS", "网络安全", "源码分析"]
---

回到第一篇开头你提到的场景：平时用抓包工具看接口，如果目标网站是 `http://`，点开就能直接看明文；可一旦换成 `https://`，不装证书看到的就全是一堆乱码，直到你在手机上把抓包工具的证书装好并点信任，明文才奇迹般地显示出来。

为什么装一张证书就能破解 HTTPS？线上 App 又是怎么防着别人抓包的？作为系列的最后一篇，我们用最通俗的话把 **HTTPS（TLS 1.3）的底层握手、抓包工具的解密套路、以及 OkHttp 里的安全防线**全部拆明白。

![OkHttp 源码学习（七）：HTTPS 抓包解密原理与客户端安全攻防封面图](https://cdn.jsdelivr.net/gh/visiongem/BlogImages@master/posts/2026/12/okhttp-http-07-https-tls-security/cover.jpg)

## 1. HTTPS 到底靠什么防窃听、防篡改、防冒充？

普通的 HTTP 就像**寄明信片**：快递员、路由器、免费 Wi-Fi 老板，路上任何一个人都能随便翻看内容，甚至拿笔把你的收款账号改掉。

HTTPS 就是在 HTTP 和 TCP 之间加了一层防弹装甲（**TLS 协议**）。这套装甲解决三个问题，分别由三种密码学工具分工合作（以目前主流的 **TLS 1.3** 为准）：

### ① 对称加密（AEAD）：真正传数据用的「高速防盗箱」
把所有业务 JSON 装进箱子，用同一把钥匙（**会话密钥**）锁上和打开，速度非常快。TLS 1.3 使用的是带认证的对称加密（如 `AES-GCM`、`ChaCha20-Poly1305`），既防止别人偷看（**机密性**），只要中途被人改了哪怕 1 个比特，开箱校验就会立刻失败报错（**防篡改**）。

### ② 密钥协商（ECDHE）：隔空商量出一把「只有你俩知道的钥匙」
问题来了：手机和服务器隔着不安全的公网，怎么把上面那把「会话密钥」安全商量出来，还不被偷听的 Wi-Fi 老板知道？

TLS 1.3 彻底废弃了老旧的静态 RSA 直接传密钥的方式，强制采用 **ECDHE 临时密钥交换**。你可以把它想象成「**公开混颜料魔术**」：
- 手机和服务器先约定一种公开底色（比如黄色）；
- 手机偷偷选一个自己的秘密颜色（红色），混上黄色变成橙色发过去；
- 服务器偷偷选一个自己的秘密颜色（蓝色），混上黄色变成绿色发过来；
- 手机拿到绿色加上自己的秘密红色，服务器拿到橙色加上自己的秘密蓝色，**双方各自在本地算出了完全一模一样的最终混合色（会话密钥）**！而半路偷看的人只拿到黄色、橙色、绿色，在数学上几乎不可能反推出最终颜色。

更厉害的是，这把会话密钥用完这次连接就销毁。哪怕几年后服务器被黑客攻破偷走了私钥，黑客也解不开以前录下来的历史流量，这叫**前向保密（Forward Secrecy）**。

### ③ 数字证书与签名（CA 信任链）：证明「对面不是骗子」
上面还有最后一个漏洞：如果 Wi-Fi 老板假装自己是淘宝服务器，跟你玩了一遍混颜料魔术呢？

这就需要**权威公证处（CA 机构）颁发的身份证（数字证书）**。服务器把自己的域名、公钥交给全球公认的 CA 机构审核，CA 用自己的私钥给这张证书盖上防伪印章（数字签名）。你的 Android 手机和电脑在出厂时，操作系统就已经内置了全球一百多家正规 CA 的「公章样本」（根证书）。

握手时，服务器不仅要出示这张身份证，还要用自己的私钥对本次握手内容现场签个名（`CertificateVerify`），证明「我手里真有这张身份证对应的私钥，不是偷别人身份证来冒充的」。

顺带提两个高频小词：
- **SNI**：一台服务器上可能挂着几十个网站，手机在握手第一句话（`ClientHello`）里会先报出「我要找 `api.example.com`」，服务器才知道该掏出哪张身份证。
- **TLS 1.2 vs TLS 1.3 速度差在哪？** TLS 1.2 握手要来回跑 **2 趟（2-RTT）** 才开始发加密业务数据；TLS 1.3 把手机的混颜料参数直接塞进第一句打招呼里，**1 趟（1-RTT）** 就能发加密数据，建连速度快了一倍。

## 2. 抓包工具（Charles / Proxyman）是怎么看到 HTTPS 明文的？

很多开发者装了十年抓包证书，其实没仔细想过它背后的套路。

先看普通代理转发 HTTPS 的流程：你在手机里配好电脑的 HTTP 代理后，OkHttp 想访问 `https://api.example.com`，会先给代理发一条明文指令：

```http
CONNECT api.example.com:443 HTTP/1.1
Host: api.example.com:443
```

代理收到后，帮手机和目标服务器拉起一条 TCP 管道（**CONNECT 隧道**），回复 `200 Connection Established`。之后手机在管道里跑 TLS 加密，正常代理只能原封不动盲转密文，完全看不到里面说了什么。

而抓包工具开启「HTTPS 解密（SSL Proxying）」后，干的其实就是一场**经过你本人授权的中间人攻击（MITM）**：

![HTTPS 抓包解密原理 vs CertificatePinner 防抓包对比图](https://cdn.jsdelivr.net/gh/visiongem/BlogImages@master/posts/2026/12/okhttp-http-07-https-tls-security/https-mitm-and-pinning.jpg)

```text
你的 App  ◀══(TLS 连接 1：抓包工具现签的假证书)══▶  Charles/Proxyman  ◀══(TLS 连接 2：真服务器证书)══▶  真实服务器
                                                      ↑
                                              在这里拆封看明文，再重封转发
```

1. 手机以为自己在跟 `api.example.com` 握手，其实是抓包工具截胡了，立刻用**抓包工具自己的根证书**动态签发一张写着 `api.example.com` 的假证书发给手机；
2. 抓包工具另一头伪装成普通客户端，去跟真正的 `api.example.com` 正常握手；
3. 数据流经抓包工具时，它先用连接 1 解密成明文画在屏幕上给你看，再马上用连接 2 重新加密发给真服务器。

**为什么平时陌生黑客用这招偷不到你的数据？** 因为你的手机系统不认识黑客的根证书，校验直接报错断连。而你在手机设置里**手动安装并信任 Charles 根证书**的那一刻，等于亲手告诉手机：「以后这家伙盖的章，我都当真公证处认了！」（Android 7.0 及以上默认只信任系统预装证书，不信任用户手动装的证书，所以 Debug 包还得在 `network_security_config.xml` 里显式放开 `<certificates src="user" />` 才能抓包。）

## 3. 看 OkHttp 源码：TLS 校验是怎么落地的？

来看 OkHttp 4.12.0 中 `RealConnection.kt` 的 `connectTls()` 方法，你会发现刚才讲的每一步安全检查，源码里一行都不落：

```kotlin
private fun connectTls(connectionSpecSelector: ConnectionSpecSelector) {
  val address = route.address
  val sslSocketFactory = address.sslSocketFactory
  var sslSocket: SSLSocket? = null
  try {
    // 1. 在已建好的 TCP Socket 外面套上一层 SSLSocket
    sslSocket = sslSocketFactory!!.createSocket(
        rawSocket, address.url.host, address.url.port, true
    ) as SSLSocket

    // 2. 配置允许的 TLS 版本、加密套件、SNI 域名，以及 ALPN（顺路协商 HTTP/2）
    val connectionSpec = connectionSpecSelector.configureSecureSocket(sslSocket)
    if (connectionSpec.supportsTlsExtensions) {
      Platform.get().configureTlsExtensions(sslSocket, address.url.host, address.protocols)
    }

    // 3. 正式开始 TLS 握手（内部会用 TrustManager 校验 CA 证书链）
    sslSocket.startHandshake()
    val sslSocketSession = sslSocket.session
    val unverifiedHandshake = sslSocketSession.handshake()

    // 4. 域名校验：核对服务器掏出来的证书里的域名，和我们要访问的 host 一不一致
    if (!address.hostnameVerifier!!.verify(address.url.host, sslSocketSession)) {
      throw SSLPeerUnverifiedException("Hostname ${address.url.host} not verified")
    }

    // 5. 证书锁定校验（CertificatePinner）：如果配置了公钥指纹，必须严格匹配
    val certificatePinner = address.certificatePinner!!
    certificatePinner.check(address.url.host) {
      certificatePinner.certificateChainCleaner!!.clean(
          unverifiedHandshake.peerCertificates, address.url.host
      )
    }

    // 校验全通过，记录协商出的协议（h2 或 http/1.1）与握手信息
    val maybeProtocol = if (connectionSpec.supportsTlsExtensions) {
      Platform.get().getSelectedProtocol(sslSocket)
    } else null
    socket = sslSocket
    protocol = if (maybeProtocol != null) Protocol.get(maybeProtocol) else Protocol.HTTP_1_1
  } catch (e: Throwable) {
    sslSocket?.closeQuietly()
    throw e
  }
}
```

拿到响应后，你可以随时读取 `response.handshake` 打印出这次真实生效的 TLS 版本（如 `TLS_1_3`）、加密套件（如 `TLS_AES_128_GCM_SHA256`）和服务器证书链。

## 4. 线上 App 必须守住的四条安全底线

### 底线一：用 `CertificatePinner` 防抓包（公钥指纹锁定）
如果不想别人用 Charles 轻松抓你线上接口的明文，可以在 `OkHttpClient` 里配 `CertificatePinner`，把自家服务器证书**公钥的 SHA-256 指纹**写进客户端：

```kotlin
val pinner = CertificatePinner.Builder()
    // 建议同时配置主证书与备用证书指纹，避免证书到期轮换时老版本 App 断网
    .add("api.example.com", "sha256/AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=")
    .add("api.example.com", "sha256/BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB=")
    .build()

val client = OkHttpClient.Builder()
    .certificatePinner(pinner)
    .connectionSpecs(listOf(ConnectionSpec.MODERN_TLS)) // 禁止明文 HTTP（CLEARTEXT）
    .build()
```

即便用户手机装了 Charles 根证书，Charles 现签的假证书公钥指纹绝对对不上你写死的 `sha256/...`，`connectTls()` 第 5 步直接抛出 `SSLPeerUnverifiedException` 断开连接。

### 底线二：严禁在生产环境写「全信任 `X509TrustManager`」
网上很多老教程遇到证书报错，会教人复制一段把 `checkServerTrusted()` 留空、`HostnameVerifier` 直接 `return true` 的代码来「绕过证书报错」。

**绝对不要把这种代码带进线上！** 只要留空了证书校验，HTTPS 的防冒充机制瞬间归零，连着同一个公共 Wi-Fi 的任何人都能零成本冒充你的服务器，明文截获用户的账号密码和 Token。如果内网测试环境用的是自签名证书，正确做法是只把那一张自签名 CA 证书加载进自定义 `TrustManager`（或测试阶段用 `okhttp-tls` 的 `HandshakeCertificates`），只信任它，绝不能信任全世界。

### 底线三：接口防重放（Timestamp + Nonce + HMAC）
即使走了 HTTPS，如果攻击者用 Hook 或抓包拿到了你某一条转账/领券请求，原封不动重发 100 遍，服务器可能就会执行 100 次（重放攻击）。常见客户端防护做法是在 OkHttp 应用拦截器里给每个请求加上三个头：
- `X-Timestamp`：当前秒级时间戳（服务端拒绝超过 5 分钟前的过期请求）；
- `X-Nonce`：一次性随机 UUID（服务端在 Redis 记 5 分钟，重复出现直接拒绝）；
- `X-Signature`：把「请求方法 + 路径 + Timestamp + Nonce + Body 摘要」用双方共享的密钥做 `HMAC-SHA256` 签名（就像给快递内容算出一枚防伪指纹，中途改一个字指纹就完全对不上，防参数篡改）。

### 底线四：跨域重定向时的凭据泄露（OkHttp 的保护与盲区）
假设你的接口发出了带 `Authorization: Bearer <token>` 的请求，结果服务器返回了一个 `302` 重定向跳去了另一个外部域名。OkHttp 会不会傻傻地把你的 Token 也发给那个外部网站？

看 `RetryAndFollowUpInterceptor.kt` 的 `buildRedirectRequest()` 源码：

```kotlin
// 检查新 URL 和原 URL 的协议、域名、端口是否完全一致
if (!userResponse.request.url.canReuseConnectionFor(url)) {
  // 一旦跨了域，立刻把 Authorization 门禁卡撕掉！
  requestBuilder.removeHeader("Authorization")
}
```

OkHttp 帮你守住了 `Authorization` 这道门。但要注意一个容易忽略的盲区：**Cookie 的处理方式不同**。
- 如果你通过 `CookieJar` 管理 Cookie，`BridgeInterceptor` 会在重定向的新一跳按新域名重新调 `loadForRequest(newUrl)`，不会把 A 域名的 Cookie 发给 B 域名；
- 但如果你**手动**把 Cookie 硬塞进了 `Request.Builder().header("Cookie", "sid=123")`，OkHttp 在跨域重定向时**不会自动删除这个手动写的 `Cookie` 头**，可能会导致会话凭据顺着重定向泄露到第三方域名。因此始终建议用 `CookieJar` 管理 Cookie，不要手写进通用请求头。

## 5. 全系列回顾

到这里，我们顺着 OkHttp 4.12.0 的真实执行链路，用 7 篇文章把底层 HTTP 协议和客户端架构全部串联了一遍：

1. **全景与责任链**：看懂 HTTP 报文结构、`Dispatcher` 并发调度与 7 站拦截器流水线，分清 `Application` 与 `Network` 拦截器；
2. **`BridgeInterceptor`**：补全协议头、透明 Gzip 自动解压与乱码陷阱、三大请求体格式、Cookie 机制；
3. **`RetryAndFollowUpInterceptor`**：高频状态码、REST 幂等性、重定向规则、失败重试边界与并发 `401` 刷新 Token；
4. **`CacheInterceptor`**：强缓存与协商缓存状态机、分清 `no-cache` 与 `no-store`、看懂 `cacheResponse` 与 `networkResponse`；
5. **`ConnectInterceptor` 与 `CallServerInterceptor`**：连接池复用、四大超时的真实落点、TCP 字节流边界切分、Okio 8 KiB 流式防 OOM 与断点续传；
6. **HTTP/2 多路复用**：从单车道队头阻塞到二进制分帧与 Stream 并发、`ExchangeCodec` 抽象层、以及 HTTP/3 的演进方向；
7. **HTTPS 与安全攻防**：TLS 1.3 三大密码学分工、抓包工具 MITM 解密原理、`CertificatePinner` 防抓包与凭据安全底线。

下次你再打开抓包工具看到一屏请求头、304、h2 或者证书报错时，脑子里就能直接对应出它在 OkHttp 哪一行源码里流转、背后触发了哪一条网络规矩。
