---
title: "如何用 Gemini Live API 打造实时语音 AI Agent？"
date: 2026-12-08T18:30:00+08:00
draft: false
series: "AI学习笔记"
categories: ["AI"]
tags: ["AI", "Agent", "Gemini", "WebSocket", "语音交互"]
---

今天在 B 站看了一期讲 Gemini Live API 的技术视频，主讲人是 Google Cloud 的开发者关系工程师 Annie Wang。视频一上来就演示了一个叫 Mira 的音乐语音助手：她说「放点梦幻流行音乐」，助手应完声开始放歌；她话音没落直接插嘴「切下一首」，助手马上收声切歌；紧接着又顺着聊起这首歌怎么样、怎么找同风格的歌。

看完这段演示，最直观的感觉就是它真的像在打电话：你随时可以插话，对方立刻闭嘴听你讲。

以前用过不少语音助手，你一插嘴，它往往还自顾自把一整段台词念完，跟拿对讲机轮流按说话键差不多。我顺手对照着 Google 官方的 Gemini Live API 文档，把视频里讲的原理和文档里的工程细节揉在一起整理成这篇笔记，方便自己以后翻看。

![Gemini Live API 实时语音 AI Agent 封面：全双工对话与随时插话打断示意](https://cdn.jsdelivr.net/gh/visiongem/BlogImages@master/posts/2026/12/gemini-live-voice-agent-architecture/cover.jpg)

## 一、为什么普通 AI 语音总像拿对讲机

最基础的语音能力是单向 TTS（Text-to-Speech，文字转语音）：给一段文字，吐一段音频。它只管照着念，听不见你的声音。

稍微完整一点的语音助手，常见做法是三段串起来跑：

1. 用 STT（Speech-to-Text，语音转文字）把你的话转成文本；
2. 把文本发给大模型，等模型生成回复文字；
3. 再把文字交给 TTS 合成语音播出来。

这套方案能跑通，但聊起来总觉得隔着一层。一方面三个环节排队干活，延迟一层叠一层，你每次说完话都得冷场一两秒；另一方面，声音一旦被压成纯文字，你的语气、停顿、语速快慢全丢了，模型看到的只是一句干巴巴的话，分不出你是在犹豫、反问还是在催它快点。

Gemini Live API 走的是原生音频双向流（Audio-to-Audio）。模型直接听你的原始语音流，也直接往外吐语音流，省掉了中间「先转字再合成」的串行链路。

因为直接吃音频信号，模型能听出你的语气起伏和停顿节奏。而且它不用憋到整段答案都生成完才开口，前几个词刚算出来，第一批音频块就已经流式发到浏览器里了。传统 TTS 只管照本宣科，实时语音模型则是在同一条通话里边听、边想、边说。

## 二、网页版语音助手的三段式架构

真要自己搭一个网页版实时语音 Agent，跑起来就三个角色：

![Gemini Live 实时语音 Agent 三段式架构与 Open-Send-Receive-Play 四步循环示意图](https://cdn.jsdelivr.net/gh/visiongem/BlogImages@master/posts/2026/12/gemini-live-voice-agent-architecture/architecture-loop.jpg)

浏览器负责开麦克风收音，顺便把收到的音频块播出来；Gemini Live 模型在云端负责听声音、发语音、决定要不要调工具；夹在中间的轻量后端负责维持和 Gemini 的会话连接、双向转发音频流，顺带管好鉴权（避免把主 API Key 直接暴露在前端代码里）。

### 为什么得用 WebSocket

普通 HTTP 请求是一问一答：前端发一次，后端回一次，连接就关了。实时通话里，你的麦克风数据要源源不断往上传，模型的声音同时也要往下传，两条路必须一直通着。WebSocket 提供的正是这种全双工长连接，连上一次就能双向持续传数据。

### 后端里的两个并发任务

落实到后端代码，思路很清爽，就是开两个异步协程同时跑：

- **上行协程**：不断从浏览器读取麦克风音频块，推给 Gemini Live 会话。官方文档推荐的原生输入格式是 16-bit PCM、16 kHz、单声道、小端序（服务端虽然也支持自动重采样其他采样率，但前端直接按 16 kHz 发能省带宽，也能少一道服务端转换）。
- **下行协程**：不断监听模型吐回来的消息。收到语音数据块（输出固定为 16-bit PCM、24 kHz、单声道）就直接转给浏览器播放；收到打断信号就通知浏览器停播清缓存。

两条协程各跑各的，互不卡脖子。把整个运行过程拎出来，核心循环只有四步：**Open（建会话）→ Send（推音频）→ Receive（收返回）→ Play（播声音）**。

如果用 Google 官方的 `google-genai` Python SDK 写个最小骨架，大致长这样：

```python
import asyncio
from google import genai
from google.genai import types

client = genai.Client(http_options={"api_version": "v1beta"})
config = {"response_modalities": ["AUDIO"]}


async def run_voice_session(browser_ws):
    # 1. Open：与 Gemini Live 建立持久会话（具体 Live 模型 ID 以官方文档为准）
    async with client.aio.live.connect(
        model="gemini-live-2.5-flash-native-audio",
        config=config,
    ) as session:

        # 2. Send：上行协程，持续推送 16 kHz 原始 PCM 音频块
        async def send_mic_audio():
            async for pcm_chunk in browser_ws.iter_bytes():
                await session.send_realtime_input(
                    audio=types.Blob(
                        data=pcm_chunk,
                        mime_type="audio/pcm;rate=16000",
                    )
                )

        # 3 & 4. Receive & Play：下行协程，转发 24 kHz 音频并处理打断信号
        async def receive_model_audio():
            async for response in session.receive():
                server_content = response.server_content
                if not server_content:
                    continue

                if server_content.interrupted:
                    await browser_ws.send_json({"type": "interrupted"})
                    continue

                if server_content.model_turn:
                    for part in server_content.model_turn.parts:
                        if part.inline_data:
                            await browser_ws.send_bytes(part.inline_data.data)

        await asyncio.gather(send_mic_audio(), receive_model_audio())
```

> 说明：上面是方便理解并发结构的精简骨架，实际运行还需补上连接断开清理、工具调用分发和异常捕获；Live API 支持的模型 ID 会随版本迭代调整，动手前记得先核对一下官方文档。

## 三、让它听起来像真人的三个机制

走到上一步，你已经做出了一个能听会说的程序。不过能收音、能出声，离真像打电话还差三件事：它得知道你什么时候说完、允许你随时打断，还得真能替你干活。

### 1. VAD（语音活动检测）：怎么判断你说完了

面对面聊天时，你不用说完每句话都补一句「完毕」。模型也一样，靠的是 VAD（Voice Activity Detection，语音活动检测）。

VAD 在后台一直做一件事：盯着流入的音频帧，判断此刻是「有人说话」还是「背景静音」。只要抓住了声音从无到有、再从有到无的边界，模型就能划出你每一轮发言的起点和终点。

这里有个新手很容易踩的坑：**哪怕你暂时闭着嘴没说话，前端也得继续往外推静音音频流，不要因为安静就把流断掉。** 服务端 VAD 靠连续的音频流来捕捉你重新开口的那一瞬间，一旦断流，起音检测就会发钝甚至漏判。

好在 Gemini Live 已经在服务端内置了 VAD，默认开启，不用自己折腾第三方检测库。

### 2. Barge-in（插话打断）与「秒闭嘴」的门道

打电话时，对方说到一半你喊一句「等等，换一首」，对方会立刻停嘴。语音交互里把这种抢话打断叫做 **Barge-in**。

云端这边复用的还是同一套 VAD。哪怕模型自己正在开口说话，服务端依然在听你的上行音频流。一旦发现你说话了，服务端会马上掐断当前生成，给客户端发回 `interrupted` 信号；如果这一轮刚好有还没执行完的工具调用，服务端还会同步下发 `toolCallCancellation` 通知，告诉你的代码把对应任务撤回或停掉。

但要是只等云端发回 `interrupted` 信号再停播，耳朵听起来还是会慢半拍。

你想，声音从嘴边进麦克风，过一遍后端传到云端，模型发现你插话再把信号发回浏览器，这一来一回怎么也得几百毫秒。就在这几百毫秒里，扬声器还在一本正经地念着本地缓冲区里剩下的词，通话的真实感一下子就破功了。

**让打断显得干脆利落的诀窍在客户端本地：** 浏览器麦克风一检测到你本地开口，立刻清空播放队列并停掉扬声器，先闭嘴再说，不用傻等云端信号飘回来，让后端和模型自己在后面追上进度就行。这个细节视频里讲得很透，光看接口文档还真容易漏掉。

![Barge-in 插话打断对比图：只等云端 interrupted 信号与客户端本地先停播的延迟差异](https://cdn.jsdelivr.net/gh/visiongem/BlogImages@master/posts/2026/12/gemini-live-voice-agent-architecture/barge-in-flow.jpg)

### 3. Tool Calling（工具调用）：工具一慢，电话就冷场

单靠模型自己，它只能动嘴，切不了歌、点不了按钮，也查不了你的数据。想让它真正办事，得给它配工具（Tools）。

一个工具对应的就是你代码里的一个函数。注册时写清三样东西：函数名、用途描述、参数格式，比如音乐助手里的 `play_playlist`、`skip_track`、`pause_music`。

当你开口说「切下一首」时，背后会走这四步：

1. 模型判断该调工具，发回一条 `toolCall` 消息，带上调用 ID、工具名和参数；
2. 你的后端代码执行对应函数；
3. 代码把执行结果带上同一个 ID，封装成 `toolResponse` 传回给模型；
4. 模型拿到结果，再用语音告诉你「已经切到下一首了」。

模型负责拿主意，你的代码负责真干活。

放到语音通话里，工具响应速度立马成了硬约束：**工具必须快，慢工具会直接导致电话冷场。**

在默认的阻塞模式（`BLOCKING`）下，你的代码跑工具期间，模型会停在原地干等结果。网页文字聊天多转两秒圈圈大家还能忍，语音电话里突然死寂三秒，对方肯定以为断线了。

遇到这种情况，可以按工具耗时分开处理。像切歌、暂停、开关灯这种轻量动作，触发指令后马上返回确认状态，别傻等整首歌加载完才回复模型。如果是确实耗时的查询（比如调慢速外部接口查库存、查航班），较新的 Gemini Live API 支持把工具声明为 `NON_BLOCKING`（非阻塞），让工具在后台异步跑，模型先继续跟你搭话；等后台结果回来，再按 `scheduling` 策略决定是静默塞进上下文（`SILENT`）、等双方说完空闲时播报（`WHEN_IDLE`），还是直接插话播报（`INTERRUPT`）。

## 四、自己动手跑 Demo 前，顺便避开这三个坑

视频里聚焦在核心机制，如果你打算照着官方文档亲手跑一个网页 Demo，还有三个容易折腾半天的工程坑值得提前留意：

1. **浏览器回声消除（AEC）记得开**：不戴耳机直接外放时，AI 自己说出来的话会被麦克风录回去。服务端 VAD 分不清是谁在说，就会误以为你在插话，结果 AI 说俩字就把自己打断了。调 `getUserMedia` 时记得显式打开 `echoCancellation: true`。
2. **输入输出采样率别搞混**：大多数浏览器 `AudioContext` 默认跑在 48 kHz 或 44.1 kHz，而 Gemini Live 原生输入推荐 16 kHz PCM、输出固定是 24 kHz PCM。前端用 AudioWorklet 收音和放音时，记得做好重采样或把声明的 `rate` 对齐，不然播出来的声音要么变调，要么像开了倍速。
3. **主 API Key 别写进前端**：浏览器代码谁都能看。要么像本文画的那样走自己的轻量后端转发 WebSocket，要么由后端向 Google 申请短时效的 Ephemeral Token，再发给浏览器直连。

## 五、先用原生 SDK，还是直接上框架？

Annie Wang 在视频结尾提到，这一期故意用原生 Google GenAI SDK 从头搭了一遍，下一期才会用 Google ADK（Agent Development Kit）重写同一个助手。

我觉得这个顺序特别适合拿来自己学。

先用原生 SDK 亲手搭一遍，WebSocket 会话、双协程音流、本地清队列打断、工具回调这些齿轮怎么咬合，你一眼就能看清；后面真遇到延迟、杂音或者断流，也知道该去哪一层查。等真要上生产，面对断线重连、多 Agent 协作、复杂工具并发和流式队列管理时，再切到 Google ADK 这类框架，把重复的管道活交给框架托管，既省心，底子也稳。

## 参考资料

1. 原视频：Annie Wang（Google Cloud Developer Relations Engineer），《用 Gemini Live API 打造实时语音 AI Agent》：https://www.bilibili.com/video/BV1ri1vzeEQb/
2. Google Gemini Live API 官方文档：https://ai.google.dev/gemini-api/docs/live
3. Google Gemini Live API 工具调用文档（含 `NON_BLOCKING` 与 `scheduling` 说明）：https://ai.google.dev/gemini-api/docs/live-tools
4. Google Gemini Live API 官方示例仓库：https://github.com/google-gemini/gemini-live-api-examples
5. Google GenAI Python SDK（`google-genai`）：https://github.com/googleapis/python-genai
