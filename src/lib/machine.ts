/**
 * Machine-readable outputs (user, 2026-11-26, D-76): the data behind /api/*.json, /feeds/activity.xml, /calendar.ics,
 * /bibtex.bib, /llms.txt and /llms-full.txt. Everything comes from the content collections (data/*.yaml and
 * src/content/); nothing is kept by hand. Same privacy rules as the pages:
 * - projects with repo_visibility: private are left out entirely (no id, title, repo, DOI or stats);
 * - repository links only for public, non-protected repositories (isHiddenRepo), never for a private project's output;
 * - no DOI or Zenodo link for a private project's output (D-58);
 * - drafts are left out; conference entries carry no travel or booking data (the schema forbids those fields) and
 *   their notes stay out, as on the page; statuses are passed through exactly as stored.
 */
import { getCollection, getEntry, type CollectionEntry } from 'astro:content';
import { SITE } from './site';
import { getTools } from './tools';
import { isHiddenRepo } from './privacy';
import { privateProjectIds } from './outputs';
import { OUTPUT_KIND_OF } from './taxonomy';
import { resolvePublicFile } from './paths';
import { firstAdded } from './added';
import { plainSummary } from './format';

export const abs = (path: string) => new URL(path, SITE.url).href;
const isoDate = (d: unknown) => (d instanceof Date ? d.toISOString().slice(0, 10) : String(d).slice(0, 10));
/** now as ISO 8601 to the second (no decimal point: the CV privacy scan rejects some short decimal strings, D-84) */
export const isoNow = () => new Date().toISOString().replace(/\.\d{3}Z$/, 'Z');

/** {generated, count, items} — the envelope of every /api/*.json file */
export function envelope<T, E extends object = object>(items: T[], extra?: E) {
  return { generated: isoNow(), count: items.length, ...extra, items };
}

async function privateProjects(): Promise<Set<string>> {
  return new Set((await getCollection('projects', (p) => p.data.repo_visibility === 'private')).map((p) => p.id));
}

/* ---------- publications and research outputs ---------- */

export interface Publication {
  id: string;
  type: string;
  kind: string;
  title: string;
  authors: string[];
  year: number;
  journal?: string;
  volume?: string;
  issue?: string;
  doi?: string;
  doi_url?: string;
  url: string;
  code?: string;
  docs?: string;
  pypi?: string;
  citation?: string;
  added?: string;
}

export async function publications(): Promise<Publication[]> {
  const [outputs, pages, priv, privIds] = await Promise.all([
    getCollection('outputs'),
    getCollection('publications', (p) => !p.data.draft),
    privateProjects(),
    privateProjectIds(),
  ]);
  return outputs.map(({ id, data: o }) => {
    const isPrivate = !!o.project && priv.has(o.project);
    const page = pages.find((p) => p.data.output_id === id);
    const url = o.canonical ?? (page ? `/publications/${page.id}/` : `/publications/#${id}`);
    return {
      id,
      type: o.type,
      kind: OUTPUT_KIND_OF[o.type] ?? o.type,
      title: o.title,
      authors: o.authors,
      year: o.year,
      ...(o.journal && { journal: o.journal }),
      ...(o.volume && { volume: o.volume }),
      ...(o.issue && { issue: o.issue }),
      ...(o.doi && !isPrivate && { doi: o.doi, doi_url: `https://doi.org/${o.doi}` }),
      url: abs(url),
      ...(o.code && !isPrivate && !isHiddenRepo(o.code, privIds) && { code: o.code }),
      ...(o.docs && !isPrivate && { docs: o.docs }),
      ...(o.pypi && { pypi: o.pypi }),
      ...(o.citation && { citation: o.citation }),
      ...(firstAdded('outputs.yaml', id) ? { added: firstAdded('outputs.yaml', id) } : {}),
    };
  });
}

/* ---------- software ---------- */

export async function software() {
  return (await getTools())
    .filter((t) => !t.private)
    .map(({ id, title, status, summary, methods, tags, theme, pypi, doi, docs, repo }) => ({
      id,
      title,
      status,
      theme,
      summary,
      methods,
      tags,
      url: abs(`/software/index/#${id}`),
      ...(repo && { repo }),
      ...(docs && { docs }),
      ...(pypi && { pypi }),
      ...(doi && { doi, doi_url: `https://doi.org/${doi}` }),
    }));
}

/* ---------- talks and posters ---------- */

