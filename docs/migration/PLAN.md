# Migration plan: Hugo + PaperMod → Astro + Svelte islands

Goal: rebuild bibymaths.github.io so that it is easy to maintain for one person, modern, readable,
and easy to add content to. It keeps every URL, every fact and the existing privacy guarantees,
and it adds a Quine-style research-software map.

Read `CLAUDE.md` for the hard rules. Task IDs (`P<phase>.<n>`) are mirrored as checkboxes in
`PROGRESS.md`. `USER` marks a task only the user can complete (approval, push, decision).

---

## Phase 0 — Groundwork

### P0.1 Branch and baseline record
- Confirm branch `astro-migration` exists and is checked out (`USER` creates it if absent:
  `git switch -c astro-migration`). Record the base commit SHA of `main` in PROGRESS.md.
- Append to the root `.gitignore` (allowed: it is not a Hugo-only path):
  ```
  # Astro migration
  /migration/baseline/
  /site/node_modules/
  /site/dist/
  /site/.astro/
  /site/public/files/
  /site/public/images/
  /site/public/presentations/
  ```
- **Accept:** branch shown by `git branch --show-current`; `.gitignore` updated; SHA logged.

### P0.2 Hugo baseline build and URL inventory
- `git submodule update --init --recursive` (PaperMod; Blowfish under `signal/` is vendored).
- Build exactly as CI does, into the ignored baseline folder:
  ```bash
  hugo --gc --minify --buildFuture --baseURL "https://bibymaths.github.io/" --destination migration/baseline
  hugo --source signal --gc --minify --buildFuture --baseURL "https://bibymaths.github.io/signal/" --destination ../migration/baseline/signal
  ```
  (Hugo extended 0.146.0 is what CI uses; record the local `hugo version` in PROGRESS.md.
  If the local version differs and output differs, say so.)
- `python3 migration/tools/url_parity.py inventory migration/baseline migration/urls/hugo.txt`
- Commit `migration/urls/hugo.txt` (the baseline HTML stays ignored).
- **Accept:** `hugo.txt` exists, is sorted, lists HTML pages, feeds, sitemap and static files;
  the count of each kind is logged in PROGRESS.md.

### P0.3 Scaffold Astro in `site/`
- Check `node --version` is an active LTS release. If not, ask the user to install one.
  Write the major version to `site/.nvmrc`.
- Create the project with the official CLI. Check its `--help` first, because flags change
  between versions: a minimal template, TypeScript strict, no git init, into `site/`.
- Add integrations with `npx astro add svelte mdx sitemap` (from `site/`).
- Install: `yaml`, `@observablehq/plot`, `svelteplot`, `@astrojs/rss`; dev: `pagefind`,
  `@astrojs/check`, `typescript`.
- Record every direct dependency with its resolved version (from `package-lock.json`) in
  DECISIONS.md D-03.
- **Accept:** `site/package-lock.json` committed; D-03 lists versions; `npm run build` passes on the
  scaffold.

### P0.4 Install the kit's site template
- Copy everything from `migration/site-template/` into `site/`, overwriting scaffold files of the
  same name (for example `astro.config.mjs`). Merge `migration/site-template/package.scripts.json`
  into the `scripts` of `site/package.json`. Do not replace the dependencies.
- `pip install --user -r site/scripts/requirements.txt` if PyYAML is missing (log it).
- Add a placeholder `site/src/pages/index.astro` using `BaseLayout` with the site title.
- **Accept:** `npm run build` passes: prebuild sync, social cards (PNG may be skipped locally if
  `rsvg-convert` is missing; say so), astro check, build, Pagefind and the privacy scan all run.

### P0.5 CI on the branch (`USER` pushes)
- `.github/workflows/astro-ci.yml` is already in the kit. The user pushes the branch, and the
  workflow must pass. This workflow never deploys.
- **Accept:** a green run URL is pasted into PROGRESS.md.

**Phase gate 0:** P0.1–P0.4 done, build green locally, P0.5 green or explicitly deferred by the user.

---

## Phase 1 — Content model and raw import

### P1.1 Data collections from `data/*.yaml`
- `site/src/content.config.ts` from the template loads `projects`, `outputs`, `conferences`,
  `conferenceOutputs` (file loader with YAML parser that rejects duplicate ids) and validates them.
  `src/lib/network.ts` validates `data/research_network.yaml`.
