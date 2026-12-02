#!/usr/bin/env python3
"""Push a blog Markdown article to the WeChat Official Account Draft Box (article_type=news).

Reads credentials securely from environment variables or macOS Keychain
(service: 妮K妮K妮-公众号-AppSecret), renders WeChat-compatible inline-styled HTML
reusing scripts/export_wechat.py, uploads body images via /media/uploadimg and cover
via /material/add_material, creates a draft via /draft/add, and verifies via /draft/get.

This script ONLY creates drafts; it never publishes or broadcasts articles.
"""
import argparse
import html as html_lib
import json
import mimetypes
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlparse
from urllib.request import ProxyHandler, Request, build_opener
from uuid import uuid4

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import export_wechat  # noqa: E402


API_BASE = "https://api.weixin.qq.com/cgi-bin"
DEFAULT_KEYCHAIN_SERVICE = "妮K妮K妮-公众号-AppSecret"
DEFAULT_AUTHOR = "妮K妮K妮"
APP_ID_RE = re.compile(r"wx[0-9a-fA-F]{16}")
DIRECT_OPENER = build_opener(ProxyHandler({}))

THEME_STYLES: Dict[str, Dict[str, str]] = {
    "cuteGreen": {
        "section": 'font-size:16px;color:#333333;padding:0 8px;line-height:1.75;letter-spacing:0.03em;word-break:break-word;text-align:left;font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Helvetica Neue",sans-serif;',
        "p": "font-size:15px;padding-top:6px;padding-bottom:6px;margin:0 0 10px 0;line-height:1.8;color:#333333;",
        "h2": "margin:28px 0 14px 0;padding:4px 0 4px 12px;border-left:4px solid #35b378;font-size:18px;font-weight:bold;color:#1e242b;line-height:1.5;background-color:#f2fbf7;",
        "h3": "margin:20px 0 10px 0;font-size:16px;font-weight:bold;color:#1d8a6e;line-height:1.5;",
        "ul": "margin:10px 0 14px 0;padding-left:22px;color:#333333;font-size:15px;line-height:1.8;",
        "ol": "margin:10px 0 14px 0;padding-left:22px;color:#333333;font-size:15px;line-height:1.8;",
        "li": "margin:6px 0;line-height:1.8;color:#333333;font-size:15px;",
        "blockquote": "margin:14px 0;padding:10px 14px;border-left:4px solid #35b378;background-color:#f4fbf7;color:#4a5568;font-size:14px;line-height:1.7;",
        "strong": "color:#1d8a6e;font-weight:bold;",
        "em": "color:#666666;font-style:italic;font-size:14px;",
        "code": "font-family:Menlo,Consolas,monospace;font-size:13px;background-color:#eef7f3;color:#1d8a6e;padding:2px 5px;border-radius:3px;",
        "pre": "background-color:#f6f8fa;padding:12px 14px;border-radius:6px;overflow-x:auto;font-size:13px;line-height:1.6;margin:14px 0;",
        "hr": "border:none;border-top:1px solid #d9ebe2;margin:22px 0;",
        "table": "width:100%;border-collapse:collapse;margin:14px 0;font-size:14px;line-height:1.6;",
        "th": "border:1px solid #cde5da;background-color:#eaf7f1;color:#1e242b;font-weight:bold;padding:8px 10px;text-align:left;",
        "td": "border:1px solid #d9ebe2;padding:8px 10px;color:#333333;text-align:left;",
        "figure": "margin:18px 0;text-align:center;",
        "img": "max-width:100%;height:auto;border-radius:6px;display:block;margin:0 auto;",
        "figcaption": "margin-top:8px;font-size:13px;color:#888888;text-align:center;line-height:1.5;",
    },
    "blueMountain": {
        "section": 'font-size:16px;color:#2b2b2b;padding:0 8px;line-height:1.75;letter-spacing:0.03em;word-break:break-word;text-align:left;font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Helvetica Neue",sans-serif;',
        "p": "font-size:15px;padding-top:6px;padding-bottom:6px;margin:0 0 10px 0;line-height:1.8;color:#2b2b2b;",
        "h2": "margin:28px 0 14px 0;padding:4px 0 4px 12px;border-left:4px solid #2b6cb0;font-size:18px;font-weight:bold;color:#1a365d;line-height:1.5;background-color:#ebf4ff;",
        "h3": "margin:20px 0 10px 0;font-size:16px;font-weight:bold;color:#2b6cb0;line-height:1.5;",
        "ul": "margin:10px 0 14px 0;padding-left:22px;color:#2b2b2b;font-size:15px;line-height:1.8;",
        "ol": "margin:10px 0 14px 0;padding-left:22px;color:#2b2b2b;font-size:15px;line-height:1.8;",
        "li": "margin:6px 0;line-height:1.8;color:#2b2b2b;font-size:15px;",
        "blockquote": "margin:14px 0;padding:10px 14px;border-left:4px solid #2b6cb0;background-color:#f0f6fc;color:#4a5568;font-size:14px;line-height:1.7;",
        "strong": "color:#2b6cb0;font-weight:bold;",
        "em": "color:#666666;font-style:italic;font-size:14px;",
        "code": "font-family:Menlo,Consolas,monospace;font-size:13px;background-color:#edf2f7;color:#c53030;padding:2px 5px;border-radius:3px;",
        "pre": "background-color:#f6f8fa;padding:12px 14px;border-radius:6px;overflow-x:auto;font-size:13px;line-height:1.6;margin:14px 0;",
        "hr": "border:none;border-top:1px solid #cbd5e0;margin:22px 0;",
        "table": "width:100%;border-collapse:collapse;margin:14px 0;font-size:14px;line-height:1.6;",
        "th": "border:1px solid #bee3f8;background-color:#ebf8ff;color:#1a365d;font-weight:bold;padding:8px 10px;text-align:left;",
        "td": "border:1px solid #cbd5e0;padding:8px 10px;color:#2b2b2b;text-align:left;",
        "figure": "margin:18px 0;text-align:center;",
        "img": "max-width:100%;height:auto;border-radius:6px;display:block;margin:0 auto;",
        "figcaption": "margin-top:8px;font-size:13px;color:#718096;text-align:center;line-height:1.5;",
    },
}


