/**
 * Data for the research-software map: merges data/projects.yaml with the committed GitHub
 * snapshot (src/data/github-snapshot.json, written by scripts/fetch_github_snapshot.py).
 * Contract and inclusion rules: docs/migration/SOFTWARE-MAP-SPEC.md.
 * No network access here — ever.
 */
import { getCollection } from 'astro:content';
import { privateAliases, publicTitle } from './privacy';
import { z } from 'astro/zod';
import {
  STATUS_GROUP_OF,
  THEME_SHORT,
  THEMES,
  type ProjectStatus,
  type StatusGroup,
  type Theme,
} from './taxonomy';

const SnapshotRepo = z.object({
  name_with_owner: z.string(),
  url: z.url(),
  created_at: z.string(),
  pushed_at: z.string().nullable(),
  stars: z.number().int().nonnegative(),
  forks: z.number().int().nonnegative(),
  archived: z.boolean(),
  language: z.string().nullable(),
  latest_release: z.object({ tag: z.string(), published_at: z.string().nullable() }).nullable(),
  commits_total: z.number().int().nonnegative().nullable(),
  commits_recent: z.number().int().nonnegative().nullable(),
  /** monthly [YYYY-MM, lines added, lines deleted] on the default branch; null = GitHub has no statistics */
  /** bytes of code per language (GitHub language statistics: vendored, generated and data files left out) */
  languages: z.record(z.string(), z.number().int().nonnegative()).nullable().optional(),
  code_frequency: z.array(z.tuple([z.string().regex(/^\d{4}-\d{2}$/), z.number().int().nonnegative(), z.number().int().nonnegative()])).nullable().optional(),
});

const Snapshot = z.object({
  schema_version: z.literal(1),
  generated_at: z.string(),
  commits_window_days: z.number().int().positive(),
  repos: z.record(z.string(), SnapshotRepo),
  errors: z.record(z.string(), z.string()).default({}),
});
export type Snapshot = z.infer<typeof Snapshot>;

export type SoftwarePoint = {
  id: string;
  title: string;
  theme: Theme;
  row: string;
  status: ProjectStatus;
  statusGroup: StatusGroup;
  date: string; // YYYY-MM-01
  dateSource: 'started' | 'github-created';
  stars: number | null;
  commitsTotal: number | null;
  commits12m: number | null;
  lastPush: string | null;
  language: string | null;
  latestRelease: string | null;
  /** current code size per language, largest first (GitHub languages API); [] when unknown or private */
  languages: { name: string; bytes: number }[];
  /** sum of `languages`, null when unknown */
  codeBytes: number | null;
  doi: string | null;
  href: string | null;
  internal: boolean;
  archived: boolean;
  linked: boolean;
};

/** One month of one stream (a domain or a project) for the lines-of-code streamgraph. */
export type StreamRow = {
  key: string; // row label (domain) or project id
  label: string; // shown in the legend/tooltip
  row: string; // the project's or the domain's map row
  date: string; // YYYY-MM-01
  added: number;
  deleted: number;
};

export type SoftwareMapData = {
  points: SoftwarePoint[];
  rows: string[];
  generatedAt: string | null;
  commitsWindowDays: number | null;
  excluded: { id: string; reason: string }[];
  /** lines added/deleted per month, zero-filled; from each repository's map date (started, else created) */
  streams: { byDomain: StreamRow[]; byProject: StreamRow[] };
};

// Vite resolves this at build time; an absent file yields an empty object instead of a crash.
const snapshotModules = import.meta.glob('../data/github-snapshot.json', { eager: true, import: 'default' });

export function loadSnapshot(): Snapshot | null {
  const raw = Object.values(snapshotModules)[0];
  if (raw === undefined) return null;
  const parsed = Snapshot.safeParse(raw);
  if (!parsed.success) {
    throw new Error(
      `src/data/github-snapshot.json does not match the expected shape: ${parsed.error.issues
        .map((i) => `${i.path.join('.')}: ${i.message}`)
        .join('; ')}. Regenerate it with npm run snapshot.`,
    );
  }
  return parsed.data;
}

const toMonth = (iso: string) => `${iso.slice(0, 7)}-01`;

