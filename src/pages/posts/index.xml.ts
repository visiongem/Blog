import rss from '@astrojs/rss';
import type { APIContext } from 'astro';
import { getAllPosts, getPostSummary, getPostUrl } from '../../lib/posts';
import { SITE } from '../../site.config';

export async function GET(context: APIContext) {
  const posts = await getAllPosts();
  return rss({
    title: `Posts · ${SITE.title}`,
    description: SITE.description,
    site: `${context.site?.toString().replace(/\/$/, '') || SITE.siteUrl}${SITE.base}/`,
    stylesheet: `${SITE.base}/rss-style.xsl`,
    items: posts.map((post) => ({
      title: post.data.title,
      pubDate: post.data.date || new Date(0),
      description: getPostSummary(post, 220),
      link: getPostUrl(post),
      categories: post.data.categories,
    })),
  });
}
