#!/usr/bin/env python3
"""Export a Hugo blog post (or WeChat Markdown) into WeChat-ready Markdown and mdnice-styled HTML.

Theme selection (when --theme auto):
  - Code / technical posts -> blueMountain (mdnice「前端之巅同款」)
  - Other categories       -> cuteGreen    (mdnice「萌绿」)
"""
import argparse
import html
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple


TECH_CATEGORIES = {
    "android",
    "flutter",
    "kmp",
    "web",
    "ai",
    "区块链",
    "blockchain",
    "工具",
    "工具指南",
    "ai 工作流",
}

THEME_ALIASES = {
    "auto": "auto",
    "bluemountain": "blueMountain",
    "前端之巅": "blueMountain",
    "前端之巅同款": "blueMountain",
    "tech": "blueMountain",
    "cutegreen": "cuteGreen",
    "萌绿": "cuteGreen",
    "other": "cuteGreen",
}

THEME_LABELS = {
    "blueMountain": "前端之巅同款 (blueMountain)",
    "cuteGreen": "萌绿 (cuteGreen)",
}


def get_base_url(repo_root: Path) -> str:
    try:
        raw = subprocess.check_output(
            ["hugo", "config", "--format", "json"],
            cwd=repo_root,
            text=True,
            stderr=subprocess.DEVNULL,
        )
        cfg = json.loads(raw)
        url = cfg.get("baseurl") or cfg.get("baseURL") or ""
        if url:
            return url.rstrip("/") + "/"
    except Exception:
        pass
    toml_path = repo_root / "hugo.toml"
    if toml_path.is_file():
        m = re.search(r'(?m)^\s*baseURL\s*=\s*["\']([^"\']+)["\']', toml_path.read_text(encoding="utf-8"))
        if m:
            return m.group(1).rstrip("/") + "/"
    return "https://visiongem.github.io/Blog/"


def parse_frontmatter(text: str) -> Tuple[Dict[str, object], str]:
    """Parse simple YAML frontmatter without third-party dependencies."""
    if not text.startswith("---\n") and not text.startswith("---\r\n"):
        return {}, text
    lines = text.splitlines()
    end_idx = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx is None:
        return {}, text

    fm_lines = lines[1:end_idx]
    body = "\n".join(lines[end_idx + 1 :]).lstrip("\n")
    meta: Dict[str, object] = {}
    current_list_key: Optional[str] = None
    in_cover = False

    for line in fm_lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if in_cover and (line.startswith("  ") or line.startswith("\t")):
            if stripped.startswith("image:"):
                val = stripped.split(":", 1)[1].strip().strip('"').strip("'")
                meta["cover_image"] = val
            continue
        if not line.startswith(" ") and not line.startswith("\t"):
            in_cover = False
        if current_list_key and stripped.startswith("- "):
            item = stripped[2:].strip().strip('"').strip("'")
            meta.setdefault(current_list_key, []).append(item)  # type: ignore[union-attr]
            continue
        current_list_key = None
        if ":" not in stripped:
            continue
        key, val = stripped.split(":", 1)
        key = key.strip()
        val = val.strip()
        if key == "cover" and not val:
            in_cover = True
            continue
        if key in ("categories", "tags"):
            if val.startswith("[") and val.endswith("]"):
                inner = val[1:-1].strip()
                items = [x.strip().strip('"').strip("'") for x in inner.split(",") if x.strip()] if inner else []
                meta[key] = items
            elif not val:
                meta[key] = []
                current_list_key = key
            else:
                meta[key] = [val.strip('"').strip("'")]
        else:
            meta[key] = val.strip('"').strip("'")

    return meta, body


def detect_theme(requested: str, meta: Dict[str, object], body: str) -> str:
    key = THEME_ALIASES.get(requested.lower(), requested)
    if key in ("blueMountain", "cuteGreen"):
        return key
    categories = [str(c).strip().lower() for c in meta.get("categories", [])]  # type: ignore[union-attr]
    if any(c in TECH_CATEGORIES for c in categories):
        return "blueMountain"
    if not categories and re.search(r"(?m)^```", body):
        return "blueMountain"
    return "cuteGreen"


def resolve_relref(body: str, base_url: str) -> str:
    pattern = re.compile(r'\{\{[<%]\s*relref\s+["\']([^"\']+)["\']\s*[%>]\}\}')

    def repl(match: re.Match) -> str:
        target = match.group(1).strip().lstrip("/")
        if target.endswith(".md"):
            target = target[:-3]
        if target.startswith("content/"):
            target = target[len("content/") :]
        return f"{base_url}{target.strip('/')}/"

    return pattern.sub(repl, body)


