#!/usr/bin/env python3
"""Check built Astro outputs and same-site root-relative links, without network access."""
import argparse
from html.parser import HTMLParser
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            self.urls.extend(value for key, value in attrs if key == 'href' and value)


def load_baseurl(root: Path) -> str:
    astro_cfg = root / 'astro.config.mjs'
    if astro_cfg.is_file():
        text = astro_cfg.read_text(encoding='utf-8')
        site_m = re.search(r"site:\s*['\"]([^'\"]+)['\"]", text)
        base_m = re.search(r"base:\s*['\"]([^'\"]+)['\"]", text)
        if site_m:
            site = site_m.group(1).rstrip('/')
            base = (base_m.group(1) if base_m else '/').strip('/')
            return f'{site}/{base}/' if base else f'{site}/'
    return 'https://visiongem.github.io/Blog/'


def check(output: Path, baseurl: str):
    base = urlsplit(baseurl)
    prefix = base.path.rstrip('/') + '/'
    errors = []
    required = (
        'index.html',
        'index.xml',
        'index.json',
        'llms.txt',
        'robots.txt',
        'sitemap.xml',
        'search/index.html',
        'topics/index.html',
        'series/index.html',
        'projects/index.html',
        'archives/index.html',
        'about/index.html',
    )
    for name in required:
        if not (output / name).is_file() or not (output / name).stat().st_size:
            errors.append(f'Missing or empty output: {name}')

    for page in output.rglob('*.html'):
        parser = Links()
        parser.feed(page.read_text(encoding='utf-8'))
        for url in parser.urls:
            parsed = urlsplit(url)
            if parsed.scheme not in ('', 'http', 'https'):
                continue
            if parsed.netloc and parsed.netloc != base.netloc:
                continue
            if not parsed.path.startswith('/'):
                continue
            if not parsed.path.startswith(prefix):
                errors.append(f'{page.relative_to(output)}: link escapes site base: {url}')
                continue
            rel_path = unquote(parsed.path[len(prefix):])
            target = output / rel_path
            if not target.is_file() and not (target / 'index.html').is_file():
                errors.append(f'{page.relative_to(output)}: missing target: {url}')
    return sorted(set(errors))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    baseurl = load_baseurl(root)
    errors = check(args.output, baseurl)
    if errors:
        print('\n'.join(errors), file=sys.stderr)
        sys.exit(1)
    print('Required outputs and same-site root-relative links: OK')
