# Yane's Blog

[访问博客](https://visiongem.github.io/Blog/) · [专题阅读](https://visiongem.github.io/Blog/topics/) · [项目规范](AGENTS.md)

个人技术博客，记录 Android / Kotlin、区块链与 AI 工具实践。使用 Hugo + PaperMod，部署到 GitHub Pages。博客和公众号的原稿在本项目管理，公开配图统一放在 [BlogImages](https://github.com/visiongem/BlogImages)。

## 目录与规范

| 路径 | 用途 |
| --- | --- |
| `content/posts/` | 博客文章（含 YAML frontmatter，也是技术/科普类公众号的单源原稿） |
| `content/topics.md` | 专题与阅读顺序 |
| `wechat/` | 公众号独立原稿（自述文、人生百态、节日文、贴图等），可包含子目录 |
| `research/` | 可复用的调研笔记与配图 prompt |
| `output/` | 本地临时导出与生成产物（已 `.gitignore`） |
| `archetypes/default.md` | 新文章模板 |
| `hugo.toml` | 网站配置 |
| `layouts/` | 项目维护的主题兼容覆盖 |
| `scripts/validate_blog.sh` | 博客一键校验（生产/草稿双构建 + RSS + 站内链接 + diff 检查） |
| `scripts/export_wechat.py` | 博客文章一键转公众号（输出干净 Markdown + 主题预览 HTML） |
| `scripts/check_site.py` | 构建产物与站内链接检查 |
| `.agents/skills/` | 跨工具共用的写作技能，按任务读取 |
| `docs/` | 项目永久规范（`PROJECT_GUIDELINES.md`、`WRITING_SKILLS.md`、`IMAGE_PUBLISHING.md`） |

AI 从 [AGENTS.md](AGENTS.md) 开始；Claude、Gemini CLI、Cursor 和 Copilot 的入口均指向同一套规则。写文章前按 [技能路由](docs/WRITING_SKILLS.md) 选择技能，风格冲突以项目里的 `stop-slop` 为准。迁移后应检查客户端技能列表；目录存在不等于已经调用。

## 本地运行

```bash
git clone --recurse-submodules https://github.com/visiongem/Blog.git
cd Blog
brew install hugo
hugo version
hugo server -D
```

Hugo 使用 extended 版本，版本号以 [构建工作流](.github/workflows/deploy.yml) 为准；升级时同步验证本地与 CI。`brew install` 不保证安装的版本与 CI 相同，请先检查版本。已有克隆缺少主题时，运行 `git submodule update --init --recursive`。

打开命令输出的预览地址。`-D` 包含草稿，仅供本地检查。

## 写稿与配图

1. 使用 `hugo new content posts/article-slug.md` 创建博客文章。新文件使用英文小写短横线命名；旧文章路径保持原样。
2. 保留 `draft: true` 撰写和预览。公众号独立稿件可以只放在 `wechat/`，无需另建博客稿。
3. 按 [图片流程](docs/IMAGE_PUBLISHING.md) 上传配图到 BlogImages，验证公开链接后回填原稿。PicGo、Git 或 API 均可。
4. 已有博客和公众号两个版本时，同步需要共享的改动，保留各自排版。当前没有自动导出或推送公众号草稿箱的功能。
5. 正式发布博客时再设为 `draft: false`。公众号文章仍由作者自行发布；普通 Markdown 外链不能保证在公众号中可点击。

## 验证、导出与发布

博客一键校验：

```bash
bash scripts/validate_blog.sh
```

博客文章一键转公众号（技术/代码类自动套用 mdnice「前端之巅同款」`blueMountain` 主题，其他分类自动套用「萌绿」`cuteGreen` 主题；产物输出到被忽略的 `output/wechat-export/`）：

```bash
python3 scripts/export_wechat.py content/posts/article-slug.md
# 可选：手动指定主题或同时将干净 Markdown 复制到剪贴板
python3 scripts/export_wechat.py content/posts/article-slug.md --theme blueMountain --copy-md
```

构建目录应为空或专用于本次检查，避免旧文件掩盖失效链接。检查脚本需要 Python 3.9 或更新版本，以及与构建相同的 Hugo。

只暂存本次要发布的文件。例如：

```bash
git add -- content/posts/article-slug.md
git diff --cached
git commit -m "content: publish article-slug"
git push origin master
```

先核对暂存区，确保没有其他文章或草稿。推送 `master` 会自动部署，以 [GitHub Actions](https://github.com/visiongem/Blog/actions) 成功为准。PR 只进行验证，不部署；是否强制通过检查由仓库分支保护设置决定。

旧文章和图片可能已被外部引用，整理目录前先阅读项目规范。图片上传成功不代表博客或公众号已经发布。
