# 区块链与 Web3 科普系列：后续补齐路线图（19 篇）

> 承接 `research/series/blockchain.md` 已发的 23 篇，补齐交易所内部机制、挖矿/矿池与出块共识、钱包与冷钱包深水区、跨链桥/Layer2/链上基建四大缺口。
> 定位保持「大众高频困惑切入 + 底层技术原理拆透」；严格遵守纯技术科普与风险识别红线，不涉及 C2C 出入金实操、不写合约/杠杆交易玩法、不推荐具体平台或钱包品牌。

## 板块 A：交易所内部机制与安全（5 篇）

| 编号 | 优先级 | 建议文件 | 建议标题 | 核心机制 | 衔接旧文 | 状态 |
| --- | --- | --- | --- | --- | --- | --- |
| A1 | P0 | `content/posts/exchange-deposit-sweep-architecture.md` | 往交易所充了币，提现时为什么不是从我那个地址发出来的？ | 热/温/冷钱包三层架构、充值地址分配与资金归集（Sweep）、内部数据库记账、站内互转零手续费原理 | `exchange-vs-self-custody.md` | 已发布（2026-12-02） |
| A2 | P0 | `content/posts/exchange-orderbook-vs-amm.md` | 在交易所挂单买卖，价格到底是谁定出来的？订单簿 vs 链上池子 | 撮合引擎、Order Book 买一卖一、Maker/Taker、市价单滑点与盘口深度，对比链上 AMM | `wallet-swap-liquidity-pool.md` | 已发布（2026-12-06） |
| A3 | P1 | `content/posts/exchange-deposit-memo-tag.md` | 转账只漏填了一个 Memo / Tag，币为什么就「掉进黑洞」了？ | 共享充值地址架构（XRP/TON 等）、Memo/Tag 自动入账分账原理、链上成功但平台无法归属的排查边界 | `usdt-deposit-pending.md` | 待写（第 4 批） |
| A4 | P1 | `content/posts/exchange-proof-of-reserves.md` | 交易所怎么证明没挪用用户的钱？聊聊「储备金证明（PoR）」和它的盲区 | Merkle Tree 资产自证、为何只看链上资产快照不够（负债隐匿、瞬时借币）、挤兑触发路径 | `exchange-vs-self-custody.md` | 待写（第 4 批） |
| A5 | P2 | `content/posts/onchain-kyt-risk-tracing.md` | 链上的钱都长一样，平台是怎么判断一笔 USDT「干不干净」的？ | 链上 KYT 追踪原理、地址标签库、多跳交易图谱与混币关联告警（纯技术科普） | `wallet-address-privacy.md` | 待写（第 5 批） |

## 板块 B：挖矿、矿池与出块共识（5 篇）

| 编号 | 优先级 | 建议文件 | 建议标题 | 核心机制 | 衔接旧文 | 状态 |
| --- | --- | --- | --- | --- | --- | --- |
| B1 | P0 | `content/posts/bitcoin-mining-pow-explained.md` | 比特币「挖矿」到底在算什么？自己买台矿机为什么几乎挖不到币？ | PoW 工作量证明、SHA-256 哈希猜数（Nonce）、2016 区块难度调节、出块奖励与减半、单机算力概率直觉 | `block_account.md` | 已发布（2026-12-02） |
| B2 | P0 | `content/posts/mining-pool-payout-mechanism.md` | 几万台矿机一起进矿池挖矿，怎么分钱才不怕有人「划水」或作弊？ | 矿池架构、低难度 Share 工作量证明、PPS/PPLNS/FPPS 分账差异、算力集中与 51% 攻击边界 | 紧接 B1 | 已发布（2026-12-06） |
| B3 | P1 | `content/posts/mempool-speedup-cancel-tx.md` | 链上转账一直卡在「确认中」，点「加速」或「取消」背后发生了什么？ | Mempool 排队、交易 Nonce 阻塞、Gas 竞价（EIP-1559）、同 Nonce 更高 Gas 覆写（RBF） | `usdt-gas.md` | 待写（第 3 批） |
| B4 | P1 | `content/posts/pow-vs-pos-staking.md` | 以太坊为什么不再「挖矿」了？PoW 和 PoS 质押（Staking）差在哪？ | 算力竞争 vs 权益质押、验证者出块与投票、质押收益来源、罚没（Slashing）与退出队列 | 紧接 B1/B2 | 待写（第 3 批） |
| B5 | P2 | `content/posts/block-confirmations-fork-reorg.md` | 为什么往交易所充币，非要等 6 个或 12 个「区块确认」才入账？ | 确认数含义、分叉（Fork）、孤块与链重组（Reorg）、双花成本、软硬分叉区别 | `usdt-deposit-pending.md` | 待写（第 5 批） |

## 板块 C：钱包与冷钱包深水区（4 篇）