def resolve_theme(theme_arg: str, meta: Dict[str, object], body: str) -> str:
    if theme_arg != "auto":
        return export_wechat.detect_theme(theme_arg, meta, body)
    cats = [str(c).strip().lower() for c in (meta.get("categories") or [])]  # type: ignore[union-attr]
    series = str(meta.get("series") or "").strip()
    # Blockchain explainer collection uses cuteGreen per research/series/blockchain.md
    if "区块链" in cats or "blockchain" in cats or "区块链" in series:
        return "cuteGreen"
    return export_wechat.detect_theme("auto", meta, body)


def render_inline_html(inner_html: str, theme_key: str) -> str:
    styles = THEME_STYLES.get(theme_key, THEME_STYLES["cuteGreen"])
    html_text = re.sub(
        r'<span class="prefix"></span><span class="content">(.*?)</span><span class="suffix"></span>',
        r"\1",
        inner_html,
    )
    for tag in [
        "p", "h2", "h3", "ul", "ol", "li", "blockquote",
        "strong", "em", "code", "pre", "hr", "table", "th", "td",
        "figure", "figcaption",
    ]:
        st = styles[tag]
        html_text = re.sub(
            rf"<{tag}(\s[^>]*)?>",
            lambda mo, t=tag, s=st: f'<{t}{mo.group(1) or ""} style="{s}">',
            html_text,
        )
    html_text = re.sub(r"<img\s+", f'<img style="{styles["img"]}" ', html_text)
    return f'<section style="{styles["section"]}">\n{html_text}\n</section>'


