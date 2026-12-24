#!/usr/bin/env python3
"""Deterministic linter for Blog/WeChat rules, articles, and image posts.

Zero external dependencies (Python 3.9+ stdlib only) so any machine and any
AI agent can run the exact same mechanical checks:

  python3 scripts/lint_content.py --rules
  python3 scripts/lint_content.py wechat/image-posts/<track>/<slug>/copy.md
  python3 scripts/lint_content.py content/posts/<slug>.md
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent

TOPIC_LINE_RE = re.compile(r"^#[^#\s＃]+(?:\s+#[^#\s＃]+)*$")
MD_LINK_RE = re.compile(r"\[[^\]]+\]\((https?://[^)]+)\)")
REL_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
ABS_HOME_RE = re.compile(r"(/Users/[A-Za-z0-9._-]+/|/home/[A-Za-z0-9._-]+/|C:\\\\Users\\\\)")

S_TIER_PHRASES = [
    "在当今快速发展",
    "随着.*不断演进",
    "接下来，我们将深入探讨",
    "本文将带你全面了解",
    "不可否认的是",
    "深度剖析",
    "一文看懂",
    "赋能",
    "抓手",
    "闭环",
    "颠覆性",
    "全方位",
    "总而言之",
    "综上所述",
]
FAKE_STAT_RE = re.compile(r"(?:9[0-9]|8[0-9])%\s*的(?:人|新手|新人|用户|职场人|开发者)")
NEG_CONTRAST_RE = re.compile(r"不是[^，。！？\n]{1,20}[，,]?\s*(?:而是|是)")
FENCED_CODE_RE = re.compile(r"```.*?```", re.S)


def _strip_code(text: str) -> str:
    text = FENCED_CODE_RE.sub("", text)
    return re.sub(r"`[^`\n]+`", "", text)


def _check_chinese_slop(prose: str) -> List[str]:
    warnings: List[str] = []
    clean = _strip_code(prose)
    if "——" in clean:
        warnings.append("正文含中文破折号「——」，建议改用逗号、句号或括号拆开（stop-slop/zh-patterns）")
    hits = [pat for pat in S_TIER_PHRASES if re.search(pat, clean)]
    if hits:
        warnings.append(f"命中高频 AI 套话/空泛大词: {', '.join(hits[:5])}")
    neg_count = len(NEG_CONTRAST_RE.findall(clean))
    if neg_count >= 3:
        warnings.append(f"「不是……而是/是……」翻案否定结构出现 {neg_count} 次，建议拆改直接陈述结论")
    if FAKE_STAT_RE.search(clean):
        warnings.append("出现疑似泛化百分比（如 80%/90%+ 的人），请确认有明确一手来源，否则改为具体事实")
    return warnings


def lint_image_post(copy_path: Path) -> Tuple[List[str], List[str], Dict[str, object]]:
    """Return (errors, warnings, stats) for a WeChat image-post copy.md."""
    errors: List[str] = []
    warnings: List[str] = []
    text = copy_path.read_text(encoding="utf-8")

    title = ""
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("# ") and not s.startswith("## "):
            title = s[2:].strip()
            break
    if not title:
        errors.append("缺少一级标题（# 标题）")
    else:
        if len(title) > 20:
            errors.append(f"贴图标题超 20 字硬上限（当前 {len(title)} 字）: {title}")
        if "?" in title or "？" in title:
            warnings.append(f"贴图标题含问号，可能触发诱导评论风控或偏离陈述规范: {title}")
        if title.startswith("📢"):
            warnings.append("贴图标题含冗余前缀 📢")
        if title.count("！") + title.count("!") >= 2:
            warnings.append(f"贴图标题感叹号过多: {title}")

    m_body = re.search(r"^##\s+发布配文\s*\n(.*?)(?=^##\s+|\Z)", text, re.M | re.S)
    prose_len = 0
    topic_count = 0
    if not m_body or not m_body.group(1).strip():
        errors.append("缺少或空的「## 发布配文」区块")
    else:
        body = m_body.group(1).strip()
        lines = [ln.strip() for ln in body.splitlines() if ln.strip()]
        last_line = lines[-1] if lines else ""
        if last_line.startswith(("#", "＃")):
            if not TOPIC_LINE_RE.fullmatch(last_line):
                errors.append(f"底部话题标签格式不规范（须单 # 开头、词内无空格、半角空格分隔）: {last_line}")
            else:
                tags = last_line.split()
                topic_count = len(tags)
                if not (4 <= topic_count <= 6):
                    warnings.append(f"底部话题标签数量为 {topic_count} 个，规范建议 4–6 个")
            prose = "\n".join(lines[:-1])
        else:
            errors.append("「## 发布配文」末尾缺少独立的话题标签行（4–6 个单 # 标签）")
            prose = body

        prose_len = len(re.sub(r"\s+", "", prose))
        if prose_len < 200:
            warnings.append(f"配文正文偏短（{prose_len} 字，规范 200–450 字）")
        elif prose_len > 450:
            warnings.append(f"配文正文偏长（{prose_len} 字，规范 200–450 字）")

        if MD_LINK_RE.search(prose):
            errors.append("「## 发布配文」正文中存在 Markdown 外链（公众号不可点击，请移至「## 来源」）")
        warnings.extend(_check_chinese_slop(prose))

    m_imgs = re.search(r"^##\s+发图顺序\s*\n(.*?)(?=^##\s+|\Z)", text, re.M | re.S)
    img_count = 0
    if not m_imgs:
        errors.append("缺少「## 发图顺序」区块")
    else:
        refs: List[str] = []
        for line in m_imgs.group(1).splitlines():
            s = line.strip()
            if not s or not re.match(r"^(?:\d+\.|[-*])\s+", s):
                continue
            m_link = re.search(r"\[[^\]]+\]\(([^)]+)\)", s)
            m_code = re.search(r"`([^`]+)`", s)
            if m_link:
                refs.append(m_link.group(1).strip())
            elif m_code:
                refs.append(m_code.group(1).strip())
        img_count = len(refs)
        if not refs:
            errors.append("「## 发图顺序」中未解析到图片路径")
        elif len(refs) > 20:
            errors.append(f"微信贴图最多 20 张图片，当前 {len(refs)} 张")
        for ref in refs:
            p = Path(ref)
            if not p.is_absolute():
                p = (copy_path.parent / p).resolve()
            if not p.is_file():
                errors.append(f"配图文件不存在: {ref}")

    stats = {
        "title": title,
        "title_len": len(title),
        "prose_len": prose_len,
        "topic_count": topic_count,
        "image_count": img_count,
    }
    return errors, warnings, stats


def lint_article(article_path: Path) -> Tuple[List[str], List[str], Dict[str, object]]:
    """Return (errors, warnings, stats) for a blog or WeChat long article."""
    errors: List[str] = []
    warnings: List[str] = []
    text = article_path.read_text(encoding="utf-8")
    is_blog = "content/posts" in article_path.as_posix()

    fm = ""
    body = text
    m_fm = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if m_fm:
        fm, body = m_fm.group(1), m_fm.group(2)
    elif is_blog:
        errors.append("博客文章缺少 YAML frontmatter")

    title = ""
    if fm:
        m_t = re.search(r'^title:\s*["\']?(.+?)["\']?\s*$', fm, re.M)
        if m_t:
            title = m_t.group(1).strip()
        if is_blog:
            if not re.search(r"^date:\s*\S+", fm, re.M):
                errors.append("博客 frontmatter 缺少 date 字段")
            if not re.search(r"^categories:\s*", fm, re.M):
                errors.append("博客 frontmatter 缺少 categories 字段")
            if re.search(r"^# .+", _strip_code(body), re.M):
                warnings.append("博客正文含重复一级标题（# H1），通常应由 frontmatter title 渲染")
    if not title:
        m_h1 = re.search(r"^# (.+)$", body, re.M)
        if m_h1:
            title = m_h1.group(1).strip()

    if not title:
        errors.append("未找到文章标题")
    else:
        if len(title) > 28:
            warnings.append(f"长文标题超过 28 字破例上限（当前 {len(title)} 字）: {title}")
        elif len(title) > 20:
            warnings.append(f"长文标题超过 20 字默认目标（当前 {len(title)} 字，确认是否确需破例）: {title}")

    warnings.extend(_check_chinese_slop(body))
    stats = {"title": title, "title_len": len(title)}
    return errors, warnings, stats


def lint_rules(repo_root: Path) -> Tuple[List[str], List[str]]:
    """Verify cross-agent rules, skill frontmatter, links, portability, and .gitignore."""
    errors: List[str] = []
    warnings: List[str] = []

    required_entries = [
        "AGENTS.md",
        "CLAUDE.md",
        "GEMINI.md",
        ".cursor/rules/skills.mdc",
        ".cursor/rules/article-images.mdc",
        "docs/WRITING_SKILLS.md",
        "docs/PROJECT_GUIDELINES.md",
        "docs/IMAGE_PUBLISHING.md",
        "wechat/image-posts/AGENTS.md",
    ]
    for rel in required_entries:
        if not (repo_root / rel).is_file():
            errors.append(f"缺少跨 Agent 关键入口/规则文件: {rel}")

    # 1. Skill frontmatter
    skills_dir = repo_root / ".agents" / "skills"
    for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
        txt = skill_md.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n", txt, re.S)
        if not m:
            errors.append(f"Skill 缺少 YAML frontmatter: {skill_md.relative_to(repo_root)}")
            continue
        fm = m.group(1)
        if not re.search(r"^name:\s*\S+", fm, re.M) or not re.search(r"^description:\s*\S+", fm, re.M):
            errors.append(f"Skill frontmatter 缺少 name 或 description: {skill_md.relative_to(repo_root)}")

    # 2. Relative markdown links, hardcoded paths, and retired drift checks
    rule_files: List[Path] = [
        repo_root / "AGENTS.md",
        repo_root / "CLAUDE.md",
        repo_root / "GEMINI.md",
        repo_root / "README.md",
        repo_root / "docs/WRITING_SKILLS.md",
        repo_root / "docs/PROJECT_GUIDELINES.md",
        repo_root / "wechat/image-posts/AGENTS.md",
        *sorted((repo_root / ".agents/skills").rglob("*.md")),
        *sorted((repo_root / "wechat/image-posts").glob("*/AGENTS.md")),
    ]
    retired_terms = ["writing-wechat-narrative", "自述文", "人生百态", "PaperMod"]

    for f in rule_files:
        if not f.is_file():
            continue
        rel_str = str(f.relative_to(repo_root))
        txt = f.read_text(encoding="utf-8")
        for target in REL_LINK_RE.findall(txt):
            if target.startswith(("http://", "https://", "mailto:", "#", "<")):
                continue
            resolved = (f.parent / target.split("#")[0]).resolve()
            if not resolved.exists():
                errors.append(f"规则文件断链 {rel_str} -> {target}")
        if ABS_HOME_RE.search(txt):
            errors.append(f"规则文件含本机绝对路径（破坏跨电脑迁移）: {rel_str}")
        for term in retired_terms:
            if term in txt:
                errors.append(f"规则文件残留已退役模块词「{term}」: {rel_str}")

    for py_file in sorted((repo_root / "scripts").glob("*.py")):
        if py_file.name == "lint_content.py":
            continue
        if ABS_HOME_RE.search(py_file.read_text(encoding="utf-8")):
            errors.append(f"脚本含本机绝对路径: {py_file.relative_to(repo_root)}")

    # 3. Verify .gitignore contract when inside a git repo
    if (repo_root / ".git").exists():
        must_keep = [
            "wechat/image-posts/AGENTS.md",
            *[str(p.relative_to(repo_root)) for p in sorted((repo_root / "wechat/image-posts").glob("*/AGENTS.md"))],
        ]
        for path_str in must_keep:
            res = subprocess.run(
                ["git", "check-ignore", "-q", path_str],
                cwd=repo_root,
                check=False,
            )
            if res.returncode == 0:
                errors.append(f".gitignore 错误地忽略了贴图规则文件: {path_str}")

        sample_draft = "wechat/image-posts/tv-movie-calendar/2099-01-01-smoke-test/copy.md"
        res_draft = subprocess.run(
            ["git", "check-ignore", "-q", sample_draft],
            cwd=repo_root,
            check=False,
        )
        if res_draft.returncode != 0:
            errors.append(f".gitignore 未忽略贴图草稿路径: {sample_draft}")

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="*", type=Path, help="Article or image-post copy.md files to lint")
    parser.add_argument("--rules", action="store_true", help="Verify cross-agent rules, skills, links, and .gitignore")
    parser.add_argument("--strict", action="store_true", help="Treat warnings as errors (non-zero exit)")
    args = parser.parse_args()

    if not args.rules and not args.paths:
        parser.print_help()
        return 2

    total_errors = 0
    total_warnings = 0

    if args.rules:
        errs, warns = lint_rules(REPO_ROOT)
        total_errors += len(errs)
        total_warnings += len(warns)
        print(f"[rules] errors={len(errs)} warnings={len(warns)}")
        for e in errs:
            print(f"  ERROR: {e}")
        for w in warns:
            print(f"  WARN : {w}")

    for raw_p in args.paths:
        p = raw_p if raw_p.is_absolute() else (REPO_ROOT / raw_p)
        if p.is_dir() and (p / "copy.md").is_file():
            p = p / "copy.md"
        if not p.is_file():
            print(f"ERROR: file not found: {raw_p}", file=sys.stderr)
            total_errors += 1
            continue
        is_image_post = p.name == "copy.md" or "wechat/image-posts/" in p.as_posix()
        if is_image_post:
            errs, warns, stats = lint_image_post(p)
            summary = (
                f"title={stats['title_len']}c prose={stats['prose_len']}c "
                f"topics={stats['topic_count']} images={stats['image_count']}"
            )
        else:
            errs, warns, stats = lint_article(p)
            summary = f"title={stats['title_len']}c"
        total_errors += len(errs)
        total_warnings += len(warns)
        print(f"[{raw_p}] {summary} | errors={len(errs)} warnings={len(warns)}")
        for e in errs:
            print(f"  ERROR: {e}")
        for w in warns:
            print(f"  WARN : {w}")

    if total_errors > 0 or (args.strict and total_warnings > 0):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
