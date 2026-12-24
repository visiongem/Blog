#!/usr/bin/env python3
"""Push a WeChat image post (贴图 / article_type=newspic) copy.md to the Draft Box.

Reuses macOS Keychain / env credential loading from publish_wechat_draft.py,
parses title, ## 发布配文, and ## 发图顺序 from copy.md, uploads each image via
/material/add_material?type=image, creates (or updates with --update) a newspic
draft via /draft/add (/draft/update), verifies via /draft/get, and writes a
local receipt under gitignored output/.

This script ONLY creates or updates drafts; it never publishes or broadcasts.
"""
import argparse
import json
import os
import random
import re
import string
import sys
import time
from pathlib import Path
from typing import Dict, List, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import lint_content  # noqa: E402
import publish_wechat_draft as pwd  # noqa: E402


def parse_copy_md(copy_path: Path) -> Tuple[str, str, List[Path]]:
    """Return (title, plain_content, resolved_image_paths) from a copy.md file."""
    text = copy_path.read_text(encoding="utf-8")
    lines = text.splitlines()

    title = ""
    for line in lines:
        s = line.strip()
        if s.startswith("# ") and not s.startswith("## "):
            title = s[2:].strip()
            break
    if not title:
        raise ValueError(f"未在 {copy_path} 中找到一级标题（# 标题）。")

    m_body = re.search(r"^##\s+发布配文\s*\n(.*?)(?=^##\s+|\Z)", text, re.M | re.S)
    if not m_body:
        raise ValueError(f"未在 {copy_path} 中找到「## 发布配文」区块。")
    content = m_body.group(1).strip()
    if not content:
        raise ValueError(f"{copy_path} 的「## 发布配文」为空。")

    m_imgs = re.search(r"^##\s+发图顺序\s*\n(.*?)(?=^##\s+|\Z)", text, re.M | re.S)
    if not m_imgs:
        raise ValueError(f"未在 {copy_path} 中找到「## 发图顺序」区块。")
    imgs_block = m_imgs.group(1)

    raw_refs: List[str] = []
    for line in imgs_block.splitlines():
        s = line.strip()
        if not s or not re.match(r"^(?:\d+\.|[-*])\s+", s):
            continue
        m_link = re.search(r"\[[^\]]+\]\(([^)]+)\)", s)
        if m_link:
            raw_refs.append(m_link.group(1).strip())
            continue
        m_code = re.search(r"`([^`]+)`", s)
        if m_code:
            raw_refs.append(m_code.group(1).strip())

    if not raw_refs:
        raise ValueError(f"未在 {copy_path} 的「## 发图顺序」中解析到图片路径。")
    if len(raw_refs) > 20:
        raise ValueError(f"微信贴图最多支持 20 张图片，当前有 {len(raw_refs)} 张。")

    resolved: List[Path] = []
    for ref in raw_refs:
        p = Path(ref)
        if not p.is_absolute():
            p = (copy_path.parent / p).resolve()
        if not p.is_file():
            raise FileNotFoundError(f"图片文件不存在: {p}（引用自 {ref}）")
        resolved.append(p)

    return title, content, resolved


TOPIC_LINE_RE = re.compile(r"^#[^#\s＃]+(?:\s+#[^#\s＃]+)*$")


def _to_base36(n: int) -> str:
    chars = "0123456789abcdefghijklmnopqrstuvwxyz"
    out: List[str] = []
    while n:
        n, r = divmod(n, 36)
        out.append(chars[r])
    return "".join(reversed(out)) or "0"


def _make_topic_id() -> str:
    ts = _to_base36(int(time.time() * 1000))
    rnd = "".join(random.choices(string.ascii_lowercase + string.digits, k=6))
    return f"{ts}-{rnd}"


def format_wechat_topics(content: str) -> Tuple[str, int]:
    """Convert standalone `#tag1 #tag2` lines into WeChat native wx_topic_link anchors."""
    out_lines: List[str] = []
    topic_count = 0
    for line in content.splitlines():
        stripped = line.strip()
        if stripped and TOPIC_LINE_RE.fullmatch(stripped):
            tags = stripped.split()
            anchors = [
                (
                    f'<a class="wx_topic_link" topic-id="{_make_topic_id()}" '
                    f'style="color: var(--weui-LINK) !important;" '
                    f'data-topic="1" data-recommend="">{tag}</a>'
                )
                for tag in tags
            ]
            out_lines.append(" ".join(anchors))
            topic_count += len(tags)
        else:
            out_lines.append(line)
    return "\n".join(out_lines), topic_count