| 编号 | 优先级 | 建议文件 | 建议标题 | 核心机制 | 衔接旧文 | 状态 |
| --- | --- | --- | --- | --- | --- | --- |
| C1 | P0 | `content/posts/hardware-wallet-signing-blind-signing.md` | 硬件冷钱包号称「私钥永不触网」，它是怎么完成转账签名的？ | 安全芯片（SE）物理隔离、离线签名流程（USB/蓝牙/二维码气隙传输）、盲签（Blind Signing）与供应链风险 | `hot-cold-wallet.md`、`wallet-signature.md` | 已发布（2026-12-02） |
| C2 | P0 | `content/posts/hd-wallet-derivation-path.md` | 为什么同一组 12 个助记词，能同时管比特币、以太坊和波场几十条链？ | HD 分层确定性钱包（BIP-39/32/44）、派生路径与多链地址格式、选错派生路径导致恢复余额为 0 | `usdt-wallet-recovery.md` | 已发布（2026-12-06） |
| C3 | P1 | `content/posts/multisig-mpc-aa-wallet.md` | 多签钱包、MPC 钱包、无助记词钱包：不想背 12 个单词，哪种更靠谱？ | 链上多签（M-of-N）vs 链下 MPC vs 账户抽象（AA / ERC-4337）、Passkey/社交恢复与 Gas 代付 | `mpc-wallet.md` | 待写（第 4 批） |
| C4 | P2 | `content/posts/seed-phrase-backup-passphrase.md` | 助记词抄纸上、截屏存网盘，还是加「第 25 个词」？5 种常见备份翻车方式 | Passphrase（隐藏钱包/诱饵钱包）、OCR 截屏窃取/剪贴板木马/假钱包包、物理容灾权衡 | `usdt-wallet-recovery.md` | 待写（第 5 批） |

## 板块 D：跨链桥、Layer2、节点基建与链上防坑（5 篇）

| 编号 | 优先级 | 建议文件 | 建议标题 | 核心机制 | 衔接旧文 | 状态 |
| --- | --- | --- | --- | --- | --- | --- |
| D1 | P0 | `content/posts/cross-chain-bridge-risks.md` | 跨链桥到底怎么把 A 链的币「搬」到 B 链？为什么总成黑客提款机？ | 币没真正「穿墙」：锁定+铸造 vs 流动性池互换、验证人多签与合约单点风险 | `usdt-network.md` | 待写（第 3 批） |
| D2 | P1 | `content/posts/mev-sandwich-attack.md` | 在链上换币莫名少拿了一截：什么是专门盯着你滑点的「MEV 夹子」？ | 公开 Mempool 暴露意图、三明治攻击（抢跑+尾随）、滑点设置与防夹私有 RPC | `wallet-swap-liquidity-pool.md` | 待写（第 4 批） |
| D3 | P1 | `content/posts/ethereum-layer2-rollup.md` | 同样是以太坊生态，Arbitrum / Base 这些 Layer2 为什么又快又便宜？ | L1 拥堵根源、Rollup 打包压缩、Optimistic Rollup 7 天挑战期 vs ZK Rollup 零知识证明 | `usdt-gas.md` | 待写（第 4 批） |
| D4 | P2 | `content/posts/wallet-rpc-full-light-node.md` | 手机钱包才几十兆，怎么知道全网账本里我有多少钱？ | 全节点/轻节点/归档节点分工、RPC 节点角色、切换 RPC 刷出余额与恶意 RPC 展示篡改 | `wallet-address-privacy.md` | 待写（第 5 批） |
| D5 | P2 | `content/posts/smart-contract-proxy-upgrade-risk.md` | 智能合约号称「上链不可篡改」，为什么项目方还能改规则甚至跑路？ | 代理合约（Proxy）可升级模式、Owner 权限（增发/暂停/黑名单）、如何判断权限是否放弃 | `usdt-freeze.md` | 待写（第 5 批） |

## 推荐发布节拍（「2 篇高频实务 + 1 篇底层硬核」穿插）

- **第 1 批（P0 开局）**：A1（交易所归集） → C1（硬件冷钱包与盲签） → B1（比特币挖矿）
- **第 2 批（P0 补齐）**：A2（订单簿 vs AMM） → C2（HD 多链派生） → B2（矿池分账）
- **第 3 批（P0/P1 衔接）**：D1（跨链桥） → B3（交易加速/取消） → B4（PoW vs PoS 质押）
- **第 4 批（P1 深化）**：A3（Memo/Tag） → D2（MEV 夹子） → A4（储备金 PoR） → C3（多签/MPC/AA） → D3（Layer2）
- **第 5 批（P2 收官）**：C4（助记词备份与第 25 词） → B5（确认数与分叉） → A5（链上 KYT） → D4（RPC 与节点） → D5（合约可升级后门）
