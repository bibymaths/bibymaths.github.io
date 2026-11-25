/**
 * Filesystem locations used at build time.
 *
 * Before cutover the Astro root is `site/` and the shared data lives in `../data/`.
 * After cutover the Astro root is the repository root and data lives in `./data/`.
 * We find the repository root by walking up from the working directory until we
 * find `data/projects.yaml`, so the same code works in both layouts (and in the
 * temporary workspaces of migration/tools/validation_parity.py).
 * `SITE_REPO_ROOT` overrides the search.
 */
import fs from 'node:fs';
import path from 'node:path';

function findRepoRoot(): string {
  const override = process.env.SITE_REPO_ROOT;
  if (override) return path.resolve(override);
  let dir = process.cwd();
  for (;;) {
    if (fs.existsSync(path.join(dir, 'data', 'projects.yaml'))) return dir;
    const parent = path.dirname(dir);
    if (parent === dir) {
      throw new Error(
        `Could not find data/projects.yaml above ${process.cwd()}. Run Astro from site/ (or from the repo root after cutover), or set SITE_REPO_ROOT.`,
      );
    }
    dir = parent;
  }
}

export const REPO_ROOT = findRepoRoot();
export const SITE_ROOT = process.cwd();
export const DATA_DIR = path.join(REPO_ROOT, 'data');
export const CONFIG_DIR = path.join(REPO_ROOT, 'config');

/** Path of a data file relative to the Astro root, as the content loaders expect. */
export function dataFileForLoader(name: string): string {
  return path.relative(SITE_ROOT, path.join(DATA_DIR, name)).split(path.sep).join('/');
}

/**
 * Resolve a site file (URL path such as `/presentations/x.pdf` or `/images/a.png`).
 * Looks in site/public first, then (before cutover) in the Hugo `static/` folder that
 * site/scripts/sync_static.py copies from. Returns the first existing absolute path or null.
 */
export function resolvePublicFile(urlPath: string): string | null {
  const rel = urlPath.replace(/^\/+/, '');
  const candidates = [path.join(SITE_ROOT, 'public', rel), path.join(REPO_ROOT, 'static', rel)];
  return candidates.find((p) => fs.existsSync(p)) ?? null;
}

/**
 * Resolve an image asset by file name (research-network photos and similar).
 * Looks in site/src/assets first, then (before cutover) in Hugo's `assets/`.
 */
export function resolveAsset(name: string): string | null {
  const rel = name.replace(/^\/+/, '');
  const candidates = [path.join(SITE_ROOT, 'src', 'assets', rel), path.join(REPO_ROOT, 'assets', rel)];
  return candidates.find((p) => fs.existsSync(p)) ?? null;
}
