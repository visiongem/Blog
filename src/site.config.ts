export const SITE = {
  title: "Yane's Blog",
  brand: 'Yane.dev',
  author: 'Yane',
  description: 'Android / Kotlin、区块链 / DeFi 与 AI 工程实践笔记，记录学习、思考与实战。',
  siteUrl: 'https://visiongem.github.io',
  base: '/Blog',
  pageSize: 10,
  locale: 'zh-CN',
  githubUrl: 'https://github.com/visiongem',
  editBaseUrl: 'https://github.com/visiongem/Blog/tree/master/content/posts/',
  wechat: {
    name: 'Yane 技术笔记',
    description: '同步发布 Android / Kotlin、区块链安全科普与 AI 工程实践长文。',
    qrImage: '', // 可随时填入公开二维码图片 URL，留空时展示简洁提示卡片
  },
  nav: [
    { label: '首页', href: '/' },
    { label: '专栏/合集', href: '/series/' },
    { label: '文章', href: '/posts/' },
    { label: '项目', href: '/projects/' },
    { label: '关于', href: '/about/' },
  ],
  projects: [
    {
      name: "Yane's Blog",
      tagline: '基于 Astro 5 + Tailwind CSS v4 构建的科技感个人门面与技术博客，100% 兼容历史 Hugo URL、RSS 与多平台写稿工作流。',
      status: 'Active',
      accent: 'sky',
      tech: ['Astro', 'Tailwind CSS', 'TypeScript', 'GitHub Pages'],
      repoUrl: 'https://github.com/visiongem/Blog',
      demoUrl: 'https://visiongem.github.io/Blog/',
    },
    {
      name: 'Android / Kotlin 工程实践笔记',
      tagline: '系统沉淀协程、Jetpack Compose、性能调优与高频架构场景的实战拆解与面试复盘。',
      status: 'Ongoing',
      accent: 'emerald',
      tech: ['Kotlin', 'Jetpack Compose', 'Coroutines', 'Android'],
      repoUrl: 'https://github.com/visiongem',
      demoUrl: '/Blog/categories/android/',
    },
    {
      name: 'Web3 钱包与安全科普专栏',
      tagline: '面向普通用户的自托管钱包、USDT 转账网络、Gas 与链上授权安全系列指南。',
      status: 'Ongoing',
      accent: 'amber',
      tech: ['Web3', 'DeFi', 'Security', 'Wallet'],
      repoUrl: 'https://github.com/visiongem',
      demoUrl: '/Blog/categories/区块链/',
    },
  ],
  focusAreas: [
    {
      name: 'Android / Kotlin',
      tagline: '协程、Compose、性能调优与架构实践',
      category: 'Android',
      accent: 'emerald',
    },
    {
      name: '区块链 / DeFi',
      tagline: '钱包安全、转账原理与链上机制科普',
      category: '区块链',
      accent: 'amber',
    },
    {
      name: 'AI 工程实践',
      tagline: 'Agent 规则设计、代码审查与提效工作流',
      category: 'AI',
      accent: 'violet',
    },
  ],
  featuredTopics: [
    {
      index: '01',
      title: 'Android / Kotlin：从日常开发到原理',
      summary: '从 adb 调试、ViewModel/MVVM 到协程作用域、Compose 副作用与高频场景面试。',
      category: 'Android',
      accent: 'emerald',
      anchor: '#android-kotlin',
      count: 5,
      startSlug: 'adb-daily',
    },
    {
      index: '02',
      title: '钱包与转账安全：先弄懂，再操作',
      summary: '理清交易所与自托管钱包、USDT 网络、Gas 手续费、授权风险与到账排查。',
      category: '区块链',
      accent: 'amber',
      anchor: '#wallet-security',
      count: 5,
      startSlug: 'exchange-vs-self-custody',
    },
    {
      index: '03',
      title: 'AI 工具实践：让项目规则真正有用',
      summary: '从 CLAUDE.md 设计、规则做减法到 AI 时代的代码审查与理解题机制。',
      category: 'AI',
      accent: 'violet',
      anchor: '#ai-practice',
      count: 5,
      startSlug: 'claude0',
    },
  ],
} as const;

export const RETIRED_CATEGORY_ALIASES: Record<string, string> = {
  'ai-工作流': 'ai',
  blockchain: '区块链',
  工具指南: '工具',
  投资: '投资科普',
};

export function withBase(path: string): string {
  const cleanBase = SITE.base.replace(/\/$/, '');
  if (!path || path === '/') return `${cleanBase}/`;
  if (/^https?:\/\//i.test(path)) return path;
  if (path.startsWith('#')) return path;
  if (path.startsWith(`${cleanBase}/`) || path === cleanBase) return path;
  return `${cleanBase}${path.startsWith('/') ? path : `/${path}`}`;
}