def strip_leading_duplicate_h1(body: str, title: str) -> str:
    lines = body.splitlines()
    for i, line in enumerate(lines):
        if not line.strip():
            continue
        if line.startswith("# "):
            heading = line[2:].strip()
            if not title or heading == title:
                return "\n".join(lines[i + 1 :]).lstrip("\n")
        break
    return body


def extract_links_and_clean(body: str) -> Tuple[str, List[Tuple[int, str, str]], List[str]]:
    """Convert Markdown links to numbered references outside code blocks/inline code."""
    refs: List[Tuple[int, str, str]] = []
    url_to_num: Dict[str, int] = {}
    local_images: List[str] = []

    def record_image(match: re.Match) -> str:
        url = match.group(2).strip()
        if not re.match(r"^https?://", url, re.IGNORECASE):
            local_images.append(url)
        return match.group(0)

    def replace_link_in_segment(seg: str) -> str:
        # Check images first so we warn on local paths and don't turn them into refs.
        seg = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", record_image, seg)
        # Replace non-image Markdown links [label](url)
        link_re = re.compile(r"(?<!!)\[([^\]]+)\]\((https?://[^)\s]+)(?:\s+\"[^\"]*\")?\)")

        def link_repl(m: re.Match) -> str:
            label = m.group(1).strip()
            url = m.group(2).strip()
            if url not in url_to_num:
                num = len(refs) + 1
                url_to_num[url] = num
                refs.append((num, label, url))
            else:
                num = url_to_num[url]
            return f"{label}[[REF:{num}]]"

        return link_re.sub(link_repl, seg)

    out_lines: List[str] = []
    in_fence = False
    fence_marker = ""
    for line in body.splitlines():
        stripped = line.lstrip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            marker = stripped[:3]
            if not in_fence:
                in_fence = True
                fence_marker = marker
            elif marker == fence_marker:
                in_fence = False
                fence_marker = ""
            out_lines.append(line)
            continue
        if in_fence:
            out_lines.append(line)
            continue

        # Split by inline code spans `...` so we don't touch links inside backticks.
        parts = re.split(r"(`[^`]+`)", line)
        rebuilt = []
        for idx, part in enumerate(parts):
            if idx % 2 == 1:
                rebuilt.append(part)
            else:
                rebuilt.append(replace_link_in_segment(part))
        out_lines.append("".join(rebuilt))

    return "\n".join(out_lines), refs, local_images


def build_clean_markdown(body_with_tokens: str, refs: List[Tuple[int, str, str]]) -> str:
    md = re.sub(r"\[\[REF:(\d+)\]\]", r"[\1]", body_with_tokens).strip() + "\n"
    if refs:
        md += "\n## 参考资料\n\n"
        for num, label, url in refs:
            md += f"[{num}] {label}: {url}\n"
    return md


def render_inline_html(text: str) -> str:
    """Render inline Markdown elements into mdnice-compatible HTML."""
    # Protect inline code first.
    code_tokens: List[str] = []

    def hold_code(m: re.Match) -> str:
        code_tokens.append(f"<code>{html.escape(m.group(1))}</code>")
        return f"\x00CODE{len(code_tokens) - 1}\x00"

    text = re.sub(r"`([^`]+)`", hold_code, text)

    # Protect inline images.
    img_tokens: List[str] = []

    def hold_img(m: re.Match) -> str:
        alt = html.escape(m.group(1))
        src = html.escape(m.group(2).strip())
        img_tokens.append(f'<img src="{src}" alt="{alt}">')
        return f"\x00IMG{len(img_tokens) - 1}\x00"

    text = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", hold_img, text)

    # Escape HTML in remaining prose.
    text = html.escape(text)

    # Convert reference markers label[[REF:N]] -> mdnice footnote span + sup.
    text = re.sub(
        r"([^\s<>]+?)\[\[REF:(\d+)\]\]",
        r'<span class="footnote-word">\1</span><sup class="footnote-ref">[\2]</sup>',
        text,
    )
    text = re.sub(r"\[\[REF:(\d+)\]\]", r'<sup class="footnote-ref">[\1]</sup>', text)

    # Bold + italic, bold, italic, strikethrough.
    text = re.sub(r"\*\*\*(.+?)\*\*\*", r"<em><strong>\1</strong></em>", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"~~(.+?)~~", r"<del>\1</del>", text)
    text = re.sub(r"(?<!\*)\*([^*]+?)\*(?!\*)", r"<em>\1</em>", text)

    for idx, tok in enumerate(img_tokens):
        text = text.replace(f"\x00IMG{idx}\x00", tok)
    for idx, tok in enumerate(code_tokens):
        text = text.replace(f"\x00CODE{idx}\x00", tok)
    return text


