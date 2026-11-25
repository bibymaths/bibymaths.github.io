// @ts-check
// Astro configuration for bibymaths.github.io.
// Kit template: merge with whatever `npx astro add` wrote; keep the options below.
import { readFileSync } from 'node:fs';
import { defineConfig } from 'astro/config';
import svelte from '@astrojs/svelte';
import mdx from '@astrojs/mdx';
import sitemap from '@astrojs/sitemap';

/** Legacy URL → new URL. Also read by migration/tools/url_parity.py. */
const redirects = JSON.parse(readFileSync(new URL('./src/redirects.json', import.meta.url), 'utf8'));

export default defineConfig({
  site: 'https://bibymaths.github.io',
  output: 'static',
  trailingSlash: 'always',
  build: { format: 'directory' },
  redirects,
  integrations: [
    svelte(),
    mdx(),
    sitemap({
      // temporary comparison pages are never indexed
      filter: (page) => !page.includes('/software/map-compare/'),
    }),
  ],
  markdown: {
    shikiConfig: { themes: { light: 'github-light', dark: 'github-dark' } },
  },
});
