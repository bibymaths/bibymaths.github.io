/**
 * When a data entry was added to the site: the date of the first commit that added `id: <id>` to data/<file>
 * (git history; the deploy checks out the full history). Used by the home "Latest" feed ("New" tag, D-74) and the
 * Atom activity feed (D-76). Undefined without git history, never guessed.
 */
import { execFileSync } from 'node:child_process';
import { REPO_ROOT } from './paths';

const cache = new Map<string, string | undefined>();

/** Date (YYYY-MM-DD) of the first commit that added `id: <id>` to data/<file>, or undefined. */
export function firstAdded(file: string, id: string): string | undefined {
  const key = `${file}\0${id}`;
  if (cache.has(key)) return cache.get(key);
  let date: string | undefined;
  try {
    const out = execFileSync('git', ['log', '--reverse', '--format=%cs', '-S', `id: ${id}`, '--', `data/${file}`], {
      cwd: REPO_ROOT,
      encoding: 'utf8',
      stdio: ['ignore', 'pipe', 'ignore'],
    });
    date = out.split('\n').find(Boolean);
  } catch {
    date = undefined;
  }
  cache.set(key, date);
  return date;
}