- Adjust enums in `src/lib/taxonomy.ts` **only** to match the values actually present in `data/`.
  Do not change `data/`.
- **Accept:** `npx astro sync` passes on the unmodified `data/`; `git diff main -- data/` is empty.

### P1.2 Validation parity with the Ruby checks
- Every rule in the "Validation parity" table in `CONTENT-MODEL.md` has a case in
  `migration/tools/validation_parity.py`, and every case fails the build with the expected message.
- **Accept:** `python3 migration/tools/validation_parity.py` reports all cases PASS (output pasted
  into the log).

### P1.3 Raw content import
- `python3 migration/tools/import_hugo_content.py --dry-run`, review the plan, then run it without
  `--dry-run`. It copies Markdown bodies **unchanged**, maps front matter (see `content-porting`) and
  writes `migration/reports/import.md` (dropped keys, page bundles, files needing MDX).
- Shortcodes stay in the text as literal text for now. They are converted in Phase 3.
- **Accept:** every `content/**/*.md` has a counterpart (count matches, listed in the report);
  `npm run build` passes; collections validate.

### P1.4 Cross-collection integrity
- `src/lib/integrity.ts` implements the cross-file rules from `CONTENT-MODEL.md` (unique slugs and
  detail URLs, detail pages exist, references resolve, files exist), throwing one error that
  lists every problem.
- **Accept:** the integrity cases in `validation_parity.py` PASS; a clean build passes.

**Phase gate 1:** `validation_parity.py` all PASS, build passes, `data/` unchanged.

---

## Phase 2 — Design system and site shell

### P2.1 Tokens, base layout, navigation
- `tokens.css`, `global.css`, `prose.css`; `BaseLayout.astro` with skip link, header with the same
  menu order as Hugo (`src/lib/nav.ts`), active state, mobile menu without JS (`<details>`), theme
  toggle, footer with copyright, Impressum link and "back to top".
- Design direction, inspired by what the user liked: calm, typographic, generous whitespace;
  monospace small-caps eyebrows and labels (like the Quine map); one accent colour; cards with
  thin borders rather than shadows; a search-first header like rubygems.org.
- **Accept:** keyboard-only navigation works; both themes pass AA contrast for text tokens
  (list the ratios); no layout shift from the theme script.

### P2.2 Head/SEO parity
- Compare `<head>` of 5 baseline pages (home, a research page, a publication, a blog post,
  `/about/`) with the new ones: title pattern, description, canonical, OG/Twitter, theme-color,
  favicons, RSS `<link>`, JSON-LD for `schema_type` pages.
- **Accept:** a table of the 5 pages × fields in the log, every field present or intentionally
  changed with a reason.

### P2.3 Home page
- Port `layouts/index.html` sections in the same order and with the same words: hero, identity
  links, research focus, guiding questions, selected work (featured projects from data), working
  approach. The CV link comes from `src/lib/site.ts`.
- **Accept:** `text_parity.py` on `/` = 1.00 for `<main>`; featured projects come from data.

### P2.4 Visual approval (`USER`)
- The user runs `npm run dev` and reviews home, nav, footer and both themes at phone and desktop
  widths. Iterate until approved. Record the approval and date.

**Phase gate 2:** P2.1–P2.4 done.

---

## Phase 3 — Pages and shortcodes

**Visual spec: `PAGE-DESIGNS.md`** (approved designs, 2026-11-25). **`DECISIONS.md` D-24 overrides it**:
home, header, footer, Impressum, fonts, colour tokens, the light/dark toggle on every page, and /projects/
stay as already built. Each page task below names its section there. One page per `/migrate-next`. The
`content-porter` agent may do the porting work, one dispatch per page.

Every page task is accepted only with all of these, each logged with the command and its result:
- **text parity:** `text_parity.py` against the Hugo baseline is 1.00, or every difference is explained
  (Hugo chrome, or a label marked *(draft label)* in PAGE-DESIGNS.md);
- **URL parity:** `npm run parity` shows the page's URLs present or redirected, including anchors used in
  data, with no new gaps;
