# Decisions

Short architecture decision records. Add new ones at the end; do not rewrite accepted ones.
If you change a decision, add a new record that supersedes the old one.

## D-01 Astro static site with Svelte islands — accepted (2026-11-25)
**Context:** The Hugo + PaperMod site works, but it depends on full overrides of PaperMod's
header and footer, 22 shortcodes, 572 lines of custom CSS, a second Blowfish site, and Ruby,
Python and Node tooling. The planned software map needs a real JS component.
**Decision:** Astro (static output) with content collections. Svelte 5 is used only for
interactive islands.
**Consequences:** npm dependencies must be maintained (lockfile, monthly Dependabot batch). There
is no third-party theme to override. Validation moves into typed schemas. Runner-up was Hugo
with a self-written minimal theme.

## D-02 Build the new site in `site/`, keep Hugo live until cutover — accepted
Hugo's `public/` is its output folder, but Astro's `public/` is an input folder, so the two
cannot share a root. Working in `site/` keeps the live site deployable from `main` throughout. At
cutover, `site/` moves to the repo root.

## D-03 Dependency versions — recorded at P0.3 (2026-11-25)
Scaffolded with `create-astro` 5.3.2 (`--template minimal --install --no-git --no-ai`); the
template's `tsconfig.json` extends `astro/tsconfigs/strict`. Integrations added with
`npx astro add svelte mdx sitemap`. Versions below are the resolved versions from
`site/package-lock.json`.

| Package | Purpose | Resolved version (from package-lock.json) |
|---|---|---|
| astro | framework | 7.4.13 |
| @astrojs/svelte, svelte | islands | 9.1.6, 5.59.1 |
| @astrojs/mdx | components in Markdown | 8.1.6 |
| @astrojs/markdown-satteri | Markdown processor; required peer of @astrojs/mdx 8 (see note) | 0.4.10 |
| @astrojs/sitemap | sitemap | 3.7.6 |
| @astrojs/rss | feeds | 4.0.19 |
| @astrojs/check, typescript | type checking (dev) | 0.9.12, 6.0.3 |
| yaml | YAML parser for data/ collections | 2.9.1 |
| svelteplot | software map (primary) | 0.14.2 |
| @observablehq/plot | software map (reference/fallback) | 0.6.19 |
| pagefind | search index (dev) | 1.6.0 |
Node LTS major (site/.nvmrc): 26 (active LTS since 2026-10-28 per nodejs/Release schedule.json;
local v26.3.1, npm 11.16.0). The user installed Node 26 because the earlier local Node 22 was
maintenance-only.

Note: `@astrojs/markdown-satteri` is not on the plan's list. `npx astro add mdx` added it as a
direct dependency because `@astrojs/mdx@8.1.6` declares it as a required (non-optional) peer, and
`astro@7.4.13` already depends on it, so it is installed whether or not it is listed. No other
package was added. User approved this dependency on 2026-11-25 (D-U9).

## D-04 `data/*.yaml` stays the single source of truth, shared during migration — accepted
The Astro collections read `../data/*.yaml` through `src/lib/paths.ts`, which finds the repository
root that contains `data/projects.yaml`, so the same code works before and after cutover. Only
additive fields are allowed until cutover (Hugo still reads the files).

