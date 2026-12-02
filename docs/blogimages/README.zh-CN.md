# BlogImages

[English](README.md) | **简体中文**

这是博客文章的公共图床仓库，用于保存博客及其他平台共用的图片。可以通过 PicGo 上传，也可以由 AI 使用 Git 或 GitHub API 上传。

## 目录和命名规范

新增、修改、登记或整理图片前，请先阅读 [项目规范（英文）](PROJECT_GUIDELINES.md)。**已经上传的图片保持原来的路径、文件名和内容，避免影响已发布文章中的图片链接。**

新文章的图片按下面的结构存放：

```text
posts/YYYY/MM/article-slug/image-name.ext
```

例如：

```text
posts/2026/12/screenshot-verification/cover.png
posts/2026/12/screenshot-verification/verification-flow.png
shared/branding/logo-v1.png
```

- `YYYY/MM` 是文章图片首次归档的年月，按北京时间计算，月份使用两位数字。
- `article-slug` 是文章的固定英文标识；文章文件名符合规范时，使用去掉扩展名后的文件名。
- 同一篇文章以后补充图片，仍放在原目录里，不随月份或标题变化迁移。
- 目录和图片名使用小写英文字母、数字和连字符，例如 `verification-flow.png`。
- 有意供多篇文章共用的图片放在 `shared/<purpose>/`，例如 `shared/branding/`。
- 已发布图片需要修改时，另存为 `cover-v2.png` 等新文件，保留旧文件。

中文说明和图片中的中文文字不受英文命名要求限制。项目规则原文保持英文，方便不同 AI 工具共用；中文版说明应与规则原文保持一致。

## 使用 PicGo 上传

具体操作和常见配置问题见 [PicGo 上传说明（英文）](PICGO_WORKFLOW.md)。

| 设置项 | 值 |
| --- | --- |
| 仓库 | `visiongem/BlogImages` |
| 分支 | `master` |
| 自定义域名 | `https://cdn.jsdelivr.net/gh/visiongem/BlogImages@master` |
| 上传路径 | `posts/YYYY/MM/article-slug/` |

上传前，需要把 `YYYY`、`MM` 和 `article-slug` 换成实际值，例如 `posts/2026/12/screenshot-verification/`。**这是一种目录约定，不是 PicGo 会自动替换的模板。**

每次更换文章，都要检查当前上传路径。PicGo 上传会直接写入 GitHub；规范文档不会自动修改 PicGo 的配置，也不会自动更新图片索引。

## 图片链接

新目录下的图片链接格式如下：

```text
https://cdn.jsdelivr.net/gh/visiongem/BlogImages@master/posts/2026/12/screenshot-verification/cover.png
```

这只是命名示例，不代表该图片已存在。上传后，需要确认链接实际打开的是对应图片，再放进文章。

旧目录里的图片继续使用原链接。整理目录规范不意味着可以移动或删除旧图片，外部平台上的文章可能仍在引用它们。

## 查找和登记图片

[图片索引](IMAGE_INDEX.md) 用于记录文章与图片目录的对应关系。上传新图片后，应登记准确的目录和文件名。

旧图片可以逐步补充到索引中，登记时保留原路径。索引不一定已经收录全部历史图片。

## 让 AI 帮忙上传

[AGENTS.md](AGENTS.md) 是 AI 的项目规则入口。仓库也为 Claude、Cursor 和 Copilot 提供了指向同一套规则的入口文件。

涉及文章配图时，AI 还应读取关联 Blog 仓库中的 [图片发布流程](https://github.com/visiongem/Blog/blob/master/docs/IMAGE_PUBLISHING.md)，按流程完成上传、验证图片链接，并把链接填入对应文章。

你可以这样交代：

> 先读取并遵守项目根目录的 AGENTS.md，把这篇文章的图片上传到 BlogImages，按规范命名和归档，验证链接后回填文章。

不同 AI 工具读取项目规则的方式可能不同，不能保证每个工具都会自动加载。对于不会自动读取的工具，需要明确要求它先看规则。

PicGo 不是必需的，AI 也可以使用已获授权的 Git 或 GitHub API 上传。规范文档本身不提供上传程序或访问权限；凭据应保存在本地，不要写入这个公开仓库。
