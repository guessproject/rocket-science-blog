// @ts-check
import { defineConfig } from 'astro/config';
import mdx from '@astrojs/mdx';
import sitemap from '@astrojs/sitemap';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';

// SITE and BASE are set automatically by the GitHub Pages workflow.
// For local development the defaults below are fine.
export default defineConfig({
  site: process.env.SITE ?? 'https://guessproject.github.io',
  base: process.env.BASE ?? '/',
  trailingSlash: 'ignore',
  integrations: [mdx(), sitemap()],
  markdown: {
    remarkPlugins: [remarkMath],
    rehypePlugins: [rehypeKatex],
  },
});