## D-05 Validation: Zod schemas + one integrity module; Ruby removed — accepted
Per-entry rules → Zod in `content.config.ts`. Cross-file rules → `src/lib/integrity.ts`.
`migration/tools/validation_parity.py` proves that every rule from the three Ruby scripts still
fails the build. Python stays for the privacy scan, social cards and the GitHub snapshot (the
maintainer's main language).

## D-06 Plain CSS with tokens — accepted
No Tailwind. Custom properties in `tokens.css`, scoped component styles. Fewer dependencies, and
no class soup to read years later.

## D-07 Static files are synced, not duplicated in git, during migration — accepted
`site/scripts/sync_static.py` copies `static/{files,images,presentations}` into `site/public/` at
prebuild (gitignored). After cutover, the files live in `public/` (or wherever D-U2 decides).

## D-08 URL parity is a hard gate — accepted
`migration/urls/hugo.txt` (baseline) vs the build output; redirects in `site/src/redirects.json`
(Astro generates static redirect pages). Dropping a URL needs the user's approval.

## D-09 Software map data: curated projects + committed weekly snapshot — accepted
Only projects in `data/projects.yaml` appear on the map (this keeps the "approved for public
display" model). The snapshot script lists public, uncurated repos as candidates for the user to
add with `/add-project`. This replaces the earlier idea of auto-including repos by GitHub topic,
because that would publish repos the user never approved. The snapshot is committed, so builds
never depend on the GitHub API.

## D-10 SveltePlot vs Observable Plot for the map — to decide at P4.4
SveltePlot is the intended primary (user preference; Svelte-native). It is young (one main
author), so the Observable Plot reference implementation stays in the repo as a fallback with
the same data contract. Record the comparison and the choice here.

## D-11 Search: Pagefind as postbuild — accepted
Same tool as today. It indexes `[data-pagefind-body]` (the `<main>` of content pages) only.

## D-12 Hosting: GitHub Pages via Actions — accepted
No change of host. The deploy workflow is installed at cutover; until then `astro-ci.yml` only
builds and checks.

## D-13 Ignore signal sub-site build output — accepted (2026-11-25)
At P0.1 the user approved two lines beyond the plan's `.gitignore` block: `/signal/public/` and
`/signal/resources/`. They are Hugo build output of the `signal/` sub-site, which the root-anchored
`/public/` and `/resources/` patterns do not match.

## D-14 Integrity check deferred from BaseLayout until P1.4 — accepted (2026-11-25)
With the kit installed (P0.4), `BaseLayout` called `assertIntegrity()`, and the build failed
because `data/projects.yaml` links to `/research/phoskintime/` and `/research/tirzepatide-pbpk/`,
whose write-ups are imported only in P1.3. The rule was not weakened. Instead the import and the
call are removed from `site/src/layouts/BaseLayout.astro`, with a comment that shows the two lines
to restore. P1.4 restores them and the build must pass with the check active.
Resolved 2026-11-25 in P1.4: BaseLayout is identical to the kit template again and the build passes with the check active.
User approved this deferral on 2026-11-25 (D-U9).


## D-15 data/*.yaml loader fails the build on a bad file — accepted (2026-11-25)
Astro 7.4.13's `file()` loader catches any parser error, logs `Error reading data from …` and
returns, so `astro sync`/`astro build` exit 0 with an empty collection. A duplicate or missing
`id` (R19) or a YAML syntax error in `data/projects.yaml` would therefore pass silently.
`content.config.ts` now wraps `file()` in `yamlDataFile()`, which runs the same `yamlList` check on
the file first and throws, so the build stops with the message. No dependency; Hugo data unchanged.
Limit: in `astro dev`, a file edited while the server runs is re-read by the inner `file()` loader
only, so the pre-check runs at startup and in every build, not on each hot reload.

## D-16 Site shell: search-first header and JS-gated theme toggle — accepted for P2.4 review (2026-11-25)
- The header carries a plain search form (`<form role="search" action="/search/" method="get">`, field
  `q`) next to the site name, before the menu, as the plan's "search-first header like rubygems.org".
  It works without JS. P3.8 must make `/search/` read `?q=` and run the Pagefind query. The menu
  keeps all 9 Hugo entries, "Search" included.
- The menu sits on its own row on desktop. Below 52rem it is a `<details>` disclosure (no JS) and the
  desktop menu is `display: none`, so there are no duplicate tab stops.
- The theme toggle is shown only when `html.js` is set. The inline head script sets that class and the
  stored theme before first paint, so the button never appears late. The previous kit version unhid
  the button from a deferred script.
- `prose.css` styles Markdown bodies inside `.prose` and is imported by `global.css`.
- Colour tokens are unchanged from the kit. All text pairs pass WCAG AA in both themes (ratios in the
  P2.1 log).
All of this is open to change in the visual review (P2.4).
Superseded in part by D-19 (2026-11-25): no site name in the header; the "Search" menu item is replaced by the search box in the menu row; a home icon starts the row (D-U13).

## D-17 `<head>` parity rules — accepted (2026-11-25, P2.2; scope chosen by the user)
BaseLayout reproduces the Hugo head field for field (see `HEAD-PARITY.md`). JSON-LD is built in
`site/src/lib/seo.ts`: Organization on home, BreadcrumbList on every other page, BlogPosting for pages
that pass `article`, plus the page's `schema_type` object. Intentional differences:
- `og:locale` is `en_US`, the Open Graph format. Hugo wrote `en-us`.
- BlogPosting omits `articleBody` and `wordCount`. Hugo copied the whole page text into the head
  (2–10 KB per page). The text is already in the HTML body.
- Dates are omitted when a page has none. Hugo wrote `0001-01-01T00:00:00Z` into BlogPosting for the
  research and publication pages.
- Hugo's duplicated OG/Twitter tags (PaperMod plus extend_head) are emitted once, and its empty
  `og:description` on home is gone.
- The RSS `<link rel="alternate">` is on every page. Hugo had it on list pages only. This lets feed
  readers find the feed from any page.
- Dropped as obsolete: `X-UA-Compatible`, `shrink-to-fit=no`, `generator`.
User scope decision (P2.2): compare home and `/about/` now. Record the head spec for research,
publication and blog pages as acceptance for P3.2/P3.4/P3.6 (`HEAD-PARITY.md`, `migration/tools/head_parity.py`).
D-U11 (user, 2026-11-25): the publication CreativeWork `author` lists every author from `data/outputs.yaml` in YAML order. This differs from Hugo's single-author output, which came from a bug in extend_head.html.

## D-18 Distribution statistics on project cards read data/metrics.json — accepted (2026-11-25, P2.3)
The Hugo project cards show PyPI, Zenodo and GHCR statistics from `data/metrics.json` (written by
`scripts/update_metrics.py`; partial `layouts/partials/project-metrics.html`). The plan does not mention
this file, but home-page text parity needs those lines. `site/src/lib/metrics.ts` reads the file at build
time, validates the fields shown (Zod, loose objects so the collector can add fields), and builds the same
lines as the Hugo partial: wording, order, `en-US` thousands separators, " · stale" marker, and the
collection date. It never fetches. `src/components/catalog/ProjectCard.astro` renders them and is reused in
P3.1. This is not the software map, whose numbers still come only from `github-snapshot.json`.
Open: refreshing the numbers in the new deploy workflow at cutover (D-U12).
User approved this source on 2026-11-25 (D-U14).

## D-19 Home page, header and card changes from the user's review — accepted (2026-11-25, P2.4 round 1)
User request: remove the headline "Mechanistic models and scientific software for signalling dynamics,
multi-omics and drug response."; put the action links and the profile links under one umbrella and keep
only contact links and the CV under the name; remove the name from the header; move the search box into
the menu row in place of the "Search" item, next to CV; remove "Research focus" and everything after it
from the home page; keep project cards in their own sections; use icons for card links and for the counts,
keep them small, and hide a count when fetching failed or it is zero.
Done as:
- Home (`src/pages/index.astro`) = eyebrow, name (serif, the large element now), the "I combine …" paragraph,
  and one link row "Professional profiles and contact": GitHub, LinkedIn, Email, CV ↗.
  Removed from the home page: the headline, "Explore research", "Research software", "Publications &
  outputs", the Conferences/Blog/About links, Research focus, Questions driving my research, Selected work,
  and Working approach. Their text existed only on the Hugo home page (checked with grep over the
  baseline), so it is no longer on the site. It stays in the Hugo sources and git history.
  This supersedes P2.3's acceptance (text parity 1.00): parity on `/` is now 0.159 by the user's choice.
- Header: no site name; menu row = 8 Hugo menu items without "Search", then the search box, then the
  theme toggle. `/search/` remains (P3.8). Below 60rem: Menu (`<details>`), search box, toggle.
- Project cards (`ProjectCard.astro`, shown on /projects/ from P3.1): resource links are 32 px icon
  buttons (`src/components/ui/Icon.astro`, inline SVG drawn for this site, no package, no brand logos)
  with a tooltip and a visually hidden name ("GitHub for PhosKinTime"). Statistics are small badges
  (download/container icon + compact count + "PyPI / 30 d", "Zenodo", "GHCR"), with the full wording
  and collection date in hidden text and the tooltip. A badge is omitted when the source is unavailable
  or the count is 0. The card footer is omitted when there are neither links nor badges.
- The research-dossier icon is an arrow, so it differs from the documentation book.
D-U13 (user, 2026-11-25): a small home icon link (house, 36 px round outline like the theme toggle, colours from theme tokens, accent ring on the home page) starts the header row, left of "Research" (desktop) or "Menu" (phones).

## D-20 P3.1 porting choices — accepted (2026-11-25)
- `og:type` is `article` only for pages that pass `article` (Hugo single pages) and `website` otherwise
  (home and list/section pages such as /projects/), as Hugo emitted it. Changed in BaseLayout.
- The generic page route (`[...path].astro`) follows Hugo for pages without a `description`: it uses an
  automatic plain-text summary of the body (`plainSummary`, 70 words extended to the sentence end).
  A page inside a section (e.g. /projects/earlier-work/) gets `article:section` = the first path segment
  and a BreadcrumbList with the section page as parent.
- `{{< github url >}}` → `<RepoLink url />`: a plain "GitHub" link with the site's code icon instead of
  Hugo's img.shields.io badge image, so no third-party image request. It renders nothing for a
  repository named in config/private-repositories.txt or matching a private project's id/slug
  (`src/lib/privacy.ts`; tested on all protected names, case and `.git` variants).
- /projects/ lists its child pages (today "Earlier Work") as one bordered row link after the catalogue,
  in place of Hugo's PaperMod list entry, without a second `<h2>`.
- ResearchFilter: plain `<script>`; hidden without JS (`html.js`); the live status is not announced on
  load, only after a filter is chosen.
- `/projects/page/1/` (Hugo pagination alias, a meta-refresh to /projects/) → `src/redirects.json`.
- `head_parity.py` compares text with whitespace collapsed and entities unescaped, and treats Hugo's
  0001-01-01 placeholder date as absent (D-17).
Open for P3.6: Hugo pointed the RSS `<link>` on /projects/ to the section feed `/projects/index.xml`
(in the URL inventory); the new page links `/index.xml` (D-17). Revisit when the feeds are built.

## D-21 Impressum not rendered; footer small, centred, at the bottom — user decision (2026-11-25)
User: "Remove the impressum from render but keep the source files. Move the footer all the way down to
bottom center, keeping it small."
- `site/src/content/pages/impressum/index.md` is kept, with `draft: true`, so /impressum/ is not built,
  not in the sitemap and not in the search index. The Hugo source `content/impressum/index.md` is untouched
  (read-only before cutover). The footer link "Impressum" is removed.
- URL drop approved by the user: `/impressum/` is in `migration/urls/approved-drops.txt` (no page, no
  redirect). `url_parity.py` now reads that file and reports such URLs as "dropped (approved)". Each line
  must cite a decision id that exists here.
- Note given to the user: the page's own text cites § 5 TMG (now § 5 DDG); a German site may need an
  Impressum if it counts as business-like. The user decides.
- Footer: 0.75rem, centred, items "2026 © Abhinav Mishra · Built with Astro · Back to top ↑". `body` is a
  full-height flex column (`min-height: 100dvh`) and `main` grows, so the footer sits at the bottom of the
  window on short pages and after the content on long ones.

## D-22 P3.2 porting choices — accepted (2026-11-25)
- `/research/<id>/` route `src/pages/research/[id].astro`; the JSON-LD for `schema_type` comes from
  `schemaTypeJsonLd` in `src/lib/seo.ts` (name, description, url, author), matching the baseline object.
- `ProjectResources`: Hugo's links, order and labels, each with a site icon before the unchanged text
  label. GitHub only for public, non-protected repos. An unknown project id fails the build (Hugo
  rendered nothing).
- `RelatedWriting`: non-draft blog entries whose `related_projects` include the id, newest first.
  Legacy `/posts/<slug>/` entries are excluded, as Hugo's shortcode looked at the blog section only.
- `ResearchWorkflow`: numbered steps in accent rings inside a bordered figure. Figcaption and aria-label
  are verbatim.
- `/research/` lists the dossiers as cards (title link, whole card clickable) with Hugo's automatic
  summary text (`hugoSummary` in `src/lib/format.ts`: 70 words, then to the sentence end, Hugo's line
  breaks, trailing " ..."). Note: Hugo ≥ 0.134 ends the summary at the end of the paragraph that
  contains the 70th word. Both rules give the same text for every page so far; recheck when a new
  summary appears.
- `/research/page/1/` → `/research/` in `src/redirects.json` (pagination alias).

