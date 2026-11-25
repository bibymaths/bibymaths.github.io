// @ts-check
// Astro configuration for bibymaths.github.io.
// Kit template: merge with whatever `npx astro add` wrote; keep the options below.
import { copyFileSync, existsSync, readFileSync } from 'node:fs';
import { defineConfig } from 'astro/config';
import svelte from '@astrojs/svelte';
import mdx from '@astrojs/mdx';
import sitemap from '@astrojs/sitemap';

/**
 * Hugo served its sitemap at /sitemap.xml; @astrojs/sitemap writes sitemap-index.xml. Copy it after the
 * sitemap integration so the old URL keeps working (an HTML redirect does not work for XML). P3.11.
 */
const sitemapAtHugoPath = {
  name: 'sitemap-at-hugo-path',
  hooks: {
    /** @param {{ dir: URL }} options */
    'astro:build:done': ({ dir }) => copyFileSync(new URL('sitemap-index.xml', dir), new URL('sitemap.xml', dir)),
  },
};

/**
 * Dev server only: serve public/<path>/index.html for a folder URL such as /presentations/sugarcane/, as GitHub
 * Pages and the built site do. Astro's dev server returns 404 for these (the talk decks are plain HTML in
 * public/presentations/<slug>/, built by talks/build_decks.py, P5.2). No effect on the build.
 */
const publicFolderIndex = {
  name: 'public-folder-index',
  enforce: 'pre',
  /** @param {import('vite').ViteDevServer} server */
  configureServer(server) {
    server.middlewares.use((req, _res, next) => {
      const path = (req.url ?? '').split('?')[0];
      if (path.endsWith('/') && existsSync(new URL(`./public${decodeURI(path)}index.html`, import.meta.url))) {
        req.url = `${path}index.html`;
      }
      next();
    });
  },
};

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
    sitemapAtHugoPath, // after sitemap()
  ],
  vite: { plugins: [publicFolderIndex] },
  markdown: {
    shikiConfig: { themes: { light: 'github-light', dark: 'github-dark' } },
  },
});
