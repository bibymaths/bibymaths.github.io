/**
 * schema.org JSON-LD for BaseLayout, following what the Hugo site (PaperMod schema_json.html plus
 * layouts/partials/extend_head.html) emitted. Intentional differences are listed in
 * docs/migration/DECISIONS.md (D-17).
 */
import { SITE } from './site';

type JsonLd = Record<string, unknown>;

export interface Crumb {
  name: string;
  /** site path with trailing slash, e.g. /research/ */
  path: string;
}

export interface ArticleMeta {
  /** og article:section, e.g. "research" (Hugo: the content section) */
  section?: string;
  published?: Date;
  modified?: Date;
  /** shown as article:tag (display form) */
  tags?: string[];
  /** meta keywords and BlogPosting keywords (Hugo used the lower-cased tags) */
  keywords?: string[];
}

const abs = (path: string) => new URL(path, SITE.url).href;

/** Home page: the publisher entity, as PaperMod emitted it (publisherType Organization). */
export function organizationJsonLd(): JsonLd {
  return {
    '@context': 'https://schema.org',
    '@type': 'Organization',
    name: SITE.title,
    url: abs('/'),
    description: SITE.description,
    logo: abs(SITE.favicons.ico),
    sameAs: SITE.social.map((s) => s.url),
  };
}

export function breadcrumbJsonLd(crumbs: Crumb[]): JsonLd {
  return {
    '@context': 'https://schema.org',
    '@type': 'BreadcrumbList',
    itemListElement: crumbs.map((c, i) => ({ '@type': 'ListItem', position: i + 1, name: c.name, item: abs(c.path) })),
  };
}

/**
 * Single pages: BlogPosting as PaperMod emitted it, without `articleBody` and `wordCount`
 * (the page body is already in the HTML), and without dates the page does not have
 * (Hugo wrote 0001-01-01 for those).
 */
export function blogPostingJsonLd(opts: {
  title: string;
  description: string;
  path: string;
  image: string;
  article: ArticleMeta;
}): JsonLd {
  const { title, description, path, image, article } = opts;
  const modified = article.modified ?? article.published;
  return {
    '@context': 'https://schema.org',
    '@type': 'BlogPosting',
    headline: title,
    name: title,
    description,
    keywords: article.keywords ?? [],
    inLanguage: 'en',
    image: abs(image),
    ...(article.published && { datePublished: article.published.toISOString() }),
    ...(modified && { dateModified: modified.toISOString() }),
    author: { '@type': 'Person', name: SITE.author },
    mainEntityOfPage: { '@type': 'WebPage', '@id': abs(path) },
    publisher: {
      '@type': 'Organization',
      name: SITE.title,
      logo: { '@type': 'ImageObject', url: abs(SITE.favicons.ico) },
    },
  };
}

/**
 * The page's own schema.org object from front-matter `schema_type`, as
 * layouts/partials/extend_head.html emitted it: name, description, canonical url and the site author
 * (research dossiers: SoftwareSourceCode). Publication pages pass `output`, the joined entry of
 * data/outputs.yaml: `datePublished` is its year as a string, `sameAs` its doi.org URL (only with a doi),
 * and `author` lists every author in YAML order (D-U11; Hugo's merge order kept only the site author).
 */
export function schemaTypeJsonLd(opts: {
  type: string;
  name: string;
  description: string;
  path: string;
  output?: { authors: string[]; year: number; doi?: string };
}): JsonLd {
  const { output } = opts;
  return {
    '@context': 'https://schema.org',
    '@type': opts.type,
    name: opts.name,
    description: opts.description,
    url: abs(opts.path),
    author: output
      ? output.authors.map((name) => ({ '@type': 'Person', name }))
      : { '@type': 'Person', name: SITE.author },
    ...(output && { datePublished: String(output.year) }),
    ...(output?.doi && { sameAs: `https://doi.org/${output.doi}` }),
  };
}
