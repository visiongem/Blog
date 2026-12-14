# 合集规则：区块链与 Web3 科普

> 对应公众号区块链合集。覆盖所有区块链相关知识——包括底层共识与账户模型、DeFi / RWA / 稳定币机制、交易所与自托管钱包实务及转账安全；其中**钱包与 USDT 实务场景**是读者关注度和阅读量最高的主线。

## 1. 元数据与平台约定
- **对应 frontmatter**：`series: "区块链科普"`（可按公众号实际合集名同步调整），`categories: ["区块链"]`
- **公众号导出主题**：`cuteGreen`（萌绿，适合通俗科普长文阅读）
- **常用标签池**：`区块链`、`USDT`、`稳定币`、`钱包`、`转账安全`、`DeFi`、`RWA`、`智能合约`、`自托管`、`交易所`

## 2. 定位与读者边界
- **覆盖范围**：
  - **区块链底层基础**：共识算法、账户模型、UTXO、私钥/助记词/签名、地址生成与链上隐私；
  - **DeFi / RWA / 稳定币机制**：稳定币发行（mint/burn）、买卖价差、AMM 流动性池兑换、DeFi 与 RWA 原理；
  - **钱包与 USDT 高频实务（核心流量主线）**：交易所 vs 自托管钱包、冷热/MPC 钱包、USDT 网络选择、Gas 手续费、合约授权（approve）、冻结、假代币、地址投毒、转账未到账与恢复机制。
- **目标读者**：对区块链/加密货币有好奇或实际操作需求、但缺乏底层技术背景的普通读者与新手。
- **表达边界**：
  - **零术语门槛**：首次出现专业词（如 ERC-20、TRC-20、原生币、Gas、Approve、UTXO、流动性池）必须先用生活化类比讲清楚；
  - **严格合规与克制**：只讲技术机制、风险识别与常识科普；不给任何投资/交易建议，不喊单，不推荐具体交易所或钱包品牌；
  - 区分「示例数字」与「实时市场/平台规则」，涉及真实转账时固定提醒读者核对当时的平台规则、网络与收款信息。

## 3. 标题、结构与风格约定
- **标题策略（实战经验）**：
  - **字数约定**：默认控制在 **20 字以内**（贴图硬性不超过 20 字；普通文章也可能被转为贴图，仅在确实需要靠更长表达吸引点击时可破例超过）；
  - 面向大众传播时，**带「USDT」「钱包」「转账」等具体高频场景词 + 反直觉疑问句**的标题打开率明显更高（例如 *私钥明明在我手里，USDT 为什么还能被冻结？*、*USDT 够，手续费却不够？*）；
  - 讲偏底层的区块链基础概念时，也尽量用钱包/转账里的真实困惑做钩子，再把底层原理自然带出来。
- **正文结构**：
  - 开头：3 段内抛出现实困惑或反常识现象（不讲宏大叙事）；
  - 中段：跟着一笔真实交易或操作路径拆解「背后到底发生了什么」；
  - 结尾：给出 3 条以内普通人能直接对照执行的安全核对习惯，并附简洁风险提示。
- **配图规范**：流程示意图、角色关系图（用户 / 交易所 / 钱包 / 合约）优先直观易懂，图床路径遵循 `BlogImages` 规则。

## 4. 已发与已成稿篇目衔接表（41 篇）

