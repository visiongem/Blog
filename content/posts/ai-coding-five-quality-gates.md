---
title: "AI 写代码越快，越要靠这 5 道不依赖 AI 的防线"
date: 2026-12-30T23:00:00+08:00
draft: false
series: "AI学习笔记"
categories: ["AI"]
tags: ["AI", "代码审查", "Agent", "软件工程", "测试", "Android", "Kotlin"]
---

用 Claude Code、Cursor 或 Codex 写完一个功能后，顺手跑一次 `/code review`（或 `/review`）已经成了常见习惯。模型扫完 diff，给出几条命名或可读性建议，改完合并，流程看着很顺。

但真到了打包发版，Debug 正常的包切到 Release 可能直接闪退，或者新加的逻辑把旧功能的边界条件改坏了。

最近看到一句很中肯的工程建议：**别只依赖 `/code review`，把 Lint 规则、静态分析、单元测试、端到端测试、冒烟测试做好，这些在 AI 时代比以前更重要。**

这 5 样全不是 AI 时代的新发明。Lint 最早可以追溯到 1978 年贝尔实验室为 C 语言写的 `lint` 工具，静态分析、单元测试、端到端测试和冒烟测试也都是存在了几十年的传统软件工程实践。过去写代码速度有限，人还能靠肉眼审查扛住一部分问题；现在 AI 几分钟就能改完几个文件，这些不依赖模型概率判断的传统防线，反而从可选项变成了必选项。

前面在 [AI 写代码越来越快，代码审查为什么成了瓶颈？]({{< relref "review.md" >}}) 里讨论过，代码产出速度提高后，人工逐行看 PR 很难跟上，需要把精力转向自动化验证。那篇没有展开具体的验证手段。这篇作为总览，把这 5 道传统防线的边界、在 Android/Kotlin 与常见 Web 项目里的对应工具，以及不同规模项目的落地顺序一次理清。

