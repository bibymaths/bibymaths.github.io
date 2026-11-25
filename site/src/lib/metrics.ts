/**
 * Distribution statistics (data/metrics.json), written by scripts/update_metrics.py on main.
 * This module only reads and validates the fields the project cards show; it never fetches.
 * Display rules follow the Hugo partial layouts/partials/project-metrics.html (D-18).
 */
import fs from 'node:fs';
import path from 'node:path';
import { z } from 'astro/zod';
import { DATA_DIR } from './paths';

const status = z.string().optional(); // "current" | "stale" | "unavailable" …

const Pypi = z.looseObject({
  available: z.boolean(),
  url: z.url().optional(),
  downloads_30d: z.number().int().nonnegative().optional(),
  status,
  collected_at: z.string().optional(),
});

const ZenodoRecord = z.looseObject({
  url: z.url(),
  resource_type: z.string(),
  unique_downloads_all_versions: z.number().int().nonnegative().optional(),
});
const Zenodo = z.looseObject({
  available: z.boolean(),
  status,
  collected_at: z.string().optional(),
  records: z.array(ZenodoRecord).default([]),
});

const Ghcr = z.looseObject({
  available: z.boolean(),
  status,
  collected_at: z.string().optional(),
  packages: z.array(z.looseObject({ name: z.string(), url: z.url() })).default([]),
});

const ProjectMetrics = z.looseObject({ pypi: Pypi.optional(), zenodo: Zenodo.optional(), ghcr: Ghcr.optional() });
const MetricsFile = z.looseObject({ projects: z.record(z.string(), ProjectMetrics) });

export interface MetricLine {
  /** link target; undefined for GHCR, whose packages are linked in `details` */
  url?: string;
  text: string;
  /** small print after the line; plain text, or a list of linked packages for GHCR */
  note: string;
  packages?: { name: string; url: string }[];
}

let cache: z.infer<typeof MetricsFile> | null = null;

function load(): z.infer<typeof MetricsFile> {
  if (cache) return cache;
  const file = path.join(DATA_DIR, 'metrics.json');
  const parsed = MetricsFile.safeParse(JSON.parse(fs.readFileSync(file, 'utf8')));
  if (!parsed.success) {
    const problems = parsed.error.issues.map((i) => `metrics.json: ${i.path.join('.')}: ${i.message}`);
    throw new Error(`data/metrics.json is not valid:\n- ${problems.join('\n- ')}`);
  }
  cache = parsed.data;
  return cache;
}

const count = new Intl.NumberFormat('en-US', { maximumFractionDigits: 0 });
const day = (iso?: string) => (iso ?? '').slice(0, 10);

/**
 * The statistic lines for one project, in Hugo's order (PyPI, Zenodo records, GHCR).
 * Empty when nothing is available, so the card shows no list.
 */
export function metricLines(projectId: string): MetricLine[] {
  const m = load().projects[projectId];
  if (!m) return [];
  const lines: MetricLine[] = [];
  if (m.pypi?.available && m.pypi.downloads_30d !== undefined) {
    lines.push({
      url: m.pypi.url,
      text: `PyPI · ${count.format(m.pypi.downloads_30d)} downloads / 30 days`,
      note: `Latest available window; dates not reported${m.pypi.status === 'stale' ? ' · stale' : ''}; collected ${day(m.pypi.collected_at)}`,
    });
  }
  if (m.zenodo?.available) {
    const stale = m.zenodo.status === 'stale';
    for (const r of m.zenodo.records) {
      if (r.unique_downloads_all_versions === undefined) continue;
      lines.push({
        url: r.url,
        text: `Zenodo · ${count.format(r.unique_downloads_all_versions)} unique downloads`,
        note: `All versions · ${r.resource_type}${stale ? ' · stale' : ''}; collected ${day(m.zenodo.collected_at)}`,
      });
    }
  }
  if (m.ghcr?.available && m.ghcr.packages.length > 0) {
    const n = m.ghcr.packages.length;
    lines.push({
      text: `GHCR · ${n} public container${n === 1 ? '' : 's'}${m.ghcr.status === 'stale' ? ' · stale' : ''}`,
      note: `; collected ${day(m.ghcr.collected_at)}`,
      packages: m.ghcr.packages.map((p) => ({ name: p.name, url: p.url })),
    });
  }
  return lines;
}
