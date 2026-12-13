# 合集规则：AI学习笔记

> 对应博客专栏 `/series/` 与公众号 AI 合集。所有 AI 相关文章统一归入本合集，不额外拆分「AI 工具」「AI 工程」「大模型原理」等子合集。通用写作去 AI 味、图片上传与校验发布规范以根目录 `AGENTS.md` 和 `docs/` 为准。

## 1. 元数据与平台约定
- **对应 frontmatter**：`series: "AI学习笔记"`，`categories: ["AI"]`
- **公众号导出主题**：`blueMountain`（前端之巅同款，适合代码与技术排版）
- **常用标签池**：`AI`、`Agent`、`Gemini`、`Claude Code`、`Cursor`、`Codex`、`项目治理`、`代码审查`、`WebSocket`、`语音交互`、`生产力`

## 2. 定位与读者边界
- **覆盖范围**（统一归口，不再细分）：
  - **AI 应用与 API 实战学习笔记**：看技术视频 / 读官方文档后的原理拆解与最小代码骨架（如 Gemini Live API、Agent 框架、工作流实战）；
  - **AI Coding Agent 与工程实践**：`CLAUDE.md` / 规则治理、Skill / Hook / Subagent、AI 时代的代码审查与开发工具链；
  - **大模型原理与生态观察**：MoE、开源模型脉络、实用 AI 创作与提效场景。
- **目标读者**：对 AI 技术、Agent 开发和工程落地感兴趣的开发者与技术学习者，以及习惯通过「看视频 + 查文档」做复盘的读者。
- **表达边界**：
  - 优先写清楚「真实场景 → 核心机制 → 工程细节/避坑点」，不堆砌空泛趋势判断；
  - 涉及具体 API、SDK、模型 ID、工具配置时，必须对照官方文档核实，并注明可能随版本更新变动的边界；
  - 从视频转文稿整理而成的学习笔记，不照搬字幕逐句翻译，需修正语音识别误差、重组逻辑并补全关键工程背景，文末附带完整 URL 的参考资料。

## 3. 标题、结构与风格约定
- **标题策略**：
  - 默认控制在 20 字以内，便于同步博客与公众号传播（用户明确确认的标题优先保留）；
  - 以读者真实问题、具体能力或反常识现象切入，清晰传达学完能看懂什么。
- **正文结构**：
  - 开头：用具体演示、踩坑现象或问题直接切入，不做宏大铺垫；
  - 中段：先讲通俗原理或架构对比，再给精简可理解的代码骨架或实操步骤；
  - 结尾：补上落地前最容易踩的 2–3 个工程坑或选型建议，文末列编号参考资料（完整 URL）。
- **配图规范**：
  - 统一遵循 `BlogImages` 新规范，存放于 `posts/YYYY/MM/article-slug/`，文件名使用小写英文短横线（如 `cover.png`、`architecture-loop.png`、`barge-in-flow.png`）；
  - 默认 16:9 比例，封面主体与文字保留在中央正方形安全区内（不画裁剪框），正文优先配架构流程图或对比示意图；
  - 视觉基调偏向清爽深浅对比的科技/工程图解风，字迹清晰、信息密度克制。

## 4. 已发与已成稿篇目衔接表（22 篇）

> 写新文章前先扫一遍此表，避免重复讲透过的概念，需要时自然衔接前文。

| # | 文件 | 主题方向 | 标题 |
| --- | --- | --- | --- |
| 1 | `content/posts/moe.md` | 模型原理 | GPT-4 背后的秘密武器：MoE（混合专家）从入门到 2026 前沿全景 |
| 2 | `content/posts/llama_story_article.md` | 生态与故事 | 羊驼风暴：Meta LLaMA 从意外泄露到开源帝国的完整故事 |
| 3 | `content/posts/chatglm-intro.md` | 模型介绍 | 认识 ChatGLM：一个更懂中文的大模型 |
| 4 | `content/posts/unique_app_icon.md` | AI 实践 | 用 AI 做 App 图标：三步就够了 |
| 5 | `content/posts/ecc-agent-harness.md` | Coding Agent | ECC：一个 21 万+ Star 的 AI 编程助手「操作系统」 |
| 6 | `content/posts/agent-rules-symlink-guide.md` | 规则治理 | 把 Agent 项目规则收回治理层：用软链接维护统一规则源 |
| 7 | `content/posts/claude0.md` | 规则治理 | 别把 CLAUDE.md 写成项目百科：重新理解 AI Coding Agent 的项目规则 |
| 8 | `content/posts/claude1.md` | 规则治理 | 第 2 篇：CLAUDE.md 应该写什么？——从项目事实到隐性规则，判断 AI Agent 真正需要知道的信息 |
| 9 | `content/posts/claude2.md` | 规则治理 | 第 3 篇：CLAUDE.md 越来越臃肿怎么办？——健检的删除、改写、迁移指南 |
| 10 | `content/posts/claude3.md` | 规则治理 | 第 4 篇：别把所有规则塞进 CLAUDE.md——CLAUDE.md、Rules、Skill、Hook 怎么分工 |
| 11 | `content/posts/claude4.md` | 规则治理 | 第 5 篇：一条规则，值得占用 AI 的注意力吗？——让规则持续进化的长期维护机制 |
| 12 | `content/posts/review.md` | 代码审查 | AI 写代码越来越快，代码审查为什么成了瓶颈？ |
| 13 | `content/posts/pr_skill.md` | 代码审查 | PR 看完就批准？试试给代码审查加几道理解题 |
| 14 | `content/posts/ai-assisted-novel-writing.md` | AI 实践（草稿） | 重生之我用AI写小说 |
| 15 | `content/posts/gemini-live-voice-agent-architecture.md` | 应用与 API 实战 | 如何用 Gemini Live API 打造实时语音 AI Agent？ |
| 16 | `content/posts/ai-indie-app-idea-validation.md` | 独立开发与选题 | AI 时代做独立 App，怎么挑出靠谱点子 |
| 17 | `content/posts/ai-project-breakdown-dependency-graph.md` | 独立开发与规划 | 写代码前用 AI 拆项目：从想法到任务图 |
| 18 | `content/posts/ai-harness-crash-course.md` | Agent 架构与工程 | AI Harness 速成：四大核心模块 |
| 19 | `content/posts/ai-video-15-approaches-guide.md` | AI 视频技术全景 | AI 做视频全景：15 种技术路线与选型 |
| 20 | `content/posts/ai-code-driven-animation-guide.md` | 代码驱动动画实测 | 不用视频模型，AI 写代码也能做动画 |
| 21 | `content/posts/ai-english-animation-pipeline.md` | AI 视频量产流水线 | AI 英语动画实战：角色复用与流水线 |
| 22 | `content/posts/ai-code-3d-shader-video-guide.md` | 3D 与着色器视频 | AI 代码生成 3D 与着色器视频 |
