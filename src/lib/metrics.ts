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

/** One compact statistic for a project card (D-18, shortened at the user's request in P2.4). */
export interface MetricBadge {
  source: 'pypi' | 'zenodo' | 'ghcr';
  /** link to the source page, when there is exactly one */
  url?: string;
  /** short count as shown, e.g. "1.2K" */
  value: string;
  /** short unit next to the count, e.g. "PyPI / 30 d" */
  unit: string;
  /** full wording for screen readers and the tooltip */
  label: string;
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

const compact = new Intl.NumberFormat('en-US', { notation: 'compact', maximumFractionDigits: 1 });
const full = new Intl.NumberFormat('en-US', { maximumFractionDigits: 0 });
const day = (iso?: string) => (iso ?? '').slice(0, 10);

/**
 * Compact statistics for one project, in Hugo's order (PyPI, Zenodo records, GHCR).
 * A source is left out when it is unavailable (fetch failed) or its count is zero.
 */
export function metricBadges(projectId: string): MetricBadge[] {
  const m = load().projects[projectId];
  if (!m) return [];
  const badges: MetricBadge[] = [];
  const stale = (s?: string) => (s === 'stale' ? ', stale' : '');
  if (m.pypi?.available && m.pypi.downloads_30d) {
    const n = m.pypi.downloads_30d;
    badges.push({
      source: 'pypi',
      url: m.pypi.url,
      value: compact.format(n),
      unit: 'PyPI / 30 d',
      label: `PyPI: ${full.format(n)} downloads in the latest 30-day window (collected ${day(m.pypi.collected_at)}${stale(m.pypi.status)})`,
    });
  }
  if (m.zenodo?.available) {
    for (const r of m.zenodo.records) {
      const n = r.unique_downloads_all_versions;
      if (!n) continue;
      badges.push({
        source: 'zenodo',
        url: r.url,
        value: compact.format(n),
        unit: 'Zenodo',
        label: `Zenodo: ${full.format(n)} unique downloads, all versions, ${r.resource_type} (collected ${day(m.zenodo.collected_at)}${stale(m.zenodo.status)})`,
      });
    }
  }
  if (m.ghcr?.available && m.ghcr.packages.length > 0) {
    const pk = m.ghcr.packages;
    badges.push({
      source: 'ghcr',
      url: pk.length === 1 ? pk[0].url : undefined,
      value: String(pk.length),
      unit: 'GHCR',
      label: `GHCR: ${pk.length} public container${pk.length === 1 ? '' : 's'}: ${pk.map((p) => p.name).join(', ')} (collected ${day(m.ghcr.collected_at)}${stale(m.ghcr.status)})`,
    });
  }
  return badges;
}

/**
 * For the statistics note (Hugo layouts/partials/metrics-note.html): the latest `collected_at` of any
 * available source, and whether any available source is stale.
 */
export function metricsObservation(): { latest: string | null; stale: boolean } {
  let latest: string | null = null;
  let stale = false;
  for (const project of Object.values(load().projects)) {
    for (const source of Object.values(project as Record<string, unknown>)) {
      const s = source as { available?: boolean; collected_at?: string; status?: string } | null;
      if (!s || typeof s !== 'object' || !s.available) continue;
      if (s.collected_at && (!latest || s.collected_at > latest)) latest = s.collected_at;
      if (s.status === 'stale') stale = true;
    }
  }
  return { latest, stale };
}