def auto_digest(meta: Dict[str, object], body_md: str, max_len: int = 110) -> str:
    for key in ("digest", "description", "summary"):
        val = str(meta.get(key) or "").strip()
        if val:
            return val[:120]
    paragraphs = []
    for block in re.split(r"\n\s*\n", body_md):
        b = block.strip()
        if not b or b.startswith(("#", "!", ">", "|", "-", "*", "---")):
            continue
        plain = re.sub(r"!\[[^\]]*\]\([^)]+\)", "", b)
        plain = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", plain)
        plain = re.sub(r"[*_`~]", "", plain)
        plain = re.sub(r"\s+", " ", plain).strip()
        if plain:
            paragraphs.append(plain)
        if sum(len(p) for p in paragraphs) >= max_len:
            break
    joined = " ".join(paragraphs)
    if len(joined) <= max_len:
        return joined
    cut = joined[:max_len]
    for sep in ("。", "？", "！", "；", "，"):
        idx = cut.rfind(sep)
        if idx >= 45:
            return cut[: idx + 1]
    return cut.rstrip() + "…"


def query_keychain(service: str, *args: str) -> str:
    if sys.platform != "darwin":
        return ""
    res = subprocess.run(
        ["/usr/bin/security", "find-generic-password", "-s", service, *args],
        capture_output=True,
        text=True,
        timeout=20,
    )
    return res.stdout.strip() if res.returncode == 0 else ""


def get_access_token(keychain_service: str) -> str:
    direct = os.environ.get("WECHAT_ACCESS_TOKEN", "").strip()
    if direct:
        return direct
    app_id = os.environ.get("WECHAT_APP_ID", "").strip()
    app_secret = os.environ.get("WECHAT_APP_SECRET", "").strip()
    if not app_id:
        meta = query_keychain(keychain_service)
        m = re.search(r'^\s*"acct"<blob>="([^"]+)"', meta, re.MULTILINE)
        if m and APP_ID_RE.fullmatch(m[1]):
            app_id = m[1]
    if app_id and not app_secret:
        app_secret = query_keychain(keychain_service, "-a", app_id, "-w")
    if not app_id or not app_secret:
        raise RuntimeError(
            f"未能获取公众号凭证。请确认 macOS 钥匙串中存在服务「{keychain_service}」，"
            "或设置环境变量 WECHAT_APP_ID / WECHAT_APP_SECRET。"
        )
    resp = post_api(
        "/stable_token",
        payload={
            "grant_type": "client_credential",
            "appid": app_id,
            "secret": app_secret,
            "force_refresh": False,
        },
    )
    token = resp.get("access_token")
    if not token:
        raise RuntimeError("微信接口未返回 access_token。")
    return str(token)


def post_api(
    path: str,
    *,
    query: Optional[Dict[str, str]] = None,
    payload: Optional[Dict[str, object]] = None,
    body: Optional[bytes] = None,
    content_type: str = "application/json",
) -> Dict[str, object]:
    if body is None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    url = API_BASE + path
    if query:
        url += "?" + urlencode(query)
    req = Request(url, data=body, headers={"Content-Type": content_type}, method="POST")
    try:
        with DIRECT_OPENER.open(req, timeout=40) as resp:
            result = json.loads(resp.read().decode("utf-8"))
    except HTTPError as exc:
        raise RuntimeError(f"微信接口 {path} 返回 HTTP {exc.code}") from None
    except (URLError, TimeoutError, ValueError, OSError) as exc:
        raise RuntimeError(f"调用微信接口 {path} 失败: {type(exc).__name__}") from None
    code = result.get("errcode", 0)
    if code:
        errmsg = str(result.get("errmsg", ""))
        if code == 40164:
            m = re.search(r"\binvalid ip\s+([0-9a-f:.]+)", errmsg, re.I)
            hint = f"（检测到出口 IP: {m[1]}）" if m else ""
            raise RuntimeError(f"微信接口 {path} 拒绝（40164）：IP 不在白名单{hint}")
        raise RuntimeError(f"微信接口 {path} 拒绝（{code}）：{errmsg}")
    return result


