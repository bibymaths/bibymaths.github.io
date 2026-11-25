/**
 * Privacy guard for repository links in content (CLAUDE.md rule 2).
 * Protected names come from config/private-repositories.txt (never printed or copied).
 */
import fs from 'node:fs';
import path from 'node:path';
import { CONFIG_DIR } from './paths';
import { getCollection } from 'astro:content';
import { inDataOrder } from './data-order';

let protectedNames: Set<string> | null = null;

function names(): Set<string> {
  if (protectedNames) return protectedNames;
  const file = path.join(CONFIG_DIR, 'private-repositories.txt');
  const lines = fs.existsSync(file) ? fs.readFileSync(file, 'utf8').split('\n') : [];
  protectedNames = new Set(lines.map((l) => l.trim().toLowerCase()).filter((l) => l && !l.startsWith('#')));
  return protectedNames;
}

/** Repository name of a github.com/<owner>/<name> URL, lower-cased; null for any other URL. */
export function githubRepoName(url: string): string | null {
  const match = /^https:\/\/github\.com\/[^/]+\/([^/?#]+)/i.exec(url);
  return match ? match[1].replace(/\.git$/i, '').toLowerCase() : null;
}

/**
 * True when the URL points to a repository that must not be linked: a name in
 * config/private-repositories.txt, or one of `privateIds` (ids/slugs of private projects).
 */
export function isHiddenRepo(url: string, privateIds: Iterable<string> = []): boolean {
  const name = githubRepoName(url);
  if (!name) return false;
  if (names().has(name)) return true;
  for (const id of privateIds) if (id.toLowerCase() === name) return true;
  return false;
}

/**
 * Public id of a project, used for anchors, data attributes, tools.json and the visible id on
 * /software/index/. A private project never shows its own id or slug (they can equal a protected
 * repository name, user decision D-42): it gets "private-<n>", n = its position among the private
 * projects in data/projects.yaml. Public projects keep their id (tools) or slug (project cards).
 */

let publicIds: Promise<Map<string, string>> | null = null;

/** real project id → "private-<n>", for private projects only */
export function privateAliases(): Promise<Map<string, string>> {
  publicIds ??= getCollection('projects').then(
    (all) =>
      new Map(
        inDataOrder(all, 'projects.yaml')
          .filter((p) => p.data.repo_visibility === 'private')
          .map((p, i) => [p.id, `private-${i + 1}`]),
      ),
  );
  return publicIds;
}

/** the id a page may show for this project: its alias when private, otherwise `fallback` (id or slug) */
export async function publicProjectId(id: string, fallback: string = id): Promise<string> {
  return (await privateAliases()).get(id) ?? fallback;
}

/** real project id for a public id (inverse of privateAliases), e.g. to look up metrics */
export async function realProjectId(publicId: string): Promise<string> {
  for (const [real, alias] of await privateAliases()) if (alias === publicId) return real;
  return publicId;
}
