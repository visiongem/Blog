import { defineConfig } from 'astro/config';
import tailwindcss from '@tailwindcss/vite';
import expressiveCode from 'astro-expressive-code';
import sitemap from '@astrojs/sitemap';
import remarkHugoLinks from './src/plugins/remark-hugo-links.mjs';

const outDir = process.env.ASTRO_OUT_DIR || './dist';

export default defineConfig({
  site: 'https://visiongem.github.io',
  base: '/Blog',
  trailingSlash: 'always',
  outDir,
  publicDir: './static',
  integrations: [
    expressiveCode({
      themes: ['github-dark-default', 'github-light-default'],
      themeCssSelector: (theme) =>
        theme.type === 'dark' ? '[data-theme="dark"]' : '[data-theme="light"]',
      styleOverrides: {
        borderRadius: '0.75rem',
        codeFontFamily:
          '"JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace',
        codeFontSize: '0.875rem',
        codeLineHeight: '1.65',
        frames: {
          shadowColor: 'transparent',
        },
      },
    }),
    sitemap(),
  ],
  markdown: {
    remarkPlugins: [remarkHugoLinks],
  },
  vite: {
    plugins: [tailwindcss()],
  },
});
