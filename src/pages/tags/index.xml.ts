import rss from '@astrojs/rss';
import type { APIContext } from 'astro';
import { getAllPosts, getTags } from '../../lib/posts';
import { SITE, withBase } from '../../site.config';

export async function GET(context: APIContext) {
  const posts = await getAllPosts();
  const tags = getTags(posts);
  return rss({
    title: `标签 · ${SITE.title}`,
    description: `${SITE.title} 全部标签`,
    site: `${context.site?.toString().replace(/\/$/, '') || SITE.siteUrl}${SITE.base}/`,
    stylesheet: `${SITE.base}/rss-style.xsl`,
    items: tags.map((tag) => ({
      title: `#${tag.name}`,
      pubDate: tag.posts[0]?.data.date || new Date(),
      description: `#${tag.name} 标签下的 ${tag.count} 篇文章`,
      link: withBase(`/tags/${tag.slug}/`),
    })),
  });
}
