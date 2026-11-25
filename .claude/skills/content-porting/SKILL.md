---
name: content-porting
description: How to port a Hugo page of bibymaths.github.io into the Astro site — front-matter mapping, the Hugo shortcode → Astro component map, images, links, feeds and the text-parity check. Use for any Phase 1 import or Phase 3 porting task, or when the content-porter agent runs.
---

# Porting Hugo content to Astro

## Principles

1. **Same URL.** The page renders at exactly the path in `migration/urls/hugo.txt`, with a
   trailing slash. If it cannot, add a redirect and record a user decision.
2. **Same words.** Body text is copied, not rewritten. `text_parity.py` must show no differences in
   the main content other than approved ones.
3. **Same facts.** Data-driven blocks (project cards, outputs, conferences) read `data/*.yaml`
   through content collections. Never hard-code a fact that lives in YAML.
4. **Progressive enhancement.** Everything readable without JavaScript. Filters, the map and
   copy buttons are enhancements.

## Collections and where content goes

| Hugo source | Astro collection / file | URL |
|---|---|---|
| `content/research/<id>/index.md` | `site/src/content/research/<id>/index.md(x)` | `/research/<id>/` |
| `content/publications/<id>/index.md` | `site/src/content/publications/<id>/index.md(x)` | `/publications/<id>/` |
| `content/blog/<slug>/index.md` | `site/src/content/blog/<slug>/index.md(x)` | `/blog/<slug>/` |
| `content/posts/<slug>/index.md` | `site/src/content/blog/<slug>/index.md(x)` with `path: /posts/<slug>/` | `/posts/<slug>/` |
| section `_index.md` (projects, software, publications, conferences, blog, research, portfolio, search) | `site/src/content/pages/sections/<name>.md` (intro text) + a page in `site/src/pages/` | `/<name>/` |
| leaf pages (about, impressum, biobaes, gallery, posters, presentations, earlier work) | `site/src/content/pages/<name>.md(x)` with `path:` | path from Hugo (`url:` if set) |

`migration/tools/import_hugo_content.py` does the raw import (Phase 1). It writes
`hugo_source:` into the front matter so every file traces back to its origin.

## Front-matter mapping

| Hugo key | Astro key | Note |
|---|---|---|
| `title`, `description`, `date`, `draft`, `tags`, `categories` | same | |
| `lastmod` | `updated` | |
| `images: [x]` | `image: x` | first image only; used for OG |
| `url` | `path` | exact output path |
| `id`, `project_id`, `output_id`, `schema_type`, `related_*`, `conference` | same | validated as references |
| `type` (blog) | `kind` | eyebrow label (e.g. "Commentary") |
| `type` (research/output), `layout`, `outputs`, `showToc`, `hideSummary` | dropped | layout is chosen by the route |
| `source_url`, `authors`, `doi` (blog source) | `source: {url, authors, doi, title}` | |

## Shortcode → component map

Components live in `site/src/components/content/`. A page that uses any of them becomes `.mdx`.
Inside MDX, `{` and `<` in prose must be escaped. Check pages with math or code after renaming.

| Hugo shortcode (params) | Uses | Astro component | Notes |
|---|---|---|---|
| `figure` (src, alt, caption, width) | 6 | `<Figure src alt caption width />` | local images: relative import + `astro:assets` `<Image>`; remote: plain `<img>`; alt is required |
| `video` (src, caption, width) | 1 | `<Video src caption width />` | `<video controls preload="metadata">`, no autoplay |
| `github` (url) | 4 | `<RepoLink url />` | renders nothing if the URL points to a private/protected repo (check against projects data) |
| `report` (url) | 3 | `<ResourceLink kind="report" url />` | PDFs keep the same `/files/…` path |
| `poster` (url) | 3 | `<ResourceLink kind="poster" url />` | `/images/posters/*.pdf` paths kept by `sync_static.py` |
| `docs` (url), `pypi` (pkg), `zenodo` (doi, record) | 0 in content | `<ResourceLink kind=… />` | port only if used |
| `output-conference` (id) | 3 | `<OutputConference id />` | reads `conferenceOutputs` + `conferences` collections |
| `output-detail` (id) | 3 | `<OutputDetail id />` | citation + accessible Cite/BibTeX disclosure with copy button (JS enhancement); show only actions whose URLs exist |
| `related-commentary` (output) | 3 | `<RelatedCommentary output />` | reverse links: blog posts whose `related_publications` include the id |
| `related-writing` (project) | 2 | `<RelatedWriting project />` | reverse links: blog posts whose `related_projects` include the id |
| `related-research` | 0 in content | `<RelatedResearch />` in the blog post layout | forward links from front matter |
| `project-resources` (id) | 2 | `<ProjectResources id />` | GitHub link only if `repo_visibility: public`; docs/DOI/PyPI independent |
| `research-workflow` (steps="a\|b\|c") | 2 | `<ResearchWorkflow steps={["a","b","c"]} />` | ordered list, numbered |
| `research-filter` | 2 | `<ResearchFilter />` | buttons filter by `research_tags`; all cards visible without JS |
| `project-catalog`, `software-catalog`, `output-catalog`, `conference-catalog` | 1 each | page-level components in `site/src/components/catalog/` | grouping/sorting must match the Hugo output (compare baseline HTML) |
| `research-network` | 1 | `<ResearchNetwork />` | only people/relationships in `data/research_network.yaml`; text fallback list always rendered |
| `portfolio-photo` | 1 | `<PortfolioPhoto />` | |
| `blog-source` | 0 (archetype) | `<BlogSource />` | uses `source` front matter |
| `presented-at` (conference) | 0 in content | `<PresentedAt conference />` | |

When the Hugo template does something that is not obvious, read it in `layouts/shortcodes/` and
reproduce its behaviour. The baseline HTML in `migration/baseline/` is the reference for the output.

## Images and files

- Page-bundle images (next to `index.md` in Hugo, or under `assets/blog/…`) are copied next to
  the Astro page and imported relatively, so Astro optimises them.
- Site-wide static files (`static/files`, `static/images`, `static/presentations`) are **not**
  copied into git during migration. `site/scripts/sync_static.py` copies them into `site/public/`
  at prebuild (gitignored). Their URLs stay the same.
- Never re-encode or resize a PDF.

## Links

- Hugo `relURL`/`absURL` become root-relative paths with a trailing slash (`/projects/`).
- Links to `https://bibymaths.github.io/<path>` inside content may stay absolute; lychee checks them.
- External links: `rel="noopener noreferrer"`. Add `target="_blank"` only where Hugo had it.

## Feeds

Match whatever feeds `migration/urls/hugo.txt` lists (Hugo defaults are `/index.xml` and
`/blog/index.xml`; check the inventory). Build them with `@astrojs/rss` at the same paths.
Drafts are never included.

## Text parity check

```bash
# from the repo root, after npm run build in site/
python3 migration/tools/text_parity.py migration/baseline/<path>/index.html site/dist/<path>/index.html
```

It compares the visible text inside `<main>` (or `<article>`), normalised for whitespace, and
prints a similarity ratio and the differing sentences. The target is 1.00 for body text. Explain
every difference in the task log.
