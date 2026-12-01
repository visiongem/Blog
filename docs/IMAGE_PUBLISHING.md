# Article Image Publishing

## Purpose and authorization

Use this workflow regardless of the AI assistant or upload tool. The owner prefers completed article-image work: prepare images, upload them to `visiongem/BlogImages`, verify public URLs, and insert those URLs into the intended article.

When the user requests images for a specific article or asks to upload or insert them, this workflow includes uploading the task's publication-ready images and updating that article. Do not ask again solely because PicGo or a GitHub API writes image files remotely. A discussion of image ideas, a review request, or a documentation change does not trigger uploads.

Image-upload authorization does not include publishing the blog, pushing unrelated files, sending a WeChat article, deleting existing assets, or changing repository settings. Follow narrower instructions from the user when provided.

## Sources of truth

- Manuscript home: this Blog repository for every publishing destination. Blog articles live in `content/posts/`; WeChat manuscripts live in `wechat/`, including existing subdirectories. An article may have one or both versions. Use the intended existing manuscript; do not require a blog counterpart for a WeChat-only article.
- Image repository: `https://github.com/visiongem/BlogImages`, branch `master`.
- Public URL base: `https://cdn.jsdelivr.net/gh/visiongem/BlogImages@master`.
- Image naming and preservation rules: `PROJECT_GUIDELINES.md` in BlogImages.
- Image inventory: `IMAGE_INDEX.md` in BlogImages.

Locate a BlogImages checkout through its Git remote, not a fixed machine-specific path. A sibling `../BlogImages` checkout may exist. If absent, read the rules from the remote repository using an available authenticated tool or create a local checkout. Before remote writes, read its current `AGENTS.md`, `PROJECT_GUIDELINES.md`, and `IMAGE_INDEX.md`; reconcile a stale local rules copy with the remote version without discarding local work. The source links under `docs/blogimages/` locate the authoritative rules; do not maintain duplicate rule copies in Blog. If the current rules cannot be accessed, finish local preparation and report the limitation before uploading. Report an access limitation rather than guessing that an upload succeeded.

## Workflow

1. Read the target article and its frontmatter. Identify the cover and each illustration's intended position. Preserve existing text, manually inserted images, and unrelated edits. If the target cannot be inferred, ask which article to update before uploading.
2. Find the article's existing image directory from its references and the image index. Preserve established directories. For a new article with no asset directory, use `posts/YYYY/MM/article-slug/`, with the first archival month in Asia/Shanghai time. Subsequent images stay in that directory. Use lowercase English filenames with hyphens.
3. Prepare and visually inspect publication-ready assets. Default article illustrations and source covers to 16:9 unless the user specifies otherwise. Keep cover text and the main subject safe for a central square crop without drawing a square frame. Check additional platform crops when exporting.
4. Check the remote target before uploading. Reuse an existing matching asset if its contents are identical. If a filename exists with different contents, choose a new version such as `cover-v2.png`; preserve the original bytes. After an ambiguous upload failure, check the remote target before retrying.
5. Use an available authorized uploader: PicGo, a GitHub connector/API, or a scoped Git workflow. PicGo is convenient but not required. Confirm repository, branch, exact destination, and final filename. Prefer per-operation settings; avoid changing shared global uploader settings or uploading unrelated files. Read BlogImages/PICGO_WORKFLOW.md when using PicGo.
6. Load credentials from an existing authorized local configuration or credential store without printing them. Never put tokens in Markdown, committed configuration, logs, URLs shown to the user, or shell arguments. If access is missing, finish local preparation and explain the specific setup needed. Do not ask the user to paste a token into chat.
7. Verify each uploaded asset exists at the intended remote path and that its public URL returns the intended decodable image, not an error page. Where practical compare dimensions and a content hash to the local asset. A constructed URL or an upload success message alone is insufficient. If CDN verification fails, retain the asset and report the pending verification; do not claim the article is ready.
8. Insert verified URLs at the intended positions with meaningful alt text in the article's language. Update an existing frontmatter cover reference when applicable. Keep canonical BlogImages URLs in the source article; platform exports may substitute platform-hosted copies separately.
9. Look for an existing corresponding version in `content/posts/` or `wechat/` (including subdirectories), whichever destination the task started from. Confirm the pairing by content and article identity; filenames can differ. Update corresponding image references in that version too, preserving platform formatting and user edits. If the pairing is uncertain, update only the confirmed target and report the ambiguity. Do not create a duplicate prose version solely to upload an image. The future single-source export pipeline is not assumed to exist.
10. Record the exact article association, directory, and filenames in BlogImages/IMAGE_INDEX.md. If uploading through a tool without a local commit workflow, save the index update locally and explicitly report any unsynced index changes. Never include unrelated documentation changes in an image upload.
11. Inspect the diff: only intended article references and index entries change; legacy assets remain intact. Run a Hugo draft build after changes to Hugo article content using a temporary output directory. For WeChat-only changes, check image references and copy-ready formatting directly; Hugo does not validate these manuscripts. Report uploaded images, updated articles, validation results, and anything still pending. Do not claim that remote files, public URLs, or WeChat drafts were verified without checking them.

## Completion

Article-image work is complete when the intended images are uploaded and verified, their links are inserted into the correct article versions, and the relevant index and build checks are accounted for. Keep blog publication separate unless the user has also requested it.
