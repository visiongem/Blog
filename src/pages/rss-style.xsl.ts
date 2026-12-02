export async function GET() {
  const xsl = `<?xml version="1.0" encoding="utf-8"?>
<xsl:stylesheet version="3.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
  <xsl:output method="html" version="1.0" encoding="UTF-8" indent="yes"/>
  <xsl:template match="/">
    <html xmlns="http://www.w3.org/1999/xhtml" lang="zh-CN">
      <head>
        <title><xsl:value-of select="/rss/channel/title"/> · RSS 订阅</title>
        <meta charset="utf-8"/>
        <meta name="viewport" content="width=device-width, initial-scale=1"/>
        <style>
          :root {
            color-scheme: dark;
          }
          * { box-sizing: border-box; margin: 0; padding: 0; }
          body {
            background-color: #090c10;
            background-image:
              radial-gradient(60% 45% at 20% 0%, rgba(56, 189, 248, 0.14), transparent 70%),
              linear-gradient(to right, rgba(148, 163, 184, 0.06) 1px, transparent 1px),
              linear-gradient(to bottom, rgba(148, 163, 184, 0.06) 1px, transparent 1px);
            background-size: 100% 100%, 36px 36px, 36px 36px;
            color: #e6edf3;
            font-family: "Inter", -apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", sans-serif;
            line-height: 1.7;
            padding: 2.5rem 1.25rem 4rem;
          }
          .container {
            max-width: 780px;
            margin: 0 auto;
          }
          .banner {
            background: #11161f;
            border: 1px solid rgba(56, 189, 248, 0.28);
            border-radius: 16px;
            padding: 1.5rem 1.75rem;
            margin-bottom: 2rem;
          }
          .badge {
            display: inline-block;
            font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
            font-size: 11px;
            font-weight: 600;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            color: #38bdf8;
            background: rgba(56, 189, 248, 0.12);
            border: 1px solid rgba(56, 189, 248, 0.25);
            border-radius: 6px;
            padding: 2px 8px;
          }
          h1 {
            margin-top: 0.75rem;
            font-size: 1.75rem;
            font-weight: 700;
            letter-spacing: -0.02em;
          }
          .desc {
            margin-top: 0.5rem;
            color: #94a3b8;
            font-size: 0.92rem;
          }
          .tip {
            margin-top: 1rem;
            padding: 0.85rem 1rem;
            border-radius: 10px;
            background: #090c10;
            border: 1px solid rgba(255, 255, 255, 0.08);
            font-size: 0.85rem;
            color: #cbd5e1;
          }
          .actions {
            margin-top: 1rem;
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            gap: 0.75rem;
          }
          .btn-primary {
            cursor: pointer;
            border: none;
            border-radius: 10px;
            padding: 0.55rem 1.1rem;
            font-size: 0.85rem;
            font-weight: 600;
            color: #ffffff;
            background: linear-gradient(90deg, #0ea5e9, #6366f1);
          }
          .btn-primary:hover { filter: brightness(1.1); }
          .btn-secondary {
            display: inline-block;
            text-decoration: none;
            border-radius: 10px;
            padding: 0.5rem 1rem;
            font-size: 0.85rem;
            color: #e6edf3;
            background: #161d29;
            border: 1px solid rgba(255, 255, 255, 0.1);
          }
          .btn-secondary:hover { border-color: rgba(56, 189, 248, 0.4); }
          .section-title {
            font-size: 0.8rem;
            font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: #38bdf8;
            margin-bottom: 1rem;
          }
          .list {
            display: flex;
            flex-direction: column;
            gap: 0.85rem;
          }
          .card {
            display: block;
            text-decoration: none;
            background: #11161f;
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 14px;
            padding: 1.15rem 1.35rem;
            transition: border-color 0.2s ease;
          }
          .card:hover {
            border-color: rgba(56, 189, 248, 0.4);
          }
          .card-title {
            color: #e6edf3;
            font-size: 1.05rem;
            font-weight: 600;
          }
          .card:hover .card-title {
            color: #38bdf8;
          }
          .card-meta {
            margin-top: 0.3rem;
            font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
            font-size: 0.75rem;
            color: #64748b;
          }
          .card-desc {
            margin-top: 0.5rem;
            font-size: 0.86rem;
            color: #94a3b8;
            display: -webkit-box;
            -webkit-line-clamp: 2;
            -webkit-box-orient: vertical;
            overflow: hidden;
          }
        </style>
      </head>
      <body>
        <div class="container">
          <div class="banner">
            <span class="badge">RSS Feed</span>
            <h1><xsl:value-of select="/rss/channel/title"/></h1>
            <p class="desc"><xsl:value-of select="/rss/channel/description"/></p>
            <div class="tip">
              <strong>如何订阅：</strong>这是一个标准 RSS 订阅源。点击下方按钮复制地址，粘贴到 <strong>Follow</strong>、<strong>NetNewsWire</strong>、<strong>Feedly</strong> 或 <strong>Inoreader</strong> 等阅读器即可自动接收新文章推送。
            </div>
            <div class="actions">
              <button type="button" class="btn-primary" id="copy-feed-btn">一键复制订阅地址</button>
              <a class="btn-secondary">
                <xsl:attribute name="href"><xsl:value-of select="/rss/channel/link"/></xsl:attribute>
                ← 返回博客首页
              </a>
            </div>
          </div>

          <div class="section-title">最新更新预览</div>
          <div class="list">
            <xsl:for-each select="/rss/channel/item">
              <a class="card">
                <xsl:attribute name="href"><xsl:value-of select="link"/></xsl:attribute>
                <div class="card-title"><xsl:value-of select="title"/></div>
                <div class="card-meta"><xsl:value-of select="substring(pubDate, 1, 16)"/></div>
                <xsl:if test="description != ''">
                  <div class="card-desc"><xsl:value-of select="description"/></div>
                </xsl:if>
              </a>
            </xsl:for-each>
          </div>
        </div>
        <script>
          const btn = document.getElementById('copy-feed-btn');
          if (btn) {
            btn.addEventListener('click', async () => {
              try {
                await navigator.clipboard.writeText(window.location.href);
                btn.textContent = '已复制订阅地址 ✓';
                setTimeout(() => { btn.textContent = '一键复制订阅地址'; }, 2200);
              } catch {
                btn.textContent = window.location.href;
              }
            });
          }
        </script>
      </body>
    </html>
  </xsl:template>
</xsl:stylesheet>`;

  return new Response(xsl, {
    headers: { 'Content-Type': 'application/xml; charset=utf-8' },
  });
}
