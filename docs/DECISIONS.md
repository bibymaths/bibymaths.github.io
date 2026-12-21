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

## D-10 SveltePlot vs Observable Plot for the map — decided at P4.4: svelteplot (user, 2026-11-25)
SveltePlot is the intended primary (user preference; Svelte-native). It is young (one main
author), so the Observable Plot reference implementation stays in the repo as a fallback with
the same data contract. Record the comparison and the choice here.

Comparison (temporary /software/map-compare/, same data and encodings; deleted after the pick):
- Layout at 1280/768/360 px, light and dark: identical behaviour (chart = box width; 600 px minimum with the box
  scrolling on phones; page never overflows). Look nearly identical.
- svelteplot advantages: per-point dashed ring for archived projects (the spec's preference; Plot cannot);
  98 KiB vs 117 KiB gzip of island JavaScript.
- svelteplot 0.14.2 gaps, worked around in SoftwareMap.svelte: `Dot` requires a y channel → `DotX`; `HTMLTooltip`
  cannot find dodged points → tooltip from the Dot's own mouse events; every linked mark is labelled "link" and
  `title` is not rendered → a MutationObserver names each SVG link from the point with the same href (22/22, the
  same names as the Plot version). These rely on svelteplot's markup: re-check after a svelteplot update.
- Recommendation given: Observable Plot (no workarounds). User: "B" (svelteplot). Live on /software/index/ via
  SoftwareMapSection; SoftwareMapPlot.svelte kept as the fallback.
- Mobile confirmed at the user's request: at 360/390/412 px (touch emulation) all 22 points, 10 labels and the
  legend lie in the scrollable area, no vertical clipping; a finger swipe scrolls the box (232 px for a 200 px
  swipe, the same as a control box) and two swipes reach the right end with "2027" visible.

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

## D-23 /software/ = methods transit map + quick search; /software/index/ = full index — user spec (2026-11-25, P3.3b)
User task P3.3b. It replaces P3.3's catalogue design for /software/.
- `/software/`: server-rendered transit map (`src/components/software/TransitMap.astro`). Rows are the
  research tags in the order ODE/PDE, Optimization, Bayesian, Proteomics, Networks, HPC, Workflow, each
  with its own `--line-*` token (≥ 5.09:1 on bg and surface in both themes). Columns are projects
  grouped under theme bands, then by `order`. Interchange connectors and larger stops mark projects on
  several lines; private projects have dashed stops; untagged projects have grey names.
  Every stop is `<a href="/software/index/#<id>" aria-label="<title> — <tag>">`, 44 × 44 px. The map
  scrolls sideways inside its own box, with sticky method labels.
- Quick search: Svelte island `src/components/software/QuickSearch.svelte` (client:idle).
  - The trigger opens a modal `<dialog>` (showModal: background inert, Esc closes, blurred backdrop
    with no transition under reduced motion). Focus returns to the opener.
  - "/" opens it unless focus is in a text field. A click on a map stop opens it filtered to that
    project.
  - Data comes from `/software/tools.json`, built from the projects collection. `repo` is included
    only for public, non-protected repositories. No runtime API calls.
- `/software/index/`: hero sentence, "← Back to the methods map", counts computed from the data,
  Hugo's /software/ wording verbatim (user choice), server-rendered `<li id>` rows (works without
  JS), the same island in filter-only mode, the statistics note from Hugo's partial, and badges per
  D-18/D-19. It is a new required URL in `migration/urls/added.txt`; `url_parity.py` now checks that
  list too, so `hugo.txt` stays an exact Hugo inventory.
- The Phase 4 stars-over-time map (SOFTWARE-MAP-SPEC.md) moves to the top of /software/index/
  (user choice).
- Fonts (user choice): `@fontsource-variable/space-grotesk` 5.3.0, `@fontsource-variable/inter`
  5.3.0, `@fontsource-variable/jetbrains-mono` 5.3.0 (OFL-1.1, from package-lock.json).
  They are loaded only on the two software pages through `src/layouts/SoftwareLayout.astro`, with
  tokens `--font-display`, `--font-ui` and `--font-code`. The header and footer keep the site fonts.
- `MetricBadges.astro` was taken out of ProjectCard, unchanged, so the index rows can reuse it.
- `/software/page/1/` → `/software/` (pagination alias).
Review round 1 (user, 2026-11-25):
- The rotated project names above the map are gone; each stop carries "<title> — <tag>" as its accessible
  name and as a tooltip on hover and keyboard focus. Projects without a method tag (2) have no stop, so
  they no longer get an empty column; they stay on /software/index/. The caption was updated to match.
- Dialog: 64rem wide from 64rem viewports (was 44rem). A "Read more" / "Show less" button
  (aria-expanded) appears only when a summary is actually cut off at two lines; it is re-measured on
  every result or size change. The footer's "Open the full index →" link is replaced by an
  "Expand" / "Collapse" toggle button (aria-pressed) that switches the dialog to full screen (user's
  choice). The /software/ page keeps its "Open the full index →" link below the map.
- /software/index/ rows: no Methods line; resource links are 44 px icon buttons (write-up arrow, docs
  book, DOI link, GitHub code, PyPI package) with tooltip and hidden name, at the end of the tags row
  (user: "minimal icons … in a better position than above or before the tags").

## D-24 PAGE-DESIGNS.md adopted, with user overrides — user decision (2026-11-25)
`docs/migration/PAGE-DESIGNS.md` (written by the user) is the visual spec for the Phase 3 pages. Where it
conflicts with the earlier decisions below, the user chose to keep the earlier ones, and this entry wins
over PAGE-DESIGNS.md:
- **Home** stays as in D-19 (slim hero), plus the new "Latest" feed from PAGE-DESIGNS "Home" (up to 5 items,
  newest first, published blog posts and outputs, outputs dated by year only). (D-U17)
- **Header** stays as in D-19/D-U13: home icon, menu, search box in the menu row, theme toggle. (D-U16)
- **Footer and Impressum** stay as in D-U10/D-21. (D-U18)
- **Light/dark toggle on every page.** The pages PAGE-DESIGNS calls dark (Software map, Blog list)
  follow the toggle like every other page. (D-U19)
- **Fonts** stay as they are now: system fonts site-wide; Space Grotesk, Inter and JetBrains Mono
  (@fontsource-variable 5.3.0) on the software pages only. Newsreader is not installed. Where PAGE-DESIGNS
  asks for Newsreader or its site-wide families, use the existing tokens (`--font-serif`, `--font-sans`,
  `--font-mono`). (D-U20)
- **`/projects/`** stays as committed in P3.1 (theme-grouped cards), with the theme anchors. The
  "Dossier spreads" design (P3.1b) is not built. (D-U21)
- **Colour tokens** stay as in P2.1 (the user said "remains the same" for every global item). The
  PAGE-DESIGNS status-group and output-kind colours are added as extra tokens, in light and dark variants
  checked for AA, only when a page uses them.
Still open: the draft labels (D-U24), the blog post layout (D-U22), cv.yaml approval (D-U23), poster
thumbnails (D-U25).

## D-25 Home "Latest" feed rules — accepted (2026-11-25, P3.H)
- Sources: published blog posts (incl. legacy /posts/) and all entries of `data/outputs.yaml`. At most 5,
  newest first. Outputs carry only a year, so within a year dated posts come first and outputs follow in
  their data order. No month is ever assumed. Code: `src/lib/latest.ts`.
- Date column: `YYYY-MM-DD` for posts, `YYYY` for outputs. Kind column: "Post" for posts. For outputs,
  `OUTPUT_KIND_OF` (taxonomy.ts) maps `type` to Article / Thesis / Model / Software; an unknown type fails
  the build with a message saying where to add it.
- Description, one line with an ellipsis: the post's `description`, else its automatic summary
  (`plainSummary`, as Hugo); for outputs, the description of the publication page with that `output_id`,
  else the linked project's `summary`.
- Link: the post's path; for outputs `canonical`, else the project's `detail_url`, else doi.org / docs /
  code (PhosKinTime software → /research/phoskintime/).
- Kind colour tokens `--kind-article/thesis/model/software` in tokens.css (PAGE-DESIGNS values for light;
  lighter variants for dark), ≥ 5.58:1 on bg and surface in both themes; "Post" uses `--color-muted`.
- "All publications & outputs →" links to /publications/ (built in P3.4).

## D-26 P3.4 porting choices — accepted (2026-11-25)
- /publications/ is PAGE-DESIGNS "References", within D-24: system fonts (citations in `--font-serif`).
  It is a numbered list, newest first by year then data order. `[n]` is in the `--kind-*` colour. The
  `citation` is verbatim and links to `canonical`. Outputs without a citation (phoskintime-software)
  show title, kind and DOI only. Text/BibTeX `aria-pressed` toggle and "Copy citation" appear with JS
  only; without JS the BibTeX is readable in a `<details>`. The footnote is verbatim from PAGE-DESIGNS.
  Section entry `pages/sections/publications.mdx` with `<OutputCatalog />`.
- Every `<li id="<output id>">` is kept (Hugo card ids). Not kept: Hugo's type-group heading anchors
  `#peer-reviewed-publication`, `#thesis`, `#research-software`, `#model--zenodo-output`. Nothing in
  data/content/layouts/site links to them (checked by the porter).
- /publications/<id>/: `OutputDetail` (a faithful port of output-detail + output-actions, with site icons
  before the link labels as in D-22; code links to private or protected repos are never rendered) and
  `RelatedCommentary` (blog section only, like Hugo; it renders nothing today). "Copy BibTeX" now works
  on these pages (Hugo loaded no script for it there). The shared component is `ui/CopyButton.astro`.
- JSON-LD from `schema_type` via `schemaTypeJsonLd(…, output)`: every author (D-U11), `datePublished` =
  the year, `sameAs` = the doi.org URL. `head_parity.py` treats ScholarlyArticle `author` as intentional,
  like CreativeWork.
- The outputs schema gains optional `pdf` and `data` fields (read by Hugo's output-actions partial; not
  used in the data today). `outputKindOf()` in taxonomy.ts throws on an unknown type.
- The detail pages show the description twice (description line + first body paragraph), verbatim as Hugo.

