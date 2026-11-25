/**
 * Head props for an entry of the `pages` collection, as Hugo set them for single pages: no description
 * → automatic summary of the body; a page inside a section (e.g. /projects/earlier-work/) gets
 * article:section and a parent breadcrumb. Used by the generic route and by the pages that have
 * their own route (DEDICATED_PAGE_PATHS), so their <head> stays identical.
 */
import { getCollection, type CollectionEntry } from 'astro:content';
import type { ArticleMeta, Crumb } from './seo';
import { plainSummary } from './format';
import { termTitle } from './feeds';

/** `pages` entries rendered by their own route in src/pages/, not by src/pages/[...path].astro. */
export const DEDICATED_PAGE_PATHS = new Set(['/presentations/', '/posters/', '/about/', '/gallery/']);

export interface PageHead {
  title: string;
  description: string;
  image?: string;
  breadcrumbs: Crumb[];
  article: ArticleMeta;
}

export async function pageHead(entry: CollectionEntry<'pages'>): Promise<PageHead> {
  const { path, title } = entry.data;
  const description = entry.data.description ?? plainSummary(entry.body ?? '');
  const segments = path.split('/').filter(Boolean);
  const sectionPath = segments.length > 1 ? `/${segments[0]}/` : undefined;
  const parent = sectionPath
    ? (await getCollection('pages', (p) => p.id.startsWith('sections/') && p.data.path === sectionPath))[0]
    : undefined;
  return {
    title,
    description,
    image: entry.data.image,
    breadcrumbs: [...(parent ? [{ name: parent.data.title, path: parent.data.path }] : []), { name: title, path }],
    article: {
      section: sectionPath ? segments[0] : undefined,
      published: entry.data.date,
      modified: entry.data.updated,
      tags: entry.data.tags?.map(termTitle), // article:tag in Title Case, as Hugo printed it
      keywords: entry.data.tags, // meta keywords as written
    },
  };
}

/** The `pages` entry with this exact path; throws with the fix when it is missing. */
export async function pageByPath(path: string): Promise<CollectionEntry<'pages'>> {
  const entry = (await getCollection('pages', (p) => p.data.path === path))[0];
  if (!entry) throw new Error(`No entry in src/content/pages/ has path: ${path} (front matter "path:").`);
  return entry;
}