def receipt_path_for(copy_path: Path, repo_root: Path) -> Path:
    """Derive a gitignored receipt path under output/image-posts/..."""
    try:
        rel = copy_path.resolve().parent.relative_to((repo_root / "wechat" / "image-posts").resolve())
        return repo_root / "output" / "image-posts" / rel / "draft-receipt.json"
    except ValueError:
        return repo_root / "output" / "image-posts" / copy_path.parent.name / "draft-receipt.json"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Path to copy.md or a directory containing copy.md")
    parser.add_argument(
        "--keychain-service",
        default=os.environ.get("WECHAT_KEYCHAIN_SERVICE", pwd.DEFAULT_KEYCHAIN_SERVICE),
        help="macOS Keychain service name storing AppID/AppSecret",
    )
    parser.add_argument("--dry-run", action="store_true", help="Validate copy.md and images without calling WeChat API")
    parser.add_argument("--strict", action="store_true", help="Fail if content lint reports any warnings")
    parser.add_argument("--update", action="store_true", help="Update existing draft recorded in draft-receipt.json")
    parser.add_argument("--reupload-images", action="store_true", help="Force re-uploading images even on --update")
    parser.add_argument("--media-id", default="", help="Explicit draft media_id to update (implies --update)")
    parser.add_argument("--force", action="store_true", help="Create a new draft even if a local receipt already exists")
    args = parser.parse_args()

    repo_root = SCRIPT_DIR.parent
    src = args.source if args.source.is_absolute() else (repo_root / args.source)
    if src.is_dir():
        for name in ("copy.md", "文案.md"):
            cand = src / name
            if cand.is_file():
                src = cand
                break
    if not src.is_file():
        print(f"Error: file not found: {src}", file=sys.stderr)
        return 1

    lint_errors, lint_warnings, _ = lint_content.lint_image_post(src)
    for w in lint_warnings:
        print(f"WARN : {w}", file=sys.stderr)
    if lint_errors:
        for e in lint_errors:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1
    if args.strict and lint_warnings:
        print("Error: --strict enabled and lint warnings were found.", file=sys.stderr)
        return 1

    title, raw_content, img_paths = parse_copy_md(src)
    if len(title) > 20:
        print(f"Error: 贴图标题超过 20 字上限（当前 {len(title)} 字）: {title}", file=sys.stderr)
        return 1

    content, topic_count = format_wechat_topics(raw_content)
    receipt_path = receipt_path_for(src, repo_root)

    print(f"Source   : {src}")
    print(f"Title    : {title} ({len(title)} chars)")
    print(f"Content  : {len(raw_content)} chars (topics={topic_count})")
    print(f"Images   : {len(img_paths)}")
    for idx, p in enumerate(img_paths, 1):
        print(f"  [{idx}] {p}")
    print(f"Receipt  : {receipt_path}")

    if args.dry_run:
        print("DRY RUN OK: WeChat API not called.")
        return 0

    existing_receipt: Dict[str, object] = {}
    if receipt_path.is_file():
        try:
            existing_receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        except Exception:
            existing_receipt = {}

    do_update = bool(args.update or args.media_id)
    target_media_id = args.media_id.strip() or str(existing_receipt.get("draft_media_id") or "")
    if do_update and not target_media_id:
        print(f"Error: --update requested but no draft_media_id found in {receipt_path}.", file=sys.stderr)
        return 1
    if not do_update and receipt_path.is_file() and not args.force:
        print(
            f"Skip: draft receipt already exists at {receipt_path}. "
            "Use --update to update in place, or --force to create a new draft.",
            file=sys.stderr,
        )
        return 1

    token = pwd.get_access_token(args.keychain_service)

    # 1. Reuse existing image_media_ids on --update unless --reupload-images or image count changed
    existing_ids = existing_receipt.get("image_media_ids")
    if (
        do_update
        and not args.reupload_images
        and isinstance(existing_ids, list)
        and len(existing_ids) == len(img_paths)
        and all(isinstance(x, str) and x for x in existing_ids)
    ):
        image_media_ids = list(existing_ids)
    else:
        image_media_ids = []
        for img_path in img_paths:
            img_bytes, img_name, img_mime = pwd.load_image_bytes(str(img_path), repo_root, src.parent.name)
            up_resp = pwd.upload_multipart(
                "/material/add_material",
                token,
                img_bytes,
                img_name,
                img_mime,
                {"type": "image"},
            )
            mid = str(up_resp.get("media_id") or "")
            if not mid:
                raise RuntimeError(f"上传永久图片素材失败（未返回 media_id）: {img_path}")
            image_media_ids.append(mid)

    # 2. Build newspic draft payload (strictly draft-only, never publish)
    article = {
        "article_type": "newspic",
        "title": title,
        "content": content,
        "image_info": {
            "image_list": [{"image_media_id": mid} for mid in image_media_ids],
        },
        "need_open_comment": 1,
        "only_fans_can_comment": 0,
    }

    if do_update:
        pwd.post_api(
            "/draft/update",
            query={"access_token": token},
            payload={"media_id": target_media_id, "index": 0, "articles": article},
        )
        draft_media_id = target_media_id
        action = "UPDATED"
    else:
        add_resp = pwd.post_api(
            "/draft/add",
            query={"access_token": token},
            payload={"articles": [article]},
        )
        draft_media_id = str(add_resp.get("media_id") or "")
        if not draft_media_id:
            raise RuntimeError("微信接口未返回草稿 media_id。")
        action = "CREATED"

    # 3. Verify via /draft/get
    detail = pwd.post_api("/draft/get", query={"access_token": token}, payload={"media_id": draft_media_id})
    items = detail.get("news_item") or []
    if not isinstance(items, list) or len(items) != 1:
        raise RuntimeError(f"读回草稿条目数异常: {len(items) if isinstance(items, list) else items}")
    saved = items[0]
    saved_type = str(saved.get("article_type") or "")
    saved_imgs = (saved.get("image_info") or {}).get("image_list") or []
    saved_content = str(saved.get("content") or "")
    saved_topics = len(re.findall(r'class="wx_topic_link"', saved_content))
    verified = (
        saved_type == "newspic"
        and saved.get("title") == title
        and len(saved_imgs) == len(image_media_ids)
        and saved_topics == topic_count
    )

    receipt_path.parent.mkdir(parents=True, exist_ok=True)
    receipt = {
        "source": str(src.relative_to(repo_root)),
        "article_type": "newspic",
        "title": title,
        "draft_media_id": draft_media_id,
        "image_media_ids": image_media_ids,
        "saved_article_type": saved_type,
        "saved_image_count": len(saved_imgs),
        "saved_topic_links": saved_topics,
        "verified": verified,
    }
    receipt_path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Action   : {action}")
    print(f"Draft ID : {draft_media_id}")
    print(f"Verified : {verified} (type={saved_type}, images={len(saved_imgs)}, topics={saved_topics})")
    print(f"Receipt  : {receipt_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