def render_markdown_to_mdnice_html(body_with_tokens: str, refs: List[Tuple[int, str, str]]) -> str:
    """Convert Markdown to mdnice #nice DOM structure using only stdlib."""
    lines = body_with_tokens.splitlines()
    blocks: List[str] = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Fenced code block
        if stripped.startswith("```") or stripped.startswith("~~~"):
            fence = stripped[:3]
            code_lines: List[str] = []
            i += 1
            while i < n and not lines[i].strip().startswith(fence):
                code_lines.append(lines[i])
                i += 1
            i += 1  # consume closing fence
            line_indices = "".join("<li></li>" for _ in (code_lines or [""]))
            escaped_code = html.escape("\n".join(code_lines))
            blocks.append(
                '<pre class="custom"><section class="code-snippet__fix">'
                f'<ul class="code-snippet__line-index">{line_indices}</ul>'
                f'<pre><code>{escaped_code}</code></pre>'
                "</section></pre>"
            )
            continue

        # Horizontal rule
        if re.match(r"^([-*_])(\s*\1){2,}$", stripped):
            blocks.append("<hr>")
            i += 1
            continue

        # Heading
        hm = re.match(r"^(#{1,6})\s+(.+?)\s*#*$", stripped)
        if hm:
            level = len(hm.group(1))
            content = render_inline_html(hm.group(2))
            blocks.append(
                f'<h{level}><span class="prefix"></span>'
                f'<span class="content">{content}</span>'
                f'<span class="suffix"></span></h{level}>'
            )
            i += 1
            continue

        # Standalone image
        im = re.match(r'^!\[([^\]]*)\]\(([^)\s]+)(?:\s+"[^"]*")?\)$', stripped)
        if im:
            alt = html.escape(im.group(1).strip())
            src = html.escape(im.group(2).strip())
            cap = f"<figcaption>{alt}</figcaption>" if alt else ""
            blocks.append(f'<figure><img src="{src}" alt="{alt}">{cap}</figure>')
            i += 1
            continue

        # Blockquote
        if stripped.startswith(">"):
            q_lines: List[str] = []
            while i < n and lines[i].strip().startswith(">"):
                q_lines.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            q_paras = [p.strip() for p in "\n".join(q_lines).split("\n\n") if p.strip()]
            inner = "".join(f"<p>{render_inline_html(' '.join(p.splitlines()))}</p>" for p in q_paras)
            blocks.append(f'<blockquote class="multiquote-1">{inner}</blockquote>')
            continue

        # Markdown table
        if "|" in stripped and i + 1 < n and re.match(r"^\s*\|?[\s:|-]+\|[\s:|-]*$", lines[i + 1]):
            header_cells = [c.strip() for c in stripped.strip("|").split("|")]
            i += 2  # skip header and separator
            row_html = []
            while i < n and "|" in lines[i] and lines[i].strip():
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                tds = "".join(f"<td>{render_inline_html(c)}</td>" for c in cells)
                row_html.append(f"<tr>{tds}</tr>")
                i += 1
            ths = "".join(f"<th>{render_inline_html(c)}</th>" for c in header_cells)
            blocks.append(
                f"<table><thead><tr>{ths}</tr></thead><tbody>{''.join(row_html)}</tbody></table>"
            )
            continue

        # Unordered list
        if re.match(r"^[-*+]\s+", stripped):
            items: List[str] = []
            while i < n and re.match(r"^\s*[-*+]\s+", lines[i]):
                item_text = re.sub(r"^\s*[-*+]\s+", "", lines[i]).strip()
                items.append(f"<li><section>{render_inline_html(item_text)}</section></li>")
                i += 1
            blocks.append(f"<ul>{''.join(items)}</ul>")
            continue

        # Ordered list
        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < n and re.match(r"^\s*\d+\.\s+", lines[i]):
                item_text = re.sub(r"^\s*\d+\.\s+", "", lines[i]).strip()
                items.append(f"<li><section>{render_inline_html(item_text)}</section></li>")
                i += 1
            blocks.append(f"<ol>{''.join(items)}</ol>")
            continue

        # Paragraph
        p_lines: List[str] = []
        while (
            i < n
            and lines[i].strip()
            and not lines[i].strip().startswith(("```", "~~~", "#", ">"))
            and not re.match(r"^([-*_])(\s*\1){2,}$", lines[i].strip())
            and not re.match(r"^[-*+]\s+", lines[i].strip())
            and not re.match(r"^\d+\.\s+", lines[i].strip())
            and not re.match(r'^!\[([^\]]*)\]\(([^)\s]+)(?:\s+"[^"]*")?\)$', lines[i].strip())
        ):
            p_lines.append(lines[i].strip())
            i += 1
        blocks.append(f"<p>{render_inline_html(' '.join(p_lines))}</p>")

    if refs:
        fn_items = []
        for num, label, url in refs:
            fn_items.append(
                '<span class="footnote-item">'
                f'<span class="footnote-num">[{num}] </span>'
                f"<p>{html.escape(label)}: <em>{html.escape(url)}</em></p>"
                "</span>"
            )
        blocks.append(
            '<h3 class="footnotes-sep"></h3>'
            f'<section class="footnotes">{"".join(fn_items)}</section>'
        )

    return "\n".join(blocks)


