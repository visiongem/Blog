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

export ASTRO_TELEMETRY_DISABLED=1

echo "==> [1/4] Production build & checks"
ASTRO_OUT_DIR="$PROD_DIR" npm run build
python3 scripts/preserve_feeds.py "$PROD_DIR"
python3 scripts/check_site.py "$PROD_DIR"

echo "==> [2/4] Draft build & checks"
INCLUDE_DRAFTS=true ASTRO_OUT_DIR="$DRAFT_DIR" npm run build
python3 scripts/preserve_feeds.py "$DRAFT_DIR"
python3 scripts/check_site.py "$DRAFT_DIR"

echo "==> [3/4] Rules, skills & portability lint"
python3 scripts/lint_content.py --rules

echo "==> [4/4] Git whitespace / conflict marker check"
git diff --check

echo "All blog validation checks passed."
