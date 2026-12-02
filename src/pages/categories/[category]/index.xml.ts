import rss from '@astrojs/rss';
import type { APIContext } from 'astro';
import { getAllPosts, getCategories, getPostSummary, getPostUrl, type TaxonomyItem } from '../../../lib/posts';
import { SITE } from '../../../site.config';

export async function getStaticPaths() {
  const posts = await getAllPosts();
  const categories = getCategories(posts);
  return categories.map((item) => ({
    params: { category: item.slug },
    props: { item },
  }));
}

export async function GET(context: APIContext) {
  const { item } = context.props as { item: TaxonomyItem };
  return rss({
    title: `${item.name} · ${SITE.title}`,
    description: `${SITE.title}「${item.name}」分类文章订阅`,
    site: `${context.site?.toString().replace(/\/$/, '') || SITE.siteUrl}${SITE.base}/`,
    stylesheet: `${SITE.base}/rss-style.xsl`,
    items: item.posts.map((post) => ({
      title: post.data.title,
      pubDate: post.data.date || new Date(0),
      description: getPostSummary(post, 220),
      link: getPostUrl(post),
      categories: post.data.categories,
    })),
  });
}