def build_preview_html(title: str, theme_key: str, inner_html: str, themes_dir: Path) -> str:
    basic_css = (themes_dir / "basic.css").read_text(encoding="utf-8")
    theme_css = (themes_dir / f"{theme_key}.css").read_text(encoding="utf-8")
    theme_label = THEME_LABELS.get(theme_key, theme_key)

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title or '公众号预览')} - {html.escape(theme_label)}</title>
  <style>
    body {{
      margin: 0;
      padding: 24px 16px 64px;
      background: #f5f5f5;
      font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Helvetica Neue", sans-serif;
    }}
    .toolbar {{
      max-width: 720px;
      margin: 0 auto 16px;
      padding: 12px 16px;
      background: #fff;
      border-radius: 8px;
      box-shadow: 0 1px 4px rgba(0,0,0,0.08);
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      flex-wrap: wrap;
    }}
    .toolbar-info {{
      font-size: 13px;
      color: #555;
    }}
    .copy-btn {{
      border: none;
      border-radius: 6px;
      background: #07c160;
      color: #fff;
      padding: 8px 14px;
      font-size: 14px;
      font-weight: 600;
      cursor: pointer;
    }}
    .copy-btn:hover {{ background: #06ad56; }}
    .paper {{
      max-width: 720px;
      margin: 0 auto;
      padding: 32px 24px;
      background: #fff;
      border-radius: 8px;
      box-shadow: 0 1px 6px rgba(0,0,0,0.08);
    }}
    {basic_css}
    {theme_css}
  </style>
</head>
<body>
  <div class="toolbar">
    <div class="toolbar-info">
      <strong>主题：</strong>{html.escape(theme_label)}
    </div>
    <button class="copy-btn" id="copyWechatBtn">复制富文本（粘贴到公众号编辑器）</button>
  </div>
  <div class="paper">
    <section id="nice">
{inner_html}
    </section>
  </div>
  <script>
    const INLINE_PROPS = [
      "color", "background-color", "background-image", "background-position",
      "background-repeat", "background-size", "font-family", "font-size",
      "font-weight", "font-style", "line-height", "letter-spacing", "text-align",
      "text-decoration", "margin-top", "margin-right", "margin-bottom", "margin-left",
      "padding-top", "padding-right", "padding-bottom", "padding-left",
      "border-top", "border-right", "border-bottom", "border-left", "border-radius",
      "display", "width", "max-width", "height", "list-style-type", "word-break",
      "overflow-x", "white-space", "opacity"
    ];

    function cloneWithInlineStyles(sourceNode) {{
      const clone = sourceNode.cloneNode(true);
      const srcAll = [sourceNode, ...sourceNode.querySelectorAll("*")];
      const dstAll = [clone, ...clone.querySelectorAll("*")];
      for (let i = 0; i < srcAll.length; i++) {{
        const cs = window.getComputedStyle(srcAll[i]);
        const styleParts = [];
        for (const prop of INLINE_PROPS) {{
          const val = cs.getPropertyValue(prop);
          if (val) styleParts.push(prop + ":" + val);
        }}
        dstAll[i].setAttribute("style", styleParts.join(";"));
      }}
      return clone;
    }}

    document.getElementById("copyWechatBtn").addEventListener("click", async () => {{
      const nice = document.getElementById("nice");
      const inlined = cloneWithInlineStyles(nice);
      const htmlStr = inlined.outerHTML;
      const btn = document.getElementById("copyWechatBtn");
      try {{
        if (navigator.clipboard && window.ClipboardItem) {{
          const item = new ClipboardItem({{
            "text/html": new Blob([htmlStr], {{ type: "text/html" }}),
            "text/plain": new Blob([nice.innerText], {{ type: "text/plain" }})
          }});
          await navigator.clipboard.write([item]);
        }} else {{
          const tmp = document.createElement("div");
          tmp.style.position = "fixed";
          tmp.style.left = "-9999px";
          tmp.appendChild(inlined);
          document.body.appendChild(tmp);
          const range = document.createRange();
          range.selectNodeContents(tmp);
          const sel = window.getSelection();
          sel.removeAllRanges();
          sel.addRange(range);
          document.execCommand("copy");
          sel.removeAllRanges();
          document.body.removeChild(tmp);
        }}
        btn.textContent = "已复制！可直接粘贴进公众号编辑器";
        setTimeout(() => (btn.textContent = "复制富文本（粘贴到公众号编辑器）"), 2500);
      }} catch (err) {{
        alert("复制失败，请手动全选正文复制：" + err);
      }}
    }});
  </script>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Path to blog post or Markdown file")
    parser.add_argument(
        "--theme",
        default="auto",
        help="Theme: auto (default), blueMountain / 前端之巅, or cuteGreen / 萌绿",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=None,
        help="Output directory (defaults to output/wechat-export/<slug>)",
    )
    parser.add_argument(
        "--copy-md",
        action="store_true",
        help="Copy clean WeChat Markdown to macOS clipboard via pbcopy",
    )
    parser.add_argument(
        "--open",
        action="store_true",
        dest="open_preview",
        help="Open generated HTML preview in default browser",
    )
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parents[1]
    themes_dir = Path(__file__).resolve().parent / "wechat_themes"
    source_path = args.source if args.source.is_absolute() else (repo_root / args.source)
    if not source_path.is_file():
        print(f"Error: file not found: {source_path}", file=sys.stderr)
        return 1

    raw = source_path.read_text(encoding="utf-8")
    meta, body = parse_frontmatter(raw)
    title = str(meta.get("title", "")).strip()
    theme_key = detect_theme(args.theme, meta, body)
    base_url = get_base_url(repo_root)

    body = resolve_relref(body, base_url)
    body = strip_leading_duplicate_h1(body, title)
    body_with_tokens, refs, local_images = extract_links_and_clean(body)

    clean_md = build_clean_markdown(body_with_tokens, refs)
    inner_html = render_markdown_to_mdnice_html(body_with_tokens, refs)
    preview_html = build_preview_html(title or source_path.stem, theme_key, inner_html, themes_dir)

    slug = source_path.stem
    out_dir = args.out_dir or (repo_root / "output" / "wechat-export" / slug)
    out_dir.mkdir(parents=True, exist_ok=True)
    md_path = out_dir / f"{slug}.wechat.md"
    html_path = out_dir / f"{slug}.preview.html"
    md_path.write_text(clean_md, encoding="utf-8")
    html_path.write_text(preview_html, encoding="utf-8")

    if args.copy_md:
        try:
            subprocess.run(["pbcopy"], input=clean_md, text=True, check=True)
            print("Copied clean Markdown to clipboard (pbcopy).")
        except Exception as exc:
            print(f"Warning: pbcopy failed: {exc}", file=sys.stderr)

    if args.open_preview:
        subprocess.run(["open", str(html_path)], check=False)

    print(f"Source   : {source_path}")
    print(f"Title    : {title or '(none)'}")
    print(f"Category : {', '.join(meta.get('categories', [])) or '(none)'}")  # type: ignore[arg-type]
    print(f"Theme    : {THEME_LABELS[theme_key]}")
    if meta.get("cover_image"):
        print(f"Cover    : {meta['cover_image']}")
    print(f"Refs     : {len(refs)} external links converted to numbered references")
    print(f"Markdown : {md_path}")
    print(f"Preview  : {html_path}")

    if local_images:
        print("\nWarning: local/relative image paths detected (upload via docs/IMAGE_PUBLISHING.md first):", file=sys.stderr)
        for img in local_images:
            print(f"  - {img}", file=sys.stderr)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