- **no-JS check:** headless Chrome with JS disabled shows all content, and islands only enhance;
- **always:** build, astro check (0 errors / 0 warnings / 0 hints), privacy scan clean, keyboard
  walkthrough, no overflow at 360 / 768 / 1280 px.
Pages with no section in PAGE-DESIGNS.md keep their current porting.

- **P3.0** ~~Global styles from PAGE-DESIGNS.md "Global"~~ not needed (D-24: header, footer, fonts, tokens
  and toggle stay). Status-group and output-kind colour tokens (light + dark, AA) are added in the first
  task that uses them.
- **P3.H** Home `/`: keep the D-19 home and add the "Latest" feed from PAGE-DESIGNS.md "Home".
  - Up to 5 items, newest first, merged from published blog posts (date) and `outputs` (year only;
    never invent a month).
  - Row: date, kind (mono, kind colour), title, one-line description; then "All publications & outputs →".
  - Accept: the checks above. Text parity on `/` equals the D-19 home plus the Latest rows; no other change.
- **P3.1** `/projects/` catalogue and `/projects/earlier-work/`: done and kept as committed, with the theme
  anchors (D-24). The PAGE-DESIGNS "Dossier spreads" design (P3.1b) is not built.
- **P3.2** `/research/<id>/` write-ups: done; no section in PAGE-DESIGNS.md, kept as ported.
  Head: meets the P3.2 spec in `HEAD-PARITY.md`.
- **P3.3** ~~`/software/` catalogue~~ superseded by P3.3b (user, D-23).
- **P3.3b** `/software/` and `/software/index/`: PAGE-DESIGNS.md "Software" (= the P3.3b spec, unchanged).
  Methods transit map (server-rendered) + quick-search dialog (Svelte island, client:idle);
  `/software/index/` = full package index (server-rendered rows, filter island). Data comes from the
  projects collection only; no repo link for private projects; no invented numbers. Hugo's /software/
  wording moves verbatim to /software/index/. `/software/index/` is a required new URL
  (`migration/urls/added.txt`). **Accept:** build, astro check and privacy scan pass; keyboard-only and
  no-JS walkthroughs pass; the user approves the result before commit. Done: approved after review
  round 1. It follows the light/dark toggle (D-24).
- **P3.4** `/publications/` and `/publications/<id>/`: PAGE-DESIGNS.md "Publications `/publications/`:
  References".
  - Numbered list; `citation` verbatim, never generated; Text/BibTeX toggle showing only the formats
    present; "Copy citation".
  - The `/publications/<id>/` pages keep `OutputDetail` and `RelatedCommentary`.
  - Head: meets the P3.4 spec in `HEAD-PARITY.md` (D-U11: all authors);
    `python3 migration/tools/head_parity.py /publications/mishra-koenig-2025-tirzepatide/ --strict` passes.
  - Draft label: H1 "References".
- **P3.5a** `/conferences/`: PAGE-DESIGNS.md "Conferences `/conferences/`: Boarding passes". Groups:
  Upcoming, Submitted, Attended. Pass cards; no event codes; no travel fields. The empty state goes live
  today because `conferences.yaml` is empty. Draft labels: the H1 and the empty-state heading.
- **P3.5b** `/presentations/` and `/posters/`: PAGE-DESIGNS.md "Talks `/presentations/` and `/posters/`:
  Gallery".
  - Every `#talk-…` and `#poster-…` anchor from `conference_outputs.url` keeps working.
  - PDFs keep their URLs and are not re-encoded.
  - Poster thumbnails via `pdftoppm` only after the user's OK.
  - Draft label: H1 "Gallery".
- **P3.6** `/blog/` list: PAGE-DESIGNS.md "Blog `/blog/`: Lab notebook" (follows the light/dark toggle, D-24).
  - Year groups; reading time `ceil(words / 220)`; a grep-style filter field (a real search input with
    a label, island-enhanced).
  - Includes `/posts/…`. RSS feeds at the baseline paths. Tags/categories pages per D-U4.
  - Draft labels: the prompt line and the H1.
  - Head: meets the P3.6 spec in `HEAD-PARITY.md`;
    `python3 migration/tools/head_parity.py /blog/funding-collaboration-networks/ /posts/indian-struggle/ --strict` passes.
