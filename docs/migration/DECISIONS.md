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

## D-03 Dependency versions — to be filled at P0.3
| Package | Purpose | Resolved version (from package-lock.json) |
|---|---|---|
| astro | framework | |
| @astrojs/svelte, svelte | islands | |
| @astrojs/mdx | components in Markdown | |
| @astrojs/sitemap | sitemap | |
| @astrojs/rss | feeds | |
| @astrojs/check, typescript | type checking | |
| yaml | YAML parser for data/ collections | |
| svelteplot | software map (primary) | |
| @observablehq/plot | software map (reference/fallback) | |
| pagefind | search index | |
Node LTS major (site/.nvmrc): ___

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
