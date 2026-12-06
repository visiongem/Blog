# Project Guidelines

## Authority and scope

AGENTS.md is the shared entry point. This document governs blog content and maintenance; IMAGE_PUBLISHING.md governs cross-repository image work. BlogImages owns asset naming and preservation rules. Tool-specific instruction files link to these sources instead of maintaining copies. WRITING_SKILLS.md owns writing-task routing into `.agents/skills/`; the project stop-slop skill resolves prose-style conflicts. Keep canonical rules in English and the contributor README in Chinese.

Inspect current tracked configuration for facts: `hugo.toml`, `archetypes/default.md`, `.github/workflows/deploy.yml`, and the PaperMod gitlink. Do not describe empty directories or dependency versions as permanent rules.

## Content and platforms

Use lowercase English hyphenated filenames for new posts. Preserve historical paths, filename case, explicit slugs, URLs, and aliases. New posts use the existing YAML archetype and remain drafts until publication is requested. Keep dates in Asia/Shanghai with an explicit `+08:00` offset. Preserve existing publication dates during maintenance.

Maintain manuscripts in `content/posts/` and `wechat/` as appropriate:

- **Single-source technical/knowledge posts:** Maintain new shared blog/WeChat articles in `content/posts/` and generate WeChat-ready output via `python3 scripts/export_wechat.py <post.md>` (auto-applies the `blueMountain` / 前端之巅同款 theme for code/technical categories and `cuteGreen` / 萌绿 for other categories; blockchain explainers use `cuteGreen` per `research/series/blockchain.md`). When explicitly asked to push to the WeChat Draft Box, run `python3 scripts/publish_wechat_draft.py <post.md>` (reads credentials from macOS Keychain service `妮K妮K妮-公众号-AppSecret` without storing or printing secrets, uploads images to WeChat media endpoints, creates a `news` draft, verifies via `/draft/get`, and records a local receipt under gitignored `output/`).
- **WeChat-only originals:** Maintain first-person narratives, holiday essays, and WeChat image posts (公众号贴图) directly under `wechat/` subdirectories without requiring a blog counterpart.
- **Existing paired versions:** When both `content/posts/` and `wechat/` already hold versions of the same article, pair them by article identity and preserve manual platform edits. Creating a draft in WeChat Draft Box never authorizes broadcasting or publishing it.

Directory boundaries:
- `docs/` holds permanent project guidelines and workflow rules only. Do not store per-article image prompts, research notes, or WeChat image-post drafts in `docs/`.
- `research/` holds reusable per-article research notes and image prompts worth keeping in Git.
- `output/` and `.playwright-mcp/` are gitignored local working outputs (generated images, WeChat exports, browser artifacts).

Use a clear title, a useful opening explanation, and descriptive image alt text. Keep new titles at or under 20 characters by default: WeChat image posts (贴图) have a strict 20-character maximum, and standard articles should also stay within 20 characters because they may be converted into image posts (exceeding 20 characters is allowed for standard articles only as an intentional exception when needed for click appeal). Explain technical terms for beginners. Source technical claims when checking accuracy. Keep platform reference formatting separate from factual content.

## Taxonomy and discovery

Use one primary category where possible. Reuse these established categories: Android, Flutter, KMP, Web, AI, 区块链, 投资科普, 工具, 思考, 杂谈, 碎碎念, 游戏, 访谈笔记. Android covers Android/Kotlin development; AI includes AI workflow articles; 投资科普 covers investment education. 思考 is for reflective essays, 碎碎念 for personal notes, 杂谈 for site updates or uncategorized commentary. Add a category only when an existing one does not fit.

Canonical mappings: Blockchain → 区块链; 投资 → 投资科普; AI 工作流 → AI; 工具指南 → 工具. Preserve retired taxonomy URLs using aliases on the destination term page. Keep distinct category concepts unless a deliberate migration establishes a new home.

Reuse existing tags for the same concept. Tags describe specific technologies or reader questions; categories describe broad subjects. Avoid adding a synonymous tag solely for spelling or language variations.

`content/topics.md` curates reading paths from existing published posts. Use Hugo `relref` links so missing targets fail builds. Check the production output too: a draft target can be absent from the public site. Preserve article URLs when adding a topic.

## URL compatibility

Before renaming or moving published content, record its actual generated URL. If a change is necessary, add an alias for that exact old URL in the same change. Never infer all URLs from filenames: explicit frontmatter and permalink configuration can override them. Check historical pagination and RSS routes when merging taxonomy terms.

Existing image paths and bytes remain unchanged; image revisions receive new filenames under BlogImages rules. Removing unused-looking assets is not safe evidence that external references no longer exist.

## Theme and configuration

Keep the theme pinned by its submodule commit. Use project `layouts/` overrides for narrow compatibility fixes, documented in `layouts/README.md`; do not edit the theme working tree as a substitute for a reproducible change. Reassess overrides when upgrading the theme and remove those made redundant by upstream fixes.

Hugo version is pinned in the workflow. Change it deliberately and run production and draft checks with that version. Keep PR validation read-only; deployments run only from master pushes or manual master runs. Branch protection is managed separately and must not be claimed enabled merely because CI exists.

## Validation and delivery

Run `bash scripts/validate_blog.sh` after changes to Hugo content or site configuration. It builds production and drafts into separate clean temporary directories, runs `python3 scripts/preserve_feeds.py <output-directory>` and `python3 scripts/check_site.py <output-directory>` on each, and finishes with `git diff --check`. The feed step copies current canonical RSS feeds to retired taxonomy feed URLs; maintain its mapping alongside taxonomy aliases. The checker covers required output files, root-relative same-site links, and accidental draft-only topic targets. It does not validate external websites, image delivery, article accuracy, or WeChat formatting. Verify image URLs using IMAGE_PUBLISHING.md.

Review `git diff --check`, changed paths, and the staged diff before committing. Stage explicit paths. Preserve unrelated staged or unstaged edits. For an already dirty checkout, use an isolated checkout based on the current remote branch; reconcile completed changes without overwriting unrelated work.

For site maintenance, compare generated public paths before and after changes. Preserve or redirect old pages, including pagination and feeds. A successful build alone does not establish compatibility.

Report local checks separately from GitHub checks and deployment. A requested image upload does not authorize a Blog push. When a push is authorized, confirm its remote result and do not claim deployment success without checking the workflow.
