import fs from 'node:fs';
import path from 'node:path';

const BASE = '/Blog';
const SHORTCODE_RE = /^\{\{[<%]\s*(?:ref|relref)\s+"([^"]+)"\s*[>%]\}\}$/;

function loadPostIndex(rootDir) {
  const postsDir = path.join(rootDir, 'content', 'posts');
  const map = new Map();
  if (!fs.existsSync(postsDir)) return map;
  for (const file of fs.readdirSync(postsDir)) {
    if (!file.endsWith('.md')) continue;
    const full = path.join(postsDir, file);
    const raw = fs.readFileSync(full, 'utf-8');
    const fmMatch = raw.match(/^---\r?\n([\s\S]*?)\r?\n---/);
    const draft = fmMatch ? /^\s*draft:\s*true\s*$/m.test(fmMatch[1]) : false;
    const stem = file.replace(/\.md$/i, '');
    const slug = stem.toLowerCase();
    map.set(file.toLowerCase(), { slug, draft, file });
    map.set(`posts/${file.toLowerCase()}`, { slug, draft, file });
    map.set(stem.toLowerCase(), { slug, draft, file });
    map.set(`posts/${stem.toLowerCase()}`, { slug, draft, file });
  }
  return map;
}

const STATIC_PAGES = new Map([
  ['archives.md', `${BASE}/archives/`],
  ['search.md', `${BASE}/search/`],
  ['topics.md', `${BASE}/topics/`],
  ['about.md', `${BASE}/about/`],
]);

function visit(node, fn) {
  fn(node);
  if (Array.isArray(node.children)) {
    for (const child of node.children) visit(child, fn);
  }
}

export default function remarkHugoLinks() {
  const rootDir = process.cwd();
  const postIndex = loadPostIndex(rootDir);
  const includeDrafts = process.env.INCLUDE_DRAFTS === 'true';

  return (tree, file) => {
    const sourcePath = file?.history?.[0] || '';
    let sourceIsDraft = false;
    if (sourcePath && fs.existsSync(sourcePath)) {
      const raw = fs.readFileSync(sourcePath, 'utf-8');
      const fmMatch = raw.match(/^---\r?\n([\s\S]*?)\r?\n---/);
      sourceIsDraft = fmMatch ? /^\s*draft:\s*true\s*$/m.test(fmMatch[1]) : false;
    }

    visit(tree, (node) => {
      if (node.type !== 'link' || typeof node.url !== 'string') return;
      let decoded = node.url;
      try {
        decoded = decodeURI(node.url);
      } catch {
        decoded = node.url;
      }
      const m = decoded.trim().match(SHORTCODE_RE);
      if (!m) return;

      const targetRaw = m[1].trim();
      const [targetPath, hash] = targetRaw.split('#');
      const key = targetPath.replace(/^\/+/, '').toLowerCase();

      if (STATIC_PAGES.has(key)) {
        node.url = hash ? `${STATIC_PAGES.get(key)}#${hash}` : STATIC_PAGES.get(key);
        return;
      }

      const post = postIndex.get(key);
      if (!post) {
        throw new Error(
          `[remark-hugo-links] Broken Hugo ref/relref target "${targetRaw}" in ${sourcePath || 'unknown file'}`
        );
      }

      if (!includeDrafts && !sourceIsDraft && post.draft) {
        throw new Error(
          `[remark-hugo-links] Published document references draft post "${targetRaw}" in ${sourcePath || 'unknown file'}`
        );
      }

      node.url = hash
        ? `${BASE}/posts/${post.slug}/#${hash}`
        : `${BASE}/posts/${post.slug}/`;
    });
  };
}
