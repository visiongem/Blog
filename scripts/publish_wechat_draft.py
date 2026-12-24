#!/usr/bin/env python3
"""Push a blog Markdown article to the WeChat Official Account Draft Box (article_type=news).

Reads credentials securely from environment variables or macOS Keychain
(service: 妮K妮K妮-公众号-AppSecret), renders WeChat-compatible inline-styled HTML
matching mdnice's official cuteGreen (萌绿) and blueMountain (前端之巅同款) themes—including
the koala / mountain heading decorations uploaded to WeChat's mmbiz.qpic.cn image host—
uploads body images via /media/uploadimg and cover via /material/add_material, creates
(or updates with --update) a draft via /draft/add (/draft/update), and verifies via /draft/get.

This script ONLY creates or updates drafts; it never publishes or broadcasts articles.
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
THEME_ASSETS_DIR = SCRIPT_DIR / "wechat_themes" / "assets"

MDNICE_FONT_FAMILY = (
    "Optima-Regular, Optima, PingFangSC-light, PingFangTC-light, "
    "&quot;PingFang SC&quot;, Cambria, Cochin, Georgia, Times, &quot;Times New Roman&quot;, serif"
)

THEME_ICON_SPECS: Dict[str, Dict[str, Tuple[str, str]]] = {
    "cuteGreen": {
        "h1": ("koala-h1.png", "https://files.mdnice.com/koala-1.png"),
        "h2": ("koala-h2.png", "https://files.mdnice.com/koala-2.png"),
        "h3": ("koala-h3.png", "https://files.mdnice.com/koala-3.png"),
    },
    "blueMountain": {
        "h1": ("mountain-h2.png", "https://files.mdnice.com/mountain_2.png"),
        "h2": ("mountain-h2.png", "https://files.mdnice.com/mountain_2.png"),
        "h3": ("mountain-h3.png", "https://files.mdnice.com/mountain_1.png"),
    },
}

THEME_STYLES: Dict[str, Dict[str, str]] = {
    "cuteGreen": {
        "section": (
            f"padding-right: 10px;padding-left: 10px;word-break: break-word;overflow-wrap: break-word;"
            f"text-align: left;font-family: {MDNICE_FONT_FAMILY};"
            "line-height: 1.6;letter-spacing: 0.034em;color: rgb(63, 63, 63);font-size: 16px;"
        ),
        "p": "font-size: 16px;padding-top: 1em;padding-bottom: 8px;margin: 0;line-height: 1.75em;color: rgb(74, 74, 74);",
        "h1": (
            "display: block;font-weight: bold;color: black;font-size: 24px;text-align: center;"
            "background-image: url(&quot;__H1_ICON__&quot;);background-position: center top;"
            "background-repeat: no-repeat;background-size: 75px;line-height: 95px;"
            "margin-top: 38px;margin-bottom: 10px;"
        ),
        "h1_content": "font-size: 20px;font-weight: bold;color: #48b378;border-bottom: 2px solid #2e7950;",
        "h2": (
            "display: block;font-weight: bold;color: black;font-size: 22px;text-align: center;"
            "background-image: url(&quot;__H2_ICON__&quot;);background-position: center center;"
            "background-repeat: no-repeat;background-size: 63px;"
            "margin-top: 30px;margin-bottom: 10px;"
        ),
        "h2_content": (
            "text-align: center;display: inline-block;height: 38px;line-height: 42px;"
            "color: #48b378;margin-top: 38px;font-size: 18px;font-weight: bold;margin-bottom: 10px;"
        ),
        "h3": "margin-top: 1.2em;margin-bottom: 15px;font-weight: bold;color: black;font-size: 20px;",
        "h3_icon": (
            "background-image: url(&quot;__H3_ICON__&quot;);background-size: 100% 100%;"
            "background-repeat: no-repeat;display: inline-block;width: 16px;height: 15px;"
            "line-height: 15px;margin-bottom: -1px;"
        ),
        "h3_content": "font-size: 17px;font-weight: bold;display: inline-block;margin-left: 8px;color: #48b378;",
        "ul": "margin-top: 8px;margin-bottom: 8px;padding-left: 25px;color: rgb(74, 74, 74);list-style-type: disc;font-size: 16px;line-height: 1.75em;",
        "ol": "margin-top: 8px;margin-bottom: 8px;padding-left: 25px;color: rgb(74, 74, 74);list-style-type: decimal;font-size: 16px;line-height: 1.75em;",
        "li": "margin-top: 5px;margin-bottom: 5px;line-height: 1.75em;color: rgb(74, 74, 74);font-size: 16px;",
        "li_section": "margin-top: 5px;margin-bottom: 5px;line-height: 26px;text-align: left;color: rgb(74, 74, 74);font-weight: 500;",
        "blockquote": "display: block;padding: 15px 20px;line-height: 27px;background-color: #FBF9FD;border-left: 3px solid #35b378;margin: 20px 0;",
        "blockquote_p": "padding: 0;margin: 0;font-size: 15px;color: rgb(89, 89, 89);line-height: 27px;",
        "strong": "font-weight: bold;line-height: 1.75em;color: rgb(74, 74, 74);",
        "em": "font-style: italic;color: rgb(89, 89, 89);font-size: 15px;",
        "code": "font-size: 14px;padding: 2px 4px;border-radius: 4px;margin: 0 2px;color: #28ca71;background-color: rgba(27, 31, 35, 0.05);font-family: Operator Mono, Consolas, Monaco, Menlo, monospace;word-break: break-all;",
        "pre": "margin: 14px 0;padding: 14px 16px;background-color: #f6f8fa;border: 1px solid #e5e7eb;border-radius: 6px;overflow-x: auto;font-size: 13px;line-height: 1.65;text-align: left;white-space: nowrap;word-break: normal;hyphens: none;-webkit-hyphens: none;",
        "pre_code": "display: block;font-family: Operator Mono, Consolas, Monaco, Menlo, monospace;font-size: 13px;line-height: 1.65;color: #24292e;background-color: transparent;padding: 0;margin: 0;text-align: left;white-space: nowrap;word-break: normal;hyphens: none;-webkit-hyphens: none;",
        "hr": "height: 1px;padding: 0;border: none;text-align: center;margin: 16px 0;background-image: linear-gradient(to right, rgba(93, 186, 133, 0), rgba(93, 186, 133, 0.75), rgba(93, 186, 133, 0));",
        "table": "display: table;width: 100%;border-collapse: collapse;margin: 14px 0;text-align: left;font-size: 14px;",
        "th": "font-size: 14px;border: 1px solid #ccc;padding: 6px 10px;text-align: left;font-weight: bold;background-color: #f0f0f0;color: rgb(63, 63, 63);",
        "td": "font-size: 14px;border: 1px solid #ccc;padding: 6px 10px;text-align: left;color: rgb(74, 74, 74);",
        "figure": "margin: 14px 0 20px 0;text-align: center;",
        "img": "display: block;margin: 0 auto 10px auto;max-width: 100%;height: auto;border-radius: 4px;",
        "figcaption": "display: block;margin-top: 5px;text-align: center;color: #888888;font-size: 12px;font-family: PingFangSC-Light, sans-serif;",
    },
    "blueMountain": {
        "section": (
            f"padding-right: 10px;padding-left: 10px;word-break: break-word;overflow-wrap: break-word;"
            f"text-align: left;font-family: {MDNICE_FONT_FAMILY};"
            "line-height: 1.6;letter-spacing: 0.034em;color: rgb(63, 63, 63);font-size: 16px;"
        ),
        "p": "font-size: 16px;padding-top: 23px;padding-bottom: 8px;margin: 0;line-height: 1.75em;color: rgb(74, 74, 74);",
        "h1": (
            "display: block;font-weight: bold;color: black;font-size: 24px;text-align: center;"
            "background-image: url(&quot;__H1_ICON__&quot;);background-position: center top;"
            "background-repeat: no-repeat;background-size: 95px;line-height: 95px;"
            "margin-top: 38px;margin-bottom: 10px;"
        ),
        "h1_content": "font-size: 20px;font-weight: bold;color: rgb(60, 112, 198);border-bottom: 2px solid #3C7076;",
        "h2": (
            "display: block;font-weight: bold;color: black;font-size: 22px;text-align: center;"
            "background-image: url(&quot;__H2_ICON__&quot;);background-position: center center;"
            "background-repeat: no-repeat;background-size: 63px;"
            "margin-top: 38px;margin-bottom: 10px;"
        ),
        "h2_content": (
            "text-align: center;display: inline-block;height: 38px;line-height: 42px;"
            "color: rgb(60, 112, 198);margin-top: 38px;font-size: 18px;font-weight: bold;margin-bottom: 10px;"
        ),
        "h3": "margin-top: 30px;margin-bottom: 15px;font-weight: bold;color: black;font-size: 20px;",
        "h3_icon": (
            "background-image: url(&quot;__H3_ICON__&quot;);background-size: 15px 15px;"
            "background-repeat: no-repeat;display: inline-block;width: 15px;height: 15px;"
            "line-height: 15px;margin-bottom: -1px;"
        ),
        "h3_content": "font-size: 16px;font-weight: bold;display: inline-block;margin-left: 8px;color: rgb(60, 112, 198);",
        "ul": "margin-top: 8px;margin-bottom: 8px;padding-left: 25px;color: rgb(74, 74, 74);list-style-type: disc;font-size: 16px;line-height: 1.75em;",
        "ol": "margin-top: 8px;margin-bottom: 8px;padding-left: 25px;color: rgb(74, 74, 74);list-style-type: decimal;font-size: 16px;line-height: 1.75em;",
        "li": "margin-top: 5px;margin-bottom: 5px;line-height: 1.75em;color: rgb(74, 74, 74);font-size: 16px;",
        "li_section": "margin-top: 5px;margin-bottom: 5px;line-height: 26px;text-align: left;color: rgb(74, 74, 74);font-weight: 500;",
        "blockquote": "display: block;padding: 15px 20px;line-height: 27px;background-color: rgb(239, 239, 239);border-left: none;margin: 20px 0;",
        "blockquote_p": "padding: 0;margin: 0;font-size: 15px;color: rgb(89, 89, 89);line-height: 27px;",
        "strong": "font-weight: bold;line-height: 1.75em;color: rgb(74, 74, 74);",
        "em": "font-style: italic;color: rgb(89, 89, 89);font-size: 15px;",
        "code": "font-size: 14px;padding: 2px 4px;border-radius: 4px;margin: 0 2px;color: rgb(60, 112, 198);background-color: rgba(27, 31, 35, 0.05);font-family: Operator Mono, Consolas, Monaco, Menlo, monospace;word-break: break-all;",
        "pre": "margin: 14px 0;padding: 14px 16px;background-color: #f6f8fa;border: 1px solid #e5e7eb;border-radius: 6px;overflow-x: auto;font-size: 13px;line-height: 1.65;text-align: left;white-space: nowrap;word-break: normal;hyphens: none;-webkit-hyphens: none;",
        "pre_code": "display: block;font-family: Operator Mono, Consolas, Monaco, Menlo, monospace;font-size: 13px;line-height: 1.65;color: #24292e;background-color: transparent;padding: 0;margin: 0;text-align: left;white-space: nowrap;word-break: normal;hyphens: none;-webkit-hyphens: none;",
        "hr": "height: 1px;padding: 0;border: none;text-align: center;margin: 16px 0;background-image: linear-gradient(to right, rgba(60, 122, 198, 0), rgba(60, 122, 198, 0.75), rgba(60, 122, 198, 0));",
        "table": "display: table;width: 100%;border-collapse: collapse;margin: 14px 0;text-align: left;font-size: 14px;",
        "th": "font-size: 14px;border: 1px solid #ccc;padding: 6px 10px;text-align: left;font-weight: bold;background-color: #f0f0f0;color: rgb(63, 63, 63);",
        "td": "font-size: 14px;border: 1px solid #ccc;padding: 6px 10px;text-align: left;color: rgb(74, 74, 74);",
        "figure": "margin: 14px 0 20px 0;text-align: center;",
        "img": "display: block;margin: 0 auto 10px auto;max-width: 100%;height: auto;border-radius: 4px;",
        "figcaption": "display: block;margin-top: 5px;text-align: center;color: #888888;font-size: 12px;font-family: PingFangSC-Light, sans-serif;",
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


def render_inline_html(inner_html: str, theme_key: str, icon_urls: Dict[str, str]) -> str:
    styles = THEME_STYLES.get(theme_key, THEME_STYLES["cuteGreen"])
    html_text = inner_html

    # 1. Transform headings with exact mdnice DOM structure (including background & prefix icon spans).
    h1_style = styles["h1"].replace("__H1_ICON__", icon_urls["h1"])
    h2_style = styles["h2"].replace("__H2_ICON__", icon_urls["h2"])
    h3_icon_style = styles["h3_icon"].replace("__H3_ICON__", icon_urls["h3"])

    html_text = re.sub(
        r'<h1><span class="prefix"></span><span class="content">(.*?)</span><span class="suffix"></span></h1>',
        lambda m: (
            f'<h1 data-tool="mdnice编辑器" style="{h1_style}">'
            f'<span style="display: none;"></span>'
            f'<span style="{styles["h1_content"]}">{m.group(1)}</span>'
            f'<span style="display: none;"></span></h1>'
        ),
        html_text,
        flags=re.S,
    )
    html_text = re.sub(
        r'<h2><span class="prefix"></span><span class="content">(.*?)</span><span class="suffix"></span></h2>',
        lambda m: (
            f'<h2 data-tool="mdnice编辑器" style="{h2_style}">'
            f'<span style="display: none;"></span>'
            f'<span style="{styles["h2_content"]}">{m.group(1)}</span>'
            f'<span style="display: none;"></span></h2>'
        ),
        html_text,
        flags=re.S,
    )
    html_text = re.sub(
        r'<h3><span class="prefix"></span><span class="content">(.*?)</span><span class="suffix"></span></h3>',
        lambda m: (
            f'<h3 data-tool="mdnice编辑器" style="{styles["h3"]}">'
            f'<span style="{h3_icon_style}"></span>'
            f'<span style="display: none;"></span>'
            f'<span style="{styles["h3_content"]}">{m.group(1)}</span>'
            f'<span style="display: none;"></span></h3>'
        ),
        html_text,
        flags=re.S,
    )

    # Strip remaining prefix/suffix wrappers on h4-h6 if any
    html_text = re.sub(
        r'<span class="prefix"></span><span class="content">(.*?)</span><span class="suffix"></span>',
        r"\1",
        html_text,
    )

    # 2. Protect fenced code blocks (stripping export_wechat's outer code-snippet__fix / line-index ul
    #    wrapper, which WeChat's Draft API otherwise turns into bulleted lists pushing code off-screen)
    #    so inline <code> / <ul> styling never corrupts block code styling.
    pre_tokens: List[str] = []

    def format_wechat_code_lines(code_inner: str) -> str:
        # WeChat's mp.weixin.qq.com editor strips raw '\n' inside <pre><code> and collapses runs of spaces.
        # Convert each newline to explicit <br/> and preserve indentation / multi-space runs with &nbsp;.
        formatted_lines: List[str] = []
        for raw_line in code_inner.replace("\r\n", "\n").split("\n"):
            # Preserve leading indentation and any 2+ space runs, plus tabs -> 4 &nbsp;
            line = raw_line.replace("\t", "    ")
            line = re.sub(r"^( +)", lambda sm: "&nbsp;" * len(sm.group(1)), line)
            line = re.sub(r" {2,}", lambda sm: "&nbsp;" * len(sm.group(0)), line)
            formatted_lines.append(line if line else "&nbsp;")
        return "<br/>".join(formatted_lines)

    def hold_pre(m: re.Match) -> str:
        code_html = format_wechat_code_lines(m.group(1))
        rendered = (
            f'<section data-tool="mdnice编辑器" style="{styles["pre"]}">'
            f'<code style="{styles["pre_code"]}">{code_html}</code></section>'
        )
        pre_tokens.append(rendered)
        return f"\x00PRE{len(pre_tokens) - 1}\x00"

    html_text = re.sub(
        r'<pre class="custom"><section class="code-snippet__fix">'
        r'(?:<ul class="code-snippet__line-index">.*?</ul>)?'
        r'<pre><code[^>]*>(.*?)</code></pre></section></pre>',
        hold_pre,
        html_text,
        flags=re.S,
    )
    html_text = re.sub(r"<pre><code[^>]*>(.*?)</code></pre>", hold_pre, html_text, flags=re.S)

    # 3. Style blockquotes and paragraphs inside blockquotes distinctly.
    def style_blockquote(m: re.Match) -> str:
        inner = re.sub(r"<p>", f'<p style="{styles["blockquote_p"]}">', m.group(1))
        return f'<blockquote data-tool="mdnice编辑器" style="{styles["blockquote"]}">{inner}</blockquote>'

    html_text = re.sub(r"<blockquote>(.*?)</blockquote>", style_blockquote, html_text, flags=re.S)

    # 4. Style list items and their inner <section> wrappers.
    html_text = re.sub(
        r"<li><section>(.*?)</section></li>",
        lambda m: f'<li style="{styles["li"]}"><section style="{styles["li_section"]}">{m.group(1)}</section></li>',
        html_text,
        flags=re.S,
    )

    # 5. Style remaining standard tags without overwriting already-styled tags.
    for tag in [
        "p", "ul", "ol", "strong", "em", "code", "hr", "table", "th", "td",
        "figure", "figcaption",
    ]:
        st = styles[tag]
        html_text = re.sub(
            rf"<{tag}(?![^>]*style=)(\s[^>]*)?>",
            lambda mo, t=tag, s=st: f'<{t}{mo.group(1) or ""} style="{s}">',
            html_text,
        )

    html_text = re.sub(r"<img(?![^>]*style=)\s+", f'<img style="{styles["img"]}" ', html_text)

    for idx, tok in enumerate(pre_tokens):
        html_text = html_text.replace(f"\x00PRE{idx}\x00", tok)

    return f'<section data-tool="mdnice编辑器" style="{styles["section"]}">\n{html_text}\n</section>'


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
        local_candidate = repo_root / "output" / "generated-images" / slug / filename
        if local_candidate.is_file():
            data = local_candidate.read_bytes()
        else:
            req = Request(src, headers={"User-Agent": "Mozilla/5.0"})
            try:
                with DIRECT_OPENER.open(req, timeout=30) as resp:
                    data = resp.read()
            except (HTTPError, URLError, OSError):
                gh_match = re.match(
                    r"^https?://cdn\.jsdelivr\.net/gh/([^/]+/[^/@]+)@([^/]+)/(.+)$",
                    src,
                )
                if gh_match:
                    raw_url = (
                        f"https://raw.githubusercontent.com/"
                        f"{gh_match.group(1)}/{gh_match.group(2)}/{gh_match.group(3)}"
                    )
                    raw_req = Request(raw_url, headers={"User-Agent": "Mozilla/5.0"})
                    with DIRECT_OPENER.open(raw_req, timeout=30) as resp:
                        data = resp.read()
                else:
                    raise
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


def resolve_theme_icon_urls(
    theme_key: str,
    repo_root: Path,
    token: Optional[str],
) -> Dict[str, str]:
    """Return heading decoration icon URLs (WeChat mmbiz.qpic.cn URLs when token is provided)."""
    specs = THEME_ICON_SPECS.get(theme_key, THEME_ICON_SPECS["cuteGreen"])
    if not token:
        return {level: fallback_url for level, (_, fallback_url) in specs.items()}

    cache_path = repo_root / "output" / "wechat-export" / ".theme-icon-cache.json"
    cache: Dict[str, str] = {}
    if cache_path.is_file():
        try:
            cache = json.loads(cache_path.read_text(encoding="utf-8"))
        except Exception:
            cache = {}

    resolved: Dict[str, str] = {}
    changed = False
    for level, (asset_name, fallback_url) in specs.items():
        cached_url = cache.get(asset_name, "")
        if cached_url and "mmbiz.qpic.cn" in cached_url:
            resolved[level] = cached_url
            continue
        asset_path = THEME_ASSETS_DIR / asset_name
        if asset_path.is_file():
            img_bytes = asset_path.read_bytes()
        else:
            req = Request(fallback_url, headers={"User-Agent": "Mozilla/5.0"})
            with DIRECT_OPENER.open(req, timeout=20) as resp:
                img_bytes = resp.read()
        up_resp = upload_multipart("/media/uploadimg", token, img_bytes, asset_name, "image/png")
        wx_url = str(up_resp.get("url") or "")
        if not wx_url:
            raise RuntimeError(f"上传主题装饰图失败: {asset_name}")
        cache[asset_name] = wx_url
        resolved[level] = wx_url
        changed = True

    if changed:
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
    return resolved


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
    parser.add_argument("--update", action="store_true", help="Update the existing draft recorded in draft-receipt.json via /draft/update")
    parser.add_argument("--media-id", default="", help="Explicit draft media_id to update (implies --update)")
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

    preview_icons = resolve_theme_icon_urls(theme_key, repo_root, token=None)
    wx_html = render_inline_html(inner_html, theme_key, preview_icons)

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
    if len(title) > 20:
        print(
            f"Note     : title is {len(title)} chars (>20). Keep <=20 chars by default for image-post compatibility "
            "(allowed as an exception for long-form articles when needed for click appeal)."
        )
    print(f"Author   : {args.author}")
    print(f"Theme    : {theme_key}")
    print(f"Digest   : {digest} ({len(digest)} chars)")
    print(f"Cover    : {cover_src}")
    print(f"BodyImgs : {len(body_img_srcs)}")
    print(f"Inline   : {inline_html_path}")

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
            "Use --update to update the existing draft in place, or --force to create a new draft.",
            file=sys.stderr,
        )
        return 1

    token = get_access_token(args.keychain_service)

    # 1. Resolve/upload theme heading decoration icons to WeChat mmbiz.qpic.cn
    wx_icons = resolve_theme_icon_urls(theme_key, repo_root, token=token)
    final_html = render_inline_html(inner_html, theme_key, wx_icons)

    # 2. Reuse existing thumb_media_id when updating unless --cover was explicitly changed
    thumb_media_id = ""
    if do_update and not args.cover.strip() and existing_receipt.get("thumb_media_id"):
        thumb_media_id = str(existing_receipt["thumb_media_id"])
    else:
        cover_bytes, cover_name, cover_mime = load_image_bytes(cover_src, repo_root, slug)
        thumb_resp = upload_multipart("/material/add_material", token, cover_bytes, cover_name, cover_mime, {"type": "image"})
        thumb_media_id = str(thumb_resp.get("media_id") or "")
        if not thumb_media_id:
            raise RuntimeError("上传封面图后未返回 media_id。")

    # 3. Upload all inline body images to WeChat mmbiz.qpic.cn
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

    for old_url, new_url in url_map.items():
        final_html = final_html.replace(f'src="{old_url}"', f'src="{new_url}"')

    inline_html_path.write_text(final_html, encoding="utf-8")

    # 4. Create or update draft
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
    if do_update:
        post_api(
            "/draft/update",
            query={"access_token": token},
            payload={"media_id": target_media_id, "index": 0, "articles": article},
        )
        draft_media_id = target_media_id
        action = "UPDATED"
    else:
        add_resp = post_api("/draft/add", query={"access_token": token}, payload={"articles": [article]})
        draft_media_id = str(add_resp.get("media_id") or "")
        if not draft_media_id:
            raise RuntimeError("微信接口未返回草稿 media_id。")
        action = "CREATED"

    # 5. Read back and verify
    detail = post_api("/draft/get", query={"access_token": token}, payload={"media_id": draft_media_id})
    items = detail.get("news_item") or []
    if not isinstance(items, list) or len(items) != 1:
        raise RuntimeError(f"读回草稿条目数异常: {len(items) if isinstance(items, list) else items}")
    saved = items[0]
    saved_content = str(saved.get("content") or "")
    saved_imgs = len(re.findall(r"<img[^>]+mmbiz\.qpic\.cn", saved_content))
    saved_bg_icons = len(re.findall(r"background-image\s*:\s*url\([^)]*mmbiz\.qpic\.cn", saved_content))

    receipt = {
        "slug": slug,
        "title": title,
        "author": args.author,
        "theme": theme_key,
        "draft_media_id": draft_media_id,
        "thumb_media_id": thumb_media_id,
        "wx_body_images": saved_imgs,
        "wx_theme_bg_icons": saved_bg_icons,
        "verified": saved.get("title") == title and saved.get("thumb_media_id") == thumb_media_id,
    }
    receipt_path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Action   : {action}")
    print(f"Draft ID : {draft_media_id}")
    print(f"Verified : {receipt['verified']} (wx_body_images={saved_imgs}, wx_theme_bg_icons={saved_bg_icons})")
    print(f"Receipt  : {receipt_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