## D-27 CBC 3.0 entry and the /conferences/ page — user request (2026-11-25)
- Data, exactly as the user gave it (additive): `data/conferences.yaml` cbc-2026; `data/conference_outputs.yaml`
  poster-cbc-2026-phoskintime (no `file` yet). New optional fields `venue` and `short_name` (conferences;
  Hugo's conference-card already reads both) and `project` (conference outputs). New rule N4: a conference
  output's `project` must exist (integrity.ts; validation_parity case `conference-output-unknown-project`).
  Hugo stays compatible: `ruby scripts/check_site_data.rb` and `check_relationships.rb` pass, and
  `hugo` builds and renders the card.
- /conferences/ is PAGE-DESIGNS "Boarding passes" (this is P3.5a), within D-24:
  - group headings and eyebrows are Hugo's ("Upcoming / Planned", …); only non-empty groups are shown;
    dates ascending;
  - the pass has id = conference id; status colour (accent / --kind-model / --kind-thesis / muted);
    DATES "9–11 Dec 2026" (short months, as asked); CITY plus the venue below; PRESENTING lists the outputs;
  - a poster without `file` shows "Poster PDF after the conference" (muted, no link); with `file`, a
    "Poster PDF" link to /presentations/<file>;
  - stub: section label, short_name, "Official site ↗";
  - notes are not shown (user choice);
  - the empty state appears only when there are no conferences; its explanation line is Hugo's
    empty-state sentence. The draft-label H1 is "Boarding passes" (D-U24).
- /posters/ (P3.5b, not built yet) keeps its three existing posters and anchors. A conference poster without
  a PDF (CBC) is not added there until a PDF exists (user choice).
- `<PresentedAt conference>` (port of Hugo's presented-at) follows the status (user choice): "Presented at"
  for Attended, "Accepted at" for Accepted or Presenting, nothing otherwise. It links to the pass. It is
  placed at the top of the PhosKinTime write-up: "Accepted at CBC 3.0, 9–11 Dec 2026".
- Home "Latest" is unchanged (no conference entries).
- `/conferences/page/1/` → `/conferences/` (pagination alias).


## D-28 Answers to the pending decisions — user decision (2026-11-25)
The user's words are quoted; the line after each quote is how it is carried out.
- **D-U1 /signal** — "Remove /signal." Retired, implemented in P6.2/P7: the `/signal/` HTML pages redirect to `/`;
  its assets, feeds, `index.json` and `404.html` become approved drops citing D-28. The Hugo `signal/` source is
  removed at cutover (Hugo paths are read-only until then).
- **D-U2 large files** — "Keep large files in or if I don't need to do anything, on Git LFS." Kept in git, as
  they are now. Git LFS is not zero-effort: git-lfs is not installed here, moving files already in history
  needs a history rewrite (rule 7 forbids it), and every CI checkout would count against the LFS bandwidth
  quota. P6.1 only reports sizes; no moves.
- **D-U3 X link** — "Yes, keep the X link." Stays in the header and footer.
- **D-U4 tags/categories** — "Redirect hugo tag & category pages to blog if needed." In P3.6: the HTML pages
  under `/tags/` and `/categories/` (incl. `page/1/`) redirect to `/blog/`. Their `index.xml` feeds cannot be
  redirected by a static meta refresh, so they are generated at the same paths (RSS of the matching posts),
  so no URL is dropped.
- **D-U6 private projects on the map** — "D-U6 is fine." Hidden (the default).
- **D-U22 blog article layout** — "Write article layout matching the website built until now." P3.6b is
  unblocked. It uses the PAGE-DESIGNS "Article" structure in the site's existing look (P2.1 tokens, current
  fonts, light/dark toggle; D-24), and is shown to the user before it is committed.
- **D-U23 data/cv.yaml** — "I will give the agent full details on my CV for cv.yaml, later after full website
  built approved." P3.7b waits for those details; `content/portfolio/_index.md` stays the source until then.
- **D-U25 poster thumbnails** — "poster thumbnails with pdftoppm, yes." Generated once in P3.5b
  (`/usr/bin/pdftoppm` is installed) and committed.
- **D-U26 /publications/ list links** — "Yes, to D-U26." Each list entry shows the resource links Hugo's
  list had (PDF, Code, Data, Documentation, PyPI when present; DOI stays in the meta column), with the same
  privacy guard as the detail page.
- **D-U27 /publications/ page link** — "Add internal link to entries in /publications/." Each entry with a
  `canonical` page gets a separate "Details" link, visible in both the Text and BibTeX views. "Details" is a
  draft label (added to D-U24).
- **Affiliation (confirmed fact, rule 2)** — "My affliation was with FU Berlin, & HU Berlin until 10th March
  2025, to be precise." Recorded only; not yet used on any page. This does not answer the three D-U15
  questions, which stay open.
- Still open: D-U5 (the user asked for the list of Phase 5 extras), D-U7 (asked which URLs), D-U12 (asked
  which statistics), D-U15, D-U24.

## D-29 Affiliation dates, Zotero start questions (D-U15), statistics refresh (D-U12) — user decision (2026-11-25)
- **Affiliation (confirmed, rule 2)** — "Yes, affliation date is correct for both." The user was affiliated
  with FU Berlin and with HU Berlin, both until 10 March 2025. Recorded only; used on a page only when a task
  needs it.
- **D-U15 (P4.7 start questions)** — "Yes, it is fine to show author names and their institutions form my
  zotero library, yes. The contact email can live in data/zotero.yaml. The repo is private."
  1. The Zotero chart may show authors' names and their first-author institutions. They are facts about
     published works, not a claimed relationship with the user. The user's "publish" step and the privacy
     auditor still apply.
  2. Rule 3's number sources are extended with `site/src/data/zotero-snapshot.json` (generated by the P4.7
     script). The trailing "yes" is read as the answer to this question.
  3. [SUPERSEDED by D-57: no contact e-mail is stored or sent.] `contact_email` lives in the tracked `data/zotero.yaml`. The repository is private
     (`gh repo view --json visibility` → PRIVATE). The address is used only as the OpenAlex polite-pool
     parameter and must not be rendered into the build by P4.7, because the built site is public.
- **D-U12 (statistics refresh)** — "If not needed until deploy, you can drop the statistics on each build."
  The new deploy does not collect statistics on each build. The cards and /software/index/ keep showing the
  committed `data/metrics.json` (D-18) with its collection date. The user can refresh it by hand with
  `scripts/update_metrics.py`. Whether `/metrics/software.json` stays as a static copy of that file depends
  on D-U7, which is still open.

## D-30 Statistics are collected on every deploy (corrects D-29's D-U12 entry) — user decision (2026-11-25)
- User: "the new deploy needs to collect the statistics on each build, I misunderstood if your local
  builds are doing that." This replaces the D-U12 point of D-29.
- Local builds and the migration CI (`astro-ci.yml`) do not collect. They render the committed
  `data/metrics.json`. Collecting needs the GitHub token and network access, and the deploy is the one
  place that publishes.
- `migration/cutover/workflows/deploy.yml` (installed at cutover) runs the same five steps as Hugo's
  `.github/workflows/hugo.yaml`, copied unchanged (step-by-step comparison: same): install and test the
  metrics tools, restore the cached last-good snapshot, `update_metrics.py --github --deployed-snapshot
  --previous …` plus `validate_metrics.py`, save the cache, and export `data/metrics.json` + `generated/stats.tex`
  as the CV artifact. All five run before `npm run build`, so every deploy renders fresh numbers. It also
  gets Hugo's weekly schedule (`17 3 * * 0`), so the numbers refresh without a push.
- `/metrics/software.json` is published by the Astro build (`site/src/pages/metrics/software.json.ts`),
  byte for byte from `data/metrics.json`, because the collector reads the live copy back as a fallback.
  It is listed in `migration/urls/added.txt`, so parity requires it. Of the D-U7 URLs, only the 10 social
  cards remain open.
- Cutover: `tests/test_metrics_workflow.py` is replaced by `migration/cutover/tests/test_metrics_workflow.py`
  (same checks, reads deploy.yml). `tests/test_metrics_hugo.py` is removed, because it needs Hugo's layouts.
  In CUTOVER.md step 4, `site/scripts/*` now moves into the existing root `scripts/`. The old
  `git mv site/scripts .` would have failed, because `scripts/` already exists.

## D-31 P3.5b /presentations/ and /posters/ "Gallery" — accepted (2026-11-25)
- Both pages have their own routes (`src/pages/{presentations,posters}/index.astro`), which are skipped by the
  generic `[...path].astro` (`DEDICATED_PAGE_PATHS` in `src/lib/pages.ts`). `pageHead()` gives every
  `pages` entry the same `<head>` props it had before (head parity unchanged).
