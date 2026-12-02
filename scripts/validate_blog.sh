#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

PROD_DIR="$(mktemp -d /tmp/blog-preview-production.XXXXXX)"
DRAFT_DIR="$(mktemp -d /tmp/blog-preview-drafts.XXXXXX)"

cleanup() {
  rm -rf "$PROD_DIR" "$DRAFT_DIR"
}
trap cleanup EXIT

echo "==> [1/3] Production build & checks"
hugo --minify --destination "$PROD_DIR"
python3 scripts/preserve_feeds.py "$PROD_DIR"
python3 scripts/check_site.py "$PROD_DIR"

echo "==> [2/3] Draft build & checks"
hugo -D --destination "$DRAFT_DIR"
python3 scripts/preserve_feeds.py "$DRAFT_DIR"
python3 scripts/check_site.py "$DRAFT_DIR"

echo "==> [3/3] Git whitespace / conflict marker check"
git diff --check

echo "All blog validation checks passed."
