/**
 * Privacy guard for repository links in content (CLAUDE.md rule 2).
 * Protected names come from config/private-repositories.txt (never printed or copied).
 */
import fs from 'node:fs';
import path from 'node:path';
import { CONFIG_DIR } from './paths';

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
