import fs from 'node:fs';
import path from 'node:path';
import { getCollection, type CollectionEntry } from 'astro:content';
import { SITE, withBase } from '../site.config';

export type PostEntry = CollectionEntry<'posts'>;

const includeDrafts = process.env.INCLUDE_DRAFTS === 'true';

let originalFileMapCache: Map<string, string> | null = null;

function getOriginalFileMap(): Map<string, string> {
  if (originalFileMapCache) return originalFileMapCache;
  const map = new Map<string, string>();
  const postsDir = path.join(process.cwd(), 'content', 'posts');
  if (fs.existsSync(postsDir)) {
    for (const file of fs.readdirSync(postsDir)) {
      if (!file.endsWith('.md')) continue;
      map.set(file.replace(/\.md$/i, '').toLowerCase(), file);
    }
  }
  originalFileMapCache = map;
  return map;
}

export function hugoUrlize(input: string): string {
  return input
    .trim()
    .toLowerCase()
    .replace(/\s+/g, '-')
    .replace(/[^\p{L}\p{N}_.-]+/gu, '')
    .replace(/-+/g, '-')
    .replace(/^-|-$/g, '');
}

export function getPostTitle(post: PostEntry): string {
  if (post.data.title && post.data.title.trim()) return post.data.title.trim();
  const m = (post.body || '').match(/^#\s+(.+)$/m);
  return m ? m[1].trim() : post.id;
}

export async function getAllPosts(): Promise<PostEntry[]> {
  const all = await getCollection('posts');
  return all
    .filter((post) => includeDrafts || !post.data.draft)
    .map((post) => {
      if (!post.data.title) {
        post.data.title = getPostTitle(post);
      }
      return post;
    })
    .sort((a, b) => (b.data.date?.getTime() || 0) - (a.data.date?.getTime() || 0));
}

export function getPostUrl(post: PostEntry): string {
  return withBase(`/posts/${post.id}/`);
}

export function getPostAbsoluteUrl(post: PostEntry): string {
  return `${SITE.siteUrl}${getPostUrl(post)}`;
}

export function getEditUrl(post: PostEntry): string {
  const orig = getOriginalFileMap().get(post.id) || `${post.id}.md`;
  return `${SITE.editBaseUrl}${encodeURIComponent(orig)}`;
}

export function resolveCoverUrl(image?: string): string | null {
  if (!image) return null;
  if (/^https?:\/\//i.test(image)) return image;
  const normalized = image.replace(/^\/+/, '');
  const localPath = path.join(process.cwd(), 'static', normalized);
  if (!fs.existsSync(localPath)) return null;
  return withBase(`/${normalized}`);
}

export function stripMarkdown(md: string): string {
  return md
    .replace(/```[\s\S]*?```/g, ' ')
    .replace(/`[^`]*`/g, ' ')
    .replace(/!\[[^\]]*\]\([^)]*\)/g, ' ')
    .replace(/\[([^\]]+)\]\([^)]*\)/g, '$1')
    .replace(/\{\{[<%][\s\S]*?[>%]\}\}/g, ' ')
    .replace(/^#{1,6}\s+/gm, '')
    .replace(/[*_~>-]+/g, ' ')
    .replace(/<[^>]+>/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

export function getPostSummary(post: PostEntry, maxLength = 130): string {
  const explicit = post.data.description || post.data.summary;
  if (explicit && explicit.trim()) return explicit.trim();
  const plain = stripMarkdown(post.body || '');
  if (plain.length <= maxLength) return plain;
  return `${plain.slice(0, maxLength).trim()}…`;
}

export function getReadingStats(body = ''): { words: number; minutes: number } {
  const plain = stripMarkdown(body);
  const cjkCount = (plain.match(/[\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af]/g) || []).length;
  const latinWords = (plain.replace(/[\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af]/g, ' ').match(/[a-zA-Z0-9_]+/g) || []).length;
  const words = cjkCount + latinWords;
  const minutes = Math.max(1, Math.ceil(words / 350));
  return { words, minutes };
}

export function formatDate(date?: Date): string {
  if (!date || Number.isNaN(date.getTime())) return '';
  const y = date.getFullYear();
  const m = String(date.getMonth() + 1).padStart(2, '0');
  const d = String(date.getDate()).padStart(2, '0');
  return `${y}-${m}-${d}`;
}

export interface TaxonomyItem {
  name: string;
  slug: string;
  count: number;
  posts: PostEntry[];
}

export interface SeriesItem {
  name: string;
  slug: string;
  count: number;
  posts: PostEntry[];
  latestDate?: Date;
}

export interface PostSeriesContext {
  series: SeriesItem;
  currentIndex: number; // 0-based
  prevInSeries: PostEntry | null;
  nextInSeries: PostEntry | null;
}

export function getSeriesList(posts: PostEntry[]): SeriesItem[] {
  const map = new Map<string, PostEntry[]>();
  for (const post of posts) {
    const raw = post.data.series?.trim();
    if (!raw) continue;
    const list = map.get(raw) || [];
    list.push(post);
    map.set(raw, list);
  }

  const items: SeriesItem[] = [];
  for (const [name, list] of map.entries()) {
    const sorted = [...list].sort((a, b) => {
      const ao = a.data.series_order ?? Number.MAX_SAFE_INTEGER;
      const bo = b.data.series_order ?? Number.MAX_SAFE_INTEGER;
      if (ao !== bo) return ao - bo;
      return (a.data.date?.getTime() || 0) - (b.data.date?.getTime() || 0);
    });
    const latestTs = Math.max(...sorted.map((p) => p.data.date?.getTime() || 0));
    items.push({
      name,
      slug: hugoUrlize(name),
      count: sorted.length,
      posts: sorted,
      latestDate: latestTs > 0 ? new Date(latestTs) : undefined,
    });
  }

  return items.sort(
    (a, b) => (b.latestDate?.getTime() || 0) - (a.latestDate?.getTime() || 0) || b.count - a.count
  );
}

export function getPostSeriesContext(
  post: PostEntry,
  allPosts: PostEntry[]
): PostSeriesContext | null {
  const seriesName = post.data.series?.trim();
  if (!seriesName) return null;
  const series = getSeriesList(allPosts).find((s) => s.name === seriesName);
  if (!series) return null;
  const currentIndex = series.posts.findIndex((p) => p.id === post.id);
  if (currentIndex === -1) return null;
  return {
    series,
    currentIndex,
    prevInSeries: currentIndex > 0 ? series.posts[currentIndex - 1] : null,
    nextInSeries: currentIndex < series.posts.length - 1 ? series.posts[currentIndex + 1] : null,
  };
}

export function getCategories(posts: PostEntry[]): TaxonomyItem[] {
  const map = new Map<string, TaxonomyItem>();
  for (const post of posts) {
    for (const raw of post.data.categories) {
      const slug = hugoUrlize(raw);
      if (!slug) continue;
      const existing = map.get(slug);
      if (existing) {
        existing.count += 1;
        existing.posts.push(post);
      } else {
        map.set(slug, { name: raw, slug, count: 1, posts: [post] });
      }
    }
  }
  return Array.from(map.values()).sort((a, b) => b.count - a.count || a.name.localeCompare(b.name, 'zh-CN'));
}

export function getTags(posts: PostEntry[]): TaxonomyItem[] {
  const map = new Map<string, TaxonomyItem>();
  for (const post of posts) {
    for (const raw of post.data.tags) {
      const slug = hugoUrlize(raw);
      if (!slug) continue;
      const existing = map.get(slug);
      if (existing) {
        existing.count += 1;
        existing.posts.push(post);
      } else {
        map.set(slug, { name: raw, slug, count: 1, posts: [post] });
      }
    }
  }
  return Array.from(map.values()).sort((a, b) => b.count - a.count || a.name.localeCompare(b.name, 'zh-CN'));
}

export function getCategoryAccent(category?: string): string {
  if (!category) return 'sky';
  const c = category.toLowerCase();
  if (['android', 'kmp', 'flutter'].includes(c)) return 'emerald';
  if (['区块链', 'blockchain', '投资科普'].includes(c)) return 'amber';
  if (['ai', 'web'].includes(c)) return 'violet';
  return 'sky';
}