![AI 写代码越快，越要靠这 5 道不依赖 AI 的防线封面图](https://cdn.jsdelivr.net/gh/visiongem/BlogImages@master/posts/2026/12/ai-coding-five-quality-gates/cover.jpg)

## 一、为什么 `/code review` 兜不住底？

`/code review` 有价值，但它建立在大模型概率推理之上，有三类问题天生拦不住：

1. **输出具有随机性**。同一份 diff 连续审查两次，模型可能第一次提示空值风险，第二次直接放行。当一次改动横跨七八个文件时，模型也容易遗漏远处调用方的隐含约定。
2. **只读文本，不执行代码**。接口字段少写一个下划线、Android 开启 R8 缩减与混淆后把反射用到的字段改名或裁掉、或者生产环境漏配环境变量，单看 diff 很难发现，必须经过编译和实际运行才会暴露。
3. **同源盲区**。AI 刚写完的代码再让 AI 审，两者常常共享同一套隐含假设。只要代码结构工整、注释齐全，审查时很容易顺着同样的思路漏过去。

Lint、静态分析和自动化测试提供的是**确定性检查**：规则与断言固化在代码仓库里，触发条件明确，同一个错误跑一百次就会拦一百次。

在 Coding Agent 工作流里，这些工具还承担着另一项作用：**给模型提供可执行的报错反馈**。过去 `./gradlew lint` 或单元测试失败，需要开发者逐行读日志、定位、手改；现在可以让 Agent 自己跑命令，依据编译器、静态分析器或测试框架返回的精确堆栈持续修复，直到全部通过。验证命令报错越明确，Agent 自行定位和修复的成功率越高。

## 二、5 道防线的执行阶段与分工

按「是否运行代码」和「触发时机」排列，这 5 道检查与代码审查一起，构成代码从编写到上线的完整验证链：

![AI 编程的质量验证流水线示意图：从 AI 写代码依次经过 Lint、静态分析、单元测试、端到端测试，再到合并前代码审查与打包发版冒烟测试](https://cdn.jsdelivr.net/gh/visiongem/BlogImages@master/posts/2026/12/ai-coding-five-quality-gates/five-quality-gates-pipeline.png)

| 防线 | 是否运行代码 | 常见执行时机 | 重点拦截的错误类型 | 代表工具（Android / Kotlin 与通用栈） |
| :--- | :---: | :--- | :--- | :--- |
| **Lint 规则** | 不运行 | 保存时 / 提交前 | 代码格式漂移、多余导入、违背项目或平台约定 | ktlint、Spotless、Android Lint、ESLint、Ruff |
| **静态分析** | 不运行 | 编译时 / PR 检查 | 类型错配、空值风险、宽泛捕获异常、高复杂度、安全漏洞 | Kotlin 编译器、detekt、`tsc`、SonarQube、Semgrep |
| **单元测试** | 运行 | 修改逻辑后 / CI | 算法边界错误、状态流转异常、回归破坏旧逻辑 | JUnit、`kotlinx-coroutines-test`、Vitest、pytest |
| **端到端测试（E2E）** | 运行 | 合并前 / 提测前 | 前后端字段不匹配、真实 UI 遮挡、鉴权或数据链路断层 | UI Automator、Maestro、Compose UI Test、Playwright |
| **冒烟测试** | 运行 | 打包后 / 部署后 | R8 混淆冷启动崩溃、构建配置遗漏、服务不可用、首页 500 | Release 包冷启动脚本、`/health` 探活、核心链路子集 |

越靠前的检查耗时越短（毫秒到数十秒）、定位越精确；越靠后的检查越贴近真实运行环境，但执行慢、维护成本高。

## 三、不运行代码的两道关：Lint 规则与静态分析

这两层都不需要启动应用或部署环境，直接分析源码、资源文件或字节码，成本最低、反馈最快。

### 1. Lint 规则：把项目约定写成机器硬约束

Lint 通过扫描源码文本或抽象语法树（AST），检查代码格式、常见语法陷阱和项目规范。

只靠提示词约束代码规范很难稳定生效。前面刚要求过不要留未使用的 import、XML 文案统一放进 `strings.xml`，换一个会话或上下文变长后，模型还是会忘。把这些约束放进 Lint 配置，提交或构建时由工具自动拦截，可以省去大量重复提示和人工挑刺。

在 Android / Kotlin 项目里，最常用的是这两类工具：

- **ktlint / Spotless**：统一缩进、换行、导入排序和尾随逗号。AI 修改局部逻辑时常顺带改动周边空白或导入顺序，导致 PR diff 充满噪音。接入 `ktlint-gradle` 插件后可以跑 `./gradlew ktlintCheck` 与 `./gradlew ktlintFormat`（接入 Spotless 则用 `./gradlew spotlessCheck` / `./gradlew spotlessApply`），把格式问题挡在提交前。
- **Android Lint（`./gradlew lintDebug` 或 `./gradlew lint`）**：聚焦 Android 平台规范与兼容性，例如在低版本 `minSdk` 代码里调用高版本 API 且未做版本判断（`NewApi`）、在 XML 布局里硬编码文本（`HardcodedText`）、打包了未引用的资源文件（`UnusedResources`），或将 `Activity` / `View` 等生命周期受限的 `Context` 存入静态字段引发内存泄漏（`StaticFieldLeak`）。

Web 和 Python 项目里，承担同等职责的通常是 ESLint 和 Ruff。

### 2. 静态分析：顺着类型、控制流与数据流查隐患

静态分析同样不运行程序，但分析深度高于格式检查。它会借助类型系统、控制流图与数据流分析，在编译或审查阶段提前暴露潜在故障和安全问题。

两者在具体工具里确有重叠（比如 Android Lint 本身就包含大量静态分析检查）。日常分工一般这样划界：偏**代码风格与单点写法约定**的称作 Lint；偏**类型推导、复杂度控制、异常处理缺陷、并发与安全漏洞扫描（SAST）**的称作静态分析。

以 Kotlin 协程里一个高发问题为例：为了让接口调用不抛出未捕获异常，AI 经常在 `suspend` 函数里写一个宽泛的 `catch (e: Exception)`：

```kotlin
suspend fun syncProfile(): Result<Unit> {
    return try {
        api.uploadProfile()
        Result.success(Unit)
    } catch (e: Exception) {
        // 隐患：CancellationException 也是 Exception 子类，
        // 这样写会拦截协程取消信号，破坏结构化并发
        Result.failure(e)
    }
}
```

在 `kotlinx.coroutines` 中，`CancellationException` 继承自 `Exception`。直接吞掉它会导致取消信号无法沿协程树正常传播，页面销毁后循环或后续挂起步骤仍可能继续执行。稳妥写法是只捕获明确预期的异常（如 `IOException`），或者在捕获 `Exception` 前显式放行 `catch (e: CancellationException) { throw e }`（也可调用 `coroutineContext.ensureActive()`）。

`/code review` 扫过上面那段代码时，很容易把它当成正常的错误兜底。而配置了 **detekt** 的 Kotlin 项目，只要启用 `TooGenericExceptionCaught` 规则，每次构建都会稳定标红宽泛捕获 `Exception` 的代码块；如果代码中出现捕获后既不重新抛出也不继续传递的异常（如空 `catch` 块），`SwallowedException` 规则也会直接报错。

此外，Kotlin 编译器自带的空安全检查与 `sealed class` 的 `when` 穷尽检查、TypeScript 的 `tsc --noEmit`，以及侧重安全审计的 Semgrep、CodeQL、SonarQube，都属于静态分析层。

## 四、运行代码的两道关：单元测试与端到端测试

通过编译与静态分析，只代表代码结构合法、未踩已知规则红线；业务逻辑是否正确，仍必须运行代码验证。

### 3. 单元测试：隔离外部依赖，验证逻辑与边界

单元测试把程序里最小的可测单元（纯函数、`UseCase`、状态机或 `ViewModel` 的状态归约逻辑）拆出来单独执行，网络、数据库、系统时钟等外部依赖通过 Fake 或 Mock 替换，确保每次运行结果一致、不依赖外部环境。

在 AI 辅助开发场景里，单元测试有两个直接作用：一是**防止回归**，避免 AI 实现新需求时把已有逻辑改坏；二是**提供秒级反馈**。Android 里的纯 Kotlin 单元测试直接运行在本地 JVM 上（`./gradlew testDebugUnitTest`），无需启动模拟器，几秒即可跑完。

比如一个订单满减计算函数，规则是「满 100 元减 20 元，实付金额不能小于 0，优惠券过期则不生效」。改完代码后跑一遍边界断言，才能确认实现没有偏离业务规则：

```kotlin
class DiscountCalculatorTest {

    @Test
    fun `expired coupon keeps original price`() {
        val result = calculatePayable(
            orderAmountCents = 120_00, // 单位：分（120.00 元）
            couponDiscountCents = 20_00,
            isCouponExpired = true,
        )
        assertEquals(120_00, result)
    }

    @Test
    fun `payable amount never drops below zero`() {
        val result = calculatePayable(
            orderAmountCents = 10_00,
            couponDiscountCents = 50_00,
            isCouponExpired = false,
        )
        assertEquals(0, result)
    }
}
```

对于依赖协程和 `StateFlow` 的 `ViewModel`，配合 `kotlinx-coroutines-test`（`runTest`）和 Turbine 同样可以在本地 JVM 快速验证状态流转。

用 AI 写单测时要警惕一个常见问题：**不要把实现代码和测试代码一起交给 AI 生成后直接放行。** 模型习惯贴着自己刚写的实现补测试，容易出现「把错误逻辑当成预期结果去断言」，甚至把被测核心逻辑本身 Mock 掉，导致测试全绿但毫无保护力。边界清单（空集合、零值、溢出、超时重试、重复点击）应由开发者先定清楚，再让 AI 补全测试代码。

*(在单元测试和端到端测试之间，通常还有一层**集成测试**，用于验证相邻模块拼接后的真实协作，例如使用 Room 内存数据库验证 DAO 查询语句，或使用 OkHttp `MockWebServer` 验证 Retrofit 与序列化器能否正确解析真实响应报文。)*

### 4. 端到端测试（E2E）：按真实用户路径验证整条链路

端到端测试将真实界面、网络层、后端服务与数据存储串在一起，模拟真实用户走完完整操作流程：启动应用或打开页面 → 登录 → 提交订单 → 验证结果落库并正确展示。

AI 编写单个模块通常比较工整，但故障往往出在模块接缝处：
- 后端返回字段是 `user_name`，Android 数据类写成了 `userName` 却漏加 `kotlinx.serialization` 的 `@SerialName`（或 Gson 的 `@SerializedName`）；
- Compose 页面里的提交按钮被软键盘或底部弹窗遮挡，真机上无法点击；
- Web 端真实浏览器里的跨域头或 Cookie 鉴权配置不匹配。

单元测试因为替换了外部依赖，会漏掉这类系统级拼接错误，需要 E2E 来验证。

在 Android 生态里，可以通过 **UI Automator**、**Espresso** 或 **Compose UI Testing** 在模拟器或真机上执行真机测试（`./gradlew connectedDebugAndroidTest`；其中 Compose UI Testing 与 Espresso 也常用于搭配 Fake 仓库测单页交互，完整 E2E 则连真实测试环境）；如果希望降低原生脚本维护门槛，很多团队会用 **Maestro**，通过简洁的 YAML 流程文件驱动移动端全链路。Web 端则以 **Playwright** 和 Cypress 最为常见。

E2E 的短板在于执行慢、依赖测试环境稳定性，文案改动或网络抖动都容易引发偶发失败（Flaky）。不要给每个次要弹窗都写 E2E，把覆盖范围收敛在最核心的 3 到 5 条主链路（登录、核心创建或下单、支付、数据保存）即可。

## 五、发版前后的快速验活：冒烟测试

「冒烟测试（Smoke Test）」源于硬件工程：电路板焊好后，先通电观察会不会冒烟短路，确认基础状态正常再测各项精密指标。

在软件工程里，冒烟测试按**时机与目的**划分，指从现有测试或探活脚本里挑出最核心的一小撮检查，在构建产出或部署完成后立即执行，只回答一个问题：**这个新包或新版本，能不能正常启动并跑通最基本的路径？**

它和 E2E 的分工很明确：
- **E2E 追求主业务链路的完整覆盖**，运行时间往往在几分钟到半小时，适合放在 PR 合并前或定时流水线中；
- **冒烟测试追求快和即时止损**，通常在 30 秒到 2 分钟内结束。只要冒烟失败，直接阻断后续全量测试或灰度放量，避免把已经瘫痪的版本推给用户。

Android 开发里有一个高频翻车场景：**Debug 包通过了所有开发自测，但开启 R8 缩减与混淆（`isMinifyEnabled = true`）打出的签名 Release APK/AAB，装到手机上一冷启动就崩溃**（典型原因是反射解析或序列化类缺少 ProGuard/R8 keep 规则）。每次发版前，将最终签名的 Release 包安装到真机或模拟器上，自动执行冷启动、加载首页、触发一次核心接口请求，就能把这类构建期问题拦在发版前。

后端与 Web 服务同理：发布完成后自动请求 `/health` 探活、校验首页 HTTP 200 且无白屏控制台报错、验证一次登录或核心读取接口。AI 提高发版频率后，花 1 分钟跑完冒烟测试，能省去大量线上紧急回滚的成本。

## 六、不同规模项目的落地顺序

不同规模的项目不需要一步把 5 道关全配齐。按阶段逐步加码，维护成本才控得住：

1. **起步期 / 个人项目（半天可配齐）**
   先开启**编译器严格检查 + Lint（如 ktlint + Android Lint，或 ESLint + `tsc`）**，再准备一条**最小冒烟检查**（Release 打包后验证冷启动与核心页面可打开）。把这些命令写进项目规则文件（如 `CLAUDE.md` 或 `AGENTS.md`，写法可参考 [CLAUDE.md 应该写什么？]({{< relref "claude1.md" >}})），要求 Agent 每次改完代码先自行跑通再汇报。
2. **有真实用户 / 涉及资金与核心数据**
   针对计费、权限、状态流转、数据转换等核心逻辑补齐**单元测试**，并将 Lint、静态分析与单测接入 GitHub Actions，每次提交自动执行。
3. **高频迭代 / 多人协作**
   为最关键的 3 到 5 条用户路径补上 **E2E 测试**，并在发版流程末尾固定挂接 **Release 冒烟测试**。

排优先级的依据很简单：错误发现得越早，定位和修复成本越低。编译期与 Lint 几秒内能拦住的问题，不该拖到运行期测试去碰运气；本地单元测试能覆盖的逻辑分支，也没必要全部压给缓慢的 E2E。

## 七、把 `/code review` 放回正确的位置

这 5 道防线不会取代 `/code review`，而是把整条验证流水线的顺序摆正：

- **合并前**：先由 Lint、静态分析、单元测试和核心 E2E 拦住确定性错误，全部通过后再进入 `/code review` 和人工审查；
- **打包或部署后**：再由冒烟测试验活最终产物（例如开启 R8 混淆的 Release 包或线上服务），确认基础链路可用。

当格式、空安全、已知代码异味、边界计算和主链路拼接已经被前置检查验证过一遍后，`/code review` 和开发者的精力就能从琐碎纠错里抽离出来，集中看机器难以用硬规则界定的部分：模块边界划分是否合理、实现是否符合真实业务意图、权限与数据隐私是否存在设计漏洞、代码结构是否便于后续维护。

先把这 5 道确定性检查按阶段配齐，再让 `/code review` 在合并前补位，AI 提速带来的返工和线上事故才会真正降下来。

## 参考资料

1. Android Lint 官方文档：https://developer.android.com/studio/write/lint
2. detekt（Kotlin 静态代码分析工具）：https://detekt.dev/
3. ktlint（Kotlin 代码风格检查工具）：https://pinterest.github.io/ktlint/
4. Kotlin 协程取消与异常官方文档：https://kotlinlang.org/docs/cancellation-and-timeouts.html
5. Android 应用测试基础官方指南：https://developer.android.com/training/testing/fundamentals
6. Playwright 端到端测试文档：https://playwright.dev/
