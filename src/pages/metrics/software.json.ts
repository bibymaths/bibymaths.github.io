/**
 * /metrics/software.json: the distribution statistics of data/metrics.json without the private projects
 * (D-42: a private project's id never appears on the site; D-30 published the file byte for byte before).
 * The `summary` block is recomputed over the remaining projects with the same rules as
 * scripts/metrics/core.py `summarize()`, so the collector's validator still accepts the file when it
 * reads the live copy back (`--deployed-snapshot`). Serialised like core.py `json_text()`: sorted keys,
 * 2-space indent, trailing newline.
 */
import fs from 'node:fs';
import path from 'node:path';
import type { APIRoute } from 'astro';
import { getCollection } from 'astro:content';
import { DATA_DIR } from '../../lib/paths';

type Entry = Record<string, unknown> & { status: string; collected_at?: string };
type Sources = Record<string, Entry>;

/** scripts/metrics/core.py SUMMARY */
const SUMMARY: Record<string, 'pypi' | 'zenodo' | 'ghcr'> = {
  pypi_downloads_30d: 'pypi',
  zenodo_unique_downloads: 'zenodo',
  public_ghcr_packages: 'ghcr',
};

/** port of scripts/metrics/core.py summarize() */
function summarize(projects: Record<string, Sources>) {
  const summary: Record<string, unknown> = {};
  for (const [key, source] of Object.entries(SUMMARY)) {
    const entries = Object.values(projects)
      .filter((p) => source in p)
      .map((p) => p[source]);
    const values: number[] = [];
    const times: string[] = [];
    for (const entry of entries) {
      if (entry.status !== 'current') continue;
      let value: number;
      if (source === 'pypi') value = entry.downloads_30d as number;
      else if (source === 'zenodo') {
        const records = entry.records as Record<string, number>[];
        if (records.some((r) => !('unique_downloads_all_versions' in r))) continue;
        value = records.reduce((s, r) => s + r.unique_downloads_all_versions, 0);
      } else value = (entry.packages as unknown[]).length;
      values.push(value);
      times.push(entry.collected_at as string);
    }
    summary[key] = {
      value: values.length ? values.reduce((a, b) => a + b, 0) : null,
      included_projects: values.length,
      eligible_projects: entries.length,
      status: entries.length && values.length === entries.length ? 'current' : values.length ? 'partial' : 'unavailable',
      oldest_collected_at: times.length ? [...times].sort()[0] : null,
    };
  }
  return summary;
}

/** JSON with sorted keys at every level (Python json.dumps(sort_keys=True), indent 2) */
function sortKeys(value: unknown): unknown {
  if (Array.isArray(value)) return value.map(sortKeys);
  if (value && typeof value === 'object')
    return Object.fromEntries(Object.keys(value as object).sort().map((k) => [k, sortKeys((value as Record<string, unknown>)[k])]));
  return value;
}

export const GET: APIRoute = async () => {
  const data = JSON.parse(fs.readFileSync(path.join(DATA_DIR, 'metrics.json'), 'utf8'));
  const privateIds = new Set((await getCollection('projects', (p) => p.data.repo_visibility === 'private')).map((p) => p.id));
  const projects = Object.fromEntries(Object.entries(data.projects as Record<string, Sources>).filter(([id]) => !privateIds.has(id)));
  const out = { ...data, projects, summary: summarize(projects) };
  return new Response(JSON.stringify(sortKeys(out), null, 2) + '\n', {
    headers: { 'Content-Type': 'application/json; charset=utf-8' },
  });
};
