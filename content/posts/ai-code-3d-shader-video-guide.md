---
title: "AI 代码生成 3D 与着色器视频"
date: 2026-12-12T22:40:00+08:00
draft: false
series: "AI学习笔记"
categories: ["AI"]
tags: ["AI", "AI视频", "Blender", "Three.js", "GLSL", "Shader", "工程实践"]
---

看完前两篇的纯 Python 短片和英语动画后，一个很自然的疑问会冒出来：二维卡通、视差风景和粒子字确实能用几十行代码搞定，但如果我想要的是**真实物理光影、产品三维拆解、立体摄像机运镜，或者科幻片里那种引力透镜黑洞和液态金属特效**，代码这条路是不是就走到头了？

远没有。二维 Pillow 脚本受限是因为它跑在 CPU 的平面像素画布上；只要把底层引擎换成**三维程序化渲染器（Blender Python、Three.js）**或 **GPU 着色器（GLSL / WebGPU）**，同样是让 AI 写几百行代码，视觉天花板会直接跨上一个数量级。

![AI 代码生成 3D 与着色器视频封面图](https://cdn.jsdelivr.net/gh/visiongem/BlogImages@master/posts/2026/12/ai-code-3d-shader-video-guide/cover.jpg)

先看两组我们直接在本机 WebGL2 环境里实测跑出来的渲染画面。没有导入任何三维模型文件，没有使用任何贴图素材，左边是约 120 行原生 GLSL 算出来的引力透镜黑洞，右边是约 150 行原生 GLSL 算出来的液态金属与精密双环雕塑：

![本机实测：纯 GLSL 着色器渲染的引力透镜黑洞与 SDF 液态金属雕塑](https://cdn.jsdelivr.net/gh/visiongem/BlogImages@master/posts/2026/12/ai-code-3d-shader-video-guide/webgl-shader-demos.jpg)

这一篇把跳出二维平面的三条主力代码路线拆清楚：**Blender Python 离线光追**、**Three.js 实时三维**、**GLSL 着色器编程**，讲透各自怎么用 AI 驱动、怎么稳稳导出高清视频，以及哪些活适合纯代码、哪些必须配合现成三维资产。

## 一、先分清两种完全不同的三维生成思路

同样是代码出三维画面，底层其实分成了「搭摄影棚」和「写数学场」两种截然不同的工作方式：

1. **网格与场景引擎（Blender、Three.js、Unreal、Houdini）**：像真实拍片一样，先建出或导入三维网格模型，给物体贴上金属、玻璃、陶瓷等物理材质（PBR），再摆好灯光和摄像机轨道，最后由渲染引擎算光影。适合产品展示、建筑生长、机械运转和写实场景。
2. **着色器与隐式曲面（GLSL、WebGL、WebGPU、Ray Marching + SDF）**：连三角形网格都不建，直接用数学函数定义空间里每个点到物体表面的距离，或者定义光线在引力场里的弯曲方程，把整张画布上几百万个像素交给 GPU 并行算出来。适合宇宙天体、分形、液态金属、火焰烟雾和抽象科幻视觉。

![Blender Python、Three.js 与 GLSL Shader 三条三维代码视频管线对比](https://cdn.jsdelivr.net/gh/visiongem/BlogImages@master/posts/2026/12/ai-code-3d-shader-video-guide/three-engines-workflow.jpg)

## 二、路线一：Blender Python（`bpy`）+ Cycles，脚本驱动写实光追

在所有三维工具里，开源免费的 **Blender** 和 AI 编程 Agent 的契合度极高。原因有两个：第一，它内置的 **Cycles** 是货真价实的生产级光线追踪引擎，原生支持物理材质、全局光照、体积雾效和真实运动模糊；第二，你在 Blender 图形界面里点的几乎每一个按钮，背后都对应一行标准的 Python API（`bpy`），而且它支持不打开界面、纯命令行后台渲染。

这意味着 AI 写完一份 `.py` 脚本，你在终端敲一行命令就能直接开始光追出片：

```bash
blender --background --python render_scene.py
```

在无头服务器或本机批处理管线里，一段标准的 Blender Cycles 渲染控制骨架长这样（对应 Blender 官方无头渲染模式）：

```python
import bpy

scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.device = 'GPU'
scene.cycles.samples = 128
scene.cycles.adaptive_threshold = 0.01

# 激活本机可用 GPU（CUDA / OPTIX / HIP / METAL）
prefs = bpy.context.preferences.addons['cycles'].preferences
prefs.refresh_devices()
for dev in prefs.devices:
    if dev.type in {'CUDA', 'OPTIX', 'HIP', 'METAL'}:
        dev.use = True

scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 240

# 生产实践：先渲染为 PNG 序列帧，最后交 FFmpeg 压制 MP4
scene.render.filepath = "//renders/frame_"
scene.render.image_settings.file_format = 'PNG'
bpy.ops.render.render(animation=True)
```

**AI 写 Blender 脚本最擅长做哪些内容？**

- **产品拆解与爆炸视图**：导入现成的 `.glb` 或 `.fbx` 工业零件，用代码沿中心轴做带缓动的展开动画、打上三点棚拍柔光并环绕运镜。
- **建筑生长与立体数据可视化**：让建筑结构按楼层或时间轴逐批浮现，或者把业务报表读进 Python，在三维空间里生成带真实镜面反射和投影的立体柱状图。
- **行星、几何阵列与机械结构**：行星自转、齿轮按齿比精准啮合、物理刚体倾泻碰撞。

需要保持清醒的一点是：Cycles 具备输出写实画面的引擎能力，但成片究竟有多逼真，依然取决于**三维模型精度、材质贴图质量、布光审美和显卡算力**。让 AI 凭空手写顶点坐标拼出一只写实动物或复杂跑车既慢又容易穿帮；正确用法是把现成高质量模型资产（或 AI 三维模型生成器产出的 `.glb`）导入 Blender，再把**场景排布、材质调优、灯光切换、镜头轨道和批量换色渲染**交给 AI 写脚本自动化。

## 三、路线二：Three.js / WebGL，把浏览器变成可编程 3D 摄影机

如果不需要离线路径追踪那种极端写实玻璃折射，而是想做**科技产品演示、3D 界面交互、立体地球数据大屏，或者把 3D 物体和清晰的 HTML 中文排版混在一起**，Three.js（以及 Babylon.js）比 Blender 轻快得多。

Three.js 最大的工程红利是能和 **Remotion、HyperFrames 或无头浏览器** 无缝合体：底层画布用 Three.js 渲染旋转的 3D 设备和动态粒子网格，上层直接用 HTML 和 CSS 叠上苹果风大标题、价格卡片与数据标注，渲染出来的文字和三维模型边缘同样锐利。

把 Three.js 实时画面导出成专业视频，有一个必须守住的铁律：**千万不要靠 `requestAnimationFrame` 实时录屏**。只要电脑后台稍微卡顿半拍，录出来的视频就会丢帧抖动。

标准做法是改成**确定性时间驱动（Seek-driven）**：

1. 把所有模型旋转、摄像机轨迹和灯光变化写成关于输入时间 `t`（秒）的纯函数 `window.renderAt(t)`，彻底关掉基于系统时钟 `Date.now()` 的递增逻辑；
2. 用脚本（例如 Playwright / Puppeteer 或 HyperFrames 调度器）按 `t = frame / fps` 逐帧调用 `window.renderAt(t)`，等待渲染完成后截帧或导出像素；
3. 把连续帧通过管道喂给 FFmpeg，就能稳稳拿到 60 fps 零掉帧的高清 MP4，哪怕你的笔记本实时预览只有 10 帧，最终成片依然帧率恒定、画面连贯。

## 四、路线三：GLSL Shader + Ray Marching，用数学公式直接「算」画面

前面看到的那两张本机实测渲染图，就是着色器路线的典型威力。它连三维顶点数组都不需要，整个场景只靠一段运行在 GPU 上的 **Fragment Shader（片元着色器）**，对屏幕上每一个像素独立执行数学计算。

### 实测案例 1：120 行 GLSL 算出引力透镜黑洞

如果要用普通二维画图或者传统三维网格去还原电影《星际穿越》里的黑洞，最难的是表现「黑洞背后的吸积盘光线被强引力掰弯，同时绕到黑洞上方和下方形成光环」。

在 GLSL 光线步进（Ray Marching）里，这个物理效果核心只占 4 行代码。每条从摄像机射出的光线向前走一小步，同时向黑洞中心偏折一点方向：

```glsl
for (int i = 0; i < 220; i++) {
    float r = length(pos);
    if (r < 1.01) { captured = true; break; }  // 落入事件视界，画面归黑
    if (r > 32.0) break;

    float stepSize = clamp(r * 0.04, 0.032, 0.32);
    vec3 gravity = -pos / (r * r * r) * 1.55;  // 模拟强引力偏折
    vec3 nextDir = normalize(dir + gravity * stepSize);
    vec3 nextPos = pos + nextDir * stepSize;
    // 检测光线是否穿过 y = 0 吸积盘平面并累加气体颜色……
    pos = nextPos;
    dir = nextDir;
}
```

只要光线在弯曲过程中穿过 `y = 0` 的吸积盘平面，我们就用多层分形噪声（FBM）算出螺旋气体纹理，再根据气体运动方向朝向还是远离镜头叠加多普勒增亮（左侧偏向炽白微蓝，右侧偏向暗橙红移），最后过一道电影级 ACES 色调映射。短短 120 行代码，就能让光线自然绕过黑洞背部，在视界上下方勾出完整对称的光子环。

### 实测案例 2：150 行 GLSL 算出 SDF 液态金属与双环雕塑

第二张图的原理叫 **SDF（Signed Distance Field，有向距离场）**：用一个函数 `map(p)` 返回三维空间中任意一点 `p` 到最近物体表面的距离。

它的魔力在于几何体之间可以直接做「平滑融合」：核心球体和 4 颗公转小球之间套一句平滑最小值函数 `smin(a, b, 0.42)`，硬邦邦的球体立刻像液态水银一样自然拉丝粘连；旁边再叠上两个精确的环形函数 `sdTorus` 和背景圆角方柱 `sdRoundBox`。随后只需对 `map(p)` 求数值梯度拿到表面法线，顺着主光源方向再做一次步进算出**软阴影（Soft Shadow）**和**环境光遮蔽（AO）**，叠上冷暖双棚灯反射，150 行代码就搭出了一座纯数学的立体摄影棚。

想把这样的着色器渲染成完整视频同样直接：把时间变量写成 `uniform float u_time = frame / fps`，在无头浏览器里逐帧推进 `u_time` 截屏，或者用 Python 的 `moderngl` 离屏渲染帧缓冲直接通过管道喂给 FFmpeg，几秒就能压出一段 60 fps 科幻视觉片头。

## 五、三条三维代码路线选型对比与 3 个避坑提醒

| 对比维度 | Blender Python（Cycles） | Three.js / WebGL | GLSL Shader / WebGPU |
| --- | --- | --- | --- |
| **核心强项** | 离线光线追踪、真实材质折射与阴影、物理仿真 | 轻量化实时 3D、无缝融合 HTML/CSS 字幕与 UI | 引力透镜、分形、液态金属、极光火焰等数学视觉特效 |
| **资产来源** | 支持导入 `.glb / .fbx` 高精度模型，也支持代码建模 | 支持 `.glb / .gltf` 轻量模型与程序化几何体 | 几乎无需外部模型，靠数学公式直接定义 |
| **渲染速度** | 写实光追较慢（高采样吃显卡） | 极快（浏览器毫秒级出帧） | 极快（全 GPU 并行计算） |
| **AI 编写难度** | 中等（熟悉 `bpy` 场景与材质节点即可） | 较低（前端生态资料极其丰富） | 中高（涉及矢量数学与图形学概念，需多轮微调） |
| **最适合视频** | 产品拆解、写实广告镜头、建筑生长 | 科技产品宣传、3D 数据大屏、交互演示 | 品牌科幻片头、音乐视觉背景、抽象艺术短片 |

实际动手落地前，记牢 3 个最值钱的工程习惯：

1. **明确「纯代码生成」与「导入资产」的分界线**：几何阵列、产品爆炸位移动画、数据地形、黑洞和分形，直接让 AI 纯写代码效率最高；一旦涉及真实汽车、人物或复杂工业机身，请直接用现成或 AI 生成的 `.glb` 模型，让 AI 写脚本接管布光、材质和镜头语言，事半功倍。
2. **离线长渲染永远先输出序列帧（PNG / EXR），不要直出 MP4**：Blender 跑高采样光追时，如果直接输出视频文件，渲染到第 200 帧突然断电或显存溢出，整条文件都会损坏。先落成 `frame_0001.png` 序列帧，不仅支持断点续渲，后期调码率、加配乐也完全不用重新渲染三维画面。
3. **调构图和配色一律先降采样预览**：在 Blender 里调试阶段把 `samples` 压到 16 到 32、分辨率减半；在 Shader 里先用 `640×360` 跑通镜头运动和色彩曲线，确认每一秒都满意后，再把参数拉满到 1080p 或 4K 走最终成片。

## 六、四篇系列回顾：选对工具，把创意变成可复用的工程

走到这里，这个 4 篇 AI 视频技术系列正好画上一个完整的句号：

- **第 1 篇**《AI 做视频全景：15 种技术路线与选型》帮你建立顶层框架：分清 AI 的三种角色（画面生成器、程序员、导演协调者），按写实度、可控性和复用成本选对赛道；
- **第 2 篇**《不用视频模型，AI 写代码也能做动画》用 5 部纯 Python 实测短片证明，普通电脑靠几十到两百行代码就能跑出视差、粒子、倒影和节拍动画；
- **第 3 篇**《AI 英语动画实战：角色复用与流水线》通过双场景英语课源码，演示如何用「固定资产库 + 剧本 JSON + 音频振幅嘴型 + 互动组件」把单条视频变成可量产的系列课流水线；
- **第 4 篇**（本篇）则借 Blender Cycles、Three.js 和实测 GLSL 着色器，把代码做视频的边界从二维平面一路拉到了写实三维光影和实时科幻特效。

回头看最初的直觉其实非常朴素：视频生成模型擅长「从无到有的感性画面」，代码引擎擅长「精准可控的确定性表达」，而 AI Agent 正在把两者编织成同一条流水线。下次面对一条新视频需求，不必再对着文生视频输入框死磕提示词，把镜头拆开、给每一段配最称手的工具，出片速度和质感都会完全不同。

## 参考资料

1. Blender 官方渲染引擎介绍（Cycles）：https://www.blender.org/features/rendering/
2. Blender Python API（`bpy`）官方文档：https://docs.blender.org/api/current/
3. Blender 命令行无头渲染文档：https://docs.blender.org/manual/en/latest/advanced/command_line/render.html
4. Three.js 官方文档：https://threejs.org/docs/
5. Inigo Quilez 三维有向距离场（SDF）函数参考库：https://iquilezles.org/articles/distfunctions/
6. MDN WebGL2 与 GLSL ES 3.0 开发文档：https://developer.mozilla.org/en-US/docs/Web/API/WebGL2RenderingContext
