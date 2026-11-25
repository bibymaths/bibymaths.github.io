/**
 * "Latest" feed for the home page (P3.H; PAGE-DESIGNS "Home", kept within D-24).
 * Up to `limit` items, newest first, merged from published blog posts (full date) and outputs
 * (year only — a month is never invented). Within a year, dated posts come before year-only outputs;
 * outputs keep their order in data/outputs.yaml. Every field comes from the collections.
 */
import { getCollection } from 'astro:content';
import { OUTPUT_KIND_OF } from './taxonomy';
import { plainSummary } from './format';

export interface LatestItem {
  kind: string;
  /** shown in the date column: YYYY-MM-DD for posts, YYYY for outputs */
  dateLabel: string;
  datetime: string;
  title: string;
  description: string;
  href: string;
}

export async function getLatest(limit = 5): Promise<LatestItem[]> {
  const [posts, outputs, publications, projects] = await Promise.all([
    getCollection('blog', (p) => !p.data.draft),
    getCollection('outputs'),
    getCollection('publications', (p) => !p.data.draft),
    getCollection('projects'),
  ]);

  const postItems = posts.map((p) => {
    const iso = p.data.date.toISOString().slice(0, 10);
    return {
      year: p.data.date.getUTCFullYear(),
      dated: true,
      time: p.data.date.getTime(),
      seq: 0,
      item: {
        kind: 'Post',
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
        dateLabel: String(o.data.year),
        datetime: String(o.data.year),
        title: o.data.title,
        description: page?.data.description ?? project?.data.summary ?? '',
        href,
      },
    };
  });

  return [...postItems, ...outputItems]
    .sort(
      (a, b) =>
        b.year - a.year || Number(b.dated) - Number(a.dated) || b.time - a.time || a.seq - b.seq,
    )
    .slice(0, limit)
    .map((x) => x.item);
}
