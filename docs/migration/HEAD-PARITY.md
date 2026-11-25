# `<head>` parity (P2.2)

Check with `python3 migration/tools/head_parity.py <url paths…> --strict` after `npm run build`.
It compares every field below with the Hugo baseline. Intentional differences are listed in
`DECISIONS.md` D-17: `og:locale` is `en_US` (Hugo `en-us`); CreativeWork `author` lists all authors (D-U11); BlogPosting has no `articleBody` or
`wordCount`; dates are omitted when the page has none (Hugo wrote `0001-01-01`); the RSS
`<link>` is on every page.

## Result at P2.2 (2026-11-25)

`same` = identical after normalisation (duplicates collapsed, URLs resolved, timestamps compared as
instants). Pages marked "P3.x" are not built yet. They must meet the spec below when their task runs.

| Field | `/` | `/about/` | `/research/phoskintime/` | `/publications/mishra-koenig-2025-tirzepatide/` | `/blog/funding-collaboration-networks/` |
|---|---|---|---|---|---|
| title | same | same | P3.2 | P3.4 | P3.6 |
| description | same | same | P3.2 | P3.4 | P3.6 |
| keywords | same | same (none) | P3.2 | P3.4 | P3.6 |
| canonical | same | same | P3.2 | P3.4 | P3.6 |
| hreflang alternate | same | same | P3.2 | P3.4 | P3.6 |
| robots | same | same | P3.2 | P3.4 | P3.6 |
| theme-color, TileColor | same | same | P3.2 | P3.4 | P3.6 |
| og:type, og:title, og:description, og:url, og:image, og:site_name | same | same | P3.2 | P3.4 | P3.6 |
| og:locale | intentional (D-17) | intentional (D-17) | P3.2 | P3.4 | P3.6 |
| article:section / published / modified / tag | n/a / n/a | — / same / same / — | P3.2 | P3.4 | P3.6 |
| twitter:card, title, description, image | same | same | P3.2 | P3.4 | P3.6 |
| favicons (ico, 16, 32, apple-touch, mask) | same | same | P3.2 | P3.4 | P3.6 |
| RSS `<link>` | same | added (D-17) | P3.2 | P3.4 | P3.6 |
| JSON-LD | Organization same | BreadcrumbList same, BlogPosting same (D-17) | P3.2 | P3.4 | P3.6 |

## Spec for the Phase 3 pages (values from the Hugo baseline)

Each route passes these props to `BaseLayout` (see `src/lib/seo.ts`). Values in quotes are the
exact Hugo output. Take them from the content collection or `data/`; do not hard-code them.

### P3.2 `/research/<id>/` (checked on `/research/phoskintime/`)
- `title`: the front-matter title (`PhosKinTime`). The `<title>` becomes `PhosKinTime | Abhinav Mishra`, while og:title and twitter:title stay `PhosKinTime`.
- `description`: front matter. `image`: front-matter `image` (`/images/social/phoskintime.png`).
- `article`: `{ section: 'research' }` only. No dates and no tags: Hugo emitted no
  `article:published_time` for these pages.
- `breadcrumbs`: `[{ name: 'Research dossiers', path: '/research/' }, { name: <title>, path: <self> }]`.
  'Research dossiers' is the title of `pages/sections/research.md`.
- `jsonLd` (schema_type `SoftwareSourceCode`):
  `{"@context":"https://schema.org","@type":"SoftwareSourceCode","name":<title>,"description":<description>,"url":<canonical>,"author":{"@type":"Person","name":"Abhinav Mishra"}}`.
- BlogPosting (from `article`): no dates (D-17).

### P3.4 `/publications/<id>/` (checked on `/publications/mishra-koenig-2025-tirzepatide/`)
- `title`, `description`, `image` from front matter (`/images/social/mishra-koenig-2025-tirzepatide.png`).
- `article`: `{ section: 'publications' }` only (no dates in the Hugo head).
- `breadcrumbs`: `[{ name: 'Publications & Outputs', path: '/publications/' }, { name: <title>, path: <self> }]`.
  This is the title of `pages/sections/publications.md`.
- `jsonLd` (schema_type `CreativeWork`, joined with `outputs.yaml` through `output_id`):
  `{"@context":"https://schema.org","@type":"CreativeWork","name":<title>,"description":<description>,"url":<canonical>,"author":{"@type":"Person","name":"Abhinav Mishra"},"datePublished":"<year as string>","sameAs":"https://doi.org/<doi>"}`.
  `sameAs` appears only when the output has a `doi`. **D-U11 (user, 2026-11-25):** `author` lists every
  author of the output from `outputs.yaml`, in the YAML order, each as `{"@type":"Person","name":<name>}`.
  Hugo meant to do this, but its `merge` order kept the single "Abhinav Mishra". `head_parity.py`
  reports this difference as `intentional`.

### P3.6 `/blog/<slug>/` (checked on `/blog/funding-collaboration-networks/`)
- `title`, `description` from front matter. `image`: front-matter `image`
  (`/blog/2026/funding-network-analysis/images/coauthorship_network_community.png`). This absolute URL
  must stay reachable, or the change must be recorded.
- `article`: `{ section: 'blog', published: date, modified: updated ?? date, tags: <tags in Title Case>, keywords: <tags as written> }`.
  Hugo output: `article:tag` "Network Science", "Bibliometrics", "Research Funding", "Scientific
  Computing", "Open Science". `meta keywords` and BlogPosting keywords are the front-matter tags as
  written ("network science,bibliometrics,research funding,scientific computing,open science").
- `breadcrumbs`: `[{ name: 'Blog', path: '/blog/' }, { name: <title>, path: <self> }]`.
- JSON-LD: BreadcrumbList and BlogPosting only. Blog posts have no `schema_type`.
- `/posts/<slug>/` (legacy path, checked on `/posts/indian-struggle/`): same rules with `section: 'posts'` and
  `breadcrumbs: [{ name: 'Posts', path: '/posts/' }, { name: <title>, path: <self> }]`. Hugo output: `article:tag`
  "Independence", "History", "Colonialism"; keywords "independence,history,colonialism".
