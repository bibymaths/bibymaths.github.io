/**
 * Build provenance (user, 2026-11-26, D-81): which commit a build was made from, when, and how old each data snapshot
 * was. Shown in /api/index.json ("source") and /llms.txt, so anyone using the site's data can trace it to the exact
 * version in git. No release is made per deploy: the commit is the version (see D-81).
 * - commit: GITHUB_SHA in GitHub Actions, otherwise `git rev-parse HEAD`.
 * - uncommitted_changes: true when the working tree differs from that commit, ignoring data/metrics.json and
 *   generated/, which the deploy refreshes right before every build (their time is under snapshots).
 */
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { REPO_ROOT } from './paths';
import { isoNow } from './machine';

export const REPOSITORY = 'https://github.com/bibymaths/bibymaths.github.io';

const git = (...args: string[]) => {
  try {
    return execFileSync('git', args, { cwd: REPO_ROOT, encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim();
  } catch {
    return '';
  }
};

const generatedAt = (rel: string): string | undefined => {
  try {
    const data = JSON.parse(fs.readFileSync(path.join(REPO_ROOT, rel), 'utf8'));
    return typeof data.generated_at === 'string' ? data.generated_at : undefined;
  } catch {
    return undefined;
  }
};

let cached: ReturnType<typeof compute> | undefined;

function compute() {
  const commit = process.env.GITHUB_SHA || git('rev-parse', 'HEAD') || undefined;
  const dirty = git('status', '--porcelain', '--', '.', ':!data/metrics.json', ':!generated') !== '';
  const snapshots = Object.fromEntries(
    (
      [
        ['github', 'src/data/github-snapshot.json'],
        ['zotero', 'src/data/zotero-snapshot.json'],
        ['containers', 'src/data/ghcr-snapshot.json'],
        ['metrics', 'data/metrics.json'],
      ] as const
    )
      .map(([name, rel]) => [name, generatedAt(rel)] as const)
      .filter(([, at]) => at),
  ) as Record<string, string>;
  return {
    repository: REPOSITORY,
    ...(commit && { commit, commit_url: `${REPOSITORY}/commit/${commit}` }),
    uncommitted_changes: dirty,
    built_at: isoNow(), // to the second, no decimal point (D-84)
    snapshots,
  };
}

/** The provenance of this build (computed once per build). */
export function provenance() {
  cached ??= compute();
  return cached;
}