- **P3.6b** Blog post pages `/blog/<slug>/` and `/posts/<slug>/`: the "Article" layout in PAGE-DESIGNS.md
  "Blog" (contents rail, 720 px serif article, right rail, decorative progress bar with JS only).
  D-U22 decided (D-28): the PAGE-DESIGNS structure in the site's existing look; shown to the user before commit.
- **P3.7a** `/about/`: PAGE-DESIGNS.md "About `/about/`: Editorial".
  - Sticky portrait column; "Reproducibility is part of the method" stays an `<h2>`, styled as a pull
    quote.
  - No research connections on the page (D-35: the P3.10 component exists but is not rendered).
  - "Beyond research" and "Collaboration" verbatim.
- **P3.7b** `/portfolio/`: PAGE-DESIGNS.md "CV `/portfolio/`: Timeline".
  - New additive `data/cv.yaml` plus a schema, filled verbatim from `content/portfolio/_index.md`. The
    markdown stays the source until the user approves the YAML (D-U23). Waits for the user's full CV details,
    which they give after the whole website is approved (D-28).
  - `SITE.cvUpdated`; kind filter chips; timeline; then "Research profile", "Selected outputs" and
    "Technical competencies" verbatim.
- **P3.7c** `/gallery/`, `/biobaes/`: no section in PAGE-DESIGNS.md, so they keep their current porting.
  `/impressum/` is not rendered (D-21; see D-U18).
- **P3.8** `/search/`: PAGE-DESIGNS.md "Search": the Pagefind UI styled with the tokens. It indexes
  `<main>` only, excluding nav and footer. The header search box submits here (`?q=`).
- **P3.9** Social cards: `site/scripts/social_cards.py` (port of the Ruby generator) and per-page
  `image` selection. The fallback is `/images/social/site.png`.
- **P3.10** `ResearchNetwork` component (only confirmed data, with a text fallback); svelteplot graph, not rendered
  on any page (D-35).
- **P3.11** Parity sweep:
  - `npm run parity` = 0 missing (ported or redirected; drops only with user approval);
  - privacy auditor CLEAN;
  - `lychee --offline` clean;
  - a 404 page exists.
  Then create the empty file `migration/urls/parity-enforced` so CI enforces parity and internal links
  from now on. All *(draft label)* items (D-U24) are settled before cutover.

**Phase gate 3:** P3.H, P3.1, P3.2, P3.3b and P3.4–P3.11 done; auditors report PASS/CLEAN.

---

## Phase 4 — Research-software map

Spec: `SOFTWARE-MAP-SPEC.md`. Skill: `software-map`.

- **P4.1** Run `npm run snapshot`; commit `site/src/data/github-snapshot.json`; show the user the
  candidate repos (public, not curated) and the errors. The user decides additions with
  `/add-project`. Optional `started:` values for projects whose repo was created long after the
  work began are supplied by the user, never guessed.
- **P4.2** `src/lib/software.ts`: Zod-validated snapshot + projects → `SoftwarePoint[]`; integrity
  warnings for curated public projects missing from the snapshot.
- **P4.3** `SoftwareMapPlot.svelte` (reference, Observable Plot) + `SoftwareList.astro` on
  `/software/`.
- **P4.4** `SoftwareMap.svelte` with svelteplot; side-by-side comparison; user picks (D-10).
- **P4.5** Acceptance checklist in the spec, each item with evidence.
- **P4.6** (optional, `USER` decides) compact map teaser on the home page.
- **P4.7** Zotero research-areas bubble chart on `/about/` (x = year added, y = items, bubble per
  area × year), with a pinned item popover and an always-present table fallback. Data comes from a
  committed snapshot (`site/src/data/zotero-snapshot.json`, no titles/keys/URLs). Areas come from
  `area/…` tags, and untagged items get a tuned title classifier. Institutions come from Zotero or
  OpenAlex (first author). Spec, wording kept: `ZOTERO-SPEC.md`. **Start after P4.3** unless the
  user says "start now". The user approves the area labels and DRAFT lexicon. Stop after the spec's
  "VERIFY, THEN STOP" list, and commit the snapshot only after the user says "publish".
  **Accept:** every item of the spec's VERIFY list has evidence in the log, and the user's "publish".

