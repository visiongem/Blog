# 区块链与 Web3 科普系列：后续内容计划（USDT + 小白防骗 12 篇）

> **策略调整（2026-12-07）**：实测「矿池分账」这类偏硬核底层篇在公众号阅读仅几十，而过往带 **USDT、钱包、转账、防骗避坑** 场景的通俗科普表现明显更好。后续正式计划收束为 **12 篇（4 批 × 3 篇）**，全部面向零基础小白，**标题严格控制在 20 字以内**（兼顾长图文与自动转贴图）。
> 严格遵守纯技术原理与风险识别红线：不涉及 C2C 出入金教程、不写合约/杠杆交易、不推荐具体平台或钱包品牌、不给投资建议。

---

## 一、主线执行计划（12 篇，按优先级分 4 批）

### 第 1 批：高发防骗核心（最易出阅读与转发）

| 编号 | 建议文件 | 建议标题（≤20 字） | 字数 | 核心内容与防骗点 | 衔接旧文 | 状态 |
| --- | --- | --- | --- | --- | --- | --- |
| U1 | `content/posts/usdt-tron-multisig-scam.md` | 助记词没泄，USDT却转不出？小心多签 | 19 | 波场（TRC-20）账号权限与多签机制；拆解「天降助记词诱骗充 TRX 手续费」与「扫码/点链接被篡改 Owner 权限，USDT 只能看不能转」两大高发骗局 | `wallet-signature.md`、`usdt-gas.md` | 已推公众号草稿箱 |
| U2 | `content/posts/usdt-wallet-theft-entry-points.md` | 没点陌生链接，USDT怎么一夜归零了？ | 19 | 非钓鱼链接的 4 个隐蔽盗币入口：搜索引擎假钱包 App、相册截屏存助记词泄露、电脑剪贴板木马替换地址、假客服诱骗「同步钱包/验证节点」 | `usdt-wallet-recovery.md` | 已推公众号草稿箱 |
| U3 | `content/posts/usdt-kyt-dirty-funds-risk.md` | 收了来路不明的USDT，为什么会被风控？ | 20 | 链上公开账本追踪（KYT）、地址标签与多跳关联大白话拆解；破除「链上匿名」误区，提醒远离帮陌生人「代收代转 USDT」风险 | `wallet-address-privacy.md`、`usdt-freeze.md` | 已推公众号草稿箱 |

### 第 2 批：钱包骗局进阶（戳破新手安全错觉）

| 编号 | 建议文件 | 建议标题（≤20 字） | 字数 | 核心内容与防骗点 | 衔接旧文 | 状态 |
| --- | --- | --- | --- | --- | --- | --- |
| U4 | `content/posts/usdt-fake-staking-mining-scam.md` | USDT放自己钱包生息？拆解链上假挖矿 | 19 | 拆解「币放自己钱包就安全」杀猪盘：假 DApp 生息页面、隐蔽授权、先返小利再一次性抽干及只进不出的蜜罐合约识别信号 | `usdt-approve.md` | 已推公众号草稿箱 |
| U5 | `content/posts/usdt-trc20-fee-energy-scam.md` | 转USDT手续费好几美元？租能量靠谱吗？ | 20 | 为什么波场转 TRC-20 USDT 手续费忽高忽低（对方地址无 U 消耗翻倍、无能量烧 TRX）；拆解「扫码低价买能量」钓鱼页如何骗授权/改多签 | `usdt-gas.md`、`usdt-network.md` | 已推公众号草稿箱 |
| U6 | `content/posts/usdt-watch-only-wallet-scam.md` | 钱包里真有几万USDT，为何转不出去？ | 19 | 拆解「观察钱包（Watch-only）」骗局：公开地址就能导入显示巨额余额，假装大户或售卖「带币钱包」收定金；10 秒分辨真钱包与观察钱包 | `usdt-fake-token.md`、`wallet-address-privacy.md` | 已推公众号草稿箱 |

### 第 3 批：USDT 转账高频翻车（救急搜索流量）

