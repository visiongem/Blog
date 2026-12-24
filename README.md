# Yane's Blog

[访问博客](https://visiongem.github.io/Blog/) · [专栏/合集](https://visiongem.github.io/Blog/series/) · [全部文章](https://visiongem.github.io/Blog/posts/) · [项目](https://visiongem.github.io/Blog/projects/) · [项目规范](AGENTS.md)

个人科技门面与技术博客，聚焦 **Android / Kotlin**、**区块链 / DeFi** 与 **AI 工程实践**。基于 **Astro 5 + Tailwind CSS v4** 构建，部署于 GitHub Pages（`/Blog/` 子路径），100% 兼容原有 Hugo 历史 URL、重定向、RSS 订阅与写稿工作流。

博客与公众号原稿统一在本仓库维护，公开配图托管在 [BlogImages](https://github.com/visiongem/BlogImages)。

---

## 核心特性

- **科技感个人门面**：默认暗黑主题（支持暗黑 / 浅色一键切换）、工程网格与微光层次、个人方向卡、精选专题 Bento 卡片与个人项目展示页。
- **高质量技术阅读体验**：`astro-expressive-code` 代码高亮（暗/浅双主题适配 + 一键复制）、桌面端吸顶目录（ScrollSpy 实时高亮）、阅读进度条、图片点击放大灯箱、`⌘K` 全局实时搜索。
- **分类与合集解耦**：
  - `categories` 负责大领域分类（用于 `/posts/` 文章页筛选与历史 `/categories/<cat>/` URL/RSS 兼容）；
  - 可选 `series` / `series_order` frontmatter 一一对应公众号合集，自动生成 `/series/` 专栏合集页与文章内连读导航，同时完整保留 `/topics/` 专题页。
- **历史兼容零断链**：沿用 `content/posts/` Markdown + YAML frontmatter，构建期自动解析历史 `{{< ref >}}` / `{{< relref >}}` 短代码，保留全部文章/分类 `aliases` 重定向、旧分类 RSS、`llms.txt`、`index.json` 与 `sitemap.xml`。

---

## 目录与规范

| 路径 | 用途 |
| --- | --- |
| `content/posts/` | 博客文章（含 YAML frontmatter，同时作为技术/科普类公众号的单源原稿） |
| `content/topics.md` | 精选专题阅读路线（自动同步至 `/topics/` 与 `/series/`） |
| `wechat/` | 公众号独立原稿（`wechat/indie-dev/` 独立开发手册、少量节日/杂谈）及 `wechat/image-posts/` 贴图规则（仅 `AGENTS.md` 入 Git，单篇贴图文稿与素材留本地已 `.gitignore`） |
| `research/` | 可复用的调研笔记与配图 prompt |
| `output/` | 本地临时导出与生成产物（已 `.gitignore`） |
| `src/` | Astro 页面、布局、组件、样式与 Remark 插件（站点信息/项目/公众号配置集中在 `src/site.config.ts`） |
| `astro.config.mjs` | Astro 构建配置（含 `/Blog` 子路径、Tailwind CSS v4、Expressive Code 与 Sitemap） |
| `scripts/validate_blog.sh` | 博客一键校验（生产/草稿双构建 + 旧分类 RSS 保活 + 全站链接检查 + diff 检查） |
| `scripts/lint_content.py` | 跨 Agent 规则、贴图/长文格式与中文去 AI 味确定性检查（`--rules` / 单篇校验） |
| `scripts/export_wechat.py` | 博客文章一键转公众号（输出干净 Markdown + 主题预览 HTML，纯 Python 标准库） |
| `scripts/publish_wechat_draft.py` | 长文推送至微信公众号草稿箱（`news` 草稿，不自动群发） |
| `scripts/publish_wechat_image_post.py` | 贴图/小绿书推送至微信公众号草稿箱（`newspic` 草稿，不自动群发） |
| `scripts/check_site.py` | 静态产物与 `/Blog/` 同站链接完整性检查 |
| `scripts/preserve_feeds.py` | 将规范分类 RSS 同步复制到已退役的旧分类订阅地址 |
| `.agents/skills/` | 跨工具共用的写作技能，按任务读取 |
| `docs/` | 项目永久规范（`PROJECT_GUIDELINES.md`、`WRITING_SKILLS.md`、`IMAGE_PUBLISHING.md`） |

AI 协作者请从 [AGENTS.md](AGENTS.md) 开始；写文章前按 [技能路由](docs/WRITING_SKILLS.md) 加载对应技能，中文文风冲突以项目内置的 `stop-slop` 为准。

---

## 本地运行与换电脑接续

环境要求：**Node.js 22+**、**Python 3.9+**（`scripts/` 下脚本均为纯标准库，无需额外 `pip install`）。

```bash
git clone https://github.com/visiongem/Blog.git
cd Blog
npm install

# 启动本地开发预览（默认访问 http://localhost:4321/Blog/）
npm run dev

# 包含草稿文章的本地开发预览
INCLUDE_DRAFTS=true npm run dev
```

换新电脑或切换 AI Agent（Codex / Claude Code / Gemini CLI / Cursor / Antigravity）后：
1. **规则与技能自动到位**：`AGENTS.md`、`CLAUDE.md`、`GEMINI.md`、`.cursor/rules/`、`.agents/skills/`、`docs/` 与 `wechat/image-posts/` 下 9 份贴图规则均随仓库拉取生效；日常贴图文稿自动 `.gitignore` 仅留本地，删改不污染 Git。
2. **如需推送公众号草稿箱**：在新电脑配置环境变量 `WECHAT_APP_ID` / `WECHAT_APP_SECRET`（或在 macOS 钥匙串添加服务名 `妮K妮K妮-公众号-AppSecret`），并在微信公众平台后台把新电脑出口 IP 加入 IP 白名单。
3. **如需上传博客配图**：按 [docs/IMAGE_PUBLISHING.md](docs/IMAGE_PUBLISHING.md) 在本机拉取或授权访问 `visiongem/BlogImages`。

常用构建命令：

```bash
npm run build         # 生产构建（不含 draft: true）
npm run build:drafts  # 草稿构建（含 draft: true）
npm run preview       # 本地预览构建产物
```

---

## 写稿、合集与配图

1. 在 `content/posts/` 下新建英文小写短横线命名的 `.md` 文件（历史文章路径与大小写保持不变），撰写期保持 `draft: true`。
2. 常用 frontmatter 示例：

```yaml
---
title: "文章标题"
date: 2026-12-02T12:00:00+08:00
draft: true
categories: ["Android"]
tags: ["Android", "Kotlin"]
description: "一句话摘要，用于卡片列表与 SEO。"
# 可选：关联公众号合集与连读顺序
series: "Kotlin 协程实战"
series_order: 1
---
```

3. 公众号独立稿件直接放在 `wechat/` 对应子目录，无需另建博客稿。
4. 按 [图片发布流程](docs/IMAGE_PUBLISHING.md) 上传配图至 `BlogImages`，验证公开链接后回填原稿。
5. 正式发布博客时将 `draft` 设为 `false`。公众号文章仍由作者手动复制发布；普通 Markdown 外链在公众号中不保证可点击。

---

## 验证、导出与发布

### 1. 博客一键校验

在提交博客内容或站点改动前运行：

```bash
bash scripts/validate_blog.sh
```

脚本会自动执行：生产构建与校验 → 草稿构建与校验（`INCLUDE_DRAFTS=true`）→ 旧分类 RSS 保活 → 全站 `/Blog/` 链接检查 → `git diff --check`。

### 2. 博客文章一键转公众号

技术/代码类自动套用 `blueMountain`（前端之巅同款）主题，其他分类自动套用 `cuteGreen`（萌绿）主题，产物输出至 `output/wechat-export/`：

```bash
python3 scripts/export_wechat.py content/posts/article-slug.md
# 可选：手动指定主题或同时将干净 Markdown 复制到剪贴板
python3 scripts/export_wechat.py content/posts/article-slug.md --theme blueMountain --copy-md
```

### 3. 提交与部署

只暂存本次需要发布的文件，避免误提交未完成草稿：

```bash
git add -- content/posts/article-slug.md
git diff --cached
git commit -m "content: publish article-slug"
git push origin master
```

推送至 `master` 后将由 [GitHub Actions](https://github.com/visiongem/Blog/actions) 自动构建并部署至 GitHub Pages。PR 仅执行构建与校验，不触发部署。