- /presentations/: eyebrow "Talks & presentations", H1 "Gallery" (draft, D-U24), intro verbatim; a posters
  strip (3 A0-ratio cards → /posters/#poster-…, from conference_outputs.yaml, type Poster with a /posters/ url);
  "Presentations" (the 14 Presentation outputs; `<li id="talk-…">`; title opens the PDF, "PDF ↓" downloads it)
  and "Reports". Hugo's embedded PDF previews are dropped (PAGE-DESIGNS). "Posters" is a new heading (D-U24).
- /posters/: H1 stays Hugo's "Posters & Reports" with its description; the three posters are `<PosterCard>`s in
  `posters/index.mdx` (text verbatim; card id = Hugo's `<span id>`; heading ids unchanged, e.g.
  #1-poster-molecular-docking-for-schizophrenia). Card: frame, venue in mono (from the poster's own text),
  heading, text, "Poster PDF", "GitHub ↗" (privacy guard), "Report" when a report belongs to the poster. The
  frame is also a mouse link to the PDF (tabindex -1, aria-hidden). Below: the reports list.
- Reports (`src/lib/gallery.ts`): the three report PDFs from Hugo's /posters/ page, linked root-relative
  (/files/…; Hugo used the absolute https://bibymaths.github.io/files/… URL, same files). Titles: the PDFs' own
  title metadata ("Report: Implementing a search", "Report: Data Science") and Hugo's heading "Report: Complex
  Systems in Bioinformatics" (anchor kept). The first two titles are new on the site (D-U24).
- Thumbnails (D-U25): `pdftoppm -png -f 1 -l 1 -singlefile -scale-to 720` from the poster PDFs, committed as
  `src/assets/posters/<output id>.png` (≈ 740 KB in total), served through astro:assets (`alt=""`, the title is
  next to the frame). PDFs unchanged. Without a thumbnail, the frame shows the typographic tile.
- New tokens `--paper`, `--paper-ink`, `--shadow-paper` (the frame is white paper in both themes).
- `src/lib/data-order.ts`: getCollection() returns data entries sorted by id, so lists that must follow the YAML
  order (as Hugo's `range` did) sort with `inDataOrder()`. Without it, "Simulations of Prokaryotic…" came before
  "SARS-CoV-2…".

## D-32 Meaningful report names — user request (2026-11-25)
- User: "Give meaningful names to the reports." Names come from each report's abstract and introduction
  (read with `pdftotext`), not from the course titles:
  - Advanced_Algorithms_IFA_2023.pdf ("Report: Implementing a search"; exact and approximate pattern search
    with naive search, suffix arrays and the FM index) → "Searching DNA for patterns: naive search, suffix
    arrays and the FM-index";
  - Data_Science_IFA_2023.pdf ("Report: Data Science"; project 1 classifies coronary artery disease, project 2
    classifies breast cancer tissue images (BreaKHis) with neural networks) → "Classifying coronary artery
    disease and breast cancer tissue with machine learning";
  - Complex_Systems_IFA_2023.pdf ("Report: Complex Systems"; within-host viral infection model, ODE and SSA
    simulation, parameter estimation) → "Within-host viral infection dynamics: ODE and stochastic simulation
    with parameter estimation". This replaces Hugo's heading "Report: Complex Systems in Bioinformatics";
    its anchor #report-complex-systems-in-bioinformatics is kept.
- The names appear in the "Reports" lists on /presentations/ and /posters/ (src/lib/gallery.ts). The PDFs
  and their URLs are unchanged. Supersedes the report-title point of D-31.

## D-33 P3.6 blog list, posts, feeds and redirects — accepted (2026-11-25)
- /blog/ "Lab notebook" (PAGE-DESIGNS "Blog", within D-24: site fonts and colour tokens, follows the toggle):
  prompt line "~/blog $ ls -lt" (decorative, aria-hidden) and H1 "Lab notebook" (drafts, D-U24); the section
  intro verbatim; a visible "RSS feed" link; a `grep` filter (`<input type="search">` with a label, plain inline
  script, matches every typed word against title, description and tags, "#tag" works; hidden without JS);
  year groups; rows: "05 Oct" · title with "category · #tags" · reading time ceil(words / 220) min. As the spec
  says, rows do not repeat the post description (Hugo's list did); it stays on the post and in the filter.
  The prompt green is `--kind-software` (AA in both themes) instead of #4ADE80; the year uses `--color-muted`
  instead of #3A3E45, which fails contrast.
- /blog/ lists every post, including /posts/indian-struggle/. /posts/ and /posts/page/1/ redirect to /blog/
  (rule 1 allows a redirect; nothing is dropped). /posts/index.xml stays a feed.
- Post pages (/blog/<slug>/, /posts/<slug>/) now render with a plain prose layout (`PostPage.astro`) so their
  head meets the HEAD-PARITY P3.6 spec. P3.6b replaces the layout with the "Article" design (D-U22, D-28).
  Shortcodes `figure` and `video` → `<Figure>`/`<Video>` (plain `<img>`/`<video>` at the same URLs; the post's
  og:image is one of them). The blog media come from Hugo's `assets/blog/`: `sync_static.py` copies them to
  `site/public/blog/` (gitignored); at cutover `git mv assets/blog site/public/blog` (CUTOVER.md step 2).
- Feeds (`src/lib/feeds.ts`, @astrojs/rss, already a planned dependency): every non-signal `index.xml` in
  hugo.txt is generated at its path, with Hugo's channel titles and the same items in the same order. Only
  difference: /index.xml has no /impressum/ item (not rendered, D-21). Undated items have no pubDate (Hugo
  printed the year 0001). Section list pages now link their own feed in `<head>`, as Hugo did (`rss` prop).
- D-U4: 26 tag/category pages (+ page/1/) redirect to /blog/; their feeds are generated.
- `.prose a { overflow-wrap: anywhere }`: a written-out GitHub URL widened the post to 385 px at 360 px.

## D-34 P3.6b blog "Article" layout — user approved (2026-11-25)
- PAGE-DESIGNS "Blog" Article structure in the site's existing look (D-U22 via D-28; D-24 fonts and tokens):
  ≥ 76rem three columns (11rem contents rail · 45rem article · 11rem right rail); below, one column with the
  contents in a closed `<details>` (open without JS) above the text and the right rail after it.
- Contents: the post's H2s, only when there are at least two; sticky on wide screens; with JS the section being
  read gets `aria-current="location"` (accent rule).
- Article: serif body 21 px (18 px on phones), line height 1.7, sans headings; header = section link, H1, the
  description as an italic serif lede, "date, N min read".
- Right rail: tags (Title Case, text; tag pages redirect, D-U4), Share (Copy link with JS only; Email, LinkedIn
  and X as plain share URLs, no third-party script), "Next post" = the next older post in the /blog/ list
  (none on the oldest), "All posts" → /blog/.
- Reading-progress bar: 3 px accent bar fixed at the top, JS only, aria-hidden.
- User: "commit" after review.

## D-35 Research connections: svelteplot component, not rendered — user decision (2026-11-25)
- User (during P3.10): "Remove the research connections to render, after converting the method to svelte plot
  based. Keep the source files."
- `src/components/content/ResearchNetwork.astro` (data, layout, Hugo's heading and intro, the text view) and
  `ResearchNetworkPlot.svelte` (the graph, svelteplot 0.14.2, already installed): rendered at build time without
  a client directive, so no JavaScript. Data only from data/research_network.yaml through src/lib/network.ts
  (rules R14–R18 still run in integrity.ts on every build). The portrait is `src/assets/photo.png` (copy of
  Hugo's assets/photo.png, via astro:assets; also the P3.7a portrait).
- svelteplot details found in its source (node_modules/svelteplot/dist): at build time it lays out on its
  default 500-unit canvas (the layout box is 500 units wide, so 1 unit = 1 px); constant colours need a channel
  object `{ value, scale: null }`, otherwise a string is read as a field and mapped through the colour scale;
  the y direction is set with `reverse: true`, not with the domain order. Below 30rem the graph is hidden; the
  text view stays.
- Not rendered anywhere: /about/ no longer shows "Research connections" (Hugo's section and its text view are
  dropped from the page; the source files and the data stay). To show it again, put `<ResearchNetwork />` in a
  page. This replaces PAGE-DESIGNS "About: Research connections" for P3.7a.
- The conventions name svelteplot for the software map; this second use is the user's request.

## D-36 P3.7a /about/ "Editorial" — user approved (2026-11-25)
- Own route (`src/pages/about/index.astro`, head via pageHead, unchanged). New optional pages field `headline`
  (the H1 when it differs from the title): /about/'s H1 is Hugo's first H2 "I make biological dynamics
  computationally tractable", moved verbatim from the body into front matter.
- Left column (sticky from 60rem, 340 px): portrait src/assets/photo.png via astro:assets, radius 20 px, on a
  surface tile (the photo is a transparent cut-out); greeting "Hi there." in italic serif, replacing Hugo's
  twemoji image and "Hi there — a waving hello." (PAGE-DESIGNS); links Email, LinkedIn, GitHub, CV from SITE.
- Right column: eyebrow "About", H1, serif body (first paragraph 22 px, the rest 20 px; 20/18 px on phones);
  "Reproducibility is part of the method" stays an <h2>, styled as an accent pull quote (34 px, accent rule).
- No research connections (D-35). Fonts and tokens as D-24. User: "commit" after review.

## D-37 P3.7c /gallery/ and /biobaes/ (kept as ported); summaries by whole paragraphs — accepted (2026-11-25)
- /gallery/: own route, a port of layouts/_default/gallery.html: title, intro (verbatim), every file of
  static/images/gallery/ (after cutover public/images/gallery/) in byte-wise file-name order like Hugo's
  readDir, same URLs, same alt text, lazy-loaded; grid as Hugo's CSS (min 230 px tiles, cover, 1.015 hover
  zoom, off with reduced motion). The originals stay as they are (≈ 96 MB; part of D-U2 "keep in git").
- /biobaes/ and every generic page with tags: tags in Title Case below the text, as Hugo showed them (text,
  not links; tag pages redirect, D-U4); `article:tag` in Title Case, keywords as written.
- `hugoSummary()` now keeps whole paragraphs (every block up to the one in which the 70-word limit falls)
  and strips blockquote markers, as Hugo ≥ 0.134 does. Before, it cut at the next sentence end, which made
  /biobaes/'s description differ. Re-checked: `head_parity.py` on all 20 built HTML pages → 0 MISSING/DIFF
  (before the change: 0 except /biobaes/); /research/ list text parity unchanged (0.989).

## D-38 P3.8 /search/ — accepted (2026-11-25)
- Port of layouts/search/pagefind.html: H1 "Search", the section description, Pagefind UI with Hugo's options
  (showSubResults, no images, excerptLength 24) and Hugo's <noscript> text verbatim. The Pagefind version is the
  installed one (1.6.0, D-03); Hugo's CI used pagefind 1.4.0.
- Styled with the site tokens through Pagefind's CSS variables (follows the light/dark toggle); match highlights
  are an accent underline on the surface colour instead of the browser's yellow.
- `?q=` from the header search box starts the search (`triggerSearch`). The UI scripts are `is:inline` from
  /pagefind/, written by the postbuild step, so search works on the built site, not in `npm run dev`.
- Index: `<main>` only (BaseLayout's data-pagefind-body); /search/ itself is not indexed. BaseLayout gets a
  named `head` slot for page-specific head elements (the Pagefind stylesheet).

## D-39 P3.9 social cards — accepted (2026-11-25)
- `site/scripts/social_cards.py` (from the kit, run at prebuild) is checked against the Hugo-era
  `scripts/generate_social_cards.rb`: the Ruby script, run from a scratch copy that writes to the scratchpad
  (Hugo's static/ untouched), and the Python port produce the same 12 SVGs (whitespace-normalised).
- Change: legacy `/posts/…` entries get no card, as in Hugo (the Ruby generator read content/blog/ only);
  /posts/indian-struggle/ keeps site.png. Cards stay generated (gitignored), PNG via rsvg-convert.
- Per-page selection: front-matter `image` (Hugo's first `images:` entry, D-03 import mapping), else
  `SITE.defaultImage` (/images/social/site.png). New: if the given image file does not exist, BaseLayout warns
  at build and falls back to site.png, so og:image / twitter:image / BlogPosting image never point to a
  missing file.
- The 10 CI-only card URLs of D-U7 all exist in the build; adding them to hugo.txt is still the user's D-U7.

## D-40 P3.7b /portfolio/ CV "Timeline" — user approved (2026-11-25)

- Source of wording changed by the user: `docs/migration/CV-CONTEXT.md` §3–§9 (canonical text, copied exactly)
  replaces PAGE-DESIGNS' "fill cv.yaml verbatim from content/portfolio/_index.md". DECIDE items use the §12
  defaults; every choice, check and follow-up is in `docs/CV-DECISIONS.md`.
- `data/cv.yaml` (new, additive): `entries` (kinds education | research | community | award | teaching) and
  `selected_outputs` (ids in `data/outputs.yaml`; concept DOIs 10.5281/zenodo.15334702 and 14976788).
  `data/outputs.yaml`: one additive entry, `acthermal-tumor-software` (also shown on /publications/ and in "Latest").
- `teaching` chip uses the neutral `--kind-thesis` token. Research profile, intro and competencies are read from
  `src/content/pages/sections/portfolio.md` (`src/lib/cv.ts`), verbatim.
- `site/scripts/check_public_build.py` fails the build if /portfolio/ is missing or contains one of nine strings the
  user listed (contact details, city, personal framing, grades); kept out of git (D-44).
- `/portfolio/page/1/` → `/portfolio/` added to `src/redirects.json` (Hugo pagination alias, as for other sections).
- `docs/migration/CV-CONTEXT.md` stays untracked: it names a protected repository, application targets and referees.
- Open follow-ups (not done here): talks/posters/conferences differences F1–F10 in `docs/CV-DECISIONS.md` §5;
  competency candidates (§4) await the user.

## D-41 P3.11 parity sweep — user decisions (2026-11-25)

- `/assets/css/stylesheet.a113ba20…bab9f2c.css` (Hugo/PaperMod content-hashed stylesheet, linked only by Hugo's
  own pages): **approved drop**, chosen by the user (AskUserQuestion, "Approved drop").
- `/signal/`: D-28 carried out now instead of in P6.2, because P3.11 needs 0 missing URLs. The 9 page URLs
  (ending in `/`) redirect to `/` (`site/src/redirects.json`); the 41 assets, feeds, `index.json`, `404.html`,
  `robots.txt`, `sitemap.xml` and `site.webmanifest` are approved drops citing D-28. P6.2 keeps only the removal
  of the Hugo `signal/` source at cutover.
- `/photo.png`: kept, served by the endpoint `site/src/pages/photo.png.ts` from the committed
  `site/src/assets/photo.png` (no second copy of the file).
- `/404.html`: `site/src/pages/404.astro`, Hugo's text ("404", title "404 Page not found"), not in the search index.
- Local link check: lychee from the official `lycheeverse/lychee` container image with podman, `site/dist`
  mounted read-only, the same arguments as CI (user choice); nothing installed.

## D-42 Privacy fixes after the P3.11 audit — user decisions (2026-11-25)

- User: "stop showing docs links and ids for private projects." A private project now has no Documentation/Docs
  link anywhere (/projects/ cards, /software/ map and search, /software/index/, tools.json), and its id or slug is
  replaced by the alias `private-<n>` (n = position among private projects in data/projects.yaml;
  `src/lib/privacy.ts` `privateAliases()`): card anchors, `data-tool`, `/software/index/#…`, the visible id and
  tools.json. Metric badges still look up the real id at build time (`realProjectId`). The old fragments
  `/projects/#<slug>` of private projects stop working (approved with this decision). `data/` is unchanged.
- `/metrics/software.json` no longer publishes the private projects (D-30 published data/metrics.json byte for
  byte). Its `summary` is recomputed with the rules of `scripts/metrics/core.py summarize()`; the file passes
  `core.validate()` and equals Python's `json_text()` of the same filter. When the collector reads the live copy
  back (`--deployed-snapshot`), private projects fall back to the other candidates (local/cache snapshot).
- `check_public_build.py`: a protected repository name anywhere in a built text file (bare, in any URL, id or
  anchor) now fails the build, not only github.com/API/raw links.
- User: "Fix the CV details in tracked files." The strings and the source-CV codes were removed from
  docs/CV-DECISIONS.md, DECISIONS.md (D-40) and PROGRESS.md; the forbidden-string list moved out of git (D-44).
- User: "Let the metadata in gallery pictures be." GPS EXIF stays in the 12 gallery photos (D-U30); the gallery
  shows place and year derived from it (separate change, D-43).

## D-44 Second P3.11 privacy audit — fixes (2026-11-25)

- The /portfolio/ forbidden strings are no longer in the repository in any form. The unsalted SHA-256 hashes of
  D-42 were recoverable (3- and 6-character entries in seconds, the rest by guessing). `check_public_build.py`
  reads the strings from `config/cv-forbidden.local.txt` (gitignored, created locally) or from the environment
  variable `CV_FORBIDDEN`. The CI build step passes the repository secret `CV_FORBIDDEN` (the user adds it in GitHub). Without either, the
  check is skipped with a warning (an empty secret counts as "no list"); the page must still exist.
  The unpushed commits that held the strings were rewritten with the user's approval (D-45).
- `/about/` linked to a private project's old card anchor (`/projects/#<slug>`), broken by D-42. Only the link
  target changed, to the alias `/projects/#private-1`; the wording is unchanged. `integrity.ts` now fails the
  build when content links to a `/projects/#…` anchor that no card or theme heading has.

## D-45 Rewrite of the unpushed commits that held CV strings — user approved, not yet run (2026-11-25)

- User (AskUserQuestion): "Rewrite unpushed only" — an exception to CLAUDE.md rule 7 for the commits after
  `origin/astro-migration` (da3d539) only: 7446cda, 01db35d and e47fde8 held the /portfolio/ forbidden strings (plain
  or hashed) and source-CV codes. Nothing pushed changes; no force push is needed.
- The agent's `git filter-branch` call was blocked by the permission prompt, so the user runs it (command in the
  session report; sanitizer script kept outside the repository because it contains the strings it removes).
  Backup branch: `backup/before-cv-history-rewrite` (68c7a2d), deleted by the user when satisfied.

## D-46 Private project titles that spell a protected repository name — user decision D-U31 (2026-11-25)

- User: "Neutral title". `publicTitle()` (src/lib/privacy.ts) shows "Private project (<theme>)" for a private
  project whose title contains a protected repository name, comparing case-, "-", "_" and space-insensitively
  (today: `private-2`). Used by project cards, tools (map, quick search, index, tools.json), research resources and
  the software map. No name is written in code; `data/` is unchanged (Hugo still shows the original title).
- `check_public_build.py` compares protected names the same way (separator variants fail the build).
- The title was removed from docs/CV-DECISIONS.md §4 and an older PROGRESS.md line.

## D-43 /gallery/ places from the photos' metadata — user decisions (2026-11-25)

- User: "Let the metadata in gallery pictures be, but if you can pull their location: City, Country, Year and put
  it nicely on the website"; after review: "Places only, no year".
- `site/scripts/gallery_places.py` (stdlib EXIF reader, checked against Pillow: 0 mismatches over 38 photos) matches
  each photo's GPS position offline to the nearest GeoNames place in cities15000 (CC BY 4.0, downloaded once; districts
  PPLX skipped so the city is named; at most 50 km). No coordinate is sent anywhere or written to any file:
  `site/src/data/gallery-places.json` holds only city and country (12 photos). Run it again when photos change.
- Places the user supplies for photos without GPS go in `site/src/data/gallery-places.user.json` (same shape; wins).
  The user supplied all 26 (2026-11-25), verbatim, except one spelling by the user's choice: "Dharamsala" for all
  seven photos of that town (as GeoNames spells it). Credit line since then: "… (place names from GeoNames,
  CC BY 4.0) or were added by hand."
- Caption under the photo: a pin icon and "City, Country" (mono, small); no caption without a place. One credit line
  under the grid: "Places come from the photos' location metadata; place names from GeoNames (CC BY 4.0)."
- The 12 photos keep their GPS EXIF (user decision, D-U30).

## D-47 Second rewrite of the unpushed commits; P3.11 closed (2026-11-25)

- Third P3.11 privacy audit: site/dist clean. Unpushed history still held protected repo #1 in its title form
  (two docs lines) and one CV string quoted in a log line. User: "Rewrite again" (rule 7 exception, unpushed range
  only, as D-45). The user ran the script (filter-branch over cba68b4^..HEAD, 31 commits); origin/astro-migration
  untouched; the final tree is identical to the pre-rewrite HEAD.
- Verified after the rewrite instead of a fourth full audit: in `git log -p origin/astro-migration..HEAD` no added
  line contains a protected name (any case/separator form), the old CV log quotes or the D-42 hashes; CV strings of
  6+ characters occur only as the chance substring inside the Svelte attribute `fontFamily` (not personal data).
- `migration/urls/parity-enforced` created: CI now fails on URL-parity gaps and broken internal links.

## D-48 P4.1 snapshot and new projects — user decisions (2026-11-25)

- Snapshot committed (`npm run snapshot`, 22 curated public repos, 0 errors); candidates reviewed by the user.
- Added to data/projects.yaml (additive; Hugo validators pass): KinOpt, curvefit-stats, NeuralOpt, noisecov
  (order 23–26). Summaries and methods were drafted from the user's repository descriptions/READMEs and approved by
  the user ("Yes, to both"). `started: 2024-05` for KinOpt confirmed by the user (developed during the master's
  thesis, May 2024 – Apr 2025; repo created 2026-05). No `started` for the others. noisecov has no research tag
  (none in the vocabulary fits), so it is not drawn on the /software/ transit map (like perl-snippets).
- Not added: IFA-2022, bibymaths (profile README), poster_nscb16, python_snippets, Clinical-Trials-Stats-R, CasTuner,
  arata2026, tumor-multiome.
- tirzepatide-pbpk keeps `repo: https://github.com/bibymaths/tirzepatide-model` (the user's fork); the map will show the
  fork's numbers. User: "keep the fork".

## D-49 P4.2 software-map data (2026-11-25)

- `src/lib/software.ts` (kit template, kept): Zod-validated snapshot + projects → `SoftwarePoint[]`. Changes: a private
  project appears only as its alias `private-<n>` — in `excluded` and, if it is ever drawn (`show_on_map` + `started`),
  as the point id (D-42); titles go through `publicTitle` (D-46).
- `src/lib/integrity.ts` snapshot coverage: warning when a public GitHub project has no snapshot entry (with the
  snapshot error if recorded) or its entry points at another repository; warning for a stale entry without a project;
  build failure for an entry that belongs to a private project.

## D-50 /software/ transit map: compact, scaling layout — user approved (2026-11-25)

- D-U36: with 25 tagged projects the P3.3b map (fixed 44 px columns) no longer fitted 1280 px. User: "propose a more
  compact layout which can dynamically scale", then "go with 1 + 2, show me the comparison", then "approved" after the
  side-by-side page (/software/map-compare/, temporary, deleted).
- 1. Fluid columns: the figure is a size container; each project column is clamp(24px, (box − labels) / columns, 44px)
  via container-query units; the method-label column narrows below a 60rem box. Stop hit areas ≥ 24 × 44 px
  (WCAG 2.5.8 AA; the old 44 × 44 was AAA). The map scrolls sideways only when 24 px columns no longer fit.
- 2. Phone layout (box < 40rem): transposed list — projects as rows grouped by theme, the 7 methods as vertical lines,
  a dot per project and method (dashed = private), a bar joining a project's methods, a colour legend on top, one link per
  project with the accessible name "<title> — <methods>" (+ "(private repository)"). Pure CSS; the hidden layout is
  display:none. New phone caption: "Each coloured line is a method; each row is a project, grouped by research theme.
  A dot marks a project's method, a bar joins a project's methods, and a dashed dot marks a private repository."
- Fixes found while building: hidden tooltips were `visibility: hidden` and still widened the scroll area (~115 px) →
  `display: none` until hover/focus, and the last four columns open their tooltip leftwards; the last theme label grows
  leftwards; theme labels wrap within the width up to the next label on their row; region label "Methods map".

## D-51 P4.3 research-software map on /software/index/ (2026-11-25)

- Placement per SOFTWARE-MAP-SPEC "Placement" (moved there by D-23): `SoftwareMapSection` right after the
  /software/index/ header, before the Hugo intro; /software/ keeps the transit map. Observable Plot reference island
  (`client:visible`) until the D-10 choice in P4.4.
- Kit components kept; changes: `SoftwareList` gains the spec's Domain column; `SoftwareMapPlot` resets the margins of
  Plot's `<figure>` wrapper (the browser's default 40 px pushed the chart past the box) and overrides Plot's
  `max-width: 100%` on the SVG (it shrank the 600 px minimum drawing to 232 px on phones instead of scrolling); the
  placeholder's min-height applies only with JS (`html.js`), so without JS there is no empty gap above the table.
- Kit wording now visible on the site, added to the draft labels (D-U24): eyebrow "Research software map", heading
  "Projects by domain and time", caption tail "Circle size: stars. Faded: no commits in the last 12 months. Click a
  circle to open the project.", summary "Table view".

## D-53 Lines-of-code streamgraph on the software map — user decisions (2026-11-25)

- User: "For number of lines of code added / deleted, I want a Streamgraph with an option to this existing map to display,
  and switch on a click with nice transition" (svelteplot.dev streamgraph example). Choices (AskUserQuestion and after a
  side-by-side page with four variants, deleted): streams per project and per domain compared → "2b" (one stream per
  project, symlog scale) "with hover tooltips"; added up / deleted down; segmented control.
- Data rule (rule 3): numbers come only from the committed snapshot (`code_frequency`, GitHub REST stats, default branch).
  Months before a project's map date are left out (imported history: e.g. pynetworkin from 2013, the tirzepatide fork's
  upstream months). Known limitation, stated under the chart: every file counts (pynetphorest has ~9.4 M lines added in
  Nov 2025, very likely data files).
- svelteplot API used as installed (0.14.2): `ticks` is an array (use `tickSpacing`), AreaY event handlers receive the
  series' datum and `event.dataX`; the tooltip looks the month's numbers up in the data.
- New wording, added to the draft labels (D-U24): "Projects" | "Lines of code", "Lines added ↑", "Lines deleted ↓", the
  caption under the chart, "Lines of code, table view" and its table caption.

## D-54 Net lines and code size on the software map — user decision (2026-11-25)

- User asked whether "total lines of code = added − deleted" would be a better number. Advice given: keep the mirrored
  streamgraph (both values as GitHub reports them); a plotted or cumulative net would mislead with this data (e.g.
  PyNetworKIN −2,191,177 within its window; every file counts). Offered: net in tooltip/table, and the real code size from
  GitHub's languages API. User: "Both."
- Done: tooltip "Net ±n", "Net" column in the lines table (its caption explains that net can be negative and is not the
  code size); `languages` in the snapshot (22/22 repositories, equal to GitHub's live answer for phoskintime and
  pynetphorest), "Code: …" in the projects tooltip, "Code size" column in the projects table (e.g. PyNetPhorest 141 kB ·
  Python, against 9.4 M "lines" added in one month — data files).
- New wording added to the draft labels (D-U24): "Net", "Code:", "Code size", the lines-table caption sentences.

## D-55 P4.5 software-map acceptance fixes (2026-11-25)

- The map region had no accessible name and no pointer to its table: `role="figure"`, an aria-label per view and
  `aria-describedby` with a hidden sentence naming the matching table ("Research software, by domain and start date" or
  "Lines of code, table view"); the table captions got ids.
- Without JS, svelteplot's server-rendered SVG put every circle at the left edge (no dodge or time scale on the server):
  misleading. The chart is now drawn only after the component mounts; without JS the table carries the data and there
  is no gap (placeholder min-height 0).

## D-56 P4.6 home-page map teaser — skipped (user, 2026-11-25)

- Offered: a compact map teaser on the home page (a static, no-JS strip or the interactive map), recommended to skip in
  line with the slim home page (D-19, D-24). User: "skip". The full map stays on /software/index/.

## D-57 P4.7 Zotero research areas: OpenAlex topics, quarters — user decisions (2026-11-25)

- The library (user 14011169) has 0 `area/…` tags; the spec's manual tags and title classifier (which needs ≥ 5 tagged
  examples per area) cannot work. Collections were not used: several are private (job applications, "Worked at",
  private project names). User (AskUserQuestion): areas from **OpenAlex topics**; x axis **per quarter** (all items were
  added 2024–2026). No classifier, no lexicon file, no suggestions report.
- Mapping: each DOI's OpenAlex `primary_topic` → label via `area_labels` in data/zotero.yaml (topic, else subfield, else
  field; `*` → "Other topics"). Labels proposed from the real distribution and approved by the user ("approved"): 8 areas
  + Other topics. Items without an OpenAlex topic are not shown (counted in totals).
- Same DOI saved twice (16 works, 18 items) is counted once, keeping the earliest date added (`totals.duplicates_merged`).
- OpenAlex: batched `filter=doi:a|b|…` (≤ 100 per request), `select=doi,primary_topic,authorships`, no key and **no
  e-mail** (the docs no longer document a mailto/polite pool; D-29 point 3 and the spec's contact_email are superseded).
  First author's first institution (`author_position == "first"`); Zotero university/institution wins when present.
  Cache: site/src/data/openalex-cache.json (DOI → topic, subfield, field, domain, score, inst).
- Zotero key: only env ZOTERO_API_KEY (read-only, library only; the user removed group access); also stored by the user's
  request as the GitHub Actions secret ZOTERO_API_KEY (for the post-cutover weekly step).
- Site: /about/ section "What I read, by research area" (heading, caption, "Table view: all n items" are new wording for the
  user's OK at "publish"); svelteplot bubbles (x = quarter at equal spacing, y = items, r = sqrt(n), colour per area with a
  new AA token `--area-9`), drawn only in the browser; bubbles are labelled focusable buttons (dotClass + observer); pinned
  ZoteroPopover (role dialog, Esc/outside/another bubble closes, focus returns, ≤ 8 rows + "+N more" into the table);
  table always in the HTML. The island receives only area, quarter, author, institution and doi.
- Nothing from the library is committed before the user's "publish" (spec step 5).
- User at "publish": shorter caption ("Items added to my Zotero library each quarter, by research area (OpenAlex topics).
  As of <date>.") and the table as a "Table view" button on the chart opening a modal dialog (blurred backdrop, as the
  /software/ quick search) with search (author, institution, DOI), area and quarter filters, sortable columns (aria-sort)
  and a live count; a bubble's "+N more" opens it filtered to that bubble. The server-rendered table stays in the HTML
  and is shown only without JS. Published 2026-11-25.

## D-58 No Zenodo DOIs or Zenodo links for private projects — user decision (2026-11-25)

- Phase-4 privacy audit note N3: the two private projects with a DOI (private-3, private-4) showed it, and their Zenodo
  download badges linked the Zenodo record; the record titles name the protected repositories. User: "drop the Zenodo
  DOIs for private projects".
- Done: no DOI for private projects on project cards, research resources, the software index rows, the quick search and
  tools.json; their Zenodo badges keep the download count but no link. data/ is unchanged (Hugo still has the DOIs).
- `check_public_build.py`: a private project's DOI, its Zenodo records' DOIs/concept DOIs/URLs or `zenodo.org/records/<id>`
  anywhere in the build fails it (identifiers read from data/projects.yaml and data/metrics.json, never printed).

## D-59 Phase 5 scope — user decision (2026-11-25)

- Settles D-U5. User: "CV download option from the data available via RenderCV. Conversion of each slide to svg, and then
  embedding in QuartoJS, and setting up adding future presentations by using
  https://github.com/grantmcdermott/quarto-revealjs-clean. Essentially, complete removal of pdfs for talks, if possible.
  Same for Posters. HQ SVG would do their best." and "that's it for Phase 5".
- Phase 5 = P5.1 RenderCV CV download, P5.2 talks as SVG slides in Quarto revealjs (clean theme) plus a workflow for future
  talks, P5.3 removal of talk and poster PDFs in favour of HQ SVG. The former docs section (old P5.3) is dropped.
- Constraints carried into the tasks: removed PDF URLs need redirects or approved drops per URL group (hard rule 1; "if
  possible"); large files stay in git history (no rewrite); RenderCV, Quarto and the PDF→SVG converter are confirmed with the
  user and their versions recorded at task start (rule 8); the CV PDF only contains facts already in the site's data.

## D-60 P4.7 sample review (ZOTERO-SPEC VERIFY 5) — user acknowledged (2026-11-25)
- Gate 4 re-run (f5b6c7c) found no evidence that sample items were shown before the "publish" of D-57. This entry
  records the review made afterwards; it does not claim an earlier one.
- Shown to the user on 2026-11-25: 10 rows of the research-areas table on /about/, read from the built page
  (site/dist/about/index.html, built at 2feaafb) exactly as rendered — research area, author, added (quarter),
  institution (first author), DOI (a doi.org link). Selection: every 42nd row of the 377 in page order (rows 1, 43,
  85, 126, 168, 210, 252, 293, 335, 377), so every area group is spread over. DOIs shown: 10.1101/2025.05.22.655515,
  10.1093/nar/gkaf1033, 10.1093/nar/gkm902, 10.1016/j.celrep.2020.03.078, 10.1016/s0092-8674(00)81683-9,
  10.1038/s41583-023-00740-7, 10.1109/cic.2015.7408651, 10.1016/j.bpj.2024.11.2371, 10.1007/s00204-020-02916-x,
  10.1016/j.isci.2026.118244.
- Raised with the user at the same time: the snapshot covers the whole Zotero library with no collection filter, so
  items from collections the user called private may appear (as author, institution and DOI only).
- User: "acknowledged". The snapshot stays as published (no collection filter).

## D-61 D-U7: the 10 CI-only social-card URLs are protected by the parity check — user decision (2026-11-25)
- The live site serves 11 URLs that Hugo's CI makes outside the Hugo build, so migration/urls/hugo.txt (the P0.2
  build inventory) lacks them. /metrics/software.json is already required (D-30). The other 10 are the og:image
  cards /images/social/{site,blog,conferences,posters,talks,phoskintime,tirzepatide-pbpk,
  mishra-koenig-2025-tirzepatide,mishra-2025-masters-thesis,mishra-2019-prostate}.png, linked from every shared
  page preview.
- They go into migration/urls/added.txt (required URLs outside the Hugo baseline), not into hugo.txt, so hugo.txt stays
  the exact Hugo-build inventory. `npm run parity` fails if any of them is missing from the build. The Astro build
  already produces all 10 (site/scripts/social_cards.py, D-39).
- User: "add them" (after the recommendation to use added.txt).

## D-62 P5.1 CV PDF generated with RenderCV — user choices (2026-11-25)
- Tool (user: "uv tool, user-level"): `uv tool install "rendercv[full]"` → rendercv 2.8 (with typst 0.15.2 Python
  package, rendercv_fonts 0.5.1; the PDF's Creator reads Typst 0.15.1). Not a project dependency; only needed to
  regenerate the PDF.
- Build (user: "Commit the PDF"): `python3 site/scripts/cv_pdf.py` renders and checks; the PDF is committed as
  `site/public/files/Abhinav_Mishra_CV_03_04_2026.pdf` (.gitignore exception); the deploy needs no RenderCV.
  `sync_static.py` skips Hugo's copy of that file; CUTOVER.md step 2 keeps the generated one.
- URL (user: "Replace content at old path"): the generated CV is served at the existing
  /files/Abhinav_Mishra_CV_03_04_2026.pdf (no new URL); `SITE.cvPath` unchanged, `SITE.cvUpdated` = 2026-11-25.
  The Hugo site keeps the old hand-made PDF until cutover (Hugo paths read-only).
- Theme: first rendered as `harvard` with the site's colours and fonts (user: "Use Havard theme … match fonts and
  colors from the website if allowed"); the user then asked for two samples without the site's fonts and colours,
  ModernCV and Harvard, and chose **ModernCV** (user: "ModernCV."). Final: RenderCV's `moderncv`, A4, with the theme's
  own fonts, colours and layout (3 pages; the theme prints "Last updated in <year>" from the render date). Only two
  template settings, both to keep the data's text unchanged: `single_date: YEAR` (RenderCV printed the bare years
  "2018"/"2016" as "Jan 2018"/"Jan 2016") and the education line uses AREA (the title as written) instead of
  RenderCV's "DEGREE in AREA" phrase.
- Language (user: "English only. Keep it that way for CV."): no locale. Checked before deciding (user expected a
  locale to translate the content): renders with locale german and french differ from english only in the top note
  ("Zuletzt aktualisiert 2026" / "Dernière mise à jour 2026"); `rendercv new --locale german` still writes English
  starter content; the locale model's fields are last_updated, month(s), year(s), present, the degree phrase and month
  names — RenderCV's fixed words only, never the CV text.
- Content: only the site's data — data/cv.yaml entries (newest first as on the page; education, research
  experience, teaching, open science & community, awards), the selected outputs with their citations and (concept)
  DOIs, the "Research profile" paragraph and the five competency groups from sections/portfolio.md, and header facts
  already public (name, email, website, GitHub, LinkedIn, ORCID). No phone, city, grades, referees or other CV
  material. The script fails if a header fact is no longer on the site.
- Check (acceptance "matches cv.yaml"): pdftotext of the PDF must contain every title, organisation, date label,
  detail line, citation, note, the profile and every competency item (whitespace-normalised; fallbacks for
  line-end hyphenation and the date column), and none of the CV forbidden strings.

## D-63 P5.2 talks as Quarto revealjs decks of SVG slides — user choices (2026-11-25)
- Tools (user, at task start): converter **pdftocairo** (poppler 26.08, already installed; `mutool` 1.28.2 as fallback);
  Quarto **1.9.36** (already installed); theme extension `grantmcdermott/quarto-revealjs-clean` **v1.5.0** (repo HEAD
  5f8a06d on 2026-11-25), vendored in `talks/_extensions/` (user: "Yes, vendor it"); Pillow 12.3.0 (already installed),
  used only by `talks/build_decks.py`. Rendering is local and the output is committed (user: "Render locally,
  commit"); the deploy stays Node-only.
- Local patch of the vendored theme: its Google Fonts `@import` is commented out (as its own comment suggests), so decks
  make no third-party requests and use the system sans; decks set `html-math-method: plain` (the theme otherwise loads
  MathJax from cdn.jsdelivr.net). Checked: a deck makes no request outside the site.
- Slides: every PDF page → one SVG (`site/public/presentations/<slug>/slides/slide-NN.svg`); slug = the talk's id in
  data/conference_outputs.yaml without `talk-`. pdftocairo aborts in cairo's clean-up on 4 pages of the prokaryotic
  genetic circuits talk after writing a complete file (exit 134); a page counts when its SVG parses as XML (checked
  against the PDF rendering: same difference as on pages that convert cleanly), otherwise mutool converts it (not
  needed today).
- Size (user: "Shrink oversized photos"): as converted 123 MB; 23 embedded photos larger than 2400 px or 400 KB are
  re-encoded to ≤ 2400 px (JPEG q88, PNG when transparent) → 84 MB of slides, largest 3.0 MB (was 23 MB, which librsvg
  could not open); text and vectors untouched; at 4000 px the result matches the PDF rendering (1.85 % of pixels > 24/255).
- Decks: `talks/<slug>/index.qmd` generated by `talks/build_decks.py` (GENERATED marker; hand-written decks are left
  alone), one `##` slide per page: heading = the page's largest-type line (visually hidden), the slide as an `<img>`
  with `data-src` (reveal.js lazy loading) and alt "Slide i of n: <heading>", the page text as a visually hidden text
  alternative; `<noscript>` lists every slide as a link. No title slide (the PDFs have their own). Quarto writes
  reveal.js (5.4 MB) per deck; the copies are identical (checked by hash) and are published once at
  `/presentations/_libs/`.
- /presentations/: a talk's title links to its deck when one exists (else to the PDF); "PDF ↓" stays until P5.3. A talk
  needs a PDF or a deck. The 14 deck URLs are required in migration/urls/added.txt.
- Future talks: `talks/new_talk.py <slug> "<title>"` copies `talks/_template/index.qmd` (clean theme, math off); how-to
  in `talks/README.md`.
- Build hygiene: the privacy scan skips only its generic "file URL" pattern under `presentations/_libs/` (reveal.js's
  speaker-notes plugin compares the origin with 'file://'); `site/tsconfig.json` excludes `public/` from `astro check`
  (vendored JS gave 227 hints).

## D-64 CV page: no "Research profile" or "Selected outputs"; row kind labels filter — user request (2026-11-25)
- User: "In Cv section, clicking on colored section markers doesn't work. Remove the section Research profile & Selected
  Outputs from CV section as it is mentioned in their own sections etc somewhere." and, asked about the PDF: "Web page
  only".
- /portfolio/ no longer shows "Research profile" or "Selected outputs" (with its "See Publications & Outputs …" line);
  the CV PDF (site/scripts/cv_pdf.py, D-62) keeps both. `data/cv.yaml` `selected_outputs` and the profile paragraph in
  sections/portfolio.md stay (the PDF reads them). Removed as unused: components/cv/SelectedOutputs.astro and
  `researchProfile()` in src/lib/cv.ts.
- The filter chips worked (checked in the built site and the dev server: "Research" → 6 research rows, no script
  errors); the coloured kind label on each row ("Research", "Award", …) looked clickable but was text. With JS it is now
  a button that filters like its chip, and shows all entries again when its kind is already active; without JS it
  stays text.

## D-65 Research section removed (/research/ and both write-ups), redirected — user decision (2026-11-25)
- User: "Remove Research section page from the website, everything is there in other pages. All related files which
  helped that section as well." Asked about the scope: "List + both write-ups".
- Removed: the /research/ list (src/pages/research/index.astro), the write-ups /research/phoskintime/ and
  /research/tirzepatide-pbpk/ (src/pages/research/[id].astro, src/content/research/), the section intro
  (sections/research.md), the `research` collection, and the components only they used (RelatedWriting,
  ResearchWorkflow). Their text stays in git history. Kept: ProjectResources (output pages), PresentedAt (talks, posters).
- Redirects (hard rule 1): /research/ and /research/page/1/ → /projects/; /research/phoskintime/ →
  /projects/#phoskintime; /research/tirzepatide-pbpk/ → /projects/#tirzepatide-pbpk (the project cards).
  /research/index.xml (Hugo feed URL; a feed cannot be redirected) stays as an empty feed titled "Research dossiers".
- Links that pointed to the write-ups now go elsewhere: project cards drop "Research dossier"; output pages' "Related
  project" → the project card; the home "Latest" feed → the project card for outputs without their own page; the
  software map, /software/index/ rows, the quick search and tools.json no longer use detail_url (map click target:
  docs > repo > DOI, the spec's fallback order).
- data/projects.yaml keeps `detail_url` for Hugo until cutover (data stays Hugo-compatible). Integrity R22 now requires
  each detail_url to have a redirect in src/redirects.json (validation case missing-detail-page still fails the build).

## D-66 Container images from GitHub's package registry on /software/index/ — user decision (2026-11-25)
- User: "Use the container images from Github package registry to display as a similar icons and download count if
  available for software/index/ for which containers exist." Asked about counts: "Icon + link, no count" — GitHub's
  REST API returns no download count for container packages (fields: name, visibility, repository, version_count,
  dates); only the package web page shows one.
- `site/scripts/fetch_ghcr_snapshot.py` (token as in fetch_github_snapshot.py; needs read:packages) lists the public
  container packages and keeps those linked to a public repository that is the `repo` of a public project in
  data/projects.yaml (protected names skipped) → `site/src/data/ghcr-snapshot.json` (committed; no numbers). Today: 5
  (bio-sea-pearl, cetsax, cna-resistdynamics, codonanalyzer → nf-codonanalyzer, pynetworkin). Kept separate from
  github-snapshot.json so a refresh does not change the map's numbers.
- /software/index/ rows of those projects: a container icon (like the other resource icons) linking to the package page,
  and a `docker pull ghcr.io/bibymaths/<name>` line with the same copy button as `pip install`. integrity.ts fails the
  build if a package names an unknown or private project.

## D-67 P5.3 talk and poster PDFs replaced — user decisions per URL group (2026-11-25)
- Constraint shown to the user: GitHub Pages cannot redirect a `.pdf` URL (a meta-refresh page is HTML; an HTML file
  named `….pdf` is served as a broken PDF). Options per group, in the order the question showed them: 1 one-page stub
  PDF (recommended), 2 drop (URL gives 404), 3 keep the original PDFs — so "2nd option" below means drop. The facts per URL
  (size, pages, where Hugo linked it, its replacement) were listed first: each was linked only from /presentations/ or
  /posters/.
- 14 talk PDFs (/presentations/<name>.pdf): user "2nd option & each presentation talk opens in another window of the
  browser" → **dropped** (approved drops, migration/urls/approved-drops.txt, D-67); the SVG decks replace them
  (P5.2). /presentations/: the title opens the deck in a new window (target _blank, "(slides, open in a new window)" for
  screen readers); no "PDF ↓". sync_static.py no longer copies them; a talk must have a deck (build error otherwise).
  data/conference_outputs.yaml keeps `file` (Hugo, rule R26) until cutover; talks/build_decks.py keeps the committed
  slides when the PDF is gone.
- 3 poster PDFs (/images/posters/*.pdf): user "One-page stub PDF" → each poster is one SVG at /posters/<id>.svg
  (site/scripts/poster_svgs.py: the decks' converter and photo limit; 1.0, 1.0 and 5.0 MB), shown via "Poster" (opens in a
  new tab) and the frame; the old URL serves a 1.3 KB A4 PDF with the title, "This poster is now on the website, as an
  image you can zoom:" and a link to https://bibymaths.github.io/posters/#<id> (clickable URI annotation). The frame
  thumbnails stay the committed PNGs (D-31).
- 3 report PDFs (/files/*_IFA_2023.pdf): user "Keep the PDFs" → unchanged.
- The originals stay in git history (no rewrite; D-U2). At cutover they are removed from Hugo's static/ instead of moved
  (CUTOVER.md step 2), and rule R26 / validation case conference-output-missing-file (talk `file` must exist) is changed
  then to accept a deck, since the talk PDFs will not exist.

## D-68 Text alternatives for image-only talk slides — user approval (2026-11-25)
- Phase gate 5 failed on P5.2's "each slide needs a text alternative": 27 of 443 slides come from PDF pages with no text
  layer and had only "Slide N of M". User: "draft the 27 slide descriptions", then "approved, commit".
- talks/slide-text.yaml holds the 27 descriptions (deck slug → slide number → text), each describing only what the slide
  shows (chart type, variables, printed labels and numbers). talks/build_decks.py uses an entry as the slide's heading and
  alt text when pdftotext finds no title (and refuses an entry for a slide that has text); `--check` fails while any slide
  has only "Slide N of M". talks/README.md says so.

## D-69 P6.3 remaining content questions — user decisions (2026-11-26)
- D-U24 draft labels: "Approve all as they are". The labels listed under D-U24 stay as worded. Noted when asking:
  /projects/ H1 is now "Research" (the "Two deep dives" draft went with the Research section, D-65), and the
  /conferences/ empty-state line is in the code but not shown while upcoming meetings exist.
- D-U37 map dates: "Use the CV start dates". data/projects.yaml gets the optional field `started` (additive; Hugo
  builds with it): phoskintime "2024-05" (Master's thesis, May 2024 – Apr 2025 in data/cv.yaml) and tirzepatide-pbpk
  "2025-01" (research internship, Jan–Mar 2025). The map now uses dateSource "started" for both.
- D-U38 gallery photos: "Keep the originals". No change.

## D-70 Cutover step 8: migration scaffolding removed — user decisions (2026-11-26)
- Removed as CUTOVER.md step 8 says: `migration/` (tools, URL inventories, templates, cutover checklist),
  `docs/migration/` and `MIGRATION-KIT.md`, and the `parity` script in package.json. Their history stays in git
  (PROGRESS.md held the full session log and every gate result; last version at the step-8 parent commit).
- User: "Move the 3 specs to docs/" — CONTENT-MODEL.md (read by /add-project), SOFTWARE-MAP-SPEC.md (software-map
  skill) and ZOTERO-SPEC.md (scripts/fetch_zotero_snapshot.py, data/zotero.yaml) moved to docs/ and their references
  updated, because tools that stay use them. PLAN, PROGRESS, PAGE-DESIGNS, HEAD-PARITY and URL-PARITY are deleted.
- User: "Remove it" — the content-porting skill (it only worked with the deleted migration tools) is removed, although
  CUTOVER.md listed it as kept; CLAUDE.md no longer names it.
- Left on disk, untracked and still gitignored: migration/baseline/ (192 MB Hugo build used for parity checks) and
  docs/migration/CV-CONTEXT.md (private CV source, never committed, D-40). The user may delete them.
- Cutover summary (P7.1–P7.8): main had no new commits; static files, gallery and blog media moved into public/
  (talk and poster PDFs removed per D-67); Hugo, the /signal source and the Hugo workflow removed; the Astro site moved
  from site/ to the repository root; deploy and snapshot workflows installed (plus the CV_FORBIDDEN secret on the build
  and a weekly Zotero step); README, CLAUDE.md and the Claude Code configuration replaced. Final verification before
  this step: npm ci, build (0/0/0, privacy scan clean), parity 0 missing, 77 tests OK, privacy-auditor CLEAN, preview
  spot checks all pass.

## D-71 Scheduled workflows run once a month — user decision (2026-11-26)
- User: "Make sure the github workflow only runs once a month."
- `.github/workflows/github-snapshot.yml` (GitHub and Zotero snapshots): cron `17 3 1 * *`, the 1st of each month
  (was weekly, Mondays). `.github/workflows/deploy.yml`: its own weekly schedule (Sundays, D-30) removed; it still runs
  after the snapshot workflow succeeds, so the site and the distribution statistics refresh once a month, and on every
  push to `main` (needed to publish changes) and by hand. Dependabot was already monthly.
- tests/test_metrics_workflow.py asserts this; README.md and CLAUDE.md say monthly.

## D-72 Pre-merge fixes — user requests (2026-11-26)
The user's list before merging PR #4, with the answers to the follow-up questions:
1. CV chips (All, Education, …): "Scroll to that section": a chip filters as before and scrolls the first entry of its
   kind to the top (smooth unless reduced motion); the row kind labels do the same through their chip.
2. "Remove /projects/": the page, its section entry and its components (ProjectCatalog, ProjectCard, ResearchFilter)
   are removed and the "Research" menu item goes. User: redirect to "/software/index/", which has the same project
   rows and #anchors. src/pages/projects/index.astro is now a redirect page that keeps the #anchor (Astro's
   redirects.json pages drop it), so /projects/#phoskintime lands on that row; /projects/page/1/, /research/ and the two
   research write-ups now redirect to /software/index/(#…) directly. Links built in code (latest feed, publication pages)
   and the three links in the about text point to /software/index/#…; integrity.ts checks both link forms.
   /projects/earlier-work/ and the /projects/index.xml feed keep their URLs (not asked to remove).
3. /publications/: the "Research record" block is removed; the line under "References" is the page description up to
   "…and conference outputs" (the full description stays the meta description).
4. /presentations/: the intro line under "Gallery" is removed (it also said the talks were PDFs, no longer true).
5. /about/ Collaboration: kept up to "If those questions overlap with your work,", then "please reach out to me."
   (the user's wording; the email, LinkedIn and GitHub links after it are removed).
6. /about/: "What I read" (the research-areas chart) moved above the body text.
7. /portfolio/: profile links in one line under the intro sentence; the portrait spans the intro's height down to that
   line; "Technical competencies" removed from the page (scripts/cv_pdf.py still reads it for the PDF) and replaced by
   a "Locations" dotted map. User: "svg-dotted-map like Magic UI", after checking its license; places "Berlin, Germany,
   Solan, India, Hyderabad, India". See D-73.
8. Uiverse button nathAd17/heavy-warthog-57 (MIT, Copyright (c) 2023 Uiverse.io; github.com/uiverse-io/galaxy) as
   src/components/ui/ExploreLink.astro, its Tailwind classes rewritten as plain CSS with the site's colour tokens: "Open
   the full index" (/software/), "All publications & outputs" (home) and "Back" (/software/index/, mirrored arrow).
9. Search in `npm run dev`: the Pagefind index exists only in dist/ after a build, which the dev server did not serve.
   astro.config.mjs (devPagefind) now serves /pagefind/ from dist/pagefind/ in dev, and `predev`
   (scripts/dev_search.mjs) indexes dist/ if it is built but not indexed, or says to run `npm run build` once.

## D-73 Dependency svg-dotted-map for the CV map — user decision (2026-11-26)
- Magic UI's DottedMap (magicui.design, MIT) depends on svg-dotted-map. Its npm metadata declares no license, so it was
  checked first: the repository github.com/thejessewinton/svg-dotted-map has an MIT LICENSE ("Copyright (c) 2025 Jesse
  Winton"; the project is now called piri on its main branch), and the installed package ships the same MIT LICENSE.
  No dependencies of its own. Installed with npm; package-lock.json resolves it to 2.0.1.
- src/components/cv/DottedMap.svelte ports Magic UI's component (stagger, two SMIL pulse rings) and renders at build
  time only, so no JavaScript reaches the browser. Differences: the land dots are one <path> of round-capped zero-length
  segments (about a quarter of the HTML of one <circle> per dot); every number in the SVG is a whole number (geometry
  drawn at 10×, times in ms) because the CV privacy scan rejects short decimal strings on /portfolio/ and decimal
  coordinates contained them by chance; mapSamples 4000 at 96 × 48 (5000–6000 skip every 8th–9th dot in a row).
- Places: src/lib/cv.ts (city-centre coordinates); each institution named in the caption must occur in an `org` of
  data/cv.yaml, or the build fails.

## D-74 Second round of pre-merge changes — user requests (2026-11-26)
- License (user: "Code MIT + content CC BY-NC 4.0"): code stays MIT (LICENSE); content is CC BY-NC 4.0, set out in
  LICENSE-CONTENT.md (which folders it covers; third-party material keeps its own license) with a link to the official
  legal code. Footer: "Content CC BY-NC 4.0 · Code MIT", both linked. README has a License section.
- /about/: no portrait, greeting or link list; full width. The H1 is "About" (the headline "I make biological dynamics
  computationally tractable" removed); "What I read" first, then the text, with more space after the chart caption.
  The text starts at "A model is most useful…"; the paragraph after it ("My longer-term direction…") and the two before
  it are removed; "Beyond research, I supported open scientific exchange in India through BioBaes…" (user: in the
  past, in India); "Collaboration" becomes "Open to opportunities" (PhD positions, research contracts with universities
  and research institutes), keeping the user's interests and closing sentence. The BioBaes and opportunities sentences
  are new wording for the user to review. Note: data/cv.yaml still dates BioBaes "2020–present"; not changed.
- Research-areas chart: the "Table view" button moved below the plot, on the left, just before the caption.
- Home "Latest": upcoming conferences (data/conferences.yaml, section "upcoming") are included automatically as
  "Event", dated by their start date and linking to /conferences/#<id>. A "New" tag shows for 30 days after an item was
  added: posts by their date, data entries by the first git commit that added their id (no hand-kept date). The tag
  has a fuse that burns down over the month, its glow fading with it; computed in the browser (calendar days in the
  visitor's time zone), so it is right on any day; hidden without JavaScript.
- /publications/: on wide screens the DOI link sits on the line below the kind, both on the right.
- /portfolio/: the CV download is a link with a download icon at the end of the profile line; the "Updated …" line is
  gone; the URL stays (/files/Abhinav_Mishra_CV_03_04_2026.pdf) and the browser saves the file as
  Abhinav_Mishra_CV_<DD_MM_YYYY of SITE.cvUpdated>.pdf.

## D-75 Colour themes to test — user request (2026-11-26)
- User: "Explore some color themes … open source so I can test a few"; chose Catppuccin, Nord, Rosé Pine and Solarized.
- src/styles/palettes.css: for each, a light and a dark variant of the core tokens (bg, surface, text, muted, border,
  accent, accent-contrast, focus), with hex values copied from each project's official source (Catppuccin palette.json;
  Nord src/nord.css; Rosé Pine source/index.ts; Solarized README; all MIT). Within each palette, colours meeting WCAG AA
  (4.5:1) on its backgrounds were preferred; where none exists the official colour is kept and the picker says "below
  AA" (Nord light accent 3.3; Rosé Pine Dawn muted 4.0; Solarized accents 3.0/3.5 and muted 4.4/4.1). Chart, status and
  kind colours keep the site's values.
- A "Colours" picker in the footer sets <html data-palette> and remembers the choice (localStorage, applied before
  first paint). Temporary: once the user picks a theme, its values replace the defaults in tokens.css and the picker
  and palettes.css go.

## D-76 Machine-readable outputs and conference QR codes — user request (2026-11-26)
- QR code on each conference card (ConferencePass) from `conference_url`, generated at build time as inline SVG with
  qrcode 1.5.4 (npm, MIT; user approved), always dark on white; a small type declaration (src/types/qrcode.d.ts)
  instead of an @types package. Verified: the SVG in the page equals the encoding of the stored URL.
- Generated at build time from the collections (src/lib/machine.ts, src/lib/llms.ts; no data kept by hand; no
  existing URL or data file changed): /api/index.json and /api/{publications,software,talks,conferences,posts,cv}.json
  ({generated, count, items}, absolute URLs); /feeds/activity.xml (Atom; posts, news = conference participation per the
  user, publications; newest first, max 50); /calendar.ics (RFC 5545, all-day, UID <id>@bibymaths.github.io;
  conferences and the talks/posters linked to them; undated talks are not events); /bibtex.bib (citekeys
  firstauthorYEARfirstword); /llms.txt and /llms-full.txt. Head: rel=alternate for the Atom feed, the JSON index and
  llms.txt; footer: "Feeds & data" with the five outputs.
- Dates: "updated"/"added" for data entries is the first git commit of the entry (src/lib/added.ts, shared with the
  home feed); news falls back to the conference start date; nothing undated is given a date.
- Privacy: private projects are left out entirely; repository links only for public, non-protected repositories; no
  DOI for a private project's output; conference notes and travel fields are not output. scripts/check_public_build.py
  now scans .ics and .bib, and checks the CV forbidden strings in api/cv.json, llms.txt and llms-full.txt too.
- Tests on every build (postbuild): scripts/check_machine_outputs.py (Atom via xml.etree; ICS via icalendar 7.3.2;
  BibTeX via bibtexparser 2.1.0, both user-approved and in scripts/requirements.txt; JSON counts; llms.txt sections;
  every absolute site URL resolves in dist/, fragments to ids, except the projects' own documentation sites, which
  share the domain but are published from each project's repository).
- Content types are set by the endpoints (dev and preview); GitHub Pages serves files by extension, so .xml is served
  as application/xml and .bib with a generic type there.

## D-77 Six colour themes to test — user request (2026-11-26)
- Replaces the four of D-75. The user's color-hex.com palettes 389 (Cappuccino), 4666 (Teal), 47836 (saythename),
  240 (muted), 814 (ravenclaw), 13735 (pastel); the site refuses automated access, so the user pasted the hex codes.
- Five colours are not a theme: each light and dark variant is generated from them (src/styles/palettes.css header),
  tinting or shading a palette colour only as far as needed for WCAG AA (text ≥ 7:1 light / 11:1 dark, muted and links
  ≥ 4.5:1, focus ≥ 3:1); every variant passes. Accent = the palette's signature colour, chosen by hand.

## D-78 Home hero: name and links only — user request (2026-11-26)
- User: remove the "Computational Systems Biologist" line and the line after the name from the home page. The hero is
  now the name and the row of links (GitHub, LinkedIn, Email, CV), then "Latest".

## D-79 Teal is the site's colour scheme — user decision (2026-11-26)
- User: "Teal" (asked for a recommendation between Teal and Ravenclaw; recommended Teal for calm, readable, scientific
  feel in both modes). The Teal light and dark values of D-77 are now the core colour tokens in src/styles/tokens.css
  (light, explicit dark and system dark). The test themes (src/styles/palettes.css), the footer "Colours" picker and the
  palette script in the head are removed. Chart, status, line and kind colours are unchanged and still meet their
  contrast thresholds on the Teal backgrounds (map ≥ 3:1, lines and areas ≥ 4.5:1, kinds ≥ 5.5:1; checked).

## D-80 Header search opens a dialog — user request (2026-11-26)
- User: the search bar should not open another page but a popup like the software index or "Table view" dialog,
  listing results on Enter without changing the URL. src/components/ui/SiteSearchDialog.astro (in BaseLayout): Enter in
  the header box opens a modal <dialog> with the Pagefind UI (loaded on first use), searching for what was typed;
  typing in it refines the results; Esc, the close button or a backdrop click closes it and returns focus to the header
  box. Without JavaScript, or without a Pagefind index, the form still goes to /search/?q=… (URL kept).
- Then (user: "Only keep the magnifier, remove the 'Search'"): the header search box is replaced by a round magnifier
  button like the home button; it opens the dialog with its search box focused (results as you type). Without
  JavaScript or a Pagefind index it is a link to /search/.

## D-81 Build provenance instead of a release per deploy — user decision (2026-11-26)
- Asked whether each deployment should make a release for data provenance: no. Every deploy builds one commit on
  `main`, which already identifies the exact site and data; a release per deploy (every push and monthly) would be
  mostly empty. If a citable archive is wanted, make occasional manual releases (e.g. when publications or the CV
  change) and archive them with Zenodo's GitHub integration.
- User: "Yes" to stamping each build. src/lib/provenance.ts: repository, commit (GITHUB_SHA in Actions, else
  `git rev-parse HEAD`) and its URL, uncommitted_changes (ignoring data/metrics.json and generated/, refreshed by the
  deploy), built_at, and the generated_at of the GitHub, Zotero, container-image and download-statistics snapshots.
  Published as "source" in /api/index.json and a "Source" section in /llms.txt; scripts/check_machine_outputs.py
  requires a full commit id and build time in index.json.

## D-82 Branch protection for main — user decision (2026-11-26)
- User: "Add main branch protection rules"; chose "PRs + checks, admin may bypass". Applied with the GitHub API
  (classic branch protection on main): pull request required before merging (0 approvals: a sole maintainer cannot
  approve their own PR); required status check "Build and check", branch up to date before merging; review
  conversations must be resolved; force pushes and deletion blocked (as before); not enforced for admins, so the
  owner can still push directly in an emergency.
- New .github/workflows/ci.yml (job "Build and check", on pull requests into main): tests, npm ci, the full build with
  the CV_FORBIDDEN secret (cards, astro check, Pagefind, privacy scan, output checks), Gitleaks, internal link check
  (offline). It never deploys and does not collect fresh statistics; external links stay with the deploy.
- Then (user: imported the ruleset JSON, then "Yes" and "1."): the repository ruleset "main protection" (id 28119615)
  holds the rules (deletion and force pushes blocked; pull request with 0 approvals and resolved conversations;
  "Build and check" required, branch up to date); the classic branch protection was deleted so the rules live in one
  place. Bypass: the admin role (id 5, confirmed "admin") and deploy keys. The monthly snapshot workflow pushes to
  main; the GitHub Actions app cannot be a bypass actor in a personal repository (API: "must be part of the ruleset
  source or owner organization"), so it pushes with a write-enabled deploy key (secret SNAPSHOT_DEPLOY_KEY; the key
  was generated in memory, stored only as the secret and deleted locally), its token is read-only, and its commit
  carries [skip ci] so the deploy runs once (after the workflow), not twice.

## D-83 Deploy link check: skip DOIs and the site's own pages — fix after the first deploy (2026-11-26)
- The first deploy after merging PR #4 (run 45723123163) failed at "Check links" (the build passed; nothing was
  published, so GitHub Pages kept the Hugo site). 143 errors, none a broken link of the new site: 135 doi.org links
  in the Zotero data on /about/ (133 × 403, 2 × 503: publishers block link checkers) and 8 × 404 for
  https://bibymaths.github.io/software/index/(#…), the absolute targets of the /projects/ and /research/ redirects,
  fetched from the live site, which is still the Hugo build. Cause: at cutover the Hugo-era --remap list was dropped
  on the assumption that links are checked against dist/; absolute links to the site's own domain are not.
- User: "Yes, go ahead". .lychee.toml excludes ^https://doi.org/ and the site's own pages by top-level section (the
  root, and about, api, blog, … software, tags: the top-level names in dist/). The offline internal-link check
  (ci.yml) and scripts/check_machine_outputs.py check those against dist/. The projects' documentation sites on the
  same domain are not in the list and stay checked (13 of 14; SequenceMSAligner was already excluded). Checked: all 33
  absolute own-site URLs in dist/ are excluded, the doc sites are not, other hosts are untouched. A new top-level
  section of the site must be added to the list.

## D-84 Timestamps to the second — fix after the second deploy (2026-11-26)
- The deploy after #5 (run 45724411196) failed in the build: the privacy scan found CV forbidden string #9 (a short
  decimal string, see D-73) in llms.txt. The cause was the build time in the provenance stamp (D-81), written with
  milliseconds (e.g. "…:12.345Z"): whether a build time contains a forbidden decimal is chance, so local builds and
  the PR check passed while the deploy's did not. api/cv.json ("generated") had the same weakness. Nothing was
  published; GitHub Pages kept the Hugo site.
- Fix: the build time, the JSON "generated" fields and the Atom fallback "updated" are written to the second
  (isoNow in src/lib/machine.ts), so they hold no decimal point. scripts/check_machine_outputs.py now fails the build
  if any machine-readable output has a sub-second timestamp, so the failure cannot come back by chance.

## D-85 Content consistency with the CV (user, 2026-12-03)

- /portfolio/: dates in the unrendered section body now match data/cv.yaml; one "Languages: English, Hindi" line
  (pages front-matter `languages`), also in /api/cv.json and /llms-full.txt.
- /software/: tools without a research tag were counted and in llms.txt but had no map stop. Tags proposed by Claude and
  accepted by the user: noisecov Optimization (maximum-likelihood estimation), liver-prediction and perl-snippets
  Workflow (analysis scripts). Supersedes the untagged noisecov of D-48.
- /presentations/, the poster strip and /api/talks.json are ordered by year, newest first.
- CETSAxNADPH renamed CETSAx (slug and anchor `cetsax` unchanged). Liver Prediction summary now the CV's project text.
- Blog front-matter `archive: true`: behind an "Archive" button at the bottom of /blog/, left out of the home "Latest"
  feed, the RSS feeds and /feeds/activity.xml; URL, term feeds' URLs, search and posts.json (marked) stay. Applied to
  indian-struggle only.
- The three reports show "Focus Area, FU Berlin, 2023". PhosKinTime publication entry: left unchanged (user).
- Conference outputs: optional `event`, `location`, `year`, shown on /presentations/, from the user only.
- Talks "Castor Oil" and "Sugarcane" removed (user): data entries, deck sources and published decks
  deleted (in git history); their deck URLs redirect to /presentations/.

## D-86 Monthly deploy is started by dispatch — fix (2026-12-03)

- Run 46570070913 (2026-12-01) built, then failed: gitleaks-action does not support the `workflow_run` event.
- The snapshot workflow now starts deploy.yml with `gh workflow run` (`actions: write`) as its last step; the
  `workflow_run` trigger is removed. Replaces that part of D-71; the schedule stays monthly.
- A dispatched run scans the whole history: 10 findings, all one public demo key from the Blowfish example site
  (history only). Their fingerprints are in `.gitleaksignore`.

## D-87 Gitleaks gets the workflow token; shorter README (2026-12-03)

- The deploy after #7 (run 47005633840) failed at Gitleaks: deploy.yml passed no GITHUB_TOKEN, so the action's owner
  lookup was anonymous, hit the rate limit and demanded a licence. The token is now passed, as in ci.yml.
- README shortened (user: the repository is public).

## D-88 Releases, new projects, CBC 3.0 attended, poster viewer (user, 2026-12-17)

- Software: noisecov and neuralopt are Released; KinOpt and TFOpt have their releases; added TFOpt, ChronosPTM and
  PhosKinTime Models (the last two "Research Prototype", as ChronosPTM's README says). Concept DOIs, so links follow
  new releases. The /publications/ PhosKinTime entry is unchanged.
- CBC 3.0 is "Attended"; the "Poster PDF after the conference" note is removed.
- Poster SVG links open in a fit-to-screen dialog (FitViewer.astro); without JavaScript they open the file.
- `incoming/` (git-ignored) is where the user puts PDFs and photos for conversion.
- CBC 3.0 poster (user): SVG, three certificates (public/certificates/cbc-2026/), "Best Poster Award" (`award` on the
  conference output), home "Latest" entry, photo page /conferences/cbc-2026/ (photos in src/assets/conferences/,
  metadata stripped, delegate badges blurred). The user asked for the early-morning New Delhi street photo.
- Best Poster Award added to the CV awards (data/cv.yaml); the CV PDF is not re-rendered yet.
- /publications/ PhosKinTime entry: v0.7.0, 2026, version DOI, with citation and BibTeX (user).
- CV page and CV PDF agree (user): both list every output, public project, conference, poster, talk and the
  languages from data/ (replaces the hidden "Selected outputs"); private projects are left out. The build fails when the
  PDF is stale or the page lacks a record (cv_pdf.py --check --site-dir; data/cv_pdf.sha256). CI needs poppler-utils.
  "Research profile" and "Technical competencies" are still only in the PDF (D-64).

## D-89 Site check fixes (user, 2026-12-17)

- SequenceMSAligner removed from data/projects.yaml until its documentation is published (restore from git history).
- PyPI, docs and DOI links added where confirmed; CNA-ResistDynamics is "Released".
- BioBaes page: co-founded with Pawan Verma, no longer active; "revive in 2025" and the dead Slack invite removed.
- "Publications" holds only peer-reviewed papers and preprints; theses, software and models are listed apart
  (/publications/, CV page and CV PDF).

## D-90 css-what security update through npm overrides (user, 2026-12-17)

- Dependabot: 3 moderate alerts for css-what < 8.1.0 (astro → svgo 4.1.0, no fixed svgo release yet).
  `overrides.svgo`: css-what ^8.1.0 and css-select ^7.0.0 (the version that accepts it). SVGO output on test input is
  unchanged. Remove the override once svgo requires these itself.

## D-91 Link check: skip ashoka.edu.in (2026-12-17)

- The deploy after #9 (run 50059275417) failed on one link: ashoka.edu.in answered 403 to the runner (200 locally).
  The host is excluded in .lychee.toml, like the other sites that block automated requests.

## D-92 External links no longer block the deploy (user, 2026-12-17)

- Two deploys in one day failed on other sites (ashoka.edu.in 403, zenodo.org 500; runs 50059275417, 50061195344).
- deploy.yml and ci.yml check internal links offline (blocking). External links moved to links.yml: monthly and by
  hand, never deploys; a failed run is the notice. Replaces the link check of D-82/D-83 in the deploy.

## D-93 Software index: new releases and a crates.io field (user, 2026-12-21)

- Added ptmcurve (Rust crate, v0.3.0 on crates.io; no DOI), ptmweave, phoskintime-ude and jumpax (all v0.1.0, concept
  DOIs from their CITATION.cff); phoskintime-models gained its PyPI name and DOI.
- New optional project field `crate` (crates.io name): link on the software page, `cargo add` line, project resources, CV page
  and CV PDF. No dependency added.
- /publications/ PhosKinTime entry moved to v0.7.1 (version DOI 10.5281/zenodo.25401056, from the Zenodo record and
  CITATION.cff); the other entries are unchanged (acthermal-tumor is still v0.4.0).
- /publications/ software list (user, 2026-12-21): every public project with a Zenodo DOI, at its latest Zenodo version
  (title, version, version DOI from the Zenodo record): CNA-ResistDynamics, CETSAx, nf-illumina2lineage,
  nf-codonanalyzer, pynetphorest, pynetworkin, Bio Sea Pearl, KinOpt, curvefit-stats, NeuralOpt, noisecov,
  phoskintime-models, ptmweave, phoskintime-ude, jumpax. TFOpt was added next, with its co-author Philomina Lillie Normann (user confirmed the collaboration).
  Left out: nf-grmap (the Zenodo title is an automatic "bibymaths/grmap: v0.2") and SequenceMSAligner
  (removed until its documentation is published).