**Phase gate 4:** P4.1–P4.5 and P4.7 done (P4.7 added to the gate by the user, 2026-11-25); spec checklist all ticked.

---

## Phase 5 — CV download, talks as slides, no PDFs (scope set by the user 2026-11-25, D-59)

User: "CV download option from the data available via RenderCV. Conversion of each slide to svg, and then embedding in
QuartoJS, and setting up adding future presentations by using https://github.com/grantmcdermott/quarto-revealjs-clean.
Essentially, complete removal of pdfs for talks, if possible. Same for Posters. HQ SVG would do their best." — "that's it
for Phase 5" (the former P5.3 docs section is dropped).

- **P5.1** CV download via RenderCV: generate the CV PDF from the site's data (`data/cv.yaml`, `data/outputs.yaml`, and the
  header facts already public on the site) with RenderCV, offered as the "Download CV (PDF)" on /portfolio/. Never add facts
  that are not in the data (rules 2–3); never publish an application-specific CV. The current
  `/files/Abhinav_Mishra_CV_03_04_2026.pdf` URL stays reachable (redirect or same path) unless the user approves otherwise;
  `SITE.cvPath`/`cvUpdated` follow the generated file. Decide with the user: built in CI or committed; theme/layout (show a
  sample first). **Accept:** the generated PDF matches cv.yaml (text check), the old CV URL still resolves, build/privacy
  clean, user approves the sample.
- **P5.2** Talks as Quarto revealjs decks: convert every slide of the existing talk PDFs (`static/presentations/*.pdf`,
  14 files) to high-quality SVG (one file per slide), embed them as full-slide images in Quarto revealjs decks built on
  https://github.com/grantmcdermott/quarto-revealjs-clean, published under /presentations/<slug>/, linked from the
  /presentations/ gallery. Set up the workflow for future talks: a template deck + a short how-to (and an `add-talk` skill
  or script) so a new talk is written in Quarto with the clean theme. Each slide needs a text alternative (slide title or
  extracted text) for accessibility. **Accept:** every slide of every talk renders as SVG in its deck (count = PDF page
  count), keyboard navigation works, no-JS fallback lists the slides, build/privacy/parity clean, user approves one deck.
- **P5.3** Remove the PDFs for talks and posters, replacing them with HQ SVG: talks via P5.2; posters (`static/images/posters/
  *.pdf`, 3 files, and the poster reports under /files/) as SVG on /posters/. Every removed PDF URL in
  `migration/urls/hugo.txt` must redirect to its new page or be an approved drop recorded in DECISIONS.md (hard rule 1;
  the user said "if possible" — confirm per URL group at task start). Large files stay in git history (D-U2/D-28: no
  history rewrite). **Accept:** `npm run parity` 0 missing, no PDF left under /presentations/ and /images/posters/ unless
  the user keeps one, SVG quality checked at 1280 px and on a phone.

New tools (ask at task start, record resolved versions in DECISIONS.md per rule 8): RenderCV (Python), Quarto CLI with the
clean revealjs extension, a PDF→SVG converter (e.g. poppler's pdftocairo).

---

## Phase 6 — Repository slimming and leftovers (prepare only; the user decides)

- **P6.1** Report the largest tracked files (`git ls-files -z | xargs -0 du -k | sort -n | tail -40`)
  grouped by folder, with options for each group (keep / Git LFS / Zenodo / GitHub Release
  assets) and the URL impact of each option. No moves.
- **P6.2** `/signal` sub-site: present the options (keep as a static archived copy, port as one Astro
  page, or retire with a redirect). The user decides (D-U1).
- **P6.3** X/Twitter link, gallery and other content questions collected in PROGRESS.md.

---

## Phase 7 — Cutover (only after the user creates `.claude/cutover-approved`)

Run `/cutover`. It follows `migration/cutover/CUTOVER.md`: move `site/` to the repo root,
remove Hugo (themes, layouts, submodules, Ruby scripts, `hugo.yaml` workflow), install the deploy and
snapshot workflows and Dependabot, update the README, and run the final verification. The user
pushes, reviews the PR and merges. Rollback = revert the merge commit (Hugo files return intact).
