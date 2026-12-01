# PicGo Upload Workflow

## Configuration

Use the GitHub uploader with these settings:

| Setting | Value |
| --- | --- |
| Repository | `visiongem/BlogImages` |
| Branch | `master` |
| Custom domain | `https://cdn.jsdelivr.net/gh/visiongem/BlogImages@master` |
| Storage path | The article's exact asset directory, ending in `/` |

Enter the custom domain without leading or trailing whitespace. Keep the token in PicGo's local configuration; never copy it into repository files, screenshots, or documentation.

For a new article first archived in December 2026, an example storage path is:

```text
posts/2026/12/example-article/
```

Replace the example article slug before uploading. For an existing article, reuse its established asset directory, even if it is a legacy path. The project does not depend on a date-template plugin: enter literal year and month values. In particular, `{{date}}` must not be used as a new upload template.

Desktop PicGo, PicGo CLI, and editor integrations may use different configuration files. Verify the active uploader and destination in the tool that actually performs the upload.

## Per-article procedure

1. Find the article's existing asset directory or select its first archival year, month, and English slug according to PROJECT_GUIDELINES.md.
2. Open the active GitHub uploader settings in PicGo. Set the exact storage path and save the configuration. Ensure GitHub is the selected uploader.
3. Prepare descriptive English filenames locally, such as `cover.png` and `verification-flow.png`. Preserve existing remote files; choose `cover-v2.png` for a revision.
4. For predictable names, keep automatic timestamp renaming disabled. For clipboard images, use rename-before-upload or save and rename the image locally before uploading. Inspect any plugin that changes filenames or paths.
5. Upload only images for this article in the batch. The configured storage path is shared by subsequent uploads until changed.
6. Inspect each returned link for the correct directory, filename, and unexpected whitespace or literal placeholders. Open the link and verify the image before inserting it into the article.
7. Record the actual paths in IMAGE_INDEX.md. Manual PicGo uploads do not update the index automatically.
8. Before uploading the next article, change and save the destination path again. For later additions to the same article, reuse its original directory.

PicGo creates the file at the configured repository path; pre-creating empty folders on GitHub is unnecessary. Uploaded images are already remote and do not need another Git push. If also editing a local repository checkout, fetch and reconcile remote uploads before pushing documentation changes; preserve local work and avoid force pushes.

## Existing assets

Changing PicGo's storage-path setting affects subsequent uploads, not existing images. Leave all legacy paths intact, including previously created literal `{{date}}` directories. Fixing a setting does not authorize relocating old files or rewriting published links.

If an upload fails or a new CDN URL is not immediately accessible, inspect the remote file before retrying. Do not rename or overwrite an existing asset merely to work around a delivery problem.

## Official reference

[PicGo configuration documentation](https://docs.picgo.app/zh/gui/guide/config)
