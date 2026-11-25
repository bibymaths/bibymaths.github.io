/**
 * Term feeds at Hugo's paths: /tags/<term>/index.xml and /categories/<term>/index.xml, listing the pages
 * that carry the term. The term pages themselves redirect to /blog/ (D-U4); feeds cannot be redirected
 * by a static page, so they are generated (D-28).
 */
import type { APIRoute, GetStaticPaths } from 'astro';
import { TAXONOMIES, feedResponse, taxonomyTerms } from '../../../lib/feeds';

export const getStaticPaths = (async () => {
  const paths = [];
  for (const taxonomy of TAXONOMIES) {
    for (const term of await taxonomyTerms(taxonomy)) {
      paths.push({ params: { taxonomy, term: term.slug }, props: { term } });
    }
  }
  return paths;
}) satisfies GetStaticPaths;

export const GET: APIRoute = async ({ params, props }) => {
  const { term } = props as { term: Awaited<ReturnType<typeof taxonomyTerms>>[number] };
  return feedResponse({ name: term.title, path: `/${params.taxonomy}/${params.term}/`, items: term.items });
};
