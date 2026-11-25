/**
 * RSS feeds at Hugo's paths (P3.6). Hugo built one feed per list page: the site (/index.xml), every
 * section (/blog/index.xml, /projects/index.xml, …), the taxonomy lists (/tags/index.xml,
 * /categories/index.xml) and every term (/tags/<term>/index.xml, /categories/<term>/index.xml).
 *
 * Items are the published regular pages (blog posts, pages, research write-ups, publication pages;
 * section intros and drafts never), newest first, then by title, as Hugo sorted them. Undated pages come
 * last without a pubDate (Hugo printed the year 0001). The description is the front-matter description
 * or the plain-text summary. Channel title and description follow Hugo: "<name> on Abhinav Mishra",
 * "Recent content in <name> on Abhinav Mishra". Term slugs follow Hugo's urlize
 * ("network science" → "network-science"); term names are shown in Title Case, as Hugo did.
 */
import rss from '@astrojs/rss';
import { getCollection } from 'astro:content';
import { SITE } from './site';
import { plainSummary } from './format';

export interface FeedItem {
  title: string;
  path: string;
  date?: Date;
  description: string;
  section: string;
  tags: string[];
  categories: string[];
}

export const TAXONOMIES = ['tags', 'categories'] as const;
export type Taxonomy = (typeof TAXONOMIES)[number];

/** Hugo's urlize for taxonomy terms: lower case, spaces → "-", other unsafe characters dropped. */
export function termSlug(term: string): string {
  return term
    .trim()
    .toLowerCase()
    .replace(/\s+/g, '-')
    .replace(/[^a-z0-9\-_.~]/g, '');
}

/** "network science" → "Network Science" (Hugo's term titles). */
export function termTitle(term: string): string {
  return term.replace(/(^|\s)(\S)/g, (_, space: string, ch: string) => space + ch.toUpperCase());
}

const sectionOf = (path: string) => path.split('/').filter(Boolean)[0] ?? '';

function byDateThenTitle(a: { date?: Date; title: string }, b: { date?: Date; title: string }): number {
  const ta = a.date?.getTime() ?? -Infinity;
  const tb = b.date?.getTime() ?? -Infinity;
  if (ta !== tb) return tb - ta;
  return a.title.localeCompare(b.title, 'en');
}

let cache: FeedItem[] | null = null;

/** Every published regular page, sorted as in Hugo's feeds. */
export async function feedItems(): Promise<FeedItem[]> {
  if (cache) return cache;
  const [blog, pages, research, publications] = await Promise.all([
    getCollection('blog', (e) => !e.data.draft),
    getCollection('pages', (e) => !e.data.draft && !e.id.startsWith('sections/')),
    getCollection('research', (e) => !e.data.draft),
    getCollection('publications', (e) => !e.data.draft),
  ]);
  const describe = (description: string | undefined, body: string | undefined) => description ?? plainSummary(body ?? '');
  const items: FeedItem[] = [
    ...blog.map((e) => {
      const path = e.data.path ?? `/blog/${e.id}/`;
      return { title: e.data.title, path, date: e.data.date, description: describe(e.data.description, e.body), section: sectionOf(path), tags: e.data.tags, categories: e.data.categories };
    }),
    ...pages.map((e) => ({
      title: e.data.title,
      path: e.data.path,
      date: e.data.date,
      description: describe(e.data.description, e.body),
      section: sectionOf(e.data.path),
      tags: e.data.tags ?? [],
      categories: e.data.categories ?? [],
    })),
    ...research.map((e) => ({ title: e.data.title, path: `/research/${e.id}/`, description: e.data.description, section: 'research', tags: [], categories: [] })),
    ...publications.map((e) => ({ title: e.data.title, path: `/publications/${e.id}/`, description: e.data.description, section: 'publications', tags: [], categories: [] })),
  ];
  cache = items.sort(byDateThenTitle);
  return cache;
}

/** Terms of a taxonomy with their pages; each term dated by its newest page, sorted as Hugo did. */
export async function taxonomyTerms(taxonomy: Taxonomy): Promise<Array<{ slug: string; title: string; date?: Date; items: FeedItem[] }>> {
  const terms = new Map<string, { slug: string; title: string; date?: Date; items: FeedItem[] }>();
  for (const item of await feedItems()) {
    for (const term of item[taxonomy]) {
      const slug = termSlug(term);
      const entry = terms.get(slug) ?? { slug, title: termTitle(term), items: [] };
      entry.items.push(item);
      if (item.date && (!entry.date || item.date > entry.date)) entry.date = item.date;
      terms.set(slug, entry);
    }
  }
  return [...terms.values()].sort(byDateThenTitle);
}

/** An RSS 2.0 response with Hugo's channel fields. `name` undefined = the site feed. */
export function feedResponse(opts: { name?: string; path: string; items: Array<{ title: string; path: string; date?: Date; description?: string }> }) {
  const { name, path, items } = opts;
  const site = SITE.url;
  const newest = items.map((i) => i.date).filter((d): d is Date => !!d).sort((a, b) => b.getTime() - a.getTime())[0];
  const imageUrl = new URL(SITE.defaultImage, site).href;
  return rss({
    title: name ? `${name} on ${SITE.title}` : SITE.title,
    description: name ? `Recent content in ${name} on ${SITE.title}` : `Recent content on ${SITE.title}`,
    site: new URL(path, site).href,
    xmlns: { atom: 'http://www.w3.org/2005/Atom' },
    customData: [
      `<image><title>${SITE.title}</title><url>${imageUrl}</url><link>${imageUrl}</link></image>`,
      '<language>en-us</language>',
      `<copyright>${SITE.copyright}</copyright>`,
      newest ? `<lastBuildDate>${newest.toUTCString()}</lastBuildDate>` : '',
      `<atom:link href="${new URL(`${path}index.xml`, site).href}" rel="self" type="application/rss+xml"/>`,
    ].join(''),
    items: items.map((i) => ({
      title: i.title,
      link: i.path,
      ...(i.date && { pubDate: i.date }),
      ...(i.description && { description: i.description }),
    })),
  });
}
