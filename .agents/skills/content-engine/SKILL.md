---
name: content-engine
description: Adapt an existing article for the blog, WeChat public account, Zhihu, or another explicitly requested publishing platform. Use for platform conversion or multiple requested versions, not automatic creation of extra manuscripts.
---

# Content Adaptation

## Shared source

Read AGENTS.md and identify the source manuscript and requested destinations. Preserve its factual claims and author intent. Use `../stop-slop/SKILL.md` as the style authority. Read `../brand-voice/SKILL.md` only when the user requests new voice analysis; reuse an existing confirmed profile otherwise.

Create only the requested versions. A single article may serve multiple platforms; do not invent different claims or rewrite everything merely to make copies look different. Preserve intentional platform edits in existing versions.

## Platform formats

- **Blog:** Keep the existing YAML frontmatter and cover fields, avoid a duplicate body H1, and preserve its current draft state. Markdown source links are appropriate. Follow the project's Astro validation (`bash scripts/validate_blog.sh`).
- **WeChat:** Prepare a copy-ready title and body without YAML frontmatter. Use short readable paragraphs and headings where useful. For external references, use numbered references with full URLs on separate lines; do not promise that Markdown external links will be clickable after pasting. Keep code readable and flag formatting that needs checking in the editor. Preserve an existing author signature, but add no new call to action without user direction.
- **Zhihu:** Adapt the opening to the requested question or article format. Preserve source attribution and clearly distinguish original text from quotation. Check current editor capabilities when a particular rendering feature matters rather than assuming Markdown will import unchanged.
- **Other platforms:** Adapt only after identifying the requested medium and its relevant limitations. Do not add a campaign, posting calendar, social thread, or video script unless requested.

## Images and publication

Read docs/IMAGE_PUBLISHING.md for image work. Keep canonical BlogImages URLs in manuscripts. A platform export may substitute uploaded platform copies without replacing the source asset. Cover crops must retain the essential subject and text.

For converting a blog post in `content/posts/` to a WeChat-ready package (clean Markdown + styled HTML preview), use `python3 scripts/export_wechat.py <post.md>` (auto-selects `blueMountain` / 前端之巅同款 for code/technical posts and `cuteGreen` / 萌绿 for other categories). Only when the user explicitly requests pushing to the WeChat Draft Box, run `python3 scripts/publish_wechat_draft.py <post.md>` (long-form `news` draft only, never broadcast). Delivering an adapted manuscript or export does not imply it was uploaded or published. Report the files prepared, meaningful changes, references, and any manual editor verification still needed.
