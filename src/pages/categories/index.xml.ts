import rss from '@astrojs/rss';
import type { APIContext } from 'astro';
import { getAllPosts, getCategories } from '../../lib/posts';
import { SITE, withBase } from '../../site.config';

export async function GET(context: APIContext) {
  const posts = await getAllPosts();
  const categories = getCategories(posts);
  return rss({
    title: `分类 · ${SITE.title}`,
    description: `${SITE.title} 全部分类`,
    site: `${context.site?.toString().replace(/\/$/, '') || SITE.siteUrl}${SITE.base}/`,
    stylesheet: `${SITE.base}/rss-style.xsl`,
    items: categories.map((cat) => ({
      title: cat.name,
      pubDate: cat.posts[0]?.data.date || new Date(),
      description: `${cat.name} 分类下的 ${cat.count} 篇文章`,
      link: withBase(`/categories/${cat.slug}/`),
    })),
  });
}
