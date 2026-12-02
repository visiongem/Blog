import fs from 'node:fs';
import path from 'node:path';
import { getPostUrl, type PostEntry } from './posts';

export interface TopicItem {
  label: string;
  href: string;
  slug: string;
}

export interface TopicSection {
  title: string;
  anchor: string;
  accent: string;
  note?: string;
  items: TopicItem[];
}

export function loadTopicSections(posts: PostEntry[]): TopicSection[] {
  const postBySlug = new Map(posts.map((p) => [p.id, p]));
  const topicsRaw = fs.readFileSync(path.join(process.cwd(), 'content', 'topics.md'), 'utf-8');
  const body = topicsRaw.replace(/^---\r?\n[\s\S]*?\r?\n---\r?\n?/, '');

  const anchors = ['android-kotlin', 'wallet-security', 'ai-practice'];
  const accents = ['emerald', 'amber', 'violet'];

  const sections: TopicSection[] = [];
  let current: TopicSection | null = null;

  for (const rawLine of body.split(/\r?\n/)) {
    const line = rawLine.trim();
    if (!line) continue;

    const headingMatch = line.match(/^##\s+(.+)$/);
    if (headingMatch) {
      const idx = sections.length;
      current = {
        title: headingMatch[1].trim(),
        anchor: anchors[idx] || `topic-${idx + 1}`,
        accent: accents[idx % accents.length],
        items: [],
      };
      sections.push(current);
      continue;
    }

    const itemMatch = line.match(
      /^\d+\.\s+\[([^\]]+)\]\(\{\{[<%]\s*(?:ref|relref)\s+"([^"]+)"\s*[>%]\}\}\)$/
    );
    if (itemMatch && current) {
      const label = itemMatch[1].trim();
      const target = itemMatch[2].trim();
      const slug = target.replace(/^posts\//i, '').replace(/\.md$/i, '').toLowerCase();
      const matchedPost = postBySlug.get(slug);
      if (!matchedPost) {
        throw new Error(
          `[topics] Missing or draft target "${target}" referenced in content/topics.md`
        );
      }
      current.items.push({
        label,
        href: getPostUrl(matchedPost),
        slug,
      });
      continue;
    }

    if (current && !line.startsWith('更多文章')) {
      current.note = current.note ? `${current.note} ${line}` : line;
    }
  }

  return sections;
}
