# Blog Project Instructions

## Scope and language

This repository is the working home for both blog and WeChat article manuscripts. The publishing destination does not change where manuscripts are maintained. BlogImages is the separate public image repository, not a manuscript repository.

Respond to the user in Chinese. Keep canonical project rules and new asset paths in English; reader-facing Chinese documentation is welcome.

## Manuscripts and editing

- Blog articles live in `content/posts/`; WeChat-only originals (indie-dev handbooks/diaries under `wechat/indie-dev/`, occasional essays/holidays, and image posts under `wechat/image-posts/`) live in `wechat/`. Most blog and WeChat long articles are technical posts, alongside a smaller set of indie-dev handbooks and occasional other topics. Identify the intended file from the user's request and current content before editing.
- **WeChat image posts (贴图 / 小绿书):** Before picking a topic, searching news, summarizing copy, or preparing images for any image post, read [wechat/image-posts/AGENTS.md](wechat/image-posts/AGENTS.md) and the matching track's `AGENTS.md` (`hongguo-short-drama`, `wechat-os-updates`, `game-deals-news`, `tv-movie-calendar`, `ai-daily-tools`, `gold-finance-policy`, `app-deals-tips`, `everyday-life`). Keep only `wechat/image-posts/AGENTS.md` and track `AGENTS.md` files in Git; individual image-post drafts and local assets stay local (gitignored). When explicitly asked to push an image post to the WeChat Draft Box, run `python3 scripts/publish_wechat_image_post.py <copy.md>` (`article_type=newspic`, draft only).
- For new shared technical/knowledge articles, maintain `content/posts/` as the single source of truth and export WeChat-ready output via `python3 scripts/export_wechat.py <post.md>` (auto-applies `blueMountain` / 前端之巅同款 for code/technical categories and `cuteGreen` / 萌绿 for other categories). When the user explicitly asks to push a long-form article to the WeChat Official Account Draft Box, use `python3 scripts/publish_wechat_draft.py <post.md>` (reads AppID/AppSecret from macOS Keychain service `妮K妮K妮-公众号-AppSecret` or `WECHAT_APP_ID`/`WECHAT_APP_SECRET`, transfers body images via `/media/uploadimg`, uploads the cover via `/material/add_material`, writes a `news` draft via `/draft/add`, and verifies via `/draft/get`). Never broadcast or publish directly without explicit user action.
- Preserve existing file locations and platform-specific edits. A WeChat-only article does not require a blog counterpart, and an image task does not require duplicating an article.
- When both versions already exist, identify the pair by content and article identity, not only by matching filenames. Synchronize the requested shared changes while preserving each platform's formatting.
- Keep `docs/` strictly for permanent project guidelines. Place reusable per-article research notes and image prompts in `research/`; local temporary exports and generated images go in gitignored `output/`.
- Write beginner-friendly Chinese with concrete explanations. Verify technical claims against primary sources when reviewing accuracy; distinguish examples from actual events and facts from assumptions.
- Keep new titles within 20 characters by default for both articles and WeChat image posts (贴图). Image posts must strictly stay at or under 20 characters and avoid question-ending titles; regular articles should also stay within 20 characters (since articles may be converted into image posts), allowing up to 28 characters only as a deliberate exception when needed for click appeal. Use [.agents/skills/headline-craft/SKILL.md](.agents/skills/headline-craft/SKILL.md) when crafting or optimizing headlines.
- Preserve blog frontmatter and existing cover fields. Keep WeChat manuscripts suitable for copying into the editor; ordinary Markdown external links must not be described as guaranteed clickable there. Use numbered references with full URLs when providing references for manual WeChat copying.
- Preserve the current draft/publication state unless the user requests a change. Read [docs/PROJECT_GUIDELINES.md](docs/PROJECT_GUIDELINES.md) for content, taxonomy, stable URLs, theme maintenance, and build conventions.

## Writing skills

Before drafting, reviewing, polishing, or adapting an article or its title, read [docs/WRITING_SKILLS.md](docs/WRITING_SKILLS.md) and load the skill files selected for that task. Canonical project skills live in `.agents/skills/`. For conflicting prose-style guidance across articles and image posts, the project [stop-slop skill](.agents/skills/stop-slop/SKILL.md) (with `references/zh-patterns.md` for Chinese) takes precedence. Preserve factual accuracy and executable syntax. Read the project file explicitly if a global skill shares its name.

## Required image workflow

For image creation, upload, replacement, or link insertion in **either blog or WeChat manuscripts**, read and follow [docs/IMAGE_PUBLISHING.md](docs/IMAGE_PUBLISHING.md) before acting. This is the complete cross-repository workflow, including authorization, credentials, validation, article updates, and completion criteria.

- Publish article images to `visiongem/BlogImages`, branch `master`. Adding an image to this Blog checkout alone does not upload it to the image host.
- Before uploading, read the target BlogImages repository's `AGENTS.md`, `PROJECT_GUIDELINES.md`, and `IMAGE_INDEX.md`. Its current rules govern image naming, archival directories, revisions, and legacy URL protection. Read its `PICGO_WORKFLOW.md` as well if using PicGo.
- Locate the image repository by its Git remote. The current image repository rules are authoritative; this Blog repository keeps a source link, not duplicate rule files. If they cannot be accessed, complete local preparation and report the limitation before remote writes.
- Use an existing article asset directory when present. New directories follow `posts/YYYY/MM/article-slug/`; keep existing public image paths and bytes unchanged. Apply the detailed naming and revision rules from BlogImages.
- PicGo is optional. An authorized Git or API upload is equally valid. Upload only the intended publication-ready assets and associated index changes.
- Complete the work through verified public image URLs, insertion into the intended manuscript and any existing corresponding version, and an updated image index. Report pending verification or unsynced changes explicitly.

## Validation and publication

Review the scoped diff and preserve unrelated staged and unstaged user work. After changes to blog article content or site configuration, run `bash scripts/validate_blog.sh` (runs Astro production and draft builds into temporary directories, feed preservation, site link checks, rule integrity checks via `python3 scripts/lint_content.py --rules`, and `git diff --check`). For WeChat-only articles and image posts, run `python3 scripts/lint_content.py <file>` to check title limits, topic tags, image paths, and AI-tell patterns; a blog build does not validate WeChat manuscripts.

Uploading requested images and updating manuscript references does not by itself authorize pushing the Blog repository or publishing to WeChat. A push to this blog's `master` triggers site deployment. Keep credentials outside manuscripts and repository files, and report separately what was edited locally, uploaded, verified, and published.
