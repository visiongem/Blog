# BlogImages

Public image assets for blog articles and cross-platform publishing, uploaded through PicGo or other repository workflows.

## Project conventions

Read [PROJECT_GUIDELINES.md](PROJECT_GUIDELINES.md) before adding, revising, indexing, or organizing images. Existing image paths and files are preserved for compatibility with published links.

New article images use `posts/YYYY/MM/article-slug/image-name.ext`. Dates reflect first archival in Asia/Shanghai time. Shared assets use `shared/<purpose>/`.

```text
posts/2026/12/screenshot-verification/cover.png
posts/2026/12/screenshot-verification/verification-flow.png
shared/branding/logo-v1.png
```

Directory and asset names use lowercase English words separated by hyphens. Article titles may change; published asset paths remain stable.

For the upload procedure and configuration pitfalls, read [PICGO_WORKFLOW.md](PICGO_WORKFLOW.md).

## PicGo configuration

| Setting | Value |
| --- | --- |
| Repository | visiongem/BlogImages |
| Branch | master |
| Custom domain | https://cdn.jsdelivr.net/gh/visiongem/BlogImages@master |
| Upload path | posts/YYYY/MM/article-slug/ |

Replace `YYYY`, `MM`, and `article-slug` with actual values before upload. The path above describes the convention; it is not a PicGo template expression. Check the resolved destination before uploading.

## Public image URLs

```text
https://cdn.jsdelivr.net/gh/visiongem/BlogImages@master/posts/2026/12/screenshot-verification/cover.png
```

This is a naming example, not a published asset. Preserve existing links to legacy directories. New documentation does not authorize moving or deleting their images.

## Asset index

Use [IMAGE_INDEX.md](IMAGE_INDEX.md) to find article assets and record new uploads. Legacy assets can be indexed progressively without changing their paths.

## AI-assisted uploads

[AGENTS.md](AGENTS.md) is the assistant entry point. Claude, Cursor, and Copilot entry files reference the same rules. For article tasks, the associated Blog repository contains `docs/IMAGE_PUBLISHING.md`, which covers upload verification and inserting URLs into the intended article. Assistants that do not automatically load project instructions must be explicitly directed to AGENTS.md. Documentation provides instructions; it does not install an uploader or grant credential access.
