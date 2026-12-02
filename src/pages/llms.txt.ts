import { getAllPosts, getPostAbsoluteUrl } from '../lib/posts';
import { SITE, withBase } from '../site.config';

export async function GET() {
  const posts = await getAllPosts();
  const lines = [
    `# ${SITE.title}`,
    `- [关于](${SITE.siteUrl}${withBase('/about/')})`,
    `- [专题阅读](${SITE.siteUrl}${withBase('/topics/')})`,
    '',
    '## Posts',
    ...posts.map((post) => `- [${post.data.title}](${getPostAbsoluteUrl(post)})`),
    '',
  ];

  return new Response(lines.join('\n'), {
    headers: { 'Content-Type': 'text/plain; charset=utf-8' },
  });
}
