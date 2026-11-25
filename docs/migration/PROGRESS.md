# Migration progress

Current phase: 5 — CV download, talks as slides, no PDFs
Base commit on main: 0355b4f20543915a9a8582a76047aebde4728362 (Merge pull request #3 from bibymaths/feat/research-software-metrics)
Hugo version used for the baseline: v0.146.0+extended (same as CI; local install is v0.149.0+extended, see P0.2 log)

Legend: `- [ ]` open, `- [x]` done. `USER` = needs the user. Log entries go at the bottom.

## Phase 0 — Groundwork
- [x] P0.1 Branch and baseline record
- [x] P0.2 Hugo baseline build and URL inventory
- [x] P0.3 Scaffold Astro in site/
- [x] P0.4 Install the kit's site template
- [x] P0.5 CI on the branch (USER pushes) — green: https://github.com/bibymaths/bibymaths.github.io/actions/runs/45520923100

## Phase 1 — Content model and raw import
- [x] P1.1 Data collections from data/*.yaml
- [x] P1.2 Validation parity with the Ruby checks (closed after P1.4 per D-U8: 30/30 PASS)
- [x] P1.3 Raw content import
- [x] P1.4 Cross-collection integrity (also restore `assertIntegrity()` in BaseLayout, deferred at P0.4, D-14)

## Phase 2 — Design system and site shell
- [x] P2.1 Tokens, base layout, navigation
- [x] P2.2 Head/SEO parity (home and /about/ now; research/publication/blog head spec carried into P3.2/P3.4/P3.6 by user decision)
- [x] P2.3 Home page
- [x] P2.4 Visual approval (USER) — approved by the user 2026-11-25 after review round 1 (D-19)

## Phase 3 — Pages and shortcodes
Visual spec: PAGE-DESIGNS.md. Every page task needs text parity, URL parity and a no-JS check.
- [x] P3.0 Global styles — not needed (D-24: header, footer, fonts, tokens, toggle stay)
- [x] P3.H Home: keep the D-19 home, add the "Latest" feed (D-24)
- [x] P3.1 /projects/ catalogue and earlier work (theme-grouped cards; earlier-work stays)
- [x] P3.1b /projects/ "Dossier spreads" — not built (D-24: committed catalogue and anchors stay)
- [x] P3.2 /research/<id>/ write-ups (no PAGE-DESIGNS section; kept)
- [x] P3.3 /software/ catalogue — superseded by P3.3b (user, D-23)
- [x] P3.3b /software/ methods transit map + quick search; /software/index/ full index (PAGE-DESIGNS "Software"; approved by the user after review round 1)
- [x] P3.4 Publications "References" + /publications/<id>/
- [x] P3.5a Conferences "Boarding passes" (built with the CBC 3.0 entry, D-27; the empty state is in the code but not live, since the data now has an entry)
- [x] P3.5b Talks & posters "Gallery" (thumbnails per D-U25)
- [x] P3.6 Blog list "Lab notebook", feeds (post pages render with a plain layout until P3.6b)
- [x] P3.6b Blog post "Article" layout (D-34, approved by the user)
- [x] P3.7a About "Editorial" (D-36, approved by the user)
- [x] P3.7b CV "Timeline" (data/cv.yaml from CV-CONTEXT.md §3–§9; choices in docs/CV-DECISIONS.md, D-40)
- [x] P3.7c Gallery, BioBaes (kept as ported)
- [x] P3.8 Search (Pagefind)
- [x] P3.9 Social cards
- [x] P3.10 Research network (svelteplot component, kept but not rendered, D-35)
- [x] P3.11 Parity sweep (URLs, privacy, links, 404); parity-enforced created (D-41–D-47)

## Phase 4 — Research-software map
- [x] P4.1 GitHub snapshot committed, candidates reviewed (USER) — 4 projects added (D-48)
- [x] P4.2 software.ts merge and validation (D-49)
- [x] P4.3 Observable Plot reference map + static table on /software/index/ (spec placement, D-23/D-51)
- [x] P4.4 SveltePlot map + comparison, user picks (USER) — svelteplot chosen (D-10)
- [x] P4.4b Lines-of-code streamgraph view on the software map (user request, D-53)
- [x] P4.5 Spec acceptance checklist (10/10, D-55)
- [x] P4.6 Home-page teaser (optional, USER decides) — skipped by the user (D-56)
- [x] P4.7 Zotero research-areas bubble chart on /about/ — published by the user (D-57)
- [x] P4.fix-1 Opacity encoding on the software map: svelteplot 0.14.2 maps `fillOpacity` through its opacity scale (constants.js `fillOpacity: 'opacity'`), so 0.9/0.35 render as 1/0 and the 3 archived/earlier-work points are hollow; use a scale-free channel (e.g. `{ value: fn, scale: null }`) and verify the computed fill-opacity (gate-4 review)
- [x] P4.fix-2 SOFTWARE-MAP-SPEC checklist item 5 ("legend matches fill colours") is ticked but false (checked `fill`, not what is drawn): re-verify after P4.fix-1 and correct the evidence in the spec and in PROGRESS.md (gate-4 review)
- [x] P4.fix-3 Same opacity bug in the lines-of-code streamgraph: added/deleted streams (0.9/0.55) both render at 1 (gate-4 review) (spec: ZOTERO-SPEC.md; start after P4.3 unless the user says "start now"; snapshot committed only after the user's "publish") (USER approvals inside)
- [x] P4.fix-4 (done 2026-11-25, D-60: 10 rendered rows shown, user "acknowledged") ZOTERO-SPEC VERIFY 5 has no evidence: nothing in PROGRESS.md, D-57 or 954302a shows that 10 sample items were shown to the user before "publish". Either record when and how they were shown (only if the user confirms it), or show the user 10 items from site/src/data/zotero-snapshot.json exactly as rendered (author · quarter · institution · DOI) and log their acknowledgement with the date; never back-fill an unconfirmed claim (USER) (gate-4 re-run review)

## Phase 5 — CV download, talks as slides, no PDFs (scope set by the user, D-59)
- [ ] P5.1 CV download generated with RenderCV from the site's data (user approves a sample)
- [ ] P5.2 Talks: every slide → HQ SVG, embedded in Quarto revealjs decks (grantmcdermott/quarto-revealjs-clean); workflow for future talks
- [ ] P5.3 Remove talk and poster PDFs, replaced by HQ SVG; every removed PDF URL redirected or an approved drop (confirm per URL group)

## Phase 6 — Repository slimming and leftovers
- [ ] P6.1 Large-file report and options
- [ ] P6.2 /signal options
- [ ] P6.3 Remaining content questions

## Phase 7 — Cutover
- [ ] P7 Cutover per migration/cutover/CUTOVER.md (USER creates .claude/cutover-approved first)

## Pending user decisions
Use `- [ ]` for open, `- [x]` with the decision and date when settled. Mark "blocks cutover" where true.
- [x] D-U1 (decided 2026-11-25, D-28: retire; pages redirect to /, the rest approved drops; done in P6.2/P7) /signal sub-site: keep archived copy, port as one page, or retire with redirect (blocks cutover)
- [x] D-U2 (decided 2026-11-25, D-28: keep in git; LFS is not zero-effort) Large files (≈180 MB in static/): keep in git, Git LFS, Zenodo, or Release assets (blocks cutover)
- [x] D-U3 (decided 2026-11-25, D-28: keep) Keep the X (x.com/shadytoyou) link in the header/footer?
- [x] D-U4 (decided 2026-11-25, D-28: pages redirect to /blog/, feeds generated at their paths; done in P3.6) Hugo tag/category pages: rebuild them, or redirect to /blog/
- [x] D-U5 (decided 2026-11-25, D-59: RenderCV CV download; talks as SVG slides in Quarto revealjs clean decks with a workflow for future talks; remove talk and poster PDFs in favour of HQ SVG "if possible"; no docs section) Optional extras (Phase 5): which, if any
- [x] D-U6 (decided 2026-11-25, D-28: hidden) Private projects on the map: hidden (default), or label-only unlinked circles
- [x] D-U7 (decided 2026-11-25, D-61: the 10 social cards added to migration/urls/added.txt; /metrics/software.json already there, D-30) (partly settled by D-30: /metrics/software.json is built and required; the 10 social cards remain) Add the 11 CI-only live URLs to `migration/urls/hugo.txt` so parity protects them? They are produced by CI steps outside the Hugo build, so the inventory lacks them: `/metrics/software.json` (read by `layouts/partials/metrics-note.html` and by `scripts/update_metrics.py --deployed-snapshot`) and 10 social cards `/images/social/{site,blog,conferences,posters,talks,phoskintime,tirzepatide-pbpk,mishra-koenig-2025-tirzepatide,mishra-2025-masters-thesis,mishra-2019-prostate}.png` (og:image targets). `/pagefind/*` is excluded by the tool on purpose.
- [x] D-U8 (decided 2026-11-25: keep P1.2 open, do P1.3 now, close P1.2 with a full validation_parity.py run right after P1.4) Order of P1.2: its acceptance ("all cases PASS") cannot be met before P1.3 (blog content for R27) and P1.4 (restores `assertIntegrity()`, which runs the 12 build-stage cases R14–R18, R20–R26). Proposal: keep P1.2 open and close it with a full `validation_parity.py` run right after P1.4, or fold that run into P1.4's acceptance.
- [x] D-U9 (decided 2026-11-25: yes to all three — (a) mask the name, done; (b) D-14 approved; (c) @astrojs/markdown-satteri approved) Phase-gate-0 reviewer notes: (a) docs/migration/URL-PARITY.md:37 holds a name from config/private-repositories.txt (from the kit commit), mask it?; (b) approve D-14 (integrity deferral) retroactively?; (c) approve the unplanned required peer dependency @astrojs/markdown-satteri (D-03)?
- [x] D-U10 (decided 2026-11-25: no Hugo/PaperMod line; footer says "Built with Astro"; toggle symbol made font-independent — done) Footer wording (for P2.4): Hugo's footer reads "2026 © Abhinav Mishra · Impressum · Powered by Hugo & PaperMod" with a ▲ go-to-top button. The new footer has the copyright, Impressum and "Back to top ↑", with no "Powered by" line. Keep it that way, or add a line such as "Built with Astro"? The theme-toggle glyph ◐ also renders small in some system fonts.
- [x] D-U11 (decided 2026-11-25: list all authors from outputs.yaml; spec updated in HEAD-PARITY.md, applied in P3.4) Publication JSON-LD authors: Hugo's extend_head.html was meant to list every author of an output (from data/outputs.yaml) in the CreativeWork `author`, but its `merge` order kept only "Abhinav Mishra", so the live jointly-authored tirzepatide output names one author. Keep Hugo's actual output (default, see HEAD-PARITY.md P3.4), or list all authors from outputs.yaml?
- [x] D-U12 (decided 2026-11-25, D-30 corrects D-29: the deploy collects on every build and weekly; local builds use the committed file) Distribution statistics refresh (blocks cutover): the live Hugo deploy (`.github/workflows/hugo.yaml`) runs `scripts/update_metrics.py --github --deployed-snapshot` and `validate_metrics.py` before each build and publishes `/metrics/software.json`. The Astro site now shows the same numbers from the committed `data/metrics.json` (D-18). At cutover, should the new deploy workflow run the same collector, so the numbers stay current, or should the statistics be dropped? See also D-U7 (`/metrics/software.json` URL).
- [x] D-U13 (decided 2026-11-25: a small home icon left of "Research", in the theme colours — done) Home link: since D-19 the header has no site name, so inner pages have no link back to the home page. Options: link the footer "2026 © Abhinav Mishra" to /, add "Home" to the menu, or leave as is. (Asked at P2.4; the user approved the design without choosing.)
- [x] D-U14 (decided 2026-11-25: yes, use data/metrics.json) Sign-off for D-18: the project cards show PyPI/Zenodo/GHCR counts read from `data/metrics.json` (the same file the live Hugo cards use). The kit's rule names only `data/*.yaml` and `github-snapshot.json` as number sources, so this needs the user's OK before P3.1 renders the cards. (Raised by the Phase 2 reviewer.)
- [x] D-U15 (decided 2026-11-25, D-29: (1) yes, (2) yes, (3) email in data/zotero.yaml, never rendered into the build) Before P4.7 starts (see the end of ZOTERO-SPEC.md): (1) confirm that publishing authors' names and their first-author institutions from the Zotero library is fine under CLAUDE.md rule 2 (facts about published works, no claimed relationship); (2) extend rule 3's number sources with site/src/data/zotero-snapshot.json; (3) keep contact_email in the tracked data/zotero.yaml, or read it from an environment variable.
- [x] D-U16 (decided 2026-11-25, D-24: header stays (D-19/D-U13)) Header (PAGE-DESIGNS "Global"): an "AM" monogram and the name on the left, and a search *button* with a "/" hint linking to /search/. This reverses D-19/D-U13 (no name, a home icon, a search *box* in the menu row, all approved in P2.4). Follow PAGE-DESIGNS, or keep the approved header?
- [x] D-U17 (decided 2026-11-25, D-24: home stays (D-19) plus the "Latest" feed) Home (PAGE-DESIGNS "Home: Index feed") brings back the hero headline, the Explore and secondary buttons, the full identity links, Research focus, Selected work, Questions and Working approach (text parity 1.00), plus a new "Latest" section. D-19 removed all of these at the user's request in P2.4. Follow PAGE-DESIGNS (reverse D-19), or keep the slim home?
- [x] D-U18 (decided 2026-11-25, D-24: footer and Impressum stay (D-U10/D-21)) Footer and Impressum: PAGE-DESIGNS says "Footer as in P2.1 (copyright, Impressum, back to top)", and its font rule relies on "the site has a German Impressum". D-21 stopped rendering /impressum/ (approved URL drop), and D-U10 replaced the Hugo line with "Built with Astro". Restore the Impressum (page + footer link, and take /impressum/ off approved-drops), or keep D-21?
- [x] D-U19 (decided 2026-11-25, D-24: every page keeps the light/dark toggle; colour tokens stay) Dark pages: PAGE-DESIGNS makes the Software map and the Blog list dark pages, with new light-page colours (ground #F3F4F1, ink #15171A, muted #4A4E55, line #D9DAD4). The site has a light/dark toggle (approved in P2.4). Should those two pages always be dark regardless of the toggle, or follow the toggle with dark as their look? Replace the P2.1 colour tokens with the PAGE-DESIGNS values (AA re-checked) — yes/no?
- [x] D-U20 (decided 2026-11-25, D-24: fonts stay as they are; no Newsreader) Fonts: PAGE-DESIGNS wants four self-hosted families site-wide: Space Grotesk, Inter, JetBrains Mono and **Newsreader** (new). The first three are already installed as @fontsource-variable 5.3.0, used on the software pages only (D-23). OK to install Newsreader (@fontsource-variable/newsreader or @fontsource/newsreader) and load all four on every page? Keep the variable packages, or switch to static @fontsource/* weights as the spec names?
- [x] D-U21 (decided 2026-11-25, D-24: committed /projects/ catalogue and its anchors stay) /projects/ redesign (PAGE-DESIGNS "Dossier spreads") replaces the committed P3.1 catalogue, including the D-19 project cards on that page. Hugo's theme anchors (e.g. /projects/#dynamic-signalling--regulatory-systems) would disappear; fragments cannot be redirected. Accept losing them, or keep a theme anchor per table section?
- [x] D-U22 (decided 2026-11-25, D-28: build it in the site's existing look; show before commit) Blog post "Article" layout (PAGE-DESIGNS "Blog", canvas Blog C): confirm before P3.6b is built (requested by PAGE-DESIGNS and by the user).
- [x] D-U23 (settled 2026-11-25, D-40: the user supplied the CV details as docs/migration/CV-CONTEXT.md and approved the build with "commit"; was deferred, D-28: the user gives the full CV details after the whole website is approved; P3.7b waits) data/cv.yaml (P3.7b): the user approves the YAML filled from content/portfolio/_index.md before it becomes the source.
- [ ] D-U24 Draft labels in PAGE-DESIGNS.md, which need the user's OK before cutover (blocks cutover):
  - /projects/ H1 "Two deep dives, N more projects";
  - /publications/ H1 "References";
  - /conferences/ H1 "Boarding passes";
  - /conferences/ empty-state heading "Upcoming meetings appear here once participation is confirmed.";
  - /blog/ prompt line "~/blog $ ls -lt";
  - /blog/ H1 "Lab notebook";
  - /presentations/ H1 "Gallery";
  - /publications/ entry link "Details" (D-U27);
  - /presentations/ section heading "Posters" (P3.5b, D-31); the three report names (D-32).
  - /software/index/ net and code size (D-54): "Net", "Code:", "Code size", and the lines-table caption sentences about net.
  - /software/index/ lines-of-code view (D-53): switch "Projects" | "Lines of code", "Lines added ↑", "Lines deleted ↓", the caption under the streamgraph, "Lines of code, table view" and its table caption.
  - /software/index/ map section (kit wording, D-51): eyebrow "Research software map", heading "Projects by domain and time", caption tail "Circle size: stars. Faded: no commits in the last 12 months. Click a circle to open the project.", summary "Table view".
- [x] D-U25 (decided 2026-11-25, D-28: yes) Poster thumbnails (P3.5b, optional): generate first-page images once with pdftoppm (needs poppler installed) and commit them — yes/no?
- [x] D-U26 (decided 2026-11-25, D-28: yes, add them back) /publications/ list links: PAGE-DESIGNS shows only kind · DOI per entry. Hugo's list cards also had Code (tirzepatide) and Code / Documentation / PyPI (phoskintime-software). Those links remain on the detail page, /software/index/ and /research/phoskintime/. Add them back to the list, or keep the spec?
- [x] D-U27 (decided 2026-11-25, D-28: add a separate internal link) /publications/ list: the link to an output's page sits on its citation text, so in the BibTeX view the entry has no page link until Text is chosen again. Fine as is, or add a separate link?
- [x] D-U28 (decided 2026-11-25, D-42: stop showing docs links and ids for private projects; done) (P3.11 privacy audit, finding 1+2) Protected repository names appear on the built site inside `docs` URLs (bibymaths.github.io/<name>/) and as one private project's id/slug: 3 names in 3–5 dist files each (Hugo baseline: 2 each; the extra files are /software/index/, /software/tools.json and /metrics/software.json). The privacy scan only matches github.com/API/raw URLs, so this passes. Accept (and add an explicit allowlist so any new exposure fails), or stop rendering `docs` links and the raw id for private projects (changes /software/index/ anchors: a URL decision)?
- [x] D-U29 (decided 2026-11-25, D-42: fix the CV details in tracked files; done) (P3.11 privacy audit, finding 3) CV-sensitive strings are in tracked files since 7446cda: the forbidden-string list in site/scripts/check_public_build.py (contact details, city, personal framing, grades) and city/grades/application-target codes in docs/CV-DECISIONS.md and docs/migration/DECISIONS.md (D-40). Fix in a new commit (history is not rewritten): load the list from an ignored local file or compare SHA-256 hashes, and redact those lines from the two docs?
- [x] D-U30 (decided 2026-11-25, D-42: keep the metadata; show place and year on the gallery, D-43) (P3.11 privacy audit, finding 4) 12 gallery photos (photo22, 23, 29–38) carry GPS coordinates in EXIF (same bytes as live Hugo). Strip GPS when sync_static.py copies them into site/public (Hugo static/ untouched), or supply cleaned files? (Also noted: /photo.png has capture date and editing-software XMP, no GPS.)
- [x] D-U31 (decided 2026-11-25, D-46: neutral title "Private project (<theme>)"; done) (2nd P3.11 privacy audit) The display title of private project `private-2` spells protected repository #1 without its separator (on /projects/, /software/, /software/index/, tools.json; also in docs/CV-DECISIONS.md §4 and an old PROGRESS.md line; the live Hugo site shows the same title). Keep the title public (record it, allow-list it in the scanner, and make the scanner separator-insensitive), or show a different public title for it on the new site (site-side override; data/ unchanged)?
- [x] D-U32 (done by the user 2026-11-25: rewrite ran; origin part intact, 0 CV strings in origin..HEAD, final tree differs from the pre-rewrite HEAD only in DECISIONS.md) (D-45) Run the approved rewrite of the unpushed commits (the agent's call was blocked by the permission prompt); then delete backup/before-cv-history-rewrite.
- [x] D-U33 (supplied by the user 2026-11-25: all 26, in gallery-places.user.json) (D-43) Places for the 26 gallery photos without GPS metadata, supplied by the user (one-by-one page in the session scratchpad).
- [x] D-U34 (decided 2026-11-25, D-47: rewrite again; run by the user, verified) (3rd P3.11 privacy audit) Unpushed history still holds protected repo #1 in its title form (commits cba68b4, 98ca40e) and forbidden string #8 (9c878d0); the current tree is clean. Second rewrite of the unpushed range (as D-45), or accept? (The title is already public in pushed files on main and in pushed origin/astro-migration history.)
- [x] D-U35 (decided 2026-11-25, D-48: add KinOpt, curvefit-stats, neuralopt, noisecov; KinOpt started 2024-05; keep the fork) (P4.1) Candidate repos from the snapshot (public, non-fork, not in data/projects.yaml): IFA-2022 (archived), bibymaths (profile README), poster_nscb16 (archived), python_snippets (archived), Clinical-Trials-Stats-R (archived), CasTuner (archived), arata2026 (archived), KinOpt, curvefit-stats, neuralopt, tumor-multiome, noisecov. Which to add with /add-project (none by default)? Optional `started: YYYY-MM` for projects whose repo was created long after the work began. Note: tirzepatide-pbpk's `repo` is the fork bibymaths/tirzepatide-model (upstream matthiaskoenig/tirzepatide-model), so its numbers are the fork's.
- [x] D-U36 (decided 2026-11-25, D-50: compact layout "1 + 2", approved after the comparison) (P4.1) With 25 tagged projects the /software/ transit map is wider than 1280 px: the "Earlier Work" columns are reached by scrolling inside the map box (44 px stop columns, P3.3b design; the page does not overflow). Keep it, or change the layout (visual decision)?
- [ ] D-U37 (P4.3, optional) Map dates: tirzepatide-pbpk is placed at Sep 2025 (creation of your fork) and PhosKinTime at Mar 2025 (repo creation), while your CV dates the internship Jan–Mar 2025 and the thesis work May 2024 – Apr 2025. Give `started: YYYY-MM` values if you want them placed by when the work began (never guessed).

## Session log
<!-- YYYY-MM-DD · task · files · evidence -->
2026-11-25 · P0.1 · .gitignore, docs/migration/PROGRESS.md, docs/migration/DECISIONS.md (D-13) ·
  `git branch --show-current` → astro-migration;
  `git rev-parse main` → 0355b4f20543915a9a8582a76047aebde4728362 (recorded above);
  `git check-ignore -v` on migration/baseline, site/{node_modules,dist,.astro,public/files,public/images,public/presentations} → all matched by .gitignore:31–37;
  user-approved extra: /signal/public/ and /signal/resources/ ignored (.gitignore:39–40, D-13).
  Left untouched: untracked layouts/partials/home/custom.html (Hugo path, not part of this task).
2026-11-25 · P0.2 · migration/urls/hugo.txt (new), docs/migration/PROGRESS.md ·
  `git submodule update --init --recursive` → themes/PaperMod 5a46517 (v8.0-32-g5a46517), already present;
  baseline built with HUGO_ENVIRONMENT=production TZ=America/Los_Angeles and the PLAN commands (main + `--source signal`) → main 63 pages/64 static/18 aliases, signal 18 pages/7 static/2 aliases, no errors;
  local `hugo version` → v0.149.0+extended; CI pins 0.146.0. Built again with official v0.146.0 extended (sha256 checked against release checksums, scratchpad only) → URL inventory differs in 4 content-hashed bundles (/assets/css/stylesheet.<hash>.css, /signal/css/main.bundle.min.<hash>.css, /signal/js/main.bundle.min.<hash>.js, /signal/js/shortcodes/gallery.min.<hash>.js). Baseline and hugo.txt were rebuilt with 0.146.0 to match the deployed site; `diff -rq` against a fresh 0.146.0 build → identical;
  `python3 migration/tools/url_parity.py inventory migration/baseline migration/urls/hugo.txt` → 204 URLs: page 65, feed/sitemap 32 (30 index.xml feeds + /sitemap.xml + /signal/sitemap.xml), file 105, html-file 2 (/404.html, /signal/404.html); 50 of the 204 are under /signal/;
  `LC_ALL=C sort -c migration/urls/hugo.txt` → sorted.
  Notes: no root /robots.txt in the Hugo build (only /signal/robots.txt). CI-only URLs are not in the inventory, see D-U7.
2026-11-25 · P0.3 · site/ (create-astro minimal scaffold, astro.config.mjs, svelte.config.js, tsconfig.json, .nvmrc, package.json, package-lock.json, src/pages/index.astro, public/), docs/migration/DECISIONS.md (D-03) ·
  `node --version` → v26.3.1 (Node 26 active LTS since 2026-10-28; Node 22 was maintenance-only, so the user installed 26); `site/.nvmrc` → 26;
  `npm create astro@latest -- --help` checked first (create-astro 5.3.2, no TS flag; minimal template tsconfig extends astro/tsconfigs/strict);
  `npm create astro@latest -- site --template minimal --install --no-git --no-ai --skip-houston --yes` → OK;
  `npx astro add svelte mdx sitemap --yes` → OK (also added required peer @astrojs/markdown-satteri, recorded in D-03);
  `npm install yaml @observablehq/plot svelteplot @astrojs/rss` and `npm install -D pagefind @astrojs/check typescript` → 0 vulnerabilities;
  `npm run build` (inside site/) → exit 0, 1 page built; one warning: sitemap skipped because `site` is not set (fixed by the kit's astro.config.mjs in P0.4);
  `npx astro check` → 0 errors, 0 warnings, 0 hints.
2026-11-25 · P0.4 · site/: template copied from migration/site-template/ (astro.config.mjs overwritten; scripts/, src/components, src/content.config.ts, src/layouts, src/lib, src/pages/[...path].astro, src/redirects.json, src/styles added), package.json scripts merged from package.scripts.json (dependencies unchanged), src/pages/index.astro = placeholder with BaseLayout + site title; BaseLayout integrity call deferred (D-14); docs/migration/DECISIONS.md (D-14) ·
  `python3 -c "import yaml"` → PyYAML 6.0.3 already installed, no pip install needed; `rsvg-convert --version` → 2.63.2 (PNG cards rendered locally);
  first `npm run build` → exit 1: integrity check failed, the research detail pages for phoskintime and tirzepatide-pbpk don't exist yet (they arrive in P1.3) → fixed by D-14;
  `npm run build` (inside site/) → exit 0: prebuild `sync_static: 0 copied, 64 up to date` (64 copied on the first run), `social_cards: 10 SVG cards`, `10 PNGs rendered`; `astro check` → 0 errors, 0 warnings, 3 hints; astro build → Complete, sitemap-index.xml written; postbuild Pagefind v1.6.0 → indexed 1 page; `Privacy scan: 17 files, no leakage patterns found (3 protected repositories)`.
  Remaining build warnings (11) are expected: glob-loader base dirs src/content/{pages,research,publications,blog} don't exist until P1.3; `No items found in ../data/conferences.yaml` (the file has `conferences: []`).
  The 3 `astro check` hints come from the template: ts(6385) Zod `.url()` deprecated (content.config.ts:25, lib/network.ts:21, lib/software.ts:20); left for P1.1.
2026-11-25 · P0.5 · docs/migration/PROGRESS.md ·
  user pushed astro-migration; run https://github.com/bibymaths/bibymaths.github.io/actions/runs/45520923100 (attempt 1);
  `gh run view 45520923100 --json status,conclusion,headBranch,headSha,workflowName,event,jobs` → workflow "Astro site (migration CI)", event push, branch astro-migration, headSha da3d539 (= local HEAD and origin/astro-migration), status completed, conclusion success, job build success;
  steps: Build, Social cards rendered as PNG, URL parity (report only), Internal link check, Upload migration reports → success; URL parity (enforced) → skipped (by design before Phase 3);
  `grep -nEi "deploy|pages" .github/workflows/astro-ci.yml` → only the header comment "Builds and checks; never deploys.";
  `npm run build` (inside site/) → exit 0, privacy scan: 17 files, no leakage patterns found.
2026-11-25 · Phase gate 0 PASSED · docs/migration/PROGRESS.md (current phase → 1) ·
  `npx astro check` (site/) → 0 errors, 0 warnings, 3 hints (template Zod `.url()` deprecation, deferred to P1.1);
  `npm run build` (site/) → exit 0, Pagefind indexed 1 page, privacy scan: 17 files, no leakage patterns found;
  validation_parity.py and `npm run parity` → not applicable before Phase 1 / Phase 3; lychee not installed locally (runs in CI, green in run 45520923100);
  phase-reviewer → Overall PASS, every P0.1–P0.5 criterion and gate 0 PASS.
  Reviewer notes for the user (not gate failures): (1) docs/migration/URL-PARITY.md:37 contains a name from config/private-repositories.txt (from the kit commit c93598d); (2) D-14 integrity deferral was not user-approved, P1.4 restores it; (3) unplanned dependency @astrojs/markdown-satteri (required peer, D-03) has no logged user sign-off.
2026-11-25 · P1.1 · site/src/content.config.ts, site/src/lib/network.ts, site/src/lib/software.ts (Zod 4: `z.string().url()` → `z.url()`, clears the 3 hints deferred from P0.4); taxonomy.ts unchanged ·
  enum check (python over data/projects.yaml): theme 5 values, status 9 values, research_tags 7 values, repo_visibility public/private → every value present in data is in taxonomy.ts and every taxonomy value occurs in data; conference enums kept as in the Ruby rules (data/conferences.yaml has `conferences: []`);
  `node -e` with zod 4.6.7: `z.string().url()` and `z.url()` agree on https/http/mailto/invalid samples (no behaviour change);
  `npx astro sync` (site/) → exit 0, "Synced content"; data store (node_modules/.astro/data-store.json) → projects 22, outputs 4, conferenceOutputs 17 (= entry counts in the YAML files), conferences 0;
  loadNetwork() run once with node type stripping → people 1, relationships 1, problems [];
  `npm run build` (site/) → exit 0, astro check 0 errors / 0 warnings / 0 hints, privacy scan: 17 files, no leakage patterns found; remaining warnings are the known ones (missing content dirs until P1.3, empty conferences.yaml);
  `git diff main -- data/ | wc -l` → 0.
  Not done: negative tests on scratch copies of data/ (the permission prompt was declined); the schemas' rejection paths are untested in this task.
2026-11-25 · P1.2 (partial, left open) · site/src/content.config.ts (yamlDataFile loader wrapper), docs/migration/DECISIONS.md (D-15) ·
  first `python3 migration/tools/validation_parity.py` → baseline-clean PASS; 16 PASS · 13 FAIL · 1 SKIP;
  sync-stage FAIL duplicate-project-id (R19): `astro sync` in the kept workspace logged `[ERROR] [file-loader] Error reading data from ../data/projects.yaml` and exited 0, because astro 7.4.13 `dist/content/loaders/file.js` catches parser errors and returns → fixed with yamlDataFile() (D-15);
  `validation_parity.py --only duplicate-project-id visibility-enum conference-travel-field` → 3 PASS (duplicate-project-id: failed with 'duplicate id');
  full rerun → 17 PASS · 12 FAIL · 1 SKIP (of 30). All 17 sync-stage cases PASS (R1–R13, R19, N1–N3).
  FAIL (build succeeded): network-duplicate-id, network-missing-center-image, network-missing-person-image, network-unknown-target, network-missing-label, duplicate-slug, duplicate-detail-url, missing-detail-page, duplicate-canonical, output-unknown-project, conference-output-unknown-conference, conference-output-missing-file. Cause: these rules live in integrity.ts / network.ts, and `grep -rn assertIntegrity site/src` shows the only call is commented out in BaseLayout.astro:12–13 (D-14, restored in P1.4).
  SKIP: blog-unknown-related-project (no blog content until P1.3).
  `npm run build` (site/) → exit 0, astro check 0 errors / 0 warnings / 0 hints, privacy scan: 17 files, no leakage patterns found.
  Leftover: /tmp/vp-duplicate-project-id-0urnja24 (from a `--keep` debug run; deleting it was declined at the permission prompt).
2026-11-25 · P1.3 · site/src/content/** (22 files: pages 15, blog 2, publications 3, research 2), migration/reports/import.md ·
  D-U8 decided by the user before starting: P1.2 stays open and is closed right after P1.4;
  `python3 migration/tools/import_hugo_content.py --dry-run` → 22 files planned, no duplicate destinations or paths, no page-bundle resources; dropped keys only layout/showToc/hideSummary/outputs and `type` on research/publications; nothing in hugo_extra;
  `python3 migration/tools/import_hugo_content.py` → 22 files imported; report: migration/reports/import.md;
  `find content -name '*.md' | wc -l` → 22; `find site/src/content -name '*.md' | wc -l` → 22 (each listed in the report);
  body check (python: text after the front matter vs the file named in `hugo_source`) → 22 files, 0 body differences;
  data store after build → pages 15, blog 2, publications 3, research 2, projects 22, outputs 4, conferenceOutputs 17 (collections validate);
  protected-name check (grep -F with config/private-repositories.txt over site/src/content and import.md) → 0 files;
  `npm run build` (site/) → exit 0, astro check 0 errors / 0 warnings / 0 hints, Pagefind indexed 8 pages, privacy scan: 26 files, no leakage patterns found; the 4 glob-loader "base directory does not exist" warnings are gone; remaining warning: empty data/conferences.yaml.
  Shortcodes stay as literal text (Phase 3); files needing .mdx are listed in the report. migration/reports/url-parity.md (from the gate review's parity run) left untracked.
2026-11-25 · P1.4 (and closes P1.2 per D-U8) · site/src/layouts/BaseLayout.astro restored to the kit template (`import { assertIntegrity }` + `await assertIntegrity()`), ends the D-14 deferral; integrity.ts unchanged (it already implements R14–R27) ·
  `diff -q migration/site-template/src/layouts/BaseLayout.astro site/src/layouts/BaseLayout.astro` → identical;
  `npm run build` (site/) with the check active → exit 0, astro check 0 errors / 0 warnings / 0 hints, no `[integrity]` warnings, Pagefind indexed 8 pages, privacy scan: 26 files, no leakage patterns found;
  `python3 migration/tools/validation_parity.py` → exit 0, baseline-clean PASS, 30 PASS · 0 FAIL · 0 SKIP (of 30): R1–R27 and N1–N3, including all 12 build-stage cases that failed in P1.2 and R27 (blog-unknown-related-project) that was skipped;
  `git diff main -- data/ | wc -l` → 0.
  Note: several expect strings are short ('image', 'unknown', 'label', 'duplicate', 'slug'). These cases built successfully before this change, and the clean baseline builds now, so the new failures come from the restored integrity check.
2026-11-25 · Phase gate 1 PASSED · docs/migration/PROGRESS.md (current phase → 2) ·
  `npx astro check` (site/) → 0 errors, 0 warnings, 0 hints;
  `npm run build` (site/) → exit 0, Pagefind indexed 8 pages, no `[integrity]` warnings, privacy scan: 26 files, no leakage patterns found;
  `git diff main -- data/ | wc -l` → 0; `npm run parity` not enforced before Phase 3; lychee not installed locally (runs in CI);
  phase-reviewer → Overall PASS (every P1.1–P1.4 criterion and gate 1; it also confirmed all 30 rules with its own mutations in scratch copies);
  `python3 ../migration/tools/validation_parity.py` → exit 0, full output:
    baseline-clean                           PASS (unmutated copy builds)
    visibility-enum                          PASS  failed with 'repo_visibility'
    private-with-repo                        PASS  failed with 'private'
    repo-http                                PASS  failed with 'https'
    bad-research-tag                         PASS  failed with 'research_tags'
    missing-summary                          PASS  failed with 'summary'
    bad-theme                                PASS  failed with 'theme'
    unknown-project-key                      PASS  failed with 'reop'
    bad-doi                                  PASS  failed with 'doi'
    duplicate-project-id                     PASS  failed with 'duplicate id'
    conference-missing-city                  PASS  failed with 'city'
    conference-bad-section                   PASS  failed with 'section'
    conference-bad-status                    PASS  failed with 'status'
    conference-end-before-start              PASS  failed with 'end_date'
    conference-attended-status               PASS  failed with 'attended'
    conference-upcoming-attended             PASS  failed with 'attended'
    conference-http-url                      PASS  failed with 'https'
    conference-travel-field                  PASS  failed with 'hotel'
    network-duplicate-id                     PASS  failed with 'duplicate'
    network-missing-center-image             PASS  failed with 'image_asset'
    network-missing-person-image             PASS  failed with 'image'
    network-unknown-target                   PASS  failed with 'unknown'
    network-missing-label                    PASS  failed with 'label'
    duplicate-slug                           PASS  failed with 'slug'
    duplicate-detail-url                     PASS  failed with 'detail_url'
    missing-detail-page                      PASS  failed with 'detail page'
    duplicate-canonical                      PASS  failed with 'canonical'
    output-unknown-project                   PASS  failed with 'no-such-project'
    conference-output-unknown-conference     PASS  failed with 'no-such-conference'
    conference-output-missing-file           PASS  failed with 'does-not-exist.pdf'
    blog-unknown-related-project             PASS  failed with 'no-such-project'
    30 PASS · 0 FAIL · 0 SKIP (of 30)
  Correction to the P1.3 entry: "0 body differences" is overstated. The importer and my check use the same front-matter regex (`---\s*\n?`), which also eats the blank line after the closing `---`; that blank line is dropped in the 21 files that have a body. Whitespace only, no wording or rendering change (reviewer confirmed).
  Reviewer notes (not failures): validation_parity.py has short expect strings ('image', 'unknown', 'label', 'slug', 'duplicate'); integrity gaps not required by the Ruby rules (draft research page satisfies R22; research/publication front-matter id not checked against folder; output canonical not checked against a publications entry; unique-path check covers pages and blog only); CONTENT-MODEL.md collection table lags the schemas (blog featured/related_talks/conference, pages tags/categories). D-U9 still open.
2026-11-25 · D-U9 · docs/migration/URL-PARITY.md:37 (protected repository name replaced by a neutral phrase), docs/migration/DECISIONS.md (D-03, D-14 user approval), docs/migration/PROGRESS.md ·
  user: "yes to the three questions";
  `git ls-files | xargs grep -lF -f <protected names>` → after the change only data/metrics.json and data/projects.yaml (shared Hugo data on main, read-only before cutover; not touched) besides config/private-repositories.txt; the name stays in git history (no history rewrite, per rule 7).
2026-11-25 · P2.1 · site/src/styles/prose.css (new), site/src/styles/global.css (imports prose.css), site/src/layouts/BaseLayout.astro (search-first header, menu row, `<details>` mobile menu, `js` class before first paint), site/src/components/ui/ThemeToggle.astro (shown via `html.js`, no late unhide), docs/migration/DECISIONS.md (D-16) ·
  menu order: `grep -A4 menu.main hugo.toml` → Research, Software, Publications, Conferences, Blog, Talks, About, CV, Search (weights 1–9) = src/lib/nav.ts;
  AA contrast (python WCAG 2.x script over tokens.css; system-dark block == explicit dark block, 12 tokens):
    light: text/bg 15.44, text/surface 16.84, muted/bg 6.03, muted/surface 6.58, accent/bg 5.58, accent/surface 6.09, accent-contrast/accent 6.09 (all ≥ 4.5); focus/bg 4.75, focus/surface 5.18 (non-text, ≥ 3).
    dark: text/bg 14.64, text/surface 13.38, muted/bg 7.50, muted/surface 6.85, accent/bg 8.31, accent/surface 7.60, accent-contrast/accent 8.40 (all ≥ 4.5); focus/bg 10.83, focus/surface 9.90 (≥ 3).
  keyboard-only (headless Chrome over DevTools protocol, built site served from dist/, /about/, 1280 px and 360 px) → 26 PASS, 0 FAIL: first Tab = skip link; skip link + Enter then Tab lands inside <main>; search box, Search button, theme toggle, all 9 menu links and the footer (Impressum, Back to top) reachable; every focused element visible with a 3 px outline; Enter on the toggle switches theme and stores it; at 360 px the Menu summary opens with Enter, the next Tab reaches "Research", the desktop menu is display:none;
  layout shift: CLS = 0 at 1280 and 360 px with stored theme none / light / dark (PerformanceObserver layout-shift, buffered);
  widths 360/768/1280 (CDP device emulation): the first run found the search form overflowing at 360 px (form 24–377 px, viewport widened to 377) → fixed (form min-width 0, input width 0 + flex) → form 24–336 px, document width = viewport; open mobile menu fits (ul 0–360, first item 24–336);
  `npm run build` (site/) → exit 0, astro check 0 errors / 0 warnings / 0 hints, privacy scan: 26 files, no leakage patterns found.
  Check scripts (kbd-check.mjs, shot.mjs, menu.mjs, contrast.py) live in the session scratchpad and are not committed.
2026-11-25 · D-U10 · site/src/layouts/BaseLayout.astro (footer: `Built with <a href="https://astro.build/" rel="noopener noreferrer" target="_blank">Astro</a>`, target as on Hugo's "Powered by" link), site/src/components/ui/ThemeToggle.astro (◐ text glyph → inline SVG half-filled circle, currentColor, aria-hidden) ·
  user: keep it without the Hugo footer line, use "Built with Astro", adjust the symbol;
  `npm run build` (site/) → exit 0, 0 errors / 0 warnings / 0 hints, privacy scan clean;
  headless Chrome (CDP) on /impressum/: footer text "2026 © Abhinav Mishra | Impressum | Built with Astro | Back to top ↑" in light and dark; toggle display grid, icon 18 px, renders in both themes (screenshots checked); with JS disabled `html.js` absent and toggle display none.
2026-11-25 · P2.2 · site/src/lib/seo.ts (new), site/src/layouts/BaseLayout.astro (og/twitter title = page title, keywords, robots, hreflang, TileColor, og:locale, article:* fields, JSON-LD list), site/src/pages/[...path].astro (passes `article` from date/updated/tags), migration/tools/head_parity.py (new), docs/migration/HEAD-PARITY.md (new: 5-page table + spec), docs/migration/PLAN.md (head criteria added to P3.2/P3.4/P3.6), docs/migration/DECISIONS.md (D-17) ·
  user scope decision (AskUserQuestion): compare home and /about/ now; spec for the 3 Phase 3 pages;
  first comparison found on both pages: og:title/twitter:title had " | Abhinav Mishra" (Hugo: page title); missing og:locale, msapplication-TileColor, hreflang alternate, robots, article:published/modified_time (/about/), JSON-LD Organization (home), BreadcrumbList + BlogPosting (/about/); keywords joined with ", " (Hugo ",") → all fixed;
  `python3 migration/tools/head_parity.py / /about/ /research/phoskintime/ /publications/mishra-koenig-2025-tirzepatide/ /blog/funding-collaboration-networks/ --strict` → / and /about/: every field "same" except og:locale (intentional, en_US) and the RSS link on /about/ (added); JSON-LD Organization same, BreadcrumbList same, BlogPosting same (articleBody/wordCount ignored, D-17); the 3 other pages "new page missing (not built yet)" → exit 1 by design until P3.2/P3.4/P3.6;
  table of 5 pages × fields: docs/migration/HEAD-PARITY.md; spec values checked against the baseline (section titles "Research dossiers", "Publications & Outputs", "Blog"; /posts/ breadcrumb "Posts");
  `npm run build` (site/) → exit 0, astro check 0 errors / 0 warnings / 0 hints, privacy scan: 26 files, no leakage patterns found.
  Found: Hugo's CreativeWork JSON-LD names only one author for the jointly-authored output (merge order in extend_head.html) → D-U11.
2026-11-25 · D-U11 · docs/migration/HEAD-PARITY.md (P3.4 spec: author = every author from outputs.yaml), migration/tools/head_parity.py (CreativeWork `author` difference reported as `intentional`), docs/migration/DECISIONS.md (D-17 note) ·
  user: "list all authors for D-U11";
  `python3 migration/tools/head_parity.py / /about/` → unchanged result (all same except og:locale intentional, RSS link added); `python3 -m py_compile migration/tools/head_parity.py` → OK.
2026-11-25 · P2.3 · site/src/pages/index.astro (home: hero, identity links, research focus, guiding questions, selected work, working approach; same order and words as layouts/index.html), site/src/components/catalog/ProjectCard.astro (new, port of project-card.html; GitHub link only for public projects), site/src/lib/metrics.ts (new, D-18), docs/migration/DECISIONS.md (D-18) ·
  design: frontend-design skill applied within the plan's brief (P2.1 tokens unchanged; serif hero headline as the one loud element; mono eyebrows as the plan asks; thin-bordered cards; 2×2 featured grid from 48rem; numbered markers only where Hugo had them);
  `python3 migration/tools/text_parity.py migration/baseline/index.html site/dist/index.html` → similarity 1.000, sentences 59 vs 59, no differences (the first run had 0.999: metric lines and their notes ran together; fixed by emitting the newline Hugo had);
  featured from data: expected (featured, sorted by order, first 4) phoskintime, phoscrosstalk, tirzepatide-pbpk, acthermal-tumor = new cards = Hugo cards;
  nav links (skipped by text_parity) compared by script: "Primary destinations", "Professional profiles and contact" and the 4 card resource navs have the same href/target/text as Hugo (PhosKinTime docs link: same URL, Hugo absolute vs new absolute; only my check stripped the host); CV link = SITE.cvPath;
  privacy: private project phoscrosstalk card has 0 github.com links; privacy scan: 27 files, no leakage patterns found;
  headless Chrome (CDP), 360/768/1280 px × light/dark: no horizontal overflow, CLS 0; keyboard test on / at 1280 and 360 px → 26 PASS (skip link → "Explore research"; 42/34 tab stops up to "Back to top ↑", all visible with outline);
  `python3 migration/tools/head_parity.py /` → 0 MISSING/DIFF;
  `npm run build` (site/) → exit 0, astro check 0 errors / 0 warnings / 0 hints.
2026-11-25 · P2.4 round 1 (user review; P2.4 stays open until approval) · site/src/pages/index.astro (hero only), site/src/layouts/BaseLayout.astro (header: menu, search box after CV, toggle; no site name), site/src/lib/nav.ts ("Search" item removed), site/src/components/catalog/ProjectCard.astro (icon links, stat badges), site/src/lib/metrics.ts (metricBadges: compact, skips unavailable and zero), site/src/components/ui/Icon.astro (new), docs/migration/DECISIONS.md (D-19) ·
  user feedback implemented as listed in D-19;
  grep over migration/baseline for the removed home sections → found only in /index.html (the text leaves the site; kept in Hugo/git);
  temporary page src/pages/card-preview.astro (all 22 cards) used for checking, then deleted (`ls site/dist | grep -c card-preview` → 0 after the final build);
  card checks: 70 links in cards, 0 without an accessible name (e.g. "GitHub for PhosKinTime", "PyPI: 11 downloads in the latest 30-day window (collected 2026-10-25)"); 0 zero-count badges (tirzepatide Zenodo 0 hidden); private phoscrosstalk card: 0 GitHub links, no footer;
  headless Chrome (CDP) 360/960/1280 × light/dark on / and the card preview: no horizontal overflow, header one row (65 px), menu not wrapped at 1280; keyboard test → ALL PASS (1280: skip link, 8 menu links ending at CV, search box, toggle, footer; 360: Menu opens with Enter; CLS 0 for stored theme none/light/dark);
  `python3 migration/tools/head_parity.py /` → 0 MISSING/DIFF; `text_parity.py` on / → 0.159 (intentional, D-19);
  `npm run build` (site/) → exit 0, astro check 0 errors / 0 warnings / 0 hints, privacy scan: 26 files, no leakage patterns found.
  Open for the user: with the name gone from the header, there is no link back to the home page on other pages (Hugo's header name was that link).
2026-11-25 · P2.4 · docs/migration/PROGRESS.md · user: "approved." (visual approval of home, header, footer, both themes, after round 1 / D-19); the open home-link question moved to D-U13.
2026-11-25 · Phase gate 2 PASSED · docs/migration/PROGRESS.md (current phase → 3) ·
  `npx astro check` (site/) → 0 errors, 0 warnings, 0 hints;
  `npm run build` (site/) → exit 0, Pagefind indexed 8 pages, privacy scan: 26 files, no leakage patterns found;
  `python3 ../migration/tools/validation_parity.py` → exit 0, 30 PASS · 0 FAIL · 0 SKIP (of 30);
  `git diff main -- data/ | wc -l` → 0; `npm run parity` not required before Phase 3; lychee not installed locally (runs in CI);
  phase-reviewer → Overall PASS (P2.1–P2.4 and gate 2; it re-measured contrast, ran 46/46 keyboard checks, measured CLS 0 in 24 runs, confirmed D-19 removals match the request and the remaining home text is verbatim).
  Reviewer notes (not failures): search box and toggle border vs background 1.32:1 light / 1.44:1 dark (below WCAG 1.4.11's 3:1 for control boundaries); `<link rel="sitemap">` added and Hugo's empty keywords meta on /about/ dropped (not listed in D-17); "Back to top" targets #main, not the page top; D-16 lacks a "superseded by D-19" note; D-18 lacks user sign-off (→ D-U14); raw-imported pages' text parity spot checks (about 0.863, presentations 0.245, …) are Phase 3 work.
2026-11-25 · D-U13 · site/src/components/ui/Icon.astro (home icon), site/src/layouts/BaseLayout.astro (home icon link at the start of the header row; phones: tighter row), docs/migration/DECISIONS.md (D-16 superseded note, D-19 addendum) ·
  user: "Add a small home icon … on the left of first button Research, suiting toggle modes as well";
  `npm run build` (site/) → exit 0, astro check 0 errors / 0 warnings / 0 hints, privacy scan clean;
  headless Chrome (CDP) on / and /about/, 1280 and 360 px, light and dark: home icon 36 px at the row start, directly left of "Research" (desktop) / "Menu" (phones); accessible name "Home"; aria-current="page" only on / (accent ring); no overflow (document width = viewport); header height 65 px; first fix: at 360 px the search placeholder was cut to "Searc" → row gap and input padding reduced on phones → placeholder fits;
  keyboard suite → ALL PASS (Home is tab stop 2, after the skip link).
2026-11-25 · D-U14 · docs/migration/PROGRESS.md, docs/migration/DECISIONS.md · user: "Yes, use metrics.json." (D-18 approved).
2026-11-25 · P3.1 · /projects/ ported by the content-porter agent (site/src/pages/projects/index.astro, site/src/components/catalog/ProjectCatalog.astro, site/src/components/content/ResearchFilter.astro, site/src/content/pages/sections/projects.md → .mdx, site/src/lib/format.ts `anchorize`); /projects/earlier-work/ by me (site/src/content/pages/projects-earlier-work/index.md → .mdx, site/src/components/content/RepoLink.astro, site/src/lib/privacy.ts); site/src/pages/[...path].astro (summary description, section crumbs, article:section), site/src/layouts/BaseLayout.astro (og:type rule), site/src/lib/format.ts (`plainSummary`), site/src/redirects.json (/projects/page/1/), migration/tools/head_parity.py (normalisation), docs/migration/DECISIONS.md (D-20) ·
  D-U14 recorded first (user: use metrics.json);
  `npm run build` (site/) → exit 0, astro check 0 errors / 0 warnings / 0 hints, privacy scan: 29 files, no leakage patterns found;
  `text_parity.py` /projects/ → 0.965; remaining differences: breadcrumb "Home" (Hugo chrome) and the statistic lines (badges per D-19; Hugo's "Zenodo · 0" omitted); with those removed from both sides (agent's scratch copies) → 1.000, 107 vs 107 sentences;
  `text_parity.py` /projects/earlier-work/ → 0.950; differences: "Home » Research" breadcrumb and "Abhinav Mishra" author line (Hugo chrome, not ported), "GitHub" now link text instead of the badge image's alt (same accessible name);
  `head_parity.py / /about/ /projects/ /projects/earlier-work/` → all fields same except og:locale (intentional), RSS link (added on single pages; /projects/ section feed → P3.6, D-20);
  catalogue (agent, Python over dist): all 22 projects once, under their theme, in order; 5 theme ids equal the baseline anchors; 4 private projects: 0 github.com links;
  filter (agent, headless Chrome): keyboard operable; "Bayesian" → private-2 + cetsax (= YAML), 2 of 5 sections; "HPC" → 4 (= YAML); "All" → 22; JS disabled → filter hidden, all 22 cards visible; no overflow at 360/768/1280 (1/2/3 columns);
  privacy guard (node, names not printed): 3/3 protected names hidden incl. upper-case and `.git`; private project id hidden; public perl_snippets shown;
  `npm run parity` → /projects/ and /projects/earlier-work/ present; /projects/page/1/ listed as redirect; still missing in this family: /projects/index.xml (P3.6), /categories/projects/* (D-U4).
2026-11-25 · D-21 (user request) · site/src/content/pages/impressum/index.md (`draft: true`, source kept), site/src/layouts/BaseLayout.astro (footer: Impressum link removed; 0.75rem, centred), site/src/styles/global.css (body full-height flex column), migration/urls/approved-drops.txt (new: /impressum/ D-21), migration/tools/url_parity.py (reads approved drops; each must cite an existing decision), docs/migration/DECISIONS.md (D-21) ·
  user: "Remove the impressum from render but keep the source files. Move the footer all the way down to bottom center, keeping it small.";
  `npm run build` (site/) → exit 0, astro check 0 errors / 0 warnings / 0 hints, privacy scan: 28 files, no leakage patterns found; `ls dist | grep -c impressum` → 0; sitemap mentions → 0; built HTML linking /impressum/ → 0;
  `npm run parity` → "present 72 · redirected 1 · dropped (approved) 1 · missing 130"; first run refused the drop until D-21 existed (the citation check works);
  headless Chrome (CDP), / and /projects/ at 1280 and 360 px, light and dark: footer bottom = page bottom (on / = window bottom 800 px; on /projects/ after the content), 12 px text, centred (offset 0 px), no overflow; at 360 px it wraps to two centred lines; keyboard suite → ALL PASS (footer "Back to top" reachable).
  Told the user: the Impressum text cites § 5 TMG/DDG, which can require an Impressum on German sites; their decision.
2026-11-25 · P4.7 added (not started) · docs/migration/ZOTERO-SPEC.md (new: the user's request, wording kept, contact email as a reference to data/zotero.yaml), docs/migration/PLAN.md (P4.7 entry), docs/migration/PROGRESS.md · user request; start after P4.3 unless "start now"; three points to settle at start are listed at the end of the spec (rule 2 people/affiliations, rule 3 number source, email in a tracked file).
2026-11-25 · P4.7 gate · docs/migration/PLAN.md (Phase gate 4 now includes P4.7), docs/migration/PROGRESS.md (D-U15 for the three P4.7 start questions) · user: "yes, it should be part of the gate."
2026-11-25 · P3.2 · ported by the content-porter agent, checked by me: site/src/pages/research/[id].astro, site/src/pages/research/index.astro, site/src/components/content/{ProjectResources,RelatedWriting,ResearchWorkflow}.astro, site/src/content/research/{phoskintime,tirzepatide-pbpk}/index.md → .mdx (3 imports + 3 components; prose byte-identical), site/src/lib/format.ts (`hugoSummary`; `plainSummary` output unchanged), site/src/lib/seo.ts (`schemaTypeJsonLd`), site/src/redirects.json (/research/page/1/); my change: RelatedWriting excludes /posts/ entries as Hugo did; docs/migration/DECISIONS.md (D-22) ·
  `npm run build` (site/) → exit 0, astro check 0 errors / 0 warnings / 0 hints, integrity passed, privacy scan: 32 files, no leakage patterns found;
  `text_parity.py` → /research/ 0.989, /research/phoskintime/ 0.991, /research/tirzepatide-pbpk/ 0.989; only-in-old lines are Hugo chrome (breadcrumb, author line "Abhinav Mishra", list-entry footer); nothing only in new; list summaries match Hugo word for word;
  `head_parity.py /research/ /research/phoskintime/ /research/tirzepatide-pbpk/ /projects/earlier-work/` → all same (incl. JSON-LD BreadcrumbList, BlogPosting, SoftwareSourceCode) except og:locale (intentional) and RSS link (added on single pages; /research/ section feed → P3.6, D-20);
  HEAD-PARITY.md P3.2 spec met: article:section research, no dates, breadcrumbs [Research dossiers, title], SoftwareSourceCode JSON-LD;
  Resources links (skipped by text_parity) compared by the agent: same labels/hrefs/aria-labels as Hugo; private/protected repos: 0 links in dist/research;
  `npm run parity` → the 3 pages present, /research/page/1/ redirected; still missing here: /research/index.xml (P3.6);
  agent's headless Chrome: no overflow in 18 cases (3 pages × 360/768/1280 × light/dark); every link reachable by Tab with outline at 1280 (15/15, 16/16, 14/14); screenshot checked by me (phoskintime 1280 dark).
2026-11-25 · P3.3b (built, not committed: waiting for the user) · site/src/pages/software/index.astro, site/src/pages/software/index/index.astro, site/src/pages/software/tools.json.ts, site/src/components/software/{TransitMap,ToolRow,MetricsNote}.astro, site/src/components/software/QuickSearch.svelte, site/src/components/catalog/MetricBadges.astro (from ProjectCard), site/src/layouts/SoftwareLayout.astro, site/src/lib/tools.ts, site/src/lib/metrics.ts (`metricsObservation`), site/src/lib/taxonomy.ts (MAP_LINES, LINE_TOKEN), site/src/styles/tokens.css (--line-*, --font-display/ui/code), site/src/content/pages/sections/software.md (shortcode lines removed; wording unchanged), site/src/redirects.json (/software/page/1/), site/package.json + package-lock.json (3 @fontsource-variable packages), migration/urls/added.txt (new), migration/tools/url_parity.py (required new URLs), docs (D-23, PLAN P3.3b, SOFTWARE-MAP-SPEC placement) ·
  user answers (AskUserQuestion): old /software/ wording → /software/index/; Phase 4 map → top of /software/index/; fonts → @fontsource packages;
  `npm install @fontsource-variable/{space-grotesk,inter,jetbrains-mono}` → 5.3.0 each, OFL-1.1, 0 vulnerabilities; @font-face rules only on the two software pages (16 each, 0 elsewhere);
  line tokens: contrast ≥ 5.09:1 (light) / ≥ 7.60:1 (dark) on bg and surface;
  `npm run build` (site/) → exit 0, astro check 0 errors / 0 warnings / 0 hints, privacy scan: 38 files, no leakage patterns found;
  map: 36 stops = 36 tags in data; every stop 44×44 px, href /software/index/#<id>, aria-label "<title> — <tag>"; rotated names clear the theme labels (top 415 px > band rule 401 px);
  headless Chrome walkthrough (sw-check.mjs) → 42 PASS, 0 FAIL: no page overflow at 360/768/1280 in both themes (map scrolls in its own box); Tab order skip → header → trigger → map box → stops with visible focus; "/" opens the dialog with the input focused, dialog :modal; "nextflow" → 3 results; Space on a chip sets aria-pressed; Esc closes; focus returns to the trigger / the stop; Enter or a mouse click on a stop opens the dialog filtered to that project (no navigation); Copy writes "pip install phoskintime"; backdrop click closes; "/" in a text field types; dialog fits at 360 px; index filter: "/" focuses the input, "pynet" → 2 rows, HPC chip → 4 rows and 3 empty groups hidden; no JS: trigger and filter hidden, 36 stop links, clicking a stop lands on /software/index/#phoskintime with the row in view, 22 rows visible, copy buttons hidden, pip commands as text;
  first runs found and fixed: index page 27 px too wide at 360 (filter grid column took the input's intrinsic width); rotated names overlapping theme labels; statistics-note sentences joined without spaces;
  `text_parity.py` Hugo /software/ → /software/index/: every Hugo sentence present except chrome ("Home"), the h1/description (on /software/), the filter label (now the chips' accessible name), and the statistic lines (badges, D-19);
  `npm run parity` → present 76 · redirected 3 · dropped 1 · missing 124 (later tasks); /software/index/ listed as a required added URL; /software/index.xml → P3.6;
  `head_parity.py /software/` → same except og:locale (intentional) and RSS link (section feed → P3.6);
  privacy: 0 private-project GitHub links in the two pages and tools.json; the protected names appear only inside docs URLs from projects.yaml and as one private project's id/title, all already public on the Hugo pages (baseline /projects/, /software/).
2026-11-25 · P3.3b review round 1 (still not committed) · site/src/components/software/{TransitMap,ToolRow}.astro, site/src/components/software/QuickSearch.svelte, docs/migration/DECISIONS.md (D-23 addendum) ·
  user: remove the names above the map; widen the dialog on big screens with "Read more" for cut-off descriptions; "Expand" (full-screen dialog) instead of "Open the full index"; index rows: links as minimal icons after the tags, no Methods line (two points clarified with AskUserQuestion);
  `npm run build` (site/) → exit 0, astro check 0 errors / 0 warnings / 0 hints, privacy scan: 38 files, no leakage patterns found;
  review checks (sw-review.mjs) → ALL PASS: no names; 20 project columns (22 − 2 untagged); focused stop shows its tooltip; dialog 1024 px wide at 1280 (was 704); "Read more" buttons = cut-off summaries (0 at 1280, 4 at 768, 22 at 360) and expanding works (aria-expanded true, full text); Expand → full screen (713×868 of 753×900), Collapse → 704 px; no "Open the full index" link in the dialog; index rows: no Methods line, 51 icon links (= data), all named, all ≥ 44×44 px, after the tags; no overflow at 1280 and 360;
  full walkthrough (sw-check.mjs) re-run → 42 PASS, 0 FAIL;
  fixed during the round: icons sat at the far right edge on wide screens (tags row limited to the text width); the expanded dialog showed a second scrollbar (dialog overflow hidden, only the results list scrolls).
2026-11-25 · Plan update for PAGE-DESIGNS.md (not committed: shown to the user first) · docs/migration/PLAN.md (Phase 3 rewritten: every task points to its PAGE-DESIGNS section; text parity, URL parity and no-JS check for every page; new tasks P3.0, P3.H, P3.1b, P3.5a/b, P3.6b, P3.7a/b/c), docs/migration/PROGRESS.md (Phase 3 list; D-U16–D-U25) · user: "Read docs/migration/PAGE-DESIGNS.md … show me the updated plan first". PAGE-DESIGNS.md is untracked (written by the user). Conflicts with earlier decisions (D-19, D-U13, D-21, D-U10, the theme toggle, D-23 fonts, P3.1) are listed as D-U16–D-U21, not decided.
2026-11-25 · PAGE-DESIGNS decisions · docs/migration/DECISIONS.md (D-24), docs/migration/PLAN.md (P3.0 and P3.1b not needed; P3.H = D-19 home + Latest feed; toggle on every page), docs/migration/PROGRESS.md (D-U16–D-U21 decided) · user: "Home remains the same, but with Latest feed displaying. Header remains the same. Footer & Impressum remains the same. All pages have dark/light toggle. Keep the existing fonts as they are right now. Comitted catalogue remains the same, anchors remains the same." Colour tokens kept as in P2.1 as well (recorded in D-24). Still open: D-U22, D-U23, D-U24, D-U25.
2026-11-25 · P3.3b committed · user: "commit." (approval after review round 1) · final `npm run build` (site/) → exit 0, astro check 0 errors / 0 warnings / 0 hints, privacy scan: 38 files, no leakage patterns found; `npm run parity` → present 76 · redirected 3 · dropped (approved) 1 · missing 124 (later tasks), /software/index/ present as a required added URL.
2026-11-25 · P3.H · site/src/components/home/LatestFeed.astro (new), site/src/lib/latest.ts (new), site/src/lib/taxonomy.ts (OUTPUT_KIND_OF, KIND_TOKEN), site/src/styles/tokens.css (--kind-* light/dark), site/src/pages/index.astro (feed below the hero), docs/migration/DECISIONS.md (D-25) ·
  kind colours (python WCAG): light article 5.58/6.09, thesis 8.40/9.16, model 6.65/7.26, software 7.25/7.91; dark 8.31/7.60, 9.51/8.69, 9.02/8.25, 9.61/8.78 (bg/surface);
  rendered feed: 2026-10-05 Post "Following the Funding Graph…" → /blog/funding-collaboration-networks/; 2025-08-13 Post "Indian Struggle for Independence" → /posts/indian-struggle/; 2025 Thesis → /publications/mishra-2025-masters-thesis/; 2025 Model → /publications/mishra-koenig-2025-tirzepatide/; 2025 Software "PhosKinTime" → /research/phoskintime/ (2019 article is 6th, not shown);
  `text_parity.py` / → "Only in NEW" is exactly the Latest feed (heading, 5 rows, "All publications & outputs"); the rest of the home is unchanged (D-19);
  `head_parity.py /` → 0 MISSING/DIFF; `npm run parity` → no new gaps (present 76 · redirected 3 · dropped 1 · missing 124); /publications/ (link target) → P3.4;
  headless Chrome: JS and no-JS × 360/768/1280 × light/dark → 12 PASS (5 rows, no overflow, one-line descriptions); keyboard suite → ALL PASS; date/kind aligned with the title's first line (≤ 1 px);
  fixed during the task: date and kind ran together in text ("2026-10-05Post"), now separated; date/kind aligned with the title's last line on two-line titles (inline-block baseline), now the first;
  `npm run build` (site/) → exit 0, astro check 0 errors / 0 warnings / 0 hints, privacy scan: 38 files, no leakage patterns found.
2026-11-25 · P3.4 · ported by the content-porter agent, checked by me: site/src/pages/publications/{index,[id]}.astro, site/src/components/catalog/OutputCatalog.astro, site/src/components/content/{OutputDetail,RelatedCommentary}.astro, site/src/components/ui/CopyButton.astro, site/src/content/publications/*/index.md → .mdx, site/src/content/pages/sections/publications.md → .mdx, site/src/lib/{seo,taxonomy}.ts, site/src/content.config.ts (optional pdf, data on outputs), migration/tools/head_parity.py (ScholarlyArticle author intentional), docs/migration/DECISIONS.md (D-26) ·
  `npm run build` (site/) → exit 0, astro check 0 errors / 0 warnings / 0 hints, privacy scan: 43 files, no leakage patterns found;
  `text_parity.py`: /publications/ 0.467 (PAGE-DESIGNS redesign: group headings, type eyebrows, card titles, author/venue lines → verbatim citations; draft H1 "References"); detail pages 0.983 / 0.975 / 0.972 (only Hugo breadcrumb and author line differ);
  citations and BibTeX on the list page: 3/3 and 3/3 verbatim (python check against data/outputs.yaml);
  `head_parity.py` detail pages `--strict` → 0 MISSING/DIFF (author intentional per D-U11: [N. Asati, Abhinav Mishra, A. Shukla, T. Singh], [Abhinav Mishra], [Abhinav Mishra, Matthias König]); /publications/: same except og:locale and the section RSS link (P3.6);
  `npm run parity` → present 80 · redirected 3 · dropped 1 · missing 120 (was 76/124: the 4 pages now present); /publications/index.xml → P3.6;
  `validation_parity.py` → 30 PASS · 0 FAIL · 0 SKIP;
  agent's headless Chrome → 76/76: toggle with aria-pressed (mouse and keyboard), copy of the shown format verbatim, "Copy BibTeX" on all 3 detail pages, targets ≥ 44 px, no JS → citations and BibTeX readable and no buttons, no overflow at 360/768/1280 × light/dark, all 4 /publications/#<id> anchors land on their entry.
2026-11-25 · CBC 3.0 + P3.5a (shown to the user, then committed on the user's "commit") · data/conferences.yaml, data/conference_outputs.yaml (user's values verbatim), site/src/content.config.ts (venue, short_name, project), site/src/lib/integrity.ts (N4), migration/tools/validation_parity.py (case N4), docs/migration/CONTENT-MODEL.md (fields, N4 row), site/src/lib/format.ts (formatDateRange), site/src/components/ui/Icon.astro (calendar), site/src/components/catalog/{ConferencePass,ConferenceCatalog}.astro, site/src/components/content/PresentedAt.astro, site/src/pages/conferences/index.astro, site/src/content/pages/sections/conferences.md → .mdx, site/src/content/research/phoskintime/index.mdx (+ <PresentedAt conference="cbc-2026" />), site/src/redirects.json (/conferences/page/1/), docs/migration/DECISIONS.md (D-27) ·
  user choices (AskUserQuestion): /posters/ keeps its 3 posters and skips CBC until a PDF exists; PresentedAt follows the status; notes not shown;
  Hugo compatibility: `ruby scripts/check_site_data.rb` → "Validated 1 public conference entries …"; `ruby scripts/check_relationships.rb` → "… 22 projects, 4 outputs, and 1 conferences."; `hugo --destination <scratch>` → exit 0, CBC card rendered;
  `python3 migration/tools/validation_parity.py` → 31 PASS · 0 FAIL · 0 SKIP (new: conference-output-unknown-project PASS);
  `npm run build` (site/) → exit 0, astro check 0 errors / 0 warnings / 0 hints, privacy scan: 47 files, no leakage patterns found; the "No items found in conferences.yaml" warning is gone;
  `text_parity.py` /conferences/ → 0.622: Hugo's baseline had no entries, so its empty-state lines and the empty "Archive / Attended" group are only in old; only in new: the draft H1 and the CBC pass (all values from the data); /research/phoskintime/ → 0.985: new line "Accepted at CBC 3.0, 9–11 Dec 2026", plus the known Hugo chrome;
  `head_parity.py /conferences/ /research/phoskintime/` → same except og:locale (intentional) and the RSS link (section feed → P3.6);
  `npm run parity` → present 81 · redirected 4 · dropped 1 · missing 118 (was 120: /conferences/ present, /conferences/page/1/ redirected); no new gaps; overall 0 missing only after P3.6–P3.11 (blog, tags, /signal/, feeds);
  headless Chrome (conf-check.mjs) → ALL PASS: JS and no-JS × 360/768/1280 × light/dark: pass #cbc-2026 complete, no empty state, "Poster PDF after the conference" not a link, Official site → https://ibdc.dbt.gov.in/cbc/, notes hidden, no overflow; /conferences/#cbc-2026 lands on the pass; write-up line → /conferences/#cbc-2026; keyboard reaches "Official site" with a focus ring;
  fixed during the task: venue and the "Poster PDF after the conference" note ran into the preceding text (separators added).

2026-11-25 · Decisions D-U1–D-U27 answered · docs/migration/DECISIONS.md (D-28), docs/migration/PLAN.md (P3.6b unblocked, P3.7b waits), docs/migration/PROGRESS.md · user answers quoted in D-28; decided D-U1, D-U2, D-U3, D-U4, D-U6, D-U22, D-U25, D-U26, D-U27; deferred D-U23; affiliation recorded as a confirmed fact; still open D-U5, D-U7, D-U12, D-U15, D-U24 ("Details" added to D-U24).
2026-11-25 · P3.4 follow-up (D-U26, D-U27) · site/src/lib/outputs.ts (new: `outputResources`, `privateProjectIds`, shared), site/src/components/content/OutputDetail.astro (uses it; output unchanged), site/src/components/catalog/OutputCatalog.astro (links row: "Details" → canonical page, then PDF/Code/Data/Documentation/PyPI when present) ·
  `npm run build` (site/) → exit 0, astro check 0 errors / 0 warnings / 0 hints, privacy scan: 47 files, no leakage patterns found;
  rendered links: masters-thesis [Details]; tirzepatide [Details, Code]; phoskintime-software [Code, Documentation, PyPI] (no canonical page, as in Hugo); prostate [Details] = Hugo's list links (output-actions.html) minus DOI, which stays in the meta column; detail page links unchanged (tirzepatide: DOI, Code);
  headless Chrome (pub-check.mjs) → ALL PASS: JS and no-JS × 360/768/1280 × light/dark, every link ≥ 44 px tall, no overflow, links stay visible in the BibTeX view;
  `text_parity.py` /publications/ → 0.467 (unchanged), tirzepatide detail 0.972 (unchanged); `npm run parity` → present 81 · redirected 4 · dropped 1 · missing 118 (unchanged).
2026-11-25 · D-U12, D-U15, affiliation dates · docs/migration/DECISIONS.md (D-29), docs/migration/ZOTERO-SPEC.md (start questions marked settled), docs/migration/PROGRESS.md · user answers quoted in D-29; `gh repo view --json visibility` → PRIVATE; still open D-U5, D-U7, D-U24 (and D-U23 deferred).
2026-11-25 · D-U12 correction (D-30): statistics collected on every deploy · migration/cutover/workflows/deploy.yml (5 metrics steps from hugo.yaml + weekly schedule), migration/cutover/tests/test_metrics_workflow.py (new, post-cutover version), migration/cutover/CUTOVER.md (scripts move, test swap), site/src/pages/metrics/software.json.ts (new), migration/urls/added.txt (/metrics/software.json), docs/migration/DECISIONS.md (D-30) ·
  user: "the new deploy needs to collect the statistics on each build, I misunderstood if your local builds are doing that.";
  step comparison (python, yaml.BaseLoader) hugo.yaml vs deploy.yml → the 5 metrics steps "same"; collect runs before `npm run build`; `on.schedule` = 17 3 * * 0;
  post-cutover test on a scratch copy (deploy.yml + new test) → `unittest` 2 tests OK; current `python3 -m unittest discover -s tests` → 79 tests OK;
  `npm run build` (site/) → exit 0, 0 errors / 0 warnings, privacy scan: 48 files, no leakage patterns found; `cmp dist/metrics/software.json ../data/metrics.json` → identical;
  `npm run parity` → present 81 · redirected 4 · dropped 1 · missing 118; /metrics/software.json required (added.txt) and present.
2026-11-25 · P3.5b · site/src/pages/presentations/index.astro, site/src/pages/posters/index.astro (new routes), site/src/pages/[...path].astro (skips them; head props via `pageHead`), site/src/lib/pages.ts (new), site/src/lib/gallery.ts (new: REPORTS, thumbnails), site/src/lib/data-order.ts (new), site/src/components/gallery/{PosterFrame,PosterCard,PosterStrip,TalkList,ReportList}.astro (new), site/src/content/pages/posters/index.md → .mdx (shortcodes → <PosterCard>; text unchanged), site/src/assets/posters/*.png (3 thumbnails), site/src/styles/tokens.css (paper tokens), docs/migration/DECISIONS.md (D-31) ·
  thumbnails: `pdftoppm -png -f 1 -l 1 -singlefile -scale-to 720 static/images/posters/<file>.pdf site/src/assets/posters/<id>` → 3 PNGs (146 KB, 201 KB, 396 KB); PDFs untouched (`git status static/` clean);
  `npm run build` (site/) → exit 0, astro check 0 errors / 0 warnings, privacy scan: 48 files, no leakage patterns found;
  anchors (python over dist): all 18 conference_outputs.url targets found exactly once; every Hugo id on both pages still present (incl. #1-…/#2-…/#3-poster-… headings and #report-complex-systems-in-bioinformatics);
  PDFs: 6 links on /posters/, 17 on /presentations/, all exist in dist and are byte-identical to static/ (filecmp); every PDF Hugo linked on the two pages is still linked;
  `text_parity.py` /posters/ → 0.930: only in old = Hugo chrome (breadcrumb "Home", date/author line); only in new = eyebrow, the venue lines, "Reports" + two report titles; poster headings and texts verbatim;
  `text_parity.py` /presentations/ → 0.580: Hugo's H1 "Talks & Presentations" → eyebrow + draft H1 "Gallery"; the "Preview not available. / Open PDF / 📥 Download" lines are gone (previews dropped per PAGE-DESIGNS); the 14 titles are present, in Hugo's order, each followed by "PDF ↓"; new: strip titles, the section headings, the 3 reports;
  `head_parity.py /presentations/ /posters/` → 0 MISSING/DIFF (og:locale intentional, RSS link added, as before);
  `npm run parity` → present 81 · redirected 4 · dropped 1 · missing 118 (unchanged; both pages were already present);
  headless Chrome (gallery-check.mjs) → ALL PASS (29): JS and no-JS × 360/768/1280 × light/dark on both pages (3 thumbnails decoded, 14 talks with download links, 3 reports, no link under 44 px, no overflow); 4 anchor URLs land on their element; keyboard reaches 8 card links with a focus ring, frames skipped; screenshots checked (presentations 1280 light, posters 1280 dark);
  found during the task: getCollection() orders data entries by id → `inDataOrder()`; titles and "PDF ↓" ran together in text → separated. Note for later: OutputCatalog's "data order within a year" also relies on getCollection() order (same order today by coincidence).
2026-11-25 · P3.5b follow-up (D-32): meaningful report names · site/src/lib/gallery.ts (3 titles), docs/migration/DECISIONS.md (D-32) ·
  user: "Give meaningful names to the reports."; names taken from each report's abstract/introduction (`pdftotext -l 2`);
  `npm run build` (site/) → exit 0, 0 errors / 0 warnings, privacy scan: 48 files, no leakage patterns found;
  `text_parity.py` /posters/ → 0.881 (was 0.930: Hugo's heading "Report: Complex Systems in Bioinformatics" replaced as asked; anchor #report-complex-systems-in-bioinformatics present once); /presentations/ → 0.576;
  headless Chrome (gallery-check.mjs) → ALL PASS (29), no overflow with the longer names at 360/768/1280.
2026-11-25 · P3.6 · site/src/pages/blog/index.astro, site/src/components/blog/{NotebookList,PostPage}.astro, site/src/pages/{blog,posts}/[slug].astro, site/src/lib/blog.ts, site/src/lib/feeds.ts, site/src/pages/index.xml.ts, site/src/pages/[feed]/index.xml.ts, site/src/pages/[taxonomy]/[term]/index.xml.ts (all new), site/src/components/content/{Figure,Video}.astro (new), site/src/content/blog/funding-collaboration-networks/index.md → .mdx (7 shortcodes → components; text unchanged), site/src/layouts/BaseLayout.astro (`rss` prop), section pages projects/research/software/publications/conferences (own feed in head), site/src/lib/format.ts (formatLongDate, formatDayMonth), site/src/redirects.json (+28 → /blog/), site/scripts/sync_static.py (assets/blog → public/blog), site/src/styles/prose.css (long links wrap), .gitignore (/site/public/blog/), migration/cutover/CUTOVER.md (git mv assets/blog), docs/migration/DECISIONS.md (D-33) ·
  `npm run build` (site/) → exit 0, astro check 0 errors / 0 warnings, privacy scan: 102 files, no leakage patterns found;
  `python3 migration/tools/head_parity.py /blog/funding-collaboration-networks/ /posts/indian-struggle/ --strict` → 0 MISSING/DIFF (og:locale intentional, RSS link added) — the P3.6 acceptance command passes;
  `head_parity.py /blog/ /projects/ /research/ /software/ /publications/ /conferences/` → 0 MISSING/DIFF; the section RSS links that were DIFF since P3.1–P3.5a are now same;
  feeds (python over baseline vs dist, every non-signal index.xml): 23 of 23 present and well-formed; channel titles and item links equal and in Hugo's order, except /index.xml without /impressum/ (D-21);
  `npm run parity` → present 114 · redirected 32 · dropped 1 · missing 57 · broken redirects 0 (was 81/4/1/118); the remaining missing are later tasks (/portfolio/, /search/, /sitemap.xml, /404.html, /photo.png, the Hugo CSS bundle, /signal/…);
  `text_parity.py`: /blog/funding-collaboration-networks/ 0.998 and /posts/indian-struggle/ 0.994 (only Hugo's breadcrumb and author line differ; new: section link, "date · N min read", hidden "Tags" heading); /blog/ 0.727 (draft H1, filter, year/date/reading-time rows; Hugo's row description and lower-case tag lines replaced by "category · #tags", per PAGE-DESIGNS);
  `validation_parity.py` → 31 PASS · 0 FAIL · 0 SKIP;
  headless Chrome (blog-check.mjs) → ALL PASS (45): /blog/ and both posts at JS/no-JS × 360/768/1280 × light/dark (rows, years, filter only with JS, 6 figures loaded with width/height, video, tags, no overflow); filter "#history", "network platform", "research funding" → 1 row, "zzz" → empty message and 0 years, "" → all; status text in the live region; keyboard reaches RSS, the filter and the posts; /tags/history/, /categories/projects/, /posts/ land on /blog/;
  found and fixed: separators marked aria-hidden made "Projects#network-science" and "5 October 20266 min read" for screen readers; a written-out URL overflowed the post at 360 px; site/public/blog/ was not gitignored (9.7 MB of synced media).
2026-11-25 · P3.6b (built, not committed: shown to the user first, per D-28) · site/src/components/blog/PostPage.astro (Article layout), site/src/components/blog/{ArticleContents,ArticleAside}.astro (new) ·
  `npm run build` (site/) → exit 0, astro check 0 errors / 0 warnings, privacy scan clean;
  `head_parity.py /blog/funding-collaboration-networks/ /posts/indian-struggle/ --strict` → 0 MISSING/DIFF;
  `text_parity.py` → 0.989 / 0.975: post text verbatim; only in new = section link, "date, N min read", the rail (Tags, Share, Email/LinkedIn/X, Next post, All posts) and the share URL;
  `npm run parity` → unchanged (present 114 · redirected 32 · dropped 1 · missing 57);
  headless Chrome (article-check.mjs) → ALL PASS (26): both posts at JS/no-JS × 360/768/1280 × light/dark: 3 columns from 76rem (1 below), body column 720 px with 21 px serif (18 px on phones), contents (11 H2s on the funding post; none on the short post) open on wide screens and closed under 76rem with JS, progress bar only with JS and aria-hidden, Copy link only with JS, next post → /posts/indian-struggle/, no overflow; scrolling to #institutions-form-another-network marks it in the rail (aria-current=location), progress 0.50, sticky rail at 32 px; 12 contents stops reachable by keyboard with a focus ring;
  fixed during the task: title and date of the next-post card ran together in text.
2026-11-25 · P3.6b committed · user: "commit." (approval after review) · docs/migration/DECISIONS.md (D-34).
2026-11-25 · P3.10 · site/src/components/content/ResearchNetwork.astro, site/src/components/content/ResearchNetworkPlot.svelte (new), site/src/assets/photo.png (copy of Hugo assets/photo.png), site/src/content/pages/about/index.md → .mdx (Hugo's `{{< research-network >}}` line removed; `<img …>` self-closed for MDX; no wording change), docs/migration/PLAN.md (P3.7a, P3.10), docs/migration/DECISIONS.md (D-35) ·
  first built as a hand-written SVG and shown on /about/ (12/12 browser checks, text view verbatim); then, at the user's request mid-task, redrawn with svelteplot and taken off the page;
  `cmp assets/photo.png site/src/assets/photo.png` → identical;
  svelteplot version verified on /about/ before removal: colours = site tokens in the rendered SVG (stroke: var(--color-border), fill: var(--color-bg), …), nodes at translate(125, 60) and (375, 60) in a 500 × 170 viewBox, portrait served from /_astro/…webp, labels under the nodes, graph hidden below 30rem, no overflow at 360/1280 (screenshots checked in light and dark);
  after removal: `npm run build` (site/) → exit 0, astro check 0 errors / 0 warnings, privacy scan: 103 files, no leakage patterns found; `grep -rln ResearchNetwork site/src` → only the two component files and lib/network.ts;
  `text_parity.py` /about/ → 0.861: only in old = Hugo chrome (Home, description, date line) and the research-connections section (removed by the user, D-35); the rest of /about/ unchanged;
  `validation_parity.py --only network-duplicate-id network-missing-center-image network-missing-person-image network-unknown-target network-missing-label` → 5 PASS (the data is still validated on every build).
2026-11-25 · P3.7a (built, not committed: shown to the user first) · site/src/pages/about/index.astro (new route), site/src/lib/pages.ts (/about/ in DEDICATED_PAGE_PATHS), site/src/content.config.ts (optional pages `headline`), site/src/content/pages/about/index.mdx → index.md (greeting block removed, first H2 moved to `headline`; no other change) ·
  `npm run build` (site/) → exit 0, astro check 0 errors / 0 warnings, privacy scan: 103 files, no leakage patterns found;
  `text_parity.py` /about/ → 0.852: body verbatim incl. "Beyond research" and "Collaboration"; only in old = Hugo chrome (Home, description line, date line), "Hi there" + "— a waving hello." (now "Hi there.", PAGE-DESIGNS) and the research-connections section (D-35); only in new = "Hi there." and the Email/LinkedIn/GitHub/CV links;
  `head_parity.py /about/` → 0 MISSING/DIFF (og:locale intentional, RSS link added — unchanged);
  headless Chrome (about-check.mjs) → ALL PASS (14): JS/no-JS × 360/768/1280 × light/dark: one H1 = the headline, portrait loaded with 20 px radius (340 px wide from 60rem, 192 px below), pull-quote H2 34 px in the accent colour, body 22/20 px (20/18 px on phones), 4 links ≥ 44 px, side column sticky from 60rem, no overflow; scrolled: portrait column stays at 32 px; keyboard reaches Email, LinkedIn, GitHub, CV with a focus ring.
2026-11-25 · P3.7a committed · user: "commit." (approval after review; the portrait tile was added before the approval) · docs/migration/DECISIONS.md (D-36).
2026-11-25 · P3.7c (P3.7b skipped: waits for the user's CV details, D-28) · site/src/pages/gallery/index.astro, site/src/lib/photos.ts (new), site/src/pages/[...path].astro (Title Case tags below the text), site/src/lib/pages.ts (/gallery/ dedicated; article:tag Title Case), site/src/lib/format.ts (hugoSummary: whole paragraphs, blockquote markers), docs/migration/DECISIONS.md (D-37) ·
  `npm run build` (site/) → exit 0, astro check 0 errors / 0 warnings, privacy scan: 103 files, no leakage patterns found;
  gallery images (python over baseline vs dist): 38 vs 38, same URLs in the same order;
  `text_parity.py` /gallery/ → 1.000; /biobaes/ → 0.969 (only Hugo's breadcrumb and date/author line differ; new: hidden "Tags" heading; the tag list now matches);
  `head_parity.py` on all 20 built HTML pages (/, /about/, /projects/, /projects/earlier-work/, /research/ + 2, /software/, /publications/ + 3, /conferences/, /blog/ + 2 posts, /presentations/, /posters/, /gallery/, /biobaes/) → 0 MISSING/DIFF; /biobaes/ had description and article:tag DIFF before this task (generic route), now same;
  `npm run parity` → present 114 · redirected 32 · dropped 1 · missing 57 (unchanged);
  headless Chrome (gal-check.mjs) → ALL PASS (24): /gallery/ 38/38 photos decoded with the Hugo alt text, 1/2/4 columns at 360/768/1280, no overflow; /biobaes/ tags "Initiative, Bioinformatics, Community"; JS and no-JS, light and dark.
2026-11-25 · P3.8 · site/src/pages/search/index.astro (new), site/src/layouts/BaseLayout.astro (named `head` slot), docs/migration/DECISIONS.md (D-38) ·
  `npm run build` (site/) → exit 0, astro check 0 errors / 0 warnings; Pagefind 1.6.0 "Indexed 21 pages" (the 32 pages "without an <html> element" are the meta-refresh redirect stubs); privacy scan: 104 files, no leakage patterns found;
  `head_parity.py /search/` → 0 MISSING/DIFF; `text_parity.py` /search/ → 1.000; `npm run parity` → present 115 · redirected 32 · dropped 1 · missing 56 (/search/ no longer missing);
  headless Chrome (search-check.mjs): /search/?q=phoskintime → 5 results incl. /research/phoskintime/ and its #overview sub-result, input prefilled, input background = page background, no overflow, at 360/1280 × light/dark; header box on /about/ → /search/?q=tirzepatide with 5 results; typing "gallery" → 3 results; no JS → H1, no UI, noscript message; "Built with Astro" (footer) → 0 results. "Back to top" and "Skip to content" returned 1 result each: a python scan of every indexed <main> finds neither phrase, only the separate words ("back", "top") in two posts and /software/index/ — Pagefind matches words, so the header and footer are not indexed;
  after the check: match highlights restyled with tokens (build re-run, rule present in dist).
2026-11-25 · P3.9 · site/scripts/social_cards.py (no card for /posts/ entries), site/src/layouts/BaseLayout.astro (image fallback to site.png when the file is missing), docs/migration/DECISIONS.md (D-39) ·
  Ruby vs Python: `ruby <scratch copy of scripts/generate_social_cards.rb writing to the scratchpad>` → "Generated 12 social-card SVG sources"; python compare → all 12 shared SVGs identical after whitespace normalisation; only extra in Python was blog-indian-struggle (removed: Hugo had none);
  `npm run build` (site/) → prebuild "social_cards: 12 SVG cards", "12 PNGs rendered"; astro check 0 errors / 0 warnings; privacy scan: 103 files, no leakage patterns found;
  og:image (python over dist): 22 built pages, every og:image target exists in dist (site.png on 12 pages, 9 section/dossier/publication cards, the funding post's figure);
  `head_parity.py` on the 21 pages Hugo also had → og:image, twitter:image, twitter:card same on all; 0 MISSING/DIFF;
  fallback test: temporary `image: /images/social/does-not-exist.png` on /gallery/ → build warns "[BaseLayout] /gallery/: image … not found, using /images/social/site.png" and og:image = site.png; file restored with `git checkout`, clean rebuild;
  the 10 D-U7 card PNGs all present in dist; `npm run parity` → present 115 · redirected 32 · dropped 1 · missing 56 (unchanged).
2026-11-25 · P3.7b (built, NOT committed: waits for the user's "approved"; source of wording changed by the user from content/portfolio/_index.md to docs/migration/CV-CONTEXT.md §3–§9) · data/cv.yaml (new), data/outputs.yaml (+acthermal-tumor-software, additive), site/src/content.config.ts (cv, cvOutputs), site/src/lib/{taxonomy.ts (CV_KINDS incl. teaching), integrity.ts, site.ts (cvUpdated), cv.ts (new)}, site/src/components/cv/{CvTimeline,SelectedOutputs}.astro, site/src/pages/portfolio/index.astro (new), site/src/redirects.json (/portfolio/page/1/), site/scripts/check_public_build.py (forbidden strings on /portfolio/), docs/CV-DECISIONS.md (new, for review) ·
  checks: `gh api repos/bibymaths/<name> --jq .private` → false for bachelor_thesis, phoskintime, liver_prediction, poster_nscb16, acthermal_tumor, tirzepatide-model (protected names checked first, none queried); matthiaskoenig/tirzepatide-model fork=false, bibymaths fork of it; Zenodo concept DOIs 15334702 (PhosKinTime), 14976788 (tirzepatide); JIB "Joint First Authors." from PMC JATS (De Gruyter page blocked: 202/405);
  `npm run build` (site/) → exit 0, astro check 0 errors / 0 warnings, privacy scan: 106 files, no leakage, forbidden strings absent from portfolio/index.html; negative test on a scratch copy (two injected forbidden strings; page removed) → exit 1 with both messages;
  `npm run parity` → present 116 · redirected 33 · dropped 1 · missing 54 (was 115/32/56: /portfolio/ and /portfolio/page/1/ closed; no new gaps);
  `head_parity.py /portfolio/` → 0 MISSING/DIFF; `text_parity.py` /portfolio/ → 0.293 (intentional: WEB bullets replaced by CV-CONTEXT text; header intro, research profile, competencies and the publications/software line verbatim);
  cv.yaml strings vs CV-CONTEXT/WEB (python) → all found except the coursework line (source note "(union across CVs…)" dropped) and spaced date ranges (user's example);
  headless Chrome (shot.mjs, scratchpad) /portfolio/ 1280 and 390 px × light/dark, and 390 no-JS → no overflow, 1 H1, 14 rows, images loaded, chips hidden without JS.
2026-11-25 · P3.7b committed · user: "commit." (approval after review of docs/CV-DECISIONS.md, the cv.yaml content and the screenshots; §12 defaults kept, incl. tirzepatide "(2025)", the J1 note wording and acthermal-tumor in outputs.yaml) · docs/migration/DECISIONS.md (D-40). docs/migration/CV-CONTEXT.md left untracked (it holds a protected repository name, application targets and referee surnames).
2026-11-25 · P3.11 (partial, left open: privacy auditor reported FINDINGS) · site/src/pages/404.astro (new), site/src/pages/photo.png.ts (new), site/src/layouts/BaseLayout.astro (`path` prop for the canonical URL), site/astro.config.mjs (copy sitemap-index.xml → sitemap.xml), site/src/redirects.json (9 /signal/ pages → /), migration/urls/approved-drops.txt (41 /signal/ files per D-28, Hugo stylesheet per D-41), docs/migration/DECISIONS.md (D-41) ·
  user choices (AskUserQuestion): Hugo stylesheet = approved drop; lychee via podman container;
  `npm run build` (site/) → exit 0, astro check 0 errors / 0 warnings, privacy scan: 117 files, no leakage patterns found;
  `npm run parity` → present 119 · redirected 42 · dropped (approved) 43 · missing 0 · broken redirects 0 (was missing 54) ✔;
  lychee 0.24.2 (podman, docker.io/lycheeverse/lychee@sha256:ff0724c1…, --network=none, dist read-only, CI arguments `--offline --root-dir … --index-files index.html`) → 1258 total, 937 OK, 0 errors, 321 excluded (external) ✔; negative test (planted /no-such-page/ link in a scratch copy) → exit 2, "File not found" ✔;
  404: dist/404.html exists, title "404 Page not found", canonical and og:url https://bibymaths.github.io/404.html (= Hugo), text_parity 1.000, not in Pagefind ✔;
  `cmp dist/photo.png src/assets/photo.png` → identical; `cmp dist/sitemap.xml dist/sitemap-index.xml` → identical; head_parity / /about/ /portfolio/ /blog/ /research/phoskintime/ → 0 MISSING/DIFF;
  privacy-auditor → FINDINGS (none introduced by P3.11): protected names in docs URLs/ids on the built site (D-U28), CV-sensitive strings in tracked files since 7446cda (D-U29), GPS EXIF in 12 gallery photos (D-U30); notes: CV affiliations come from the user's untracked CV-CONTEXT.md; /photo.png metadata. Re-checked by me (counts only, no names printed): names in 3/5/4 dist files vs 2/2/2 in the Hugo baseline; 12 gallery images with GPS lat+lon.
  Not done until the auditor is CLEAN: tick P3.11, create migration/urls/parity-enforced.
2026-11-25 · D-42 privacy fixes (P3.11 audit findings 1–3) · site/src/lib/privacy.ts (privateAliases, publicProjectId, realProjectId), site/src/lib/tools.ts, site/src/components/catalog/ProjectCard.astro, site/src/components/software/ToolRow.astro, site/src/pages/metrics/software.json.ts, site/scripts/check_public_build.py, docs/CV-DECISIONS.md, docs/migration/DECISIONS.md (D-40 lines, D-42) ·
  user: "stop showing docs links and ids for private projects. Fix the CV details in tracked files. Let the metdata in gallery pictures be";
  `npm run build` (site/) → exit 0, 0 errors / 0 warnings, "Privacy scan: 117 files, no leakage patterns found (3 protected repositories); no protected names; forbidden strings absent from portfolio/index.html" (bare-name rule active);
  aliases: id="private-1…4" on /projects/ and /software/index/, tools.json ids private-1…4 with no docs, data-tool private-n on /software/; protected names in dist (python, counts only) → 0 files (was 3/5/4);
  metrics: `core.validate()` on dist/metrics/software.json → OK; equals `core.json_text()` of the same filter → True; projects 20 → 18; summary zenodo 137 (11 projects);
  negative test (scratch copy: one protected name upper-cased into /blog/, two forbidden strings into /portfolio/) → exit 1, "protected repo #2: name appears in the page", "forbidden string #7", "#8";
  tracked files (git ls-files | grep) → no forbidden strings or source-CV codes outside the untracked CV-CONTEXT.md;
  `npm run parity` → missing 0 (unchanged); lychee (podman) → 937 OK, 0 errors, 315 excluded (6 docs links fewer).
2026-11-25 · D-44 (second P3.11 privacy audit) · site/scripts/check_public_build.py (forbidden strings from config/cv-forbidden.local.txt or CV_FORBIDDEN; no hashes), .gitignore, .github/workflows/astro-ci.yml (CV_FORBIDDEN secret on the build step), site/src/content/pages/about/index.md (link target only), site/src/lib/integrity.ts (/projects/#anchor check), docs/migration/DECISIONS.md (D-44) ·
  privacy-auditor (2nd run) → FINDINGS: (1) a private project's title spells protected repo #1 without separators (user decision, D-U31); (2) /about/ link to an old private anchor (fixed); (3) hashed CV strings recoverable (fixed); gallery D-43: no coordinates anywhere ✔;
  `npm run build` (site/) → exit 0, 0 errors / 0 warnings, "no protected names; 9 forbidden strings absent from portfolio/index.html";
  negative tests (scratch copy with forbidden string #8 planted in /portfolio/): local file → exit 1 "#8"; `CV_FORBIDDEN=<#8 + a dummy line>` → exit 1 "#1"; `CV_FORBIDDEN=` (empty secret) → exit 0 "check skipped (no list)";
  anchor check: old link restored temporarily → `astro build` exit 1 "link /projects/#… has no target"; restored → build exit 0, /about/ links /projects/#private-1;
  `npm run parity` → missing 0.
2026-11-25 · D-46 + D-43 · site/src/lib/privacy.ts (squash, publicTitle), site/src/lib/{tools,software}.ts, site/src/components/catalog/ProjectCard.astro, site/src/components/content/ProjectResources.astro, site/scripts/check_public_build.py (separator-insensitive names), site/scripts/gallery_places.py (new), site/src/data/gallery-places.json (new), site/src/lib/photos.ts, site/src/pages/gallery/index.astro, docs/CV-DECISIONS.md, docs/migration/{DECISIONS,PROGRESS}.md ·
  user (AskUserQuestion): neutral title; rewrite unpushed commits only (D-45, blocked at the permission prompt, user runs it); gallery "Places only, no year" + one-by-one list for the rest;
  `npm run build` (site/) → exit 0, 0 errors / 0 warnings, "no protected names; 9 forbidden strings absent";
  /projects/: private-2 → "Private project (Dynamic Signalling & Regulatory Systems)"; negative test (scratch copy: protected name #1 as "Word Word" in /blog/) → exit 1 "protected repo #1"; tracked docs/site → 0 separator variants of protected names;
  gallery: `gallery_places.py --geonames <scratch>` → 12 photos with a place (Helsinki, Berlin, Kleinmachnow ×2, Tallinn ×2, Kiel ×2, Königs Wusterhausen, Dharamsala ×2, Magdeburg); stdlib EXIF vs Pillow → 0 mismatches; dist/gallery: 12 figcaptions, 0 <time>; no coordinates in any written file;
  `npm run parity` → missing 0; lychee (podman) → 937 OK, 0 errors.
2026-11-25 · D-45 done by the user + D-U33 · site/src/data/gallery-places.user.json (new), site/src/pages/gallery/index.astro (credit line), docs/migration/{DECISIONS,PROGRESS}.md ·
  rewrite check: `git merge-base --is-ancestor origin/astro-migration HEAD` → yes; `git log -p origin/astro-migration..HEAD | grep -c <CV strings, hash>` → 0; `git diff --stat refs/original/refs/heads/astro-migration HEAD` → only docs/migration/DECISIONS.md;
  user places (26, verbatim): photo1,10–13 Dharamshala · 14–15 Bir · 16–21, 3–7 Shimla · 2 Dumehar · 24–26 Leipzig · 27–28 Berlin · 8–9 Mcleodganj; no overlap with the 12 GPS places;
  `npm run build` (site/) → exit 0, 0 errors / 0 warnings, privacy scan clean; dist/gallery: 38 of 38 figcaptions.
2026-11-25 · gallery spelling + 3rd P3.11 privacy audit · site/src/data/gallery-places.user.json ("Dharamsala" for the user's 5 photos, user request), docs/migration/{DECISIONS,PROGRESS}.md ·
  privacy-auditor (3rd run) → site/dist clean (no protected names incl. Pagefind, no CV strings, no private links/ids/docs, no coordinates); FINDINGS only in tracked text/unpushed history: F1 protected repo #1 (title form) added in unpushed commits cba68b4 and 98ca40e (removed from the tree by D-46), F2 forbidden string #8 quoted in the D-44 log line (9c878d0) → replaced by a placeholder in the tree; history: user decision D-U34;
  `npm run build` (site/) → exit 0, 0 errors / 0 warnings, privacy scan clean; /gallery/: 7 × "Dharamsala, India", 0 × "Dharamshala".
2026-11-25 · P3.11 closed · migration/urls/parity-enforced (new, empty), docs/migration/{DECISIONS (D-47),PROGRESS}.md ·
  2nd rewrite (D-U34) run by the user; verified: origin/astro-migration ancestor of HEAD; tree = pre-rewrite HEAD (`git diff --stat refs/original/… HEAD` empty); added lines in origin..HEAD (50 commits): protected names 0, old CV quotes/hashes 0, CV strings of 6+ chars only inside `fontFamily` (bdfdf69, chance substring);
  acceptance: `npm run build` (site/) → exit 0, 0 errors / 0 warnings / 0 hints, Pagefind 22 pages, privacy scan clean ("no protected names; 9 forbidden strings absent") ✔;
  `npm run parity` → exit 0, present 119 · redirected 42 · dropped (approved) 43 · missing 0 · broken redirects 0 ✔;
  lychee 0.24.2 (podman, CI arguments, --network=none) → exit 0, 937 OK, 0 errors ✔; dist/404.html exists (Hugo text and canonical) ✔;
  privacy auditor: 3rd run site/dist clean; its two history findings resolved by the rewrite (verified above) ✔;
  `python3 migration/tools/validation_parity.py` → 31 PASS · 0 FAIL · 0 SKIP.
  Still open before cutover (not part of P3.11): D-U24 draft labels.
2026-11-25 · Phase gate 3 PASSED · docs/migration/PROGRESS.md (current phase → 4) ·
  `npx astro check` (site/) → 0 errors, 0 warnings, 0 hints;
  `npm run build` (site/) → exit 0, Pagefind 22 pages, privacy scan: 117 files, no leakage, no protected names, 9 forbidden strings absent from portfolio/index.html;
  `python3 ../migration/tools/validation_parity.py` → 31 PASS · 0 FAIL · 0 SKIP;
  `npm run parity` → present 119 · redirected 42 · dropped (approved) 43 · missing 0 · broken redirects 0;
  lychee (not installed locally; podman lycheeverse/lychee 0.24.2, CI arguments, D-41) → 1253 total, 937 OK, 0 errors;
  phase-reviewer → Overall PASS (every P3.H, P3.1, P3.2, P3.3b, P3.4–P3.11 criterion and gate 3; also no-JS on 21 pages, no overflow in 126 cases, keyboard walk on 16 pages, text parity on 23 pages);
  privacy-auditor → CLEAN (dist incl. decompressed Pagefind, tracked files, 51 unpushed commits); url-parity-auditor → PASS (204/204 accounted, 42 stubs correct, feeds and /sitemap.xml present, 0 broken /projects/# anchors).
  Reviewer notes for later (not gate failures): (1) latest.ts and OutputCatalog.astro rely on getCollection id order instead of inDataOrder (correct today by chance); (2) unrecorded dropped heading anchors on /portfolio/ (#education, #research-experience, #open-science--community, #awards--honours), /about/ (old H2 id, now the H1) and /conferences/ (#attended-conferences only when non-empty), none linked anywhere; (3) docs/migration/CV-CONTEXT.md is untracked but not gitignored; (4) commit 1c597c9 message lacks the migration(P…) format; (5) D-U24 and D-U7 still open (D-U24 blocks cutover). Auditor notes: tag/category feed links point at redirect stubs (as Hugo's did); Pagefind's bundled WASM contains its own CI build paths.
2026-11-25 · P4.1 (snapshot part; left open for the user's candidate review, D-U35) · site/src/data/github-snapshot.json (new) ·
  `gh auth status` → logged in as bibymaths (token from `gh auth token`, never written);
  `npm run snapshot` (site/) → exit 0, "18 repos fetched, 0 errors", 12 candidates printed (not written into the site);
  snapshot check (python): 18 repos, 0 private project ids, 0 protected names in any case/separator form, keys sorted (= json.dumps sort_keys), generated_at 2026-11-25T08:12:57Z;
  `npm run build` (site/) → exit 0, 0 errors / 0 warnings, privacy scan clean (snapshot not rendered yet; P4.3).
2026-11-25 · P4.1 done · data/projects.yaml (+4 projects, additive), site/src/data/github-snapshot.json, docs/migration/{DECISIONS (D-48),PROGRESS}.md ·
  repos checked first: `gh api repos/bibymaths/{KinOpt,curvefit-stats,neuralopt,noisecov}` → private=false, fork=false, not archived; none in config/private-repositories.txt; PyPI curvefit-stats 0.1.1 and neuralopt 0.7.0 link to the user's repos; docs sites 200 (noisecov: none);
  `git diff data/projects.yaml` → 55 insertions, 0 deletions; `ruby scripts/check_projects.rb`, `check_site_data.rb`, `check_relationships.rb` → OK;
  `npm run snapshot` (site/) → "22 repos fetched, 0 errors" (new: kinopt ★0/60 commits, curvefit-stats ★0/22, neuralopt ★0/67, noisecov ★0/9);
  `npm run build` (site/) → exit 0, 0 errors / 0 warnings, privacy scan clean; the 4 projects on /projects/, /software/index/ and tools.json, 3 on the transit map (noisecov has no tag);
  `npm run parity` → missing 0; headless Chrome /software/ 1280 and 360 px → no page overflow (map scrolls inside its box, D-U36).
2026-11-25 · P4.2 · site/src/lib/software.ts (private aliases in excluded/point ids), site/src/lib/integrity.ts (snapshot coverage), docs/migration/{DECISIONS (D-49),PROGRESS}.md ·
  merge check (temporary endpoint dumping getSoftwareMapData(), deleted before commit): 22 points, 4 private projects excluded (as private-1…4); 0 mismatches against src/data/github-snapshot.json (stars, commits total/12 mo, last push, language, latest release) and projects.yaml (date = started or GitHub created month, dateSource, href = detail_url → docs → repo → DOI); 0 private points; generatedAt 2026-11-25T08:22:19Z, window 365 days;
  privacy: the first dump (raw private ids in `excluded`) failed the privacy scan ("protected repo #1/#2") → aliases added → scan clean;
  negative tests (snapshot edited, then `git checkout`): kinopt removed → "[integrity] projects.yaml: kinopt: public repository not in src/data/github-snapshot.json"; stale "ghost-project" → warning; entry on a private project id → "Site integrity check failed (1 problem) … belongs to a private project", exit 1; stars "many" → "github-snapshot.json does not match the expected shape: repos.phoskintime…", exit 1;
  `npm run build` (site/) after restore → exit 0, 0 errors / 0 warnings, no [integrity] warnings, privacy scan clean.
2026-11-25 · D-50 /software/ compact transit map · site/src/components/software/TransitMap.astro, docs/migration/{DECISIONS (D-50),PROGRESS}.md ·
  comparison page /software/map-compare/ (temporary: noindex, not in sitemap or Pagefind; deleted) → user "approved";
  headless Chrome /software/ (light, dark, no-JS) → page never overflows; map at 1280 px: 43 px columns, no sideways scroll; 768 px: 26 px, no scroll; 360 px: phone layout (current map scrolled at all three);
  keyboard (CDP Tab walk): 360 px → 23/23 project links reached, all with visible focus, names "<title> — <methods>"; 1280 px → 41 stops + the region reached, visible focus;
  `npm run build` (site/) → exit 0, 0 errors / 0 warnings, privacy scan clean; `npm run parity` → missing 0; lychee (podman) → 966 OK, 0 errors; sitemap has no map-compare URL.
2026-11-25 · P4.3 · site/src/pages/software/index/index.astro (SoftwareMapSection after the header), site/src/components/map/SoftwareList.astro (Domain column), site/src/components/map/SoftwareMapPlot.svelte (figure margin, SVG max-width, no-JS min-height), docs/migration/{DECISIONS (D-51),PROGRESS}.md ·
  `npm run build` (site/) → exit 0, 0 errors / 0 warnings / 0 hints, no [integrity] warnings, privacy scan clean;
  HTML: table caption "Research software, by domain and start date", 22 rows (0 private), caption "GitHub data as of 25 Nov 2026. Commit counts cover each repository's default branch. …", island client:visible;
  headless Chrome (map-check.mjs) light/dark × 1280/768/360: 22 circles, 22 links (e.g. /research/phoskintime/, https://bibymaths.github.io/KinOpt/, https://github.com/bibymaths/acthermal_tumor), legend; chart 1152/720 px = box width (no box scroll), 360 px: chart 600 px in a 312 px box (box scrolls 288 px), page never overflows; first run found a 40 px figure margin and a 232 px squeezed chart → fixed;
  no-JS × 1280/768/360: table 22 rows, no SVG, placeholder min-height 0 (with JS 470 px, no layout shift), page ok;
  table vs snapshot (PhosKinTime, KinOpt, acthermal-tumor): stars, commits 12 mo and last push equal;
  `npm run parity` → missing 0; lychee (podman) → 969 OK, 0 errors; `head_parity.py /software/` → 0 MISSING/DIFF.
2026-11-25 · P4.4 · site/src/components/map/SoftwareMap.svelte (new, svelteplot), site/src/components/map/SoftwareMapSection.astro (uses SoftwareMap), docs/migration/{DECISIONS (D-10 settled),PROGRESS}.md · temporary /software/map-compare/ (noindex, not in sitemap) built, then deleted ·
  svelteplot API read from node_modules/svelteplot 0.14.2 (dist/*.d.ts and sources) before coding; first render failed ("missing channel value: y") → DotX; y axis hidden, row labels right-aligned (fy.axisOptions.textAnchor); HTMLTooltip found no dodged points → mouse-event tooltip; links named by href (22/22 equal to the Plot names);
  `npm run build` (site/) → exit 0, 0 errors / 0 warnings / 0 hints, privacy scan clean;
  comparison (headless Chrome, light/dark × 1280/768/360): both 1152/720 px = box, 600 px in a 312 px box on phones, page never overflows; B: 22 links, 3 dashed archived rings, legend; island JS gzip A 117 KiB, B 98 KiB;
  user: "B. Confirm for mobile view if the plot is not cutting, at least it can be scrolled left-right or up-down" → 360/390/412 px (touch emulation): points 22/22, labels 10/10 and legend inside the scrollable area, vertical clip 0; raw touch swipe scrolls the map box (232 px for 200 px, same as a control box; synthesizeScrollGesture moved neither, a headless limit); two swipes → scrolled 288/288 (360 px), 20 points and "2027" visible;
  `npm run parity` → missing 0; lychee (podman) → 971 OK, 0 errors; sitemap has no map-compare URL.
2026-11-25 · P4.4b lines-of-code streamgraph (user request) · site/scripts/fetch_github_snapshot.py (code_frequency), site/src/data/github-snapshot.json, site/src/lib/software.ts (schema field, buildStreams), site/src/components/map/SoftwareMap.svelte (view switch, AreaY streamgraph, tooltips, transition), site/src/components/map/LinesList.astro (new), site/src/components/map/SoftwareMapSection.astro, docs/migration/{SOFTWARE-MAP-SPEC,DECISIONS (D-53),PROGRESS}.md ·
  svelteplot streamgraph page code is client-rendered (web-fetch got none) → API read from the installed package: stack offsets none/wiggle/center/normalize/diverging, orders incl. inside-out, AreaY stack/z/curve, event handlers with dataX;
  `gh api repos/bibymaths/phoskintime/stats/code_frequency` → 202 first, then 200 with 88 weeks; `npm run snapshot` → "22 repos fetched, 0 errors", code_frequency for all 22, 0 protected names;
  imported history found (pynetworkin from 2013, pynetphorest from 2018, tirzepatide fork from Feb 2025) → streams start at each project's map date;
  comparison page (4 variants × light/dark × 1280/360; mid-transition frame captured) → user "2b with hover tooltips";
  `npm run build` (site/) → exit 0, 0 errors / 0 warnings / 0 hints, privacy scan clean;
  live /software/index/ (headless Chrome, light/dark × 1280/360): "Lines of code" → 44 areas (22 projects × added/deleted), aria-pressed switches, caption, page never overflows; back to "Projects" → 22 linked dots; tooltip at a point inside a stream: "PyNetPhorest | Scientific computing · Nov 2025 | +9,434,270 added | −8,187,844 deleted" = snapshot ['2025-11', 9434270, 8187844]; 360 px: "nf-illumina2lineage · Oct 2023 | +11,129 | −1,324" = snapshot;
  LinesList: 22 rows; PhosKinTime 462,104 / 380,130, 9 months, Mar 2025 – Jun 2026 = snapshot from its start;
  `npm run parity` → missing 0; lychee → 971 OK, 0 errors; `head_parity.py /software/` → 0 MISSING/DIFF; comparison page deleted, not in sitemap.
2026-11-25 · D-54 net lines and code size (user request) · site/scripts/fetch_github_snapshot.py (languages), site/src/data/github-snapshot.json, site/src/lib/software.ts (languages, codeBytes), site/src/lib/format.ts (formatBytes), site/src/components/map/{SoftwareMap.svelte,SoftwareList.astro,LinesList.astro}, docs/migration/{SOFTWARE-MAP-SPEC,DECISIONS (D-54),PROGRESS}.md ·
  `gh api repos/bibymaths/{phoskintime,pynetphorest}/languages` → {"Python":1772160,"Jupyter Notebook":205062,"Dockerfile":390}, {"Python":141201}; `npm run snapshot` → 22 repos, 0 errors, languages for 22, 0 protected names; snapshot == GitHub live for both;
  `npm run build` (site/) → exit 0, 0 errors / 0 warnings / 0 hints, privacy scan clean;
  tables: projects 22 rows with Code size (PhosKinTime 2.0 MB · Python, PyNetPhorest 141 kB · Python); lines 22 rows with Net (PhosKinTime +81,974, PyNetworKIN −2,191,177);
  tooltips (headless Chrome): projects "Code: Python 1.8 MB · Jupyter Notebook 205 kB · Dockerfile 390 B"; stream "PyNetPhorest · Nov 2025 | +9,434,270 | −8,187,844 | Net +1,246,426";
  `npm run parity` → missing 0; lychee → 0 errors.
2026-11-25 · P4.5 · site/src/components/map/{SoftwareMap.svelte (figure name/description, client-only drawing),SoftwareList.astro,LinesList.astro (caption ids)}, docs/migration/{SOFTWARE-MAP-SPEC (checklist ticked with evidence),DECISIONS (D-55),PROGRESS}.md ·
  headless Chrome (p45.mjs, scratchpad) on /software/index/: 22 circles with snapshot stars in their names; tooltips of 4 projects equal the snapshot, missing release/DOI omitted; click PhosKinTime → /research/phoskintime/; fills = legend, contrast light ≥ 3.77, dark ≥ 6.74 [checked the `fill` property, not the drawn opacity; corrected by P4.fix-2]; 360 px chart 600 px in a 312 px box, page ok; no-JS: table 22 rows, as-of caption, min-height 0, no SVG; figure role/name/description, table caption + 8 col / 22 row headers, 22 named links;
  first no-JS run found svelteplot's server-rendered chart with all circles at the left edge → client-only drawing;
  privacy: map section 0 private ids/slugs/aliases/titles, 0 protected names; `gh api graphql` phoskintime/KinOpt/acthermal_tumor = snapshot (stars, commits, pushedAt);
  `npm run build` (site/) → exit 0, 0 errors / 0 warnings / 0 hints, privacy scan clean; `npm run parity` → missing 0; lychee → 970 OK, 0 errors.
2026-11-25 · P4.6 · docs/migration/{DECISIONS (D-56),PROGRESS}.md · user: "skip" (no teaser; nothing built).
2026-11-25 · P4.7 · data/zotero.yaml (new, additive), site/scripts/fetch_zotero_snapshot.py (new), site/src/data/{zotero-snapshot.json,openalex-cache.json} (new), site/src/lib/zotero.ts (new), site/src/components/charts/{ResearchAreas.astro,ResearchAreasChart.svelte,ZoteroPopover.svelte,ZoteroTableDialog.svelte} (new), site/src/pages/about/index.astro, site/src/styles/tokens.css (--area-9), docs/migration/{ZOTERO-SPEC,DECISIONS (D-57),PROGRESS}.md, migration/cutover/CUTOVER.md ·
  key: env only (24 chars, never printed); `GET /keys/current` → user 14011169, library read, write false, notes false, groups false (after the user removed group access); also stored as the GitHub secret ZOTERO_API_KEY at the user's request (`gh secret set`, value piped, not printed);
  recon (aggregates only): 417 top-level items, 415 since 2019, 0 area/ tags, 413 with DOI → user: areas from OpenAlex topics, x = quarter; OpenAlex docs read (help.openalex.org): batched doi filter ≤ 100, select, no mailto/polite pool → no e-mail sent or stored;
  `fetch_zotero_snapshot.py --propose` → 126 OpenAlex topics; mapping topic → subfield → field into 8 areas + Other proposed with totals → user "approved";
  snapshot (`--force` after merging duplicates): 397 works (18 duplicate saves merged), 377 shown in 9 areas, 20 without an OpenAlex topic, 395 with DOI, 369 with institution; items carry only area, area_source, topic, quarter, author, institution, institution_source, doi (no titles, keys, URLs);
  hand checks: 3 area/quarter bubbles — every DOI added in that quarter per Zotero; 3 institutions = OpenAlex first author (Inserm; University of Leeds; University of Notre Dame), Crossref has no affiliation for them;
  browser (headless Chrome): 45 bubbles as labelled buttons; hover tooltip; click/Enter/Space → dialog with focus inside, ≤ 8 rows, DOI links named "DOI <doi>, opens doi.org"; Esc/outside close, focus returns; 360 px: chart scrolls in its box (248 px), page width 360, tap opens the popover inside the chart; found and fixed: page widened to 584 px on phones (about column min-width), crowded bubbles (quarters at equal spacing, lanes per area), popover clipped at the bottom (fits/scrolls inside the chart), missing spaces in popover row and caption;
  table view (user request at publish): modal with 6 px blurred backdrop, focus in search; area filter 70/377, +"harvard" 4, reset 377; sort Author ▲/▼ with aria-sort; Esc returns focus to the button; "+N more" → filtered to the bubble (23); fits at 360 px; no-JS: no button, server table 377 rows;
  privacy-auditor → CLEAN (one FIX: record D-57 — done; island props trimmed to the displayed fields: 0 topic names in the page);
  `npm run build` (site/) → exit 0, 0 errors / 0 warnings / 0 hints, privacy scan clean; `npm run parity` → missing 0; text_parity /about/: only-in-old unchanged (Hugo chrome, "Hi there", research connections D-35).
  User: "publish with shorter caption …, move the table view as an option on the plot … blur the screen … filters and sort options" → done, committed.
2026-11-25 · D-58 (user request during the phase-4 gate) · site/src/lib/tools.ts, site/src/components/catalog/{ProjectCard,MetricBadges}.astro, site/src/components/content/ProjectResources.astro, site/scripts/check_public_build.py, docs/migration/{DECISIONS (D-58),PROGRESS}.md ·
  `npm run build` (site/) → exit 0, 0 errors / 0 warnings / 0 hints, privacy scan clean; private-3/private-4 on /projects/ and /software/index/: 0 doi.org, 0 zenodo.org links, Zenodo counts still shown; tools.json: 0 private entries with doi; public DOI links unchanged (10 on /software/index/); identifiers loaded for 2 private projects; negative test (a private DOI planted in a scratch copy) → exit 1 "private project #1: its DOI or Zenodo link appears"; `npm run parity` → missing 0; lychee → 0 errors.
2026-11-25 · Phase gate 4 FAILED (not advanced) · docs/migration/PROGRESS.md (P4.fix-1…3 added) ·
  `npx astro check` (site/) → 0 errors / 0 warnings / 0 hints; `npm run build` → exit 0, Pagefind 22 pages, privacy scan clean; `validation_parity.py` → 31 PASS · 0 FAIL · 0 SKIP; `npm run parity` → present 119 · redirected 42 · dropped 43 · missing 0 · broken 0; lychee (podman) → 1702 total, 971 OK, 0 errors; SOFTWARE-MAP-SPEC checklist 10/10 ticked;
  url-parity-auditor → PASS (204/204; 1177 internal links and 136 fragments resolve; no map-compare; no new URLs since phase 3);
  privacy-auditor → CLEAN (notes: N3 private Zenodo DOIs → fixed by D-58 at the user's request; pre-existing N1 pushed URL-PARITY.md line, N2 protected names in Hugo data/, N5 Zotero user id in tracked files, N6 Pagefind wasm CI paths, N7 README localhost, N8/N9 private-1 slug/comment, N10 CV affiliations);
  phase-reviewer → FAIL: svelteplot's fillOpacity goes through the opacity scale (verified: node_modules/svelteplot/dist/constants.js `fillOpacity: 'opacity'`) → map points 1/0 instead of 0.9/0.35 (3 archived points hollow), checklist item 5 false, streamgraph 1/1 → P4.fix-1…3. Reviewer notes: no-JS /about/ keeps an empty figure and its description; popover can start 12 px left of the viewport at 360 px (inside the scroll box); D-29 was annotated in place instead of superseded by a new entry; no D-52; D-U37 open.
2026-11-25 · P4.fix-1 · site/src/components/map/SoftwareMap.svelte (projects view: `fillOpacity={{ value: …, scale: null }}`) ·
  cause confirmed in node_modules/svelteplot/dist/constants.js (`fillOpacity: 'opacity'` → scaled to 1/0);
  `npm run build` (site/) → exit 0, 0 errors / 0 warnings / 0 hints, privacy scan clean;
  headless Chrome (opacity.mjs) /software/index/, light and dark: 22/22 points' computed fill-opacity equals the rule from their own table row (commits 12 mo > 0 → 0.9, else 0.35); 3 at 0.35 (Liver Prediction, Prostate Cancer Biomarker Discovery, Perl bioinformatics snippets); 0 without fill; every fill is a legend colour (screenshot checked).
  Not in this task: P4.fix-2 (re-verify checklist item 5 and correct the evidence), P4.fix-3 (streamgraph opacity).
2026-11-25 · P4.fix-2 · docs/migration/SOFTWARE-MAP-SPEC.md (checklist item 5 evidence), docs/migration/PROGRESS.md (P4.5 log line marked) ·
  headless Chrome (pixels.mjs, --force-color-profile=srgb) /software/index/ light and dark after P4.fix-1: 22/22 circles' fill is a legend colour; screenshot centre pixel vs legend colour blended at the circle's opacity over the page background: max deviation 11/255 (light), 9/255 (dark);
  contrast of drawn fills vs background: light 4.61 (blue, 1), 3.86 (green, 13), 3.61 (orange, 5) at 0.9; dark 6.90 / 7.93 / 7.53; faded grey at 0.35: 1.49 light, 1.90 dark (the "faded" encoding), each with a 2.5 px muted ring at 6.03 / 7.50; thin rings 15.44 / 14.64 → item 5 holds, with the ring carrying the ≥ 3:1 for faded circles (WCAG 1.4.11 boundary), recorded as such.
2026-11-25 · P4.fix-3 · site/src/components/map/SoftwareMap.svelte (streamgraph: `fillOpacity={{ value: d => d.series.endsWith('|deleted') ? 0.55 : 0.9, scale: null }}`) ·
  first attempt (literal value by `d.value < 0`) gave 0.9 for all 44 areas: an area takes its first row's value, often a zero month (-0 < 0 is false) → rule by series identity;
  `npm run build` (site/) → exit 0, 0 errors / 0 warnings / 0 hints, privacy scan clean;
  headless Chrome (sgop.mjs) /software/index/ → "Lines of code", light and dark: 44 areas, 22 at fill-opacity 0.9 and 22 at 0.55; no 0.9 area below the zero line; the 4 deleted areas the geometric check could not place are 0.1–0.5 px tall (few deleted lines under symlog); screenshot checked (deleted streams visibly lighter);
  side check: Zotero bubbles' constant fillOpacity 0.8 renders as 0.8 (constants are not scaled).
2026-11-25 · Session hand-over · docs/migration/{PLAN,PROGRESS,DECISIONS (D-59)}.md ·
  State: branch astro-migration, HEAD after this commit; working tree clean except the untracked Hugo partial layouts/partials/home/ (April 2026, not part of the migration). 0 commits pushed since origin da3d539 — the user pushes.
  Phase 4: all tasks and gate fixes done (P4.fix-1…3); the gate FAILED once (opacity) and has NOT been re-run → **next session: run /migrate-verify for Phase 4**, then Phase 5.
  Phase 5 scope set by the user (D-59): P5.1 RenderCV CV, P5.2 talks as SVG slides in Quarto revealjs (clean theme), P5.3 remove talk/poster PDFs (URLs need redirects or approved drops). New tools need the user's OK at task start.
  Open user decisions: D-U7 (CI-only URLs in hugo.txt), D-U23 (see D-40, effectively superseded by the CV-CONTEXT source), D-U24 draft labels (blocks cutover), D-U37 optional started dates.
  Environment notes: ZOTERO_API_KEY is needed only to refresh the Zotero snapshot (also stored as a GitHub secret); config/cv-forbidden.local.txt is local and gitignored (CI uses the CV_FORBIDDEN secret); lychee runs via podman (docker.io/lycheeverse/lychee); a static server for site/dist may still listen on 127.0.0.1:4329 from this session.
  Other Claude sessions on this repo were closed at the user's request (one had redone the committed P3.7b and reverted itself; nothing was lost). Run only one session on the migration at a time.
2026-11-25 · Phase gate 4 re-run: FAILED (not advanced) · docs/migration/PROGRESS.md (P4.fix-4 added) ·
  `npx astro check` (site/) → 0 errors / 0 warnings / 0 hints; `npm run build` → exit 0, Pagefind "Indexed 22 pages", privacy scan: 126 files, no leakage patterns, no protected names, 9 forbidden strings absent from portfolio/index.html; `validation_parity.py` → 31 PASS · 0 FAIL · 0 SKIP; `npm run parity` → present 119 · redirected 42 · dropped (approved) 43 · missing 0 · broken redirects 0;
  lychee: not run here — the podman container call was denied by the permission classifier (lychee not on PATH); runs in CI;
  url-parity-auditor → PASS (204/204; 1081 internal links and 136 fragments resolve; no new URLs since the phase-3 gate; note: P4.1 docs links bibymaths.github.io/{KinOpt,curvefit-stats,neuralopt}/ are separate GitHub Pages sites, not checkable offline — user to confirm they are live; it wrote the untracked migration/reports/url-parity-triage.md);
  privacy-auditor → CLEAN (new notes: chart props carry more fields than D-57 lists — nothing private; CV forbidden string #9 (3 chars) occurs by chance inside a third-party DOI on /about/, so very short strings risk false failures; the scanner checks GitHub links only for protected names, not for every private project; the Zotero snapshot has no collection filter, so items from collections the user called private may be included as DOI/author/institution — approved at "publish" but not raised in D-57; known notes N2, N5, N8/N9, D-U30, D-58 unchanged);
  phase-reviewer → FAIL on one item: P4.7 ZOTERO-SPEC VERIFY 5 (10 sample items shown before "publish") has no evidence → P4.fix-4. Everything else PASS, including the opacity fixes (map 19 × 0.9 / 3 × 0.35 = commits rule; streamgraph 22 × 0.9 / 22 × 0.55) and SOFTWARE-MAP-SPEC checklist 10/10. Non-blocking notes: faded circles reach 3:1 only through the 2.5 px ring of archived points; "1 stars" plural in an accessible name; /about/ popover can start off-screen inside the chart's scroll box at 360 px; earlier notes still open (empty figure on no-JS /about/, D-29 edited in place, no D-52, D-U37).
2026-11-25 · P4.fix-4 · docs/migration/DECISIONS.md (D-60), docs/migration/PROGRESS.md ·
  10 rows read from site/dist/about/index.html (python over the research-areas table: 377 rows; every 42nd row, rows 1…377) and shown to the user as rendered (area · author · added · institution (first author) · DOI); the whole-library scope (no collection filter) raised at the same time; user: "acknowledged" → VERIFY 5 now has evidence (D-60). No code or data changed. Next: re-run /migrate-verify for Phase 4.
2026-11-25 · Phase gate 4 PASSED · docs/migration/PROGRESS.md (current phase → 5) ·
  at HEAD 8ae954c: `npx astro check` (part of `npm run build`) → 0 errors / 0 warnings / 0 hints; `npm run build` → exit 0, Pagefind "Indexed 22 pages", privacy scan: 126 files, no leakage patterns, no protected names, 9 forbidden strings absent from portfolio/index.html; `validation_parity.py` → 31 PASS · 0 FAIL · 0 SKIP; `npm run parity` → present 119 · redirected 42 · dropped (approved) 43 · missing 0 · broken redirects 0; lychee not installed locally (runs in CI);
  phase-reviewer → PASS on every criterion (P4.1–P4.5, P4.7 VERIFY 1–5, P4.fix-1…4, SOFTWARE-MAP-SPEC checklist 10/10, text/URL parity, dependencies, numbers traced to snapshots);
  privacy-auditor → CLEAN (no new findings; known notes only: whole-library Zotero scope (D-60), chart props wider than D-57 lists, Zotero user id in tracked files (N5), protected names in Hugo data (N2), private titles without links (N8/N9), private Zenodo counts (D-58));
  url-parity-auditor → PASS (204/204; static files byte-identical to the baseline; 1315 internal references and 136 fragments resolve; no new URLs since the phase-3 gate);
  user (2026-11-25): the docs sites of KinOpt, curvefit-stats and neuralopt (bibymaths.github.io/<name>/) are live — closes the auditors' offline-uncheckable note;
  non-blocking reviewer notes carried forward: /about/ research-areas popover (340 px) is clipped by 14–36 px inside the 312 px chart box at 360 px; faded map circles reach 3:1 only through the archived 2.5 px ring; "1 stars" in an accessible name; D-57 lists fewer island fields than are passed; empty labelled figures without JS on /about/ and the software map; D-60 says "every 42nd row" — the rows are evenly spaced (k·376/9, rounded), not exact multiples; no D-52, D-29 edited in place, D-U37 open.
2026-11-25 · D-U7 closed (D-61) · migration/urls/added.txt (+10 /images/social/*.png, D-61), docs/migration/DECISIONS.md (D-61), docs/migration/PROGRESS.md ·
  user: "add them" (recommendation: added.txt, so hugo.txt stays the exact Hugo-build inventory);
  `npm run parity` (site/) → present 119 · redirected 42 · dropped 43 · missing 0 · broken 0 · new 19 (was 29: the 10 cards are now required URLs), exit 0;
  negative test: /images/social/talks.png moved out of dist → "missing 1 … MISSING /images/social/talks.png", exit 1; restored → missing 0, exit 0.
