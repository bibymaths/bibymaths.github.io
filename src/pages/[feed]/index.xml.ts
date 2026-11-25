/**
 * Section feeds (/blog/index.xml, /projects/index.xml, …) and taxonomy feeds (/tags/index.xml,
 * /categories/index.xml) at Hugo's paths. A section feed lists the pages under /<section>/; the
 * channel name is the section intro's title, as in Hugo ("Research" for /projects/). A taxonomy feed
 * lists its terms, each linking to /<taxonomy>/<term>/ (those pages redirect to /blog/, D-U4).
 */
import type { APIRoute, GetStaticPaths } from 'astro';
import { getCollection } from 'astro:content';
import { TAXONOMIES, feedItems, feedResponse, taxonomyTerms, type Taxonomy } from '../../lib/feeds';

/** Sections whose feed Hugo published (migration/urls/hugo.txt). `posts` and `research` (removed, D-65) have no intro
 * page; /research/index.xml stays as an empty feed under Hugo's channel title, since a feed cannot be redirected. */
// projects: the /projects/ page was removed (D-72); its feed keeps Hugo's channel title and lists /projects/earlier-work/
const NAMES: Record<string, string> = { posts: 'Posts', research: 'Research dossiers', projects: 'Research' };
const SECTIONS = ['blog', 'posts', 'projects', 'research', 'publications', 'conferences', 'software', 'portfolio'];

export const getStaticPaths = (async () => {
  const intros = await getCollection('pages', (p) => p.id.startsWith('sections/'));
  const nameOf = (section: string) => NAMES[section] ?? intros.find((p) => p.data.path === `/${section}/`)?.data.title ?? section;
  return [
    ...SECTIONS.map((section) => ({ params: { feed: section }, props: { name: nameOf(section), taxonomy: undefined } })),
    ...TAXONOMIES.map((t) => ({ params: { feed: t }, props: { name: t === 'tags' ? 'Tags' : 'Categories', taxonomy: t } })),
  ];
}) satisfies GetStaticPaths;

export const GET: APIRoute = async ({ params, props }) => {
  const { name, taxonomy } = props as { name: string; taxonomy?: Taxonomy };
  const path = `/${params.feed}/`;
  if (taxonomy) {
    const terms = await taxonomyTerms(taxonomy);
    return feedResponse({ name, path, items: terms.map((t) => ({ title: t.title, path: `${path}${t.slug}/`, date: t.date })) });
  }
  const items = (await feedItems()).filter((i) => i.section === params.feed);
  return feedResponse({ name, path, items });
};