| 编号 | 建议文件 | 建议标题（≤20 字） | 字数 | 核心内容与防骗点 | 衔接旧文 | 状态 |
| --- | --- | --- | --- | --- | --- | --- |
| U7 | `content/posts/usdt-transfer-stuck-speedup-cancel.md` | 转USDT一直卡在确认中，能取消吗？ | 18 | 转账卡在「打包中」的排队原理（交易序号阻塞与手续费竞价）；钱包「加速/取消」如何靠同序号更高手续费覆写，以及何时彻底拦不住 | `usdt-gas.md`、`usdt-deposit-pending.md` | 已推公众号草稿箱 |
| U8 | `content/posts/exchange-deposit-memo-tag.md` | 充币漏填了备注Memo，币就找不回了吗？ | 20 | 共享充值地址为何需要 Memo/Tag 自动分账；漏填后链上成功但平台无法自动归属的排查边界与必备凭证清单 | `usdt-deposit-pending.md`、`exchange-deposit-sweep-architecture.md` | 已推公众号草稿箱 |
| U9 | `content/posts/usdt-cross-chain-bridge-risks.md` | 不同链的USDT互转，跨链桥安全吗？ | 18 | 从「以太坊 USDT 换波场/其他链 USDT」切入，讲清跨链桥锁定铸造与资金池互换两种原理、为何频发失窃以及如何防假跨链桥钓鱼站 | `usdt-network.md` | 已推公众号草稿箱 |

### 第 4 批：安全收官与长尾搜索（夯实合集）

| 编号 | 建议文件 | 建议标题（≤20 字） | 字数 | 核心内容与防骗点 | 衔接旧文 | 状态 |
| --- | --- | --- | --- | --- | --- | --- |
| U10 | `content/posts/usdt-revoke-approval-guide.md` | 钱包授权太多不安全？怎么检查和取消？ | 18 | 承接旧文 `usdt-approve.md` 的实操防线：如何自查历史 USDT 无限授权、取消授权为何也花手续费、以及「假撤销授权网站」钓鱼识别 | `usdt-approve.md` | 已推公众号草稿箱 |
| U11 | `content/posts/usdt-vs-usdc-safety-difference.md` | USDT和USDC都值1美元，有啥区别？ | 20 | 新手高频搜索对比：发行机制、储备披露方式、冻结权限、常见网络分布与日常转账差异（纯客观科普，不荐买） | `USDT_mint.md`、`usdt-freeze.md` | 已推公众号草稿箱 |
| U12 | `content/posts/usdt-wrong-address-recovery-truth.md` | USDT转错地址了，找客服能追回吗？ | 18 | 拆解转错陌生人地址、充错链进交易所、转入合约地址 3 种结局；重点拆穿「付费黑客帮追回 USDT」的**二次诈骗** | `usdt-address-poisoning.md`、`usdt-network.md` | 已推公众号草稿箱 |

---

## 二、此前已完成的新增篇目（6 篇，已发布至博客）

| 编号 | 文件 | 标题 | 发布日期 |
| --- | --- | --- | --- |
| A1 | `content/posts/exchange-deposit-sweep-architecture.md` | 往交易所充了币，提现时为什么不是从我那个地址发出来的？ | 2026-12-02 |
| C1 | `content/posts/hardware-wallet-signing-blind-signing.md` | 硬件冷钱包号称「私钥永不触网」，它是怎么完成转账签名的？ | 2026-12-02 |
| B1 | `content/posts/bitcoin-mining-pow-explained.md` | 比特币「挖矿」到底在算什么？自己买台矿机为什么几乎挖不到币？ | 2026-12-02 |
| A2 | `content/posts/exchange-orderbook-vs-amm.md` | 在交易所挂单买卖，价格到底是谁定出来的？订单簿 vs 链上池子 | 2026-12-06 |
| C2 | `content/posts/hd-wallet-derivation-path.md` | 为什么同一组 12 个助记词，能同时管比特币、以太坊和波场几十条链？ | 2026-12-06 |
| B2 | `content/posts/mining-pool-payout-mechanism.md` | 几万台矿机一起进矿池挖矿，怎么分钱才不怕有人「划水」或作弊？ | 2026-12-06 |

---

## 三、暂缓 / 低优先级硬核备选池（视流量反馈再决定是否启用）

以下选题偏极客或底层架构，普通读者点击意愿较低，暂不排入正式批次：

- **B4**：PoW 与 PoS 质押差异（以太坊不再挖矿的原理）
- **D3**：Layer2 Rollup（Optimistic vs ZK）为什么便宜
- **D2**：链上 MEV 三明治夹子攻击
- **A4**：交易所储备金证明（PoR / Merkle Tree）及盲区
- **C3**：多签、MPC 与账户抽象（AA）对比
- **B5**：区块确认数、分叉与链重组
- **D4**：手机轻钱包与全节点 / RPC 节点
- **D5**：智能合约代理升级与 Owner 权限风险
