#!/usr/bin/env python3
"""Keep retired taxonomy RSS subscriptions receiving the canonical feed."""
import argparse
from pathlib import Path
import shutil

# These mappings must match the aliases in content/categories/*/_index.md.
MAPPINGS = {'blockchain': '区块链', '投资': '投资科普', 'ai-工作流': 'ai', '工具指南': '工具'}


def preserve(output):
    for old, current in MAPPINGS.items():
        source = output / 'categories' / current / 'index.xml'
        if not source.is_file():
            raise FileNotFoundError(f'Canonical category feed is missing: {source}')
        destination = output / 'categories' / old / 'index.xml'
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    preserve(parser.parse_args().output)
    print('Legacy category feeds: preserved')