def load_image_bytes(src: str, repo_root: Path, slug: str) -> Tuple[bytes, str, str]:
    """Return (bytes, filename, mime_type) for a local path or http(s) URL."""
    src = html_lib.unescape(src).strip()
    if src.startswith(("http://", "https://")):
        parsed = urlparse(src)
        filename = Path(parsed.path).name or "image.jpg"
        # Fast-path local backup if present under output/generated-images/<slug>/
        local_candidate = repo_root / "output" / "generated-images" / slug / filename
        if local_candidate.is_file():
            data = local_candidate.read_bytes()
        else:
            req = Request(src, headers={"User-Agent": "Mozilla/5.0"})
            with DIRECT_OPENER.open(req, timeout=30) as resp:
                data = resp.read()
    else:
        p = Path(src)
        if not p.is_absolute():
            p = repo_root / src
        if not p.is_file():
            raise FileNotFoundError(f"图片文件不存在: {p}")
        filename = p.name
        data = p.read_bytes()

    mime, _ = mimetypes.guess_type(filename)
    if not mime or not mime.startswith("image/"):
        if data[:8] == b"\x89PNG\r\n\x1a\n":
            mime, filename = "image/png", Path(filename).stem + ".png"
        else:
            mime, filename = "image/jpeg", Path(filename).stem + ".jpg"
    return data, filename, mime


