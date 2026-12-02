import { getAllPosts, getCategories, getPostAbsoluteUrl, getSeriesList, getTags } from '../lib/posts';
import { SITE, withBase } from '../site.config';

export async function GET() {
  const posts = await getAllPosts();
  const categories = getCategories(posts);
  const tags = getTags(posts);
  const seriesList = getSeriesList(posts);

  const staticPaths = [
    '/',
    '/posts/',
    '/series/',
    '/topics/',
    '/projects/',
    '/archives/',
    '/categories/',
    '/tags/',
    '/search/',
    '/about/',
  ];
  const urls: Array<{ loc: string; lastmod?: string }> = [
    ...staticPaths.map((p) => ({ loc: `${SITE.siteUrl}${withBase(p)}` })),
    ...seriesList.map((s) => ({ loc: `${SITE.siteUrl}${withBase(`/series/${s.slug}/`)}` })),
    ...posts.map((post) => ({
      loc: getPostAbsoluteUrl(post),
      lastmod: (post.data.lastmod || post.data.date)?.toISOString(),
    })),
    ...categories.map((c) => ({ loc: `${SITE.siteUrl}${withBase(`/categories/${c.slug}/`)}` })),
    ...tags.map((t) => ({ loc: `${SITE.siteUrl}${withBase(`/tags/${t.slug}/`)}` })),
  ];

  const xml = [
    '<?xml version="1.0" encoding="utf-8"?>',
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ...urls.map((u) =>
      u.lastmod
        ? `  <url><loc>${u.loc}</loc><lastmod>${u.lastmod}</lastmod></url>`
        : `  <url><loc>${u.loc}</loc></url>`
    ),
    '</urlset>',
    '',
  ].join('\n');

  return new Response(xml, {
    headers: { 'Content-Type': 'application/xml; charset=utf-8' },
  });
}