| # | 文件 | 子脉络 | 标题 |
| --- | --- | --- | --- |
| 1 | `content/posts/raft.md` | 底层基础 | 分布式共识算法 Raft |
| 2 | `content/posts/block_account.md` | 底层基础 | 区块链账户模型入门笔记 |
| 3 | `content/posts/block_btc_utxo.md` | 底层基础 | 比特币钱包用久了会"变穷"？聊聊 UTXO 碎片化 |
| 4 | `content/posts/rwa-start.md` | DeFi / RWA / 稳定币 | 聊聊 RWA，它到底是什么？ |
| 5 | `content/posts/USDT_mint.md` | DeFi / RWA / 稳定币 | USDT / USDC 等稳定币的 mint 是怎么一回事？ |
| 6 | `content/posts/defi0.md` | DeFi / RWA / 稳定币 | 聊聊 DeFi，这个不需要银行的金融系统 |
| 7 | `content/posts/DeFi-RWA.md` | DeFi / RWA / 稳定币 | DeFi + RWA：链上金融的「发动机」与「燃油」 |
| 8 | `content/posts/stablecoin-buy-sell-price.md` | DeFi / RWA / 稳定币 | 稳定币不是一直值 1 美元吗，为什么买入和卖出价格不一样？ |
| 9 | `content/posts/wallet-swap-liquidity-pool.md` | DeFi / RWA / 稳定币 | 钱包里的“兑换”，到底是谁在跟我换币？ |
| 10 | `content/posts/hot-cold-wallet.md` | 钱包与 USDT 实务 | 聊聊热钱包和冷钱包：私钥到底安不安全？ |
| 11 | `content/posts/mpc-wallet.md` | 钱包与 USDT 实务 | MPC 钱包到底是什么？把私钥「拆开」就不怕丢了？ |
| 12 | `content/posts/exchange-vs-self-custody.md` | 钱包与 USDT 实务 | 交易所买到的币，和提到自己钱包里的币，究竟差在哪？ |
| 13 | `content/posts/usdt-network.md` | 钱包与 USDT 实务 | 都是 USDT，为什么不能随便选个网络转？ |
| 14 | `content/posts/usdt-gas.md` | 钱包与 USDT 实务 | USDT 够，手续费却不够？新手最懵的一次转账 |
| 15 | `content/posts/usdt-freeze.md` | 钱包与 USDT 实务 | 私钥明明在我手里，USDT 为什么还能被冻结？ |
| 16 | `content/posts/usdt-approve.md` | 钱包与 USDT 实务 | 只是点了个“授权”，为什么 USDT 就能被转走？ |
| 17 | `content/posts/usdt-fake-token.md` | 钱包与 USDT 实务 | 钱包里突然多了几千 USDT，真能转出去吗？ |
| 18 | `content/posts/usdt-address-poisoning.md` | 钱包与 USDT 实务 | 只是复制了历史记录里的地址，USDT 怎么就转给别人了？ |
| 19 | `content/posts/usdt-deposit-pending.md` | 钱包与 USDT 实务 | USDT 转账成功了，怎么还没到账？先别急着再转一次 |
| 20 | `content/posts/usdt-wallet-recovery.md` | 钱包与 USDT 实务 | 手机丢了，USDT 就没了？钱包里的钱到底存在哪？ |
| 21 | `content/posts/wallet-signature.md` | 钱包与 USDT 实务 | 钱包每次都让我“签名”，我到底签了什么？ |
| 22 | `content/posts/wallet-address-generation.md` | 钱包与 USDT 实务 | 钱包不用注册就能创建，别人不会和我生成同一个地址吗？ |
| 23 | `content/posts/wallet-address-privacy.md` | 钱包与 USDT 实务 | 知道你的钱包地址，就能查到你有多少钱吗？ |
| 24 | `content/posts/exchange-deposit-sweep-architecture.md` | 交易所内部机制 | 往交易所充了币，提现时为什么不是从我那个地址发出来的？ |
| 25 | `content/posts/hardware-wallet-signing-blind-signing.md` | 钱包与冷钱包进阶 | 硬件冷钱包号称「私钥永不触网」，它是怎么完成转账签名的？ |
| 26 | `content/posts/bitcoin-mining-pow-explained.md` | 挖矿、矿池与共识 | 比特币「挖矿」到底在算什么？自己买台矿机为什么几乎挖不到币？ |
| 27 | `content/posts/exchange-orderbook-vs-amm.md` | 交易所内部机制 | 在交易所挂单买卖，价格到底是谁定出来的？订单簿 vs 链上池子 |
| 28 | `content/posts/hd-wallet-derivation-path.md` | 钱包与冷钱包进阶 | 为什么同一组 12 个助记词，能同时管比特币、以太坊和波场几十条链？ |
| 29 | `content/posts/mining-pool-payout-mechanism.md` | 挖矿、矿池与共识 | 几万台矿机一起进矿池挖矿，怎么分钱才不怕有人「划水」或作弊？ |
| 30 | `content/posts/usdt-tron-multisig-scam.md` | USDT 防骗与安全 | 助记词没泄，USDT却转不出？小心多签 |
| 31 | `content/posts/usdt-wallet-theft-entry-points.md` | USDT 防骗与安全 | 没点陌生链接，USDT怎么一夜归零了？ |
| 32 | `content/posts/usdt-kyt-dirty-funds-risk.md` | USDT 防骗与安全 | 收了来路不明的USDT，为什么会被风控？ |
| 33 | `content/posts/usdt-fake-staking-mining-scam.md` | USDT 防骗与安全 | USDT放自己钱包生息？拆解链上假挖矿 |
| 34 | `content/posts/usdt-trc20-fee-energy-scam.md` | USDT 防骗与安全 | 转USDT手续费好几美元？租能量靠谱吗？ |
| 35 | `content/posts/usdt-watch-only-wallet-scam.md` | USDT 防骗与安全 | 钱包里真有几万USDT，为何转不出去？ |
| 36 | `content/posts/usdt-transfer-stuck-speedup-cancel.md` | USDT 转账避坑 | 转USDT一直卡在确认中，能取消吗？ |
| 37 | `content/posts/exchange-deposit-memo-tag.md` | USDT 转账避坑 | 充币漏填了备注Memo，币就找不回了吗？ |
| 38 | `content/posts/usdt-cross-chain-bridge-risks.md` | USDT 转账避坑 | 不同链的USDT互转，跨链桥安全吗？ |
| 39 | `content/posts/usdt-revoke-approval-guide.md` | USDT 防骗与安全 | 钱包授权太多不安全？怎么检查和取消？ |
| 40 | `content/posts/usdt-vs-usdc-safety-difference.md` | DeFi / RWA / 稳定币 | USDT和USDC都值1美元，有啥区别？ |
| 41 | `content/posts/usdt-wrong-address-recovery-truth.md` | USDT 防骗与安全 | USDT转错地址了，找客服能追回吗？ |

## 5. 后续补齐路线图

后续主线已调整为 **12 篇「USDT + 小白防骗/转账避坑」计划**（4 批 × 3 篇，全部严格 ≤20 字标题），完整清单见 `research/blockchain-roadmap.md`（此前按旧路线已发布的 6 篇亦归档在内）。
