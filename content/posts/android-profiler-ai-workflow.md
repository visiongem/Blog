---
title: "Android 卡顿排查：把Trace交给AI分析"
date: 2026-12-28T21:00:00+08:00
draft: false
categories: ["Android"]
tags: ["Android", "性能优化", "Profiler", "Android CLI", "AI", "Agent", "Skill"]
---

很多 Android 开发者做性能优化时，最怕打开 Android Studio 的 Profiler。

点完一次 System Trace 录制，屏幕上立刻铺满几十条线程轨道、密密麻麻的 CPU 切片和帧渲染时间轴。你明明知道「点开这个弹窗时画面卡了半秒」，但要顺着满屏色块定位到具体是哪一行 Kotlin 代码拖慢了主线程，既费眼睛又吃经验。

这件事现在有了更省力的做法：人只负责把卡顿操作准确录下来，把导出的 Trace 文件交给 AI Coding Agent。只要提前装上 Google 官方的 **`android-profiler` Skill**，AI 就能自动解析 Perfetto 底层数据，再去翻你当前项目的源码，直接输出一份带耗时数据、问题代码行和修复建议的 Markdown 报告。

![Android 卡顿排查：把 Trace 交给 AI 分析封面图](https://cdn.jsdelivr.net/gh/visiongem/BlogImages@master/posts/2026/12/android-profiler-ai-workflow/cover.jpg)

这篇文章结合一段海外开发者的演示教程，并对照 Android 官方文档和本地 `android` CLI 逐条核对命令与边界条件，整理出一份按顺序照做就能跑通的实操指南。

## 先看全景：4 步跑通整套排查流程

动手前先把整条链路看明白，总共只有 4 步，前后顺序不要颠倒：

1. **装工具与技能**：一次装好 Android CLI 和官方 `android-profiler` Skill；
2. **低开销运行 App**：切到 `Release + Profileable` 模式跑起来，避开 Debug 包自带的调试噪音；
3. **录并导出 Trace**：只录你怀疑卡顿的那几秒操作，导出本地 Trace 文件；
4. **交给 AI 出报告**：把文件路径发给本地 Coding Agent，让它对照源码定位根因并给出改法。

![Android 卡顿 AI 排查 4 步实操工作流](https://cdn.jsdelivr.net/gh/visiongem/BlogImages@master/posts/2026/12/android-profiler-ai-workflow/workflow-steps.png)

下面按这 4 步逐一展开，每一步都只留真正需要敲的命令和需要点的按钮。

---

## 第一步：装好 Android CLI 和 `android-profiler` 技能

先把命令行环境一次性配齐，免得后面在终端和 Android Studio 之间来回切。

### 1. 什么是 Android CLI？它和 `adb` 有什么区别？

以前我们用 `adb` 主要是连手机、装包、看日志；Google 推出的 **Android CLI**（`android` 命令）面向的是更完整的本地开发和 AI Agent 自动化链路。除了管理设备和安装应用，它还能：

- 自动配好 Android SDK、用模板建项目、构建并运行 App；
- 管理模拟器、截取设备屏幕和 UI 布局树；
- 直接在本地把 Jetpack Compose 预览渲染成图片；
- 连接正在运行的 Android Studio 做代码语义分析和依赖版本查询；
- 通过 `android profiler` 直接采集 System Trace、Heap Dump 或排查内存泄漏；
- 分析 APK / App Bundle 体积、R8 规则，以及排查 Crashlytics 线上崩溃与 ANR；
- 检索官方 Android Knowledge Base 文档，并安装官方维护的各类 **Android Skills**。

### 2. 安装 Android CLI

**macOS（推荐 Homebrew，两条命令完成）**：

```bash
brew tap android/tap
brew install android-cli
```

如果你用 Windows，可以直接去官方下载页拿 `android.exe`，或者用官方提供的 `curl.exe` 脚本、`winget` 安装；Linux 和 macOS 也可以直接用官方 `curl` 脚本安装。

装完后顺手执行初始化和更新，确认本地 CLI 处在最新版本：

```bash
android init
android update
```

### 3. 安装官方 `android-profiler` Skill

很多人直接把原始 Trace 文件扔给通用大模型，结果 AI 压根不知道该怎么解包分析，只能给几句「避免主线程耗时操作」之类的套话。

装上 **`android-profiler` Skill** 以后情况就完全不同了。Skill 相当于写给 AI Agent 的专业操作手册，教会它怎么拆解 Perfetto Trace、怎么跑 PerfettoSQL 查线程调度和帧生命周期，以及怎么顺着调用栈排查 UI 卡顿、掉帧、冷启动慢、ANR、Binder 阻塞或内存压力。

> 核实提醒：原演示视频的自动语音字幕把技能名识别成了 `android/profiler`，实际通过本地命令验证，官方准确的 Skill ID 是 **`android-profiler`**。

在终端执行以下命令即可安装：

```bash
# 先搜索确认技能存在
android skills find profiler

# 安装到本机已检测到的 AI Coding Agent（如 Codex、Claude Code、Gemini CLI 等）
android skills add android-profiler

# 如果你只想装在当前项目里，可以加上 --project=.
android skills add android-profiler --project=.
```

---

## 第二步：改用低开销 Release 包运行 App

这一步最容易踩坑。很多同学查卡顿习惯直接拿平时开发的 Debug 包跑 Profiler，其实这样做出来的数据很容易失真。

Debug 包带着完整的调试支持和运行时插桩，本身就会明显拖慢代码执行速度。拿 Debug 包录卡顿，很可能把原本线上根本不卡的地方测成「严重卡顿」，让你白忙一场。

查卡顿、掉帧、启动耗时，官方推荐用 **Release + Profileable（低开销可分析模式）**。它基于 Release 构建，运行速度贴近用户手机上的真实发版包，同时保留 Profiler 采集系统活动所需的权限。

两种模式的适用边界看这张对照图就能记牢：

![录 Trace 怎么选：Profileable 与 Debuggable 对照](https://cdn.jsdelivr.net/gh/visiongem/BlogImages@master/posts/2026/12/android-profiler-ai-workflow/profileable-vs-debuggable.png)

### 具体配置步骤（3 分钟搞定）

官方要求测试设备系统为 **Android 10（API 29）及以上**，项目使用 **AGP 7.3+**。具体按下面 4 步做：

**1. 给 Release 配上本地临时签名**

如果你本地还没配正式发布密钥，只是为了跑性能分析，可以先在模块级 `build.gradle.kts`（Groovy 为 `build.gradle`）里让 `release` 临时借用 `debug` 签名：

```kotlin
// app/build.gradle.kts
android {
    buildTypes {
        release {
            signingConfig = signingConfigs.getByName("debug")
        }
    }
}
```

> 注意：分析完记得还原，不要把 `signingConfigs.debug` 提交到正式发版分支。

**2. 确认 Manifest 支持 Profileable**

使用 Android Studio 的低开销分析入口时，IDE 会协助构建 Profileable 应用；如果你手动打 Release 包，请确认 `AndroidManifest.xml` 的 `<application>` 标签内包含这一行：

```xml
<profileable android:shell="true" />
```

**3. 切换构建变体并同步**

在 Android Studio 顶部菜单点击 **Build > Select Build Variant**，把应用模块切换到 `release`，等 Gradle 同步完成。

**4. 以低开销模式启动应用**

在顶部运行配置旁点开更多操作（More actions），选择 **Profile 'app' with low overhead**。等待 App 启动到真机或模拟器上，底部 **Profiler** 面板会自动打开。

> 什么时候必须换回 Debug 包？只有当你要抓取 **Heap Dump（堆转储）**、排查 **Java / Kotlin 内存分配（Allocations）**，或者需要查看 **Interaction 交互时间轴**（API 26+）时，才需要切回 **Profile 'app' with complete data**。

---

## 第三步：录制并导出卡顿期间的 System Trace

App 以低开销模式跑起来后，就可以开始抓现场了。按顺序点 5 下：

1. 打开 Android Studio 底部的 **Profiler** 面板，进入 **Home** 标签页；
2. 在进程列表里选中你的应用（确认状态显示为 `profileable`，说明低开销模式已生效）；
3. 在任务区选中 **System Trace**（捕获系统活动）；
4. 如果要查页面交互卡顿，保持默认「从当前运行状态附加」即可；如果要查冷启动慢，再把下拉框改成「从启动时开始」；
5. 点击 **Start profiler task**，立刻去手机上复现卡顿操作，复现完马上点击停止录制。

### 顺手看一眼图表，然后直接导出

录完之后，Android Studio 会先解析并展示时间线。你可以在界面里看到 CPU 占用曲线出现明显的绿色尖峰。如果想先粗略看一眼，官方支持的快捷操作是：

- 放大 / 缩小时间轴：按 `W` / `S`，或者按住 **`Ctrl`（macOS 为 `Command`）+ 鼠标滚轮**；
- 左右平移时间轴：按 `A` / `D`，或者按住 `Space` 拖动鼠标。

在原视频的演示案例里，作者为了测试 AI 的定位准度，故意在点击「货币选择弹窗」的逻辑里埋了一段约 700 到 750 毫秒的主线程阻塞循环。放大时间轴虽然能看到 `onTouch` 卡了约 750ms，但换成动辄几十个模块的真实业务项目，光靠肉眼从调用栈里顺藤摸瓜非常耗神。

所以这里不需要自己硬啃，直接把数据导出给 AI：

1. 切到 Profiler 面板的 **Past Recordings（历史录制）** 标签页；
2. 选中刚录好的那条记录，点击 **Export recording**；
3. 保存到本地文件夹，比如命名成 `app_issue.trace`（API 28+ 导出的底层为 Perfetto 格式数据）。

### 命令行进阶：不打开 Android Studio 也能直接录

如果你平时习惯全流程待在终端里，新版 Android CLI 也自带了 `android profiler systemtrace` 命令，直接敲两条命令就能完成录制并拉取 Perfetto 文件：

```bash
# 开始录制指定包名的系统轨迹
android profiler systemtrace start --package=com.example.app --output=trace.perfetto-trace

# 在手机上复现卡顿后，停止录制并拉回本地文件
android profiler systemtrace stop
```

如果中途会话异常卡住，可以执行 `android profiler session terminate` 强制结束并恢复设备状态。

---

## 第四步：把 Trace 路径交给 AI，拿到源码级排查报告

现在回到你的 Android 项目根目录，打开你平时在用的、支持 Skill 的 AI Coding Agent（原视频演示用的是 Codex，Claude Code、Gemini CLI、Cursor 等同理）。

把刚导出的 Trace 文件完整路径复制出来，套用下面这段提示词直接发给它：

```text
我刚用 Release Profileable 模式录了一份 Android System Trace，记录了点击「货币选择按钮」时页面明显卡顿的问题。
请帮我分析这份 Trace，并结合当前项目的源码完成以下 4 件事：
1. 找出卡顿最严重的时间段和具体耗时（主线程阻塞、掉帧或渲染延迟）；
2. 定位到项目里导致卡顿的具体源码文件和函数；
3. 给出安全、可落地的修改方案；
4. 在当前目录生成一份 Markdown 格式的排查报告，用初级 Android 开发者也能看懂的语言写清楚原因和改法。

Trace 文件路径：/你的完整路径/app_issue.trace
```

### AI 实际会怎么干活？

从演示过程和 `android-profiler` 技能本身的能力来看，整个排查有两个很省心的特点：

1. **不用在提示词里显式点名 Skill**
   只要第一步装好了 `android-profiler`，AI 看到你在让它分析 Android Trace 文件，会自动加载这份官方技能指引，按规范去解析线程切片、帧耗时和调度延迟，不会瞎猜。
2. **能把底层轨迹和你的项目源码拼在一起**
   在视频那个演示项目里，AI 先从 Trace 里精准抓出了打开货币选择器时出现的三次约 750ms 主线程冻结，随后自动检索项目代码，直接指出了主界面里那个故意让主线程空转的循环，顺带还核查了每次卡顿结束后的几帧渲染情况，最后输出了一篇结构清楚的 `.md` 报告。

换句话说，过去你需要「看懂 Perfetto 图表 → 找卡顿时间戳 → 顺着调用栈反推代码 → 翻源码找上下文」四个步骤，现在全部压缩成了一次问答。

---

## 搬进真实业务项目前，避开这 3 个坑

演示 Demo 里只有一个孤立的 750ms 死循环，AI 一眼就能命中。等你把这套工作流真正用到公司或个人线上项目时，建议提前防好这 3 个坑：

1. **每次录制尽量控制在 10 到 20 秒内**
   Android 8.0（API 26）以后，Profiler 取消了文件大小硬上限，但录得越久，Trace 文件体积涨得越快。动辄几百 MB 的文件解析极慢，还容易塞满分析上下文。正确做法是先进入卡顿页面前一步，点开始录制、只复现 1 到 2 次卡顿动作、立刻点停止。
2. **别把 AI 报告当终审，复杂卡顿要回源码二次核对**
   真实项目的掉帧往往是多因素叠加，比如主线程做大 JSON 反序列化、Compose 列表发生无效重组，再叠加一次 GC 停顿。AI 非常擅长帮你缩小包围圈，但落代码前一定要对照源码和业务调用频次确认主次原因，避免只修了一个表面症状。
3. **修完代码必须再录第二份 Trace 做前后对比**
   性能有没有真正变好，不能靠肉眼觉得「好像流畅了一点」。改完之后重新打 Release Profileable 包，按同一条路径再录一份 Trace。`android-profiler` 本身支持对比两份 Trace，把修改前后的两个文件路径一起发给 AI，确认主线程阻塞峰值和掉帧数量确实降下来了，这次优化才算真正完成。

---

## 参考资料

1. Android CLI 概览：https://developer.android.com/tools/agents/android-cli
2. Android CLI 下载与安装：https://developer.android.com/tools/agents/android-cli/download
3. Android CLI `profiler` 命令参考：https://developer.android.com/tools/agents/android-cli/commands/profiler
4. Android CLI `profiler systemtrace` 命令参考：https://developer.android.com/tools/agents/android-cli/commands/profiler_systemtrace
5. Android Studio 性能分析官方文档：https://developer.android.com/studio/profile
6. Android Studio 记录 System Trace 与快捷键说明：https://developer.android.com/studio/profile/cpu-profiler
7. 手动构建并运行 Profileable 应用：https://developer.android.com/studio/profile/build-run-manually
8. Android 官方 Skills 仓库：https://github.com/android/skills
