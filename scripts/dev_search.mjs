// `predev`: make sure the Pagefind index that the dev server serves from dist/pagefind/ exists (astro.config.mjs,
// devPagefind). If dist/ is built but has no index, build the index; if dist/ is missing, say how to get one.
// Never fails the dev server.
import { existsSync } from 'node:fs';
import { spawnSync } from 'node:child_process';

const DIST = new URL('../dist/', import.meta.url);
if (existsSync(new URL('pagefind/pagefind-ui.js', DIST))) {
  console.log('dev search: using the Pagefind index in dist/pagefind/ (pages as of the last `npm run build`).');
} else if (existsSync(new URL('index.html', DIST))) {
  console.log('dev search: indexing dist/ with Pagefind …');
  const r = spawnSync('npx', ['pagefind', '--site', 'dist'], { stdio: 'inherit', cwd: new URL('..', import.meta.url) });
  if (r.status !== 0) console.warn('dev search: Pagefind failed; search will not work in dev until `npm run build`.');
} else {
  console.warn('dev search: no build in dist/ yet. Run `npm run build` once; search in `npm run dev` then works.');
}
