# BlogImages Project Guidelines

## Scope

This repository stores public image assets shared by blog posts and other publishing platforms. Stable image URLs take priority over directory consistency.

These conventions apply to new uploads. Existing files and paths remain unchanged.

## Directory structure

Store new article images under:

```text
posts/YYYY/MM/article-slug/image-name.ext
```

Example:

```text
posts/
  2026/
    12/
      screenshot-verification/
        cover.png
        context-comparison.png
        verification-flow.png
        cover-v2.png
shared/
  avatar/
    author-v1.png
  branding/
    logo-v1.png
```

- Use the year and month of the article's first image archival, based on Asia/Shanghai time.
- Zero-pad months: `01` through `12`. Create directories only when needed.
- Keep all subsequent images for that article in its original directory, including revisions added in later months or years.
- Match the article slug to its stable Markdown filename without the extension where that filename already follows the naming rules below. Otherwise choose an English slug once and record the association in the index.
- Preserve the directory when the article title, category, publication date, or platform changes.
- Use `shared/` only for assets intentionally reused across articles. Organize shared assets by purpose, without date directories.

## Naming and language

- Write project documentation, directory names, filenames, and metadata field names in English.
- Use lowercase ASCII letters, digits, and hyphens for new asset names: `verification-flow.png`.
- Use descriptive roles such as `cover`, `process`, `comparison`, or `architecture`. Use numbered sequences only when order matters, such as `step-01-login.png`.
- Avoid spaces, Chinese path names, unexplained abbreviations, and unresolved template placeholders such as `{{date}}`.
- Keep file extensions lowercase and consistent with the actual image format.
- Repository documentation may use conventional uppercase filenames such as `README.md`, `AGENTS.md`, and `PROJECT_GUIDELINES.md`.
- Chinese text inside images and original article titles in index records are allowed. They are content, not naming conventions.

## Existing URL protection

- Preserve every existing image's path, filename, capitalization, and bytes.
- Keep existing category directories and unusual paths, including literal `{{date}}` directories, in place. Record them in the index instead of renaming them.
- Do not move legacy files into a new `legacy/` directory; moving them changes their URLs.
- Do not delete an image merely because no local blog post references it. External articles may still use it.
- Preserve the repository name and the `master` branch used by existing image URLs. Changes to repository visibility or delivery configuration require a separate compatibility review.
- Treat any already committed image as potentially externally referenced. Cleanup requires explicit owner instructions about the specific files.

## Revisions

- Publish a revised image under a new filename, such as `cover-v2.png` or `verification-flow-v3.png`.
- Preserve earlier versions. Update references only in the articles intentionally being revised.
- Avoid names such as `final`, `latest`, and `final-final`.
- Optimize dimensions, compression, and file size before first upload. Later optimization of a published image also creates a new version.
- Keep editable source files and unused generation candidates outside the public delivery directories unless they are intentionally published assets.

## Image index

Maintain a root `IMAGE_INDEX.md` as images are added or legacy images are catalogued. Use one row per article or shared asset group:

```markdown
| Article slug | Original title | Asset directory | Files | Notes |
| --- | --- | --- | --- | --- |
| screenshot-verification | Example article title | posts/2026/12/screenshot-verification/ | cover.png; verification-flow.png | First archived in December 2026 |
```

- Use English column names. Preserve original article titles in their original language for searching.
- Record exact repository-relative paths, including legacy spelling and case.
- Index legacy assets at their actual locations; cataloguing does not authorize moving them.
- Keep the article association stable even when a display title changes.

## Public links and platform copies

The existing delivery pattern is:

```text
https://cdn.jsdelivr.net/gh/visiongem/BlogImages@master/<repository-relative-path>
```

- Check the exact path and case before inserting a URL into an article.
- Keep the original repository/CDN URL in the source article. A platform-specific export may upload a copy and substitute that platform's URL in the generated output.
- Store platform upload mappings outside the image itself; platform copies do not replace the canonical asset.
- Store credentials and access tokens outside this public repository.

## PicGo uploads

PicGo uploads directly to GitHub. Repository Markdown guidelines do not configure PicGo automatically. See [PICGO_WORKFLOW.md](PICGO_WORKFLOW.md) before uploading through the desktop app, a CLI, or an editor integration.

## Upload workflow

1. Identify the article's existing asset directory, or create its first `posts/YYYY/MM/article-slug/` directory.
2. Select publication-ready images and apply the English naming rules.
3. Check for existing filenames. Use a new version name instead of overwriting.
4. Inspect the images for legibility and intended crop. For article covers, keep essential text and subjects safe for the target platform's crops without drawing a crop frame into the artwork.
5. Add or update the image index with exact paths and article associations.
6. Review the diff: all legacy image paths and bytes must remain unchanged.
7. After an authorized upload or push, verify that each new public URL loads the expected image before using it in published content. PicGo uploads already write to the remote repository; they do not require a separate local Git push.

Documentation changes and local preparation do not by themselves authorize a commit, push, or publication.