def upload_multipart(
    path: str,
    token: str,
    data: bytes,
    filename: str,
    mime_type: str,
    query_extra: Optional[Dict[str, str]] = None,
) -> Dict[str, object]:
    boundary = uuid4().hex
    header = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="media"; filename="{filename}"\r\n'
        f"Content-Type: {mime_type}\r\n\r\n"
    ).encode("utf-8")
    body = header + data + f"\r\n--{boundary}--\r\n".encode("ascii")
    query = {"access_token": token}
    if query_extra:
        query.update(query_extra)
    return post_api(
        path,
        query=query,
        body=body,
        content_type=f"multipart/form-data; boundary={boundary}",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Path to blog Markdown file (e.g. content/posts/foo.md)")
    parser.add_argument("--theme", default="auto", help="auto (default), cuteGreen, or blueMountain")
    parser.add_argument("--author", default=DEFAULT_AUTHOR, help=f"Author name (default: {DEFAULT_AUTHOR})")
    parser.add_argument("--digest", default="", help="Custom summary/digest (<=120 chars)")
    parser.add_argument("--cover", default="", help="Optional cover image path or URL (defaults to cover frontmatter or first body image)")
    parser.add_argument(
        "--keychain-service",
        default=os.environ.get("WECHAT_KEYCHAIN_SERVICE", DEFAULT_KEYCHAIN_SERVICE),
        help="macOS Keychain service name storing AppID/AppSecret",
    )
    parser.add_argument("--dry-run", action="store_true", help="Inspect rendered metadata and images without calling WeChat API")
    parser.add_argument("--force", action="store_true", help="Create a new draft even if a local receipt already exists")
    args = parser.parse_args()

    repo_root = SCRIPT_DIR.parent
    source_path = args.source if args.source.is_absolute() else (repo_root / args.source)
    if not source_path.is_file():
        print(f"Error: file not found: {source_path}", file=sys.stderr)
        return 1

    raw = source_path.read_text(encoding="utf-8")
    meta, body = export_wechat.parse_frontmatter(raw)
    title = str(meta.get("title") or "").strip()
    if not title:
        print("Error: missing article title in frontmatter.", file=sys.stderr)
        return 1
    if len(title) > 64:
        print(f"Error: title exceeds WeChat 64-char limit ({len(title)} chars): {title}", file=sys.stderr)
        return 1

    slug = source_path.stem
    theme_key = resolve_theme(args.theme, meta, body)
    base_url = export_wechat.get_base_url(repo_root)
    clean_body = export_wechat.resolve_relref(body, base_url)
    clean_body = export_wechat.strip_leading_duplicate_h1(clean_body, title)
    body_with_tokens, refs, _ = export_wechat.extract_links_and_clean(clean_body)
    inner_html = export_wechat.render_markdown_to_mdnice_html(body_with_tokens, refs)
    wx_html = render_inline_html(inner_html, theme_key)

    digest = (args.digest.strip() or auto_digest(meta, clean_body))[:120]
    body_img_srcs: List[str] = list(dict.fromkeys(re.findall(r'<img[^>]+src="([^"]+)"', wx_html)))
    cover_src = args.cover.strip() or str(meta.get("cover_image") or "").strip() or (body_img_srcs[0] if body_img_srcs else "")
    if not cover_src:
        print("Error: no cover image found. Pass --cover <path-or-url> or insert an image in the post.", file=sys.stderr)
        return 1

    out_dir = repo_root / "output" / "wechat-export" / slug
    out_dir.mkdir(parents=True, exist_ok=True)
    receipt_path = out_dir / "draft-receipt.json"
    inline_html_path = out_dir / f"{slug}.inline.html"
    inline_html_path.write_text(wx_html, encoding="utf-8")

    print(f"Source   : {source_path}")
    print(f"Title    : {title} ({len(title)} chars)")
    print(f"Author   : {args.author}")
    print(f"Theme    : {theme_key}")
    print(f"Digest   : {digest} ({len(digest)} chars)")
    print(f"Cover    : {cover_src}")
    print(f"BodyImgs : {len(body_img_srcs)}")
    print(f"Inline   : {inline_html_path}")

    if args.dry_run:
        print("DRY RUN OK: WeChat API not called.")
        return 0

    if receipt_path.is_file() and not args.force:
        print(
            f"Skip: draft receipt already exists at {receipt_path}. "
            "Check your WeChat Draft Box or rerun with --force to create another draft.",
            file=sys.stderr,
        )
        return 1

    token = get_access_token(args.keychain_service)

    # 1. Upload cover for thumb_media_id
    cover_bytes, cover_name, cover_mime = load_image_bytes(cover_src, repo_root, slug)
    thumb_resp = upload_multipart("/material/add_material", token, cover_bytes, cover_name, cover_mime, {"type": "image"})
    thumb_media_id = str(thumb_resp.get("media_id") or "")
    if not thumb_media_id:
        raise RuntimeError("上传封面图后未返回 media_id。")

    # 2. Upload all inline body images to WeChat mmbiz.qpic.cn
    url_map: Dict[str, str] = {}
    for src in body_img_srcs:
        if "mmbiz.qpic.cn" in src:
            continue
        img_bytes, img_name, img_mime = load_image_bytes(src, repo_root, slug)
        up_resp = upload_multipart("/media/uploadimg", token, img_bytes, img_name, img_mime)
        wx_url = str(up_resp.get("url") or "")
        if not wx_url:
            raise RuntimeError(f"上传正文图片失败: {src}")
        url_map[src] = wx_url

    final_html = wx_html
    for old_url, new_url in url_map.items():
        final_html = final_html.replace(f'src="{old_url}"', f'src="{new_url}"')

    # 3. Create draft via /draft/add
    article = {
        "article_type": "news",
        "title": title,
        "author": args.author,
        "digest": digest,
        "content": final_html,
        "thumb_media_id": thumb_media_id,
        "need_open_comment": 1,
        "only_fans_can_comment": 0,
    }
    add_resp = post_api("/draft/add", query={"access_token": token}, payload={"articles": [article]})
    draft_media_id = str(add_resp.get("media_id") or "")
    if not draft_media_id:
        raise RuntimeError("微信接口未返回草稿 media_id。")

    # 4. Read back and verify
    detail = post_api("/draft/get", query={"access_token": token}, payload={"media_id": draft_media_id})
    items = detail.get("news_item") or []
    if not isinstance(items, list) or len(items) != 1:
        raise RuntimeError(f"读回草稿条目数异常: {len(items) if isinstance(items, list) else items}")
    saved = items[0]
    saved_imgs = len(re.findall(r"mmbiz\.qpic\.cn", str(saved.get("content") or "")))

    receipt = {
        "slug": slug,
        "title": title,
        "author": args.author,
        "theme": theme_key,
        "draft_media_id": draft_media_id,
        "thumb_media_id": thumb_media_id,
        "wx_body_images": saved_imgs,
        "verified": saved.get("title") == title and saved.get("thumb_media_id") == thumb_media_id,
    }
    receipt_path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Draft ID : {draft_media_id}")
    print(f"Verified : {receipt['verified']} (wx_body_images={saved_imgs})")
    print(f"Receipt  : {receipt_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
