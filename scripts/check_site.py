#!/usr/bin/env python3
"""Check built outputs and same-site root-relative links, without network access."""
import argparse
from html.parser import HTMLParser
from pathlib import Path
import sys
import json
import subprocess
from urllib.parse import unquote, urlsplit


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            self.urls.extend(value for key, value in attrs if key == 'href' and value)


def check(output, config):
    base = urlsplit(config['baseurl'])
    prefix = base.path.rstrip('/') + '/'
    errors = []
    for name in ('index.html', 'index.xml', 'index.json', 'llms.txt', 'search/index.html', 'topics/index.html'):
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
            target = output / unquote(parsed.path[len(prefix):])
            if not target.is_file() and not (target / 'index.html').is_file():
                errors.append(f'{page.relative_to(output)}: missing target: {url}')
    return sorted(set(errors))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    config = json.loads(subprocess.check_output(
        ['hugo', 'config', '--format', 'json'], cwd=root, text=True))
    errors = check(args.output, config)
    if errors:
        print('\n'.join(errors), file=sys.stderr)
        sys.exit(1)
    print('Required outputs and same-site root-relative links: OK')
