# Content model

All structured facts live in `data/*.yaml` (shared with Hugo until cutover). All prose lives in
Markdown under `site/src/content/`. Schemas: `site/src/content.config.ts`. Controlled vocabularies:
`site/src/lib/taxonomy.ts`. Cross-file rules: `site/src/lib/integrity.ts`.

## Data collections

### `projects` ← `data/projects.yaml` (list)
| Field | Type | Required | Notes |
|---|---|---|---|
| id | string | yes | stable, unique; referenced from content and outputs |
| title, slug, summary, methods | string | yes | slug unique |
| theme | enum THEMES | yes | catalogue grouping and map row |
| status | enum PROJECT_STATUSES | yes | label on cards; mapped to a status group on the map |
| repo_visibility | `public` \| `private` | yes | |
| repo | https URL | no | **forbidden** when private |
| docs, publication, report | https URL | no | |
| pypi | string | no | package name |
| doi | DOI string `10.xxxx/…` | no | |
| featured | bool | no (false) | home page "Selected work", sorted by `order` |
| archived | bool | no (false) | marked ring on the map |
| order | int | yes | catalogue order |
| research_tags | enum[] RESEARCH_TAGS | no ([]) | filter chips |
| detail_url | `/research/<id>/` | no | write-up must exist; unique |
| started | `YYYY-MM` | no | **new, additive**: map x-position override (user supplies it) |
| show_on_map | bool | no | **new, additive**: private projects only appear if true (and `started` set) |

### `outputs` ← `data/outputs.yaml` (list)
id, type, schema_type (`ScholarlyArticle` \| `CreativeWork` \| `SoftwareSourceCode` \| …), title,
authors[], year, journal?, volume?, issue?, doi?, code?, docs?, pypi?, project? (→ projects),
canonical? (`/publications/<id>/`, unique), citation?, bibtex?.
`citation` and `bibtex` are added only when the bibliographic record is complete. Never generate them.

### `conferences` ← `data/conferences.yaml` (`conferences:` list)
id, name, short_name?, start_date, end_date?, venue?, city, country, status (enum), section (`upcoming` \|
`submitted` \| `attended`), notes, conference_url? (https). Travel and booking fields are forbidden.
`short_name` and `venue` were added on 2026-11-25 (optional; Hugo's conference-card already reads them).

### `conferenceOutputs` ← `data/conference_outputs.yaml` (`outputs:` list)
id, type (`Poster` \| `Presentation` \| …), title, url (site path with optional `#anchor`),
file? (must exist in `static/presentations/` → `public/presentations/`; an output without a file is valid),
conference? (→ conferences), project? (→ projects; added 2026-11-25, rule N4).

### research network ← `data/research_network.yaml` (validated in `src/lib/network.ts`)
center {id, name, role, image_asset}, people [{id, name, title?, affiliation?,
affiliation_at_time?, current_affiliation?, image?, url?}], relationships [{source, target, label,
project?, period?, description?}]. Only publicly confirmed entries. Never inferred.

### social cards ← `data/social_cards.yaml`
slug, eyebrow, title, subtitle. Read by `site/scripts/social_cards.py`, not by Astro.

## Content collections

| Collection | Base | Key front matter |
|---|---|---|
| `pages` | `src/content/pages/**` | `path` (required, exact URL), title, description?, date?, updated?, draft?, image?, hugo_source? |
| `research` | `src/content/research/*/index.md(x)` | id, title, description, project_id (→ projects), schema_type, image, hugo_source |
| `publications` | `src/content/publications/*/index.md(x)` | id, title, description, output_id (→ outputs), schema_type, image, hugo_source |
| `blog` | `src/content/blog/*/index.md(x)` | title, description, date, updated?, draft, tags, categories, kind?, image?, path? (legacy URL), related_projects[], related_publications[], related_conferences[], source?, hugo_source? |

The entry id of a `*/index.md(x)` entry is its folder name.

## Validation parity (old Ruby rules → new location)

`migration/tools/validation_parity.py` has one mutation case per row. Each case must make the
build fail with a message containing the "expect" text.

| # | Old rule (script) | New location | Case id |
|---|---|---|---|
| R1 | repo_visibility ∈ {public, private} (check_projects) | Zod `projects` | `visibility-enum` |
| R2 | private ⇒ no `repo` (check_projects) | Zod `projects` superRefine | `private-with-repo` |
| R3 | repo uses HTTPS (check_projects) | Zod `httpsUrl` | `repo-http` |
| R4 | research_tags controlled vocabulary (check_projects) | Zod enum | `bad-research-tag` |
| R5 | id, title, slug, theme, summary present (check_projects) | Zod required | `missing-summary` |
| R6 | conference required fields (check_site_data) | Zod `conferences` | `conference-missing-city` |
| R7 | conference section enum (check_site_data) | Zod enum | `conference-bad-section` |
| R8 | conference status enum (check_site_data) | Zod enum | `conference-bad-status` |
| R9 | ISO dates, end ≥ start (check_site_data) | Zod superRefine | `conference-end-before-start` |
| R10 | attended ⇒ status Attended (check_site_data) | Zod superRefine | `conference-attended-status` |
| R11 | not attended ⇒ status ≠ Attended (check_site_data) | Zod superRefine | `conference-upcoming-attended` |
| R12 | conference_url HTTPS (check_site_data) | Zod `httpsUrl` | `conference-http-url` |
| R13 | no private travel fields (check_site_data) | Zod superRefine (explicit list) | `conference-travel-field` |
| R14 | unique network node ids (check_site_data) | `network.ts` | `network-duplicate-id` |
| R15 | center image_asset exists (check_site_data) | `network.ts` | `network-missing-center-image` |
| R16 | people images exist (check_site_data) | `network.ts` | `network-missing-person-image` |
| R17 | relationship source/target known (check_site_data) | `network.ts` | `network-unknown-target` |
| R18 | relationship label present (check_site_data) | `network.ts` | `network-missing-label` |
| R19 | ids present and unique per collection (check_relationships) | YAML parser in `content.config.ts` | `duplicate-project-id` |
| R20 | project slugs unique (check_relationships) | `integrity.ts` | `duplicate-slug` |
| R21 | detail_url unique (check_relationships) | `integrity.ts` | `duplicate-detail-url` |
| R22 | detail page exists (check_relationships) | `integrity.ts` | `missing-detail-page` |
| R23 | output canonical unique (check_relationships) | `integrity.ts` | `duplicate-canonical` |
| R24 | output.project exists (check_relationships) | `integrity.ts` | `output-unknown-project` |
| R25 | conference output → known conference (check_relationships) | `integrity.ts` | `conference-output-unknown-conference` |
| R26 | conference output file exists (check_relationships) | `integrity.ts` | `conference-output-missing-file` |
| R27 | front-matter references resolve (check_relationships) | `integrity.ts` | `blog-unknown-related-project` |
| N1 | theme in THEMES (new) | Zod enum | `bad-theme` |
| N2 | unknown keys rejected (typo guard, new) | Zod `.strict()` | `unknown-project-key` |
| N3 | DOI format (new) | Zod regex | `bad-doi` |
| N4 | conference output `project` exists (new, 2026-11-25) | `integrity.ts` | `conference-output-unknown-project` |

The Python privacy scan of the built site (`site/scripts/check_public_build.py`) is unchanged in
behaviour and runs in postbuild.
