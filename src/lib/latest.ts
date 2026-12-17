/**
 * "Latest" feed for the home page (P3.H; PAGE-DESIGNS "Home", kept within D-24).
 * Up to `limit` items, newest first, merged from published blog posts (full date; not those marked `archive: true`), upcoming conferences from
 * data/conferences.yaml (section "upcoming"; start date; user, 2026-11-26, D-74) and outputs (year only — a month is
 * never invented). Within a year, dated items come before year-only outputs; outputs keep their order in
 * data/outputs.yaml. Every field comes from the collections.
 *
 * `added`: when the item was added, for the "New" marker (LatestFeed shows it for 30 days, computed in the browser).
 * Posts: their date. Data entries: the first commit that added `id: <id>` to their YAML file (git history; the deploy
 * checks out the full history). Without git history `added` is left out and no marker is shown.
 */
import { getCollection } from 'astro:content';
import { OUTPUT_KIND_OF } from './taxonomy';
import { plainSummary } from './format';
import { firstAdded } from './added';

export interface LatestItem {
  kind: string;
  /** YYYY-MM-DD the item was added, if known */
  added?: string;
  /** shown in the date column: YYYY-MM-DD for posts, YYYY for outputs */
  dateLabel: string;
  datetime: string;
  title: string;
  description: string;
  href: string;
}

const isoOf = (d: unknown) => (d instanceof Date ? d.toISOString().slice(0, 10) : String(d).slice(0, 10));

export async function getLatest(limit = 5): Promise<LatestItem[]> {
  const [posts, outputs, publications, projects, conferences, awarded, allConferences] = await Promise.all([
    getCollection('blog', (p) => !p.data.draft && !p.data.archive),
    getCollection('outputs'),
    getCollection('publications', (p) => !p.data.draft),
    getCollection('projects'),
    getCollection('conferences', (c) => c.data.section === 'upcoming'),
    getCollection('conferenceOutputs', (o) => !!o.data.award),
    getCollection('conferences'),
  ]);

  const awardItems = awarded.flatMap((o) => {
    const c = allConferences.find((x) => x.id === o.data.conference);
    if (!c) return [];
    const iso = isoOf(c.data.end_date ?? c.data.start_date);
    return [
      {
        year: Number(iso.slice(0, 4)),
        dated: true,
        time: Date.parse(iso),
        seq: 0,
        item: {
          kind: 'Award',
          added: firstAdded('conference_outputs.yaml', o.id),
          dateLabel: iso,
          datetime: iso,
          title: `${o.data.award}: ${o.data.title}`,
          description: `${c.data.short_name ?? c.data.name} · ${c.data.city}, ${c.data.country}`,
          href: o.data.url,
        },
      },
    ];
  });

  const postItems = posts.map((p) => {
    const iso = p.data.date.toISOString().slice(0, 10);
    return {
      year: p.data.date.getUTCFullYear(),
      dated: true,
      time: p.data.date.getTime(),
      seq: 0,
      item: {
        kind: 'Post',
        added: iso,
        dateLabel: iso,
        datetime: iso,
        title: p.data.title,
        description: p.data.description ?? plainSummary(p.body ?? ''),
        href: p.data.path ?? `/blog/${p.id}/`,
      },
    };
  });

  const outputItems = outputs.map((o, seq) => {
    const kind = OUTPUT_KIND_OF[o.data.type];
    if (!kind) {
      throw new Error(`outputs.yaml: ${o.id}: type "${o.data.type}" has no kind; add it to OUTPUT_KIND_OF in src/lib/taxonomy.ts`);
    }
    const page = publications.find((p) => p.data.output_id === o.id);
    const project = projects.find((p) => p.id === o.data.project);
    const href =
      o.data.canonical ?? (project ? `/software/index/#${project.data.slug}` : undefined) ?? (o.data.doi ? `https://doi.org/${o.data.doi}` : (o.data.docs ?? o.data.code));
    if (!href) throw new Error(`outputs.yaml: ${o.id}: no page, project write-up, DOI, docs or code to link to`);
    return {
      year: o.data.year,
      dated: false,
      time: 0,
      seq,
      item: {
        kind,
        added: firstAdded('outputs.yaml', o.id),
        dateLabel: String(o.data.year),
        datetime: String(o.data.year),
        title: o.data.title,
        description: page?.data.description ?? project?.data.summary ?? '',
        href,
      },
    };
  });

  // upcoming events: the conference card is their page
  const eventItems = conferences.map((c) => {
    const iso = isoOf(c.data.start_date);
    return {
      year: Number(iso.slice(0, 4)),
      dated: true,
      time: Date.parse(iso),
      seq: 0,
      item: {
        kind: 'Event',
        added: firstAdded('conferences.yaml', c.id),
        dateLabel: iso,
        datetime: iso,
        title: c.data.name,
        description: `${c.data.status} · ${c.data.city}, ${c.data.country}`,
        href: `/conferences/#${c.id}`,
      },
    };
  });

  return [...awardItems, ...eventItems, ...postItems, ...outputItems]
    .sort(
      (a, b) =>
        b.year - a.year || Number(b.dated) - Number(a.dated) || b.time - a.time || a.seq - b.seq,
    )
    .slice(0, limit)
    .map((x) => x.item);
}
