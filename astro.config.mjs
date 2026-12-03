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
 * Dev server only: serve public/<path>/index.html for a folder URL such as /presentations/linear-models/, as GitHub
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

/**
 * Dev server only: serve the Pagefind search index from dist/pagefind/ at /pagefind/ (user, 2026-11-26: search did
 * not work in `npm run dev`). The index is written by `npm run build` (postbuild); `predev` (scripts/dev_search.mjs)
 * makes sure it exists. In dev, search therefore covers the pages as of the last build. No effect on the build.
 */
/** @type {Record<string, string>} */
const PAGEFIND_TYPES = {
  '.js': 'text/javascript',
  '.css': 'text/css',
  '.json': 'application/json',
  '.wasm': 'application/wasm',
};
const devPagefind = {
  name: 'dev-pagefind',
  enforce: 'pre',
  /** @param {import('vite').ViteDevServer} server */
  configureServer(server) {
    server.middlewares.use((req, res, next) => {
      const path = decodeURI((req.url ?? '').split('?')[0]);
      if (!path.startsWith('/pagefind/') || path.includes('..')) return next();
      const file = new URL(`./dist${path}`, import.meta.url);
      if (!existsSync(file)) return next();
      const ext = path.slice(path.lastIndexOf('.'));
      res.setHeader('Content-Type', PAGEFIND_TYPES[ext] ?? 'application/octet-stream');
      res.setHeader('Cache-Control', 'no-store');
      res.end(readFileSync(file));
    });
  },
};

/** Legacy URL → new URL. */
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
  vite: { plugins: [publicFolderIndex, devPagefind] },
  markdown: {
    shikiConfig: { themes: { light: 'github-light', dark: 'github-dark' } },
  },
});