export async function talks() {
  const [items, confs] = await Promise.all([getCollection('conferenceOutputs'), getCollection('conferences')]);
  // newest year first, as on /presentations/; a conference output takes its conference's year
  const yearOf = ({ data: t }: (typeof items)[number]) => {
    const start = confs.find((c) => c.id === t.conference)?.data.start_date;
    return t.year ?? (start ? Number(isoDate(start).slice(0, 4)) : 0);
  };
  return [...items].sort((a, b) => yearOf(b) - yearOf(a)).map(({ id, data: t }) => {
    const deckPath = `/presentations/${id.replace(/^talk-/, '')}/`;
    const deck = t.type === 'Presentation' && resolvePublicFile(`${deckPath}index.html`) ? abs(deckPath) : undefined;
    const conf = t.conference ? confs.find((c) => c.id === t.conference) : undefined;
    return {
      id,
      type: t.type,
      title: t.title,
      url: abs(t.url),
      ...(t.event && { event: t.event }),
      ...(t.location && { location: t.location }),
      ...(t.year && { year: t.year }),
      ...(t.award && { award: t.award }),
      ...(deck && { slides: deck }),
      ...(conf && { conference: conf.id, conference_url: abs(`/conferences/#${conf.id}`) }),
    };
  });
}

/* ---------- conferences ---------- */

export async function conferences() {
  return (await getCollection('conferences')).map(({ id, data: c }) => ({
    id,
    name: c.name,
    ...(c.short_name && { short_name: c.short_name }),
    start_date: isoDate(c.start_date),
    ...(c.end_date && { end_date: isoDate(c.end_date) }),
    ...(c.venue && { venue: c.venue }),
    city: c.city,
    country: c.country,
    status: c.status,
    section: c.section,
    url: abs(`/conferences/#${id}`),
    ...(c.conference_url && { official_url: c.conference_url }),
    ...(firstAdded('conferences.yaml', id) ? { added: firstAdded('conferences.yaml', id) } : {}),
  }));
}

/* ---------- posts ---------- */

export async function posts() {
  return (await getCollection('blog', (p) => !p.data.draft))
    .sort((a, b) => b.data.date.getTime() - a.data.date.getTime())
    .map((p) => ({
      id: p.id,
      title: p.data.title,
      date: isoDate(p.data.date),
      ...(p.data.updated && { updated: isoDate(p.data.updated) }),
      summary: p.data.description ?? plainSummary(p.body ?? ''),
      tags: p.data.tags,
      categories: p.data.categories,
      ...(p.data.archive && { archive: true }),
      url: abs(p.data.path ?? `/blog/${p.id}/`),
    }));
}

/* ---------- CV ---------- */

export async function cv() {
  const privIds = await privateProjectIds();
  return (await getCollection('cv')).map(({ id, data: e }) => {
    const href = e.link?.href;
    const link = href && !(href.startsWith('https://github.com/') && isHiddenRepo(href, privIds)) ? e.link : undefined;
    return {
      id,
      kind: e.kind,
      ...(e.date_label && { date: e.date_label }),
      ...(e.sort_date && { sort_date: e.sort_date }),
      title: e.title,
      ...(e.org && { org: e.org }),
      detail: e.detail.map((d) => d.replace(/\*([^*]+)\*/g, '$1')),
      ...(link && { link: { label: link.label, url: link.href.startsWith('/') ? abs(link.href) : link.href } }),
    };
  });
}

/** the languages listed on /portfolio/ */
export async function languages(): Promise<string[]> {
  return (await getEntry('pages', 'sections/portfolio'))?.data.languages ?? [];
}

/* ---------- the endpoint list (/api/index.json, footer, llms.txt) ---------- */

export const ENDPOINTS = [
  { path: '/api/index.json', type: 'application/json', description: 'This list of machine-readable endpoints.' },
  { path: '/api/publications.json', type: 'application/json', description: 'Publications, theses, models and software releases with authors, DOIs and links.' },
  { path: '/api/software.json', type: 'application/json', description: 'Public research-software projects with status, methods, tags and links.' },
  { path: '/api/talks.json', type: 'application/json', description: 'Talks and posters, with slide decks and conferences where available.' },
  { path: '/api/conferences.json', type: 'application/json', description: 'Conference participation: dates, place, status as stored.' },
  { path: '/api/posts.json', type: 'application/json', description: 'Published blog posts with date, summary and tags.' },
  { path: '/api/cv.json', type: 'application/json', description: 'CV timeline entries (education, research, community, awards, teaching).' },
  { path: '/feeds/activity.xml', type: 'application/atom+xml', description: 'Atom feed of posts, conference news and publications, newest first.' },
  { path: '/calendar.ics', type: 'text/calendar', description: 'Calendar (iCalendar) of conferences and the talks and posters presented there.' },
  { path: '/bibtex.bib', type: 'application/x-bibtex', description: 'BibTeX of every publication and research output.' },
  { path: '/llms.txt', type: 'text/plain', description: 'Site summary for language models (llmstxt.org).' },
  { path: '/llms-full.txt', type: 'text/plain', description: 'Plain text of the main pages.' },
] as const;

export type PublicationEntry = CollectionEntry<'outputs'>;