export async function getSoftwareMapData(): Promise<SoftwareMapData> {
  const snapshot = loadSnapshot();
  const projects = (await getCollection('projects')).sort((a, b) => a.data.order - b.data.order);
  const points: SoftwarePoint[] = [];
  const excluded: { id: string; reason: string }[] = [];
  const aliases = await privateAliases(); // a private project appears here only as "private-<n>" (D-42)

  for (const { id, data: p } of projects) {
    const isPrivate = p.repo_visibility === 'private';
    if (isPrivate && !(p.show_on_map && p.started)) {
      excluded.push({ id: aliases.get(id) ?? id, reason: 'private (set show_on_map and started to draw an unlinked point)' });
      continue;
    }
    const gh = !isPrivate && p.repo ? snapshot?.repos[id] : undefined;

    let date: string | null = null;
    let dateSource: SoftwarePoint['dateSource'] = 'started';
    if (p.started) date = `${p.started}-01`;
    else if (gh) {
      date = toMonth(gh.created_at);
      dateSource = 'github-created';
    }
    if (!date) {
      excluded.push({ id, reason: p.repo ? 'missing from GitHub snapshot and no "started"' : 'no repo and no "started"' });
      continue;
    }

    const langs = Object.entries(gh?.languages ?? {})
      .map(([name, bytes]) => ({ name, bytes }))
      .sort((x, y) => y.bytes - x.bytes);

    const href = isPrivate
      ? null
      : p.docs ?? p.repo ?? (p.doi ? `https://doi.org/${p.doi}` : null); // write-ups removed (D-65)

    points.push({
      id: isPrivate ? (aliases.get(id) ?? id) : id, // never a private id on the map (D-42)
      title: publicTitle(p.title, p.theme, isPrivate), // D-46
      theme: p.theme,
      row: THEME_SHORT[p.theme],
      status: p.status,
      statusGroup: STATUS_GROUP_OF[p.status],
      date,
      dateSource,
      stars: gh?.stars ?? null,
      commitsTotal: gh?.commits_total ?? null,
      commits12m: gh?.commits_recent ?? null,
      lastPush: gh?.pushed_at ?? null,
      language: gh?.language ?? null,
      latestRelease: gh?.latest_release?.tag ?? null,
      languages: langs,
      codeBytes: langs.length ? langs.reduce((s, l) => s + l.bytes, 0) : null,
      doi: isPrivate ? null : p.doi ?? null,
      href,
      internal: href?.startsWith('/') ?? false,
      archived: p.archived || (gh?.archived ?? false),
      linked: href !== null,
    });
  }

  for (const e of excluded) {
    if (!e.reason.startsWith('private')) console.warn(`[software-map] ${e.id} not drawn: ${e.reason}`);
  }

  return {
    points,
    rows: THEMES.map((t) => THEME_SHORT[t]),
    generatedAt: snapshot?.generated_at ?? null,
    commitsWindowDays: snapshot?.commits_window_days ?? null,
    excluded,
    streams: buildStreams(points, snapshot),
  };
}

/**
 * Streams for the lines-of-code view (user request after P4.4): per project and per domain (sum of its
 * projects), one row per month from the first to the last month with data, zero-filled. Months before a
 * project's map date (`started`, else the repository's creation month) are left out: lines dated earlier are
 * imported history (e.g. ports of older projects, forks). Only drawn points count, so private projects never do.
 */
function buildStreams(points: SoftwarePoint[], snapshot: Snapshot | null): SoftwareMapData['streams'] {
  const monthly = new Map<string, Map<string, [number, number]>>(); // project id → YYYY-MM → [added, deleted]
  for (const p of points) {
    const cf = snapshot?.repos[p.id]?.code_frequency;
    if (!cf) continue;
    const from = p.date.slice(0, 7);
    const m = new Map<string, [number, number]>();
    for (const [month, added, deleted] of cf) if (month >= from) m.set(month, [added, deleted]);
    if (m.size) monthly.set(p.id, m);
  }
  const all = [...monthly.values()].flatMap((m) => [...m.keys()]).sort();
  if (!all.length) return { byDomain: [], byProject: [] };
  const months: string[] = [];
  for (let [y, mo] = all[0].split('-').map(Number); `${y}-${String(mo).padStart(2, '0')}` <= all.at(-1)!; mo === 12 ? (y++, (mo = 1)) : mo++)
    months.push(`${y}-${String(mo).padStart(2, '0')}`);

  const byProject: StreamRow[] = [];
  const domainSum = new Map<string, Map<string, [number, number]>>();
  for (const p of points) {
    const m = monthly.get(p.id);
    if (!m) continue;
    const d = domainSum.get(p.row) ?? new Map<string, [number, number]>();
    domainSum.set(p.row, d);
    for (const month of months) {
      const [a, del] = m.get(month) ?? [0, 0];
      byProject.push({ key: p.id, label: p.title, row: p.row, date: `${month}-01`, added: a, deleted: del });
      const s = d.get(month) ?? [0, 0];
      d.set(month, [s[0] + a, s[1] + del]);
    }
  }
  const byDomain: StreamRow[] = [];
  for (const row of THEMES.map((t) => THEME_SHORT[t])) {
    const d = domainSum.get(row);
    if (!d) continue;
    for (const month of months) {
      const [a, del] = d.get(month) ?? [0, 0];
      byDomain.push({ key: row, label: row, row, date: `${month}-01`, added: a, deleted: del });
    }
  }
  return { byDomain, byProject };
}
