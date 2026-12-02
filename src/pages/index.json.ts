import { formatDate, getAllPosts, getPostSummary, getPostUrl, stripMarkdown } from '../lib/posts';

export async function GET() {
  const posts = await getAllPosts();
  const payload = posts.map((post) => ({
    title: post.data.title,
    permalink: getPostUrl(post),
    date: formatDate(post.data.date),
    categories: post.data.categories,
    tags: post.data.tags,
    summary: getPostSummary(post, 180),
    content: stripMarkdown(post.body || '').slice(0, 1200),
  }));

  return new Response(JSON.stringify(payload), {
    headers: { 'Content-Type': 'application/json; charset=utf-8' },
  });
}
