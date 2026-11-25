# P4.7 Zotero research-areas bubble chart on /about/ — spec

> **Changed by D-57 (user decisions, 2026-11-25):** areas come from OpenAlex topics (no `area/` tags exist; no title
> classifier), x = quarter added, duplicates by DOI counted once, no contact e-mail stored or sent. Where this spec
> differs, D-57 in DECISIONS.md applies.

Recorded 2026-11-25 from the user's request, wording kept. The only change: the contact email
address is written as `<contact_email from data/zotero.yaml>` instead of a second literal copy.
**Start:** after P4.3, unless the user says "start now".

## Request (verbatim)

New task P4.7: Zotero research-areas bubble chart on /about/. Follow CLAUDE.md
rules and the software-map skill's pattern (committed snapshot, no API calls at
build time). Add P4.7 to PLAN.md and PROGRESS.md. Start it after P4.3 unless I
say "start now".

GOAL
A SveltePlot bubble chart of my Zotero library on /about/: x = year the item was
added to Zotero, y = number of items, one bubble per (research area, year),
bubble size = count, colour = area. Static table fallback below it (same
approach as SoftwareList).

BUBBLE DETAILS
- Hover: small tooltip with area, year, count.
- Click or keyboard focus (Enter/Space): pinned popover, open until Esc, a click
  outside, or another bubble is opened. It lists the bubble's items, one per line:
    Author · Year · Institution  [DOI icon]
  - Author: Zotero meta.creatorSummary (e.g. "Smith et al.").
  - Year: the year added (same as the x-axis).
  - Institution: see INSTITUTION below; omit when unknown, never guess.
  - DOI icon: small inline SVG of our own (no icon library), linking to
    https://doi.org/<doi>, target _blank, rel noopener, aria-label
    "DOI <doi>, opens doi.org". No icon when there is no DOI.
  - Items whose area was inferred (see AREAS) get a small "inferred" marker.
  - Sort by author; show at most 8, then "+N more" linking to that area/year
    in the table below.
- The popover is a small Svelte component of our own: role="dialog" with a label,
  keyboard reachable, returns focus to the bubble on close, and works on touch.

CONFIG: create data/zotero.yaml (additive file)
  user_id: 14011169
  source: library
  placement: /about/
  area_rule: tag_prefix
  area_prefix: "area/"
  area_labels: {}            # filled from AREAS step below, after my approval
  year_field: added          # data.dateAdded
  multi_area: count_each
  min_year: 2019
  contact_email: <contact_email from data/zotero.yaml>   # SUPERSEDED by D-57: not stored, not sent
  publish_items: true
  classifier:
    enabled: true
    use_abstracts: false     # titles only; abstracts may be used later if I say so
    min_score: <set by tuning, see AREAS>
    seed: 42

API key: only from env ZOTERO_API_KEY (read-only personal library key). Never
write it to a file, log or commit. If it is missing, stop and tell me.

FETCH: site/scripts/fetch_zotero_snapshot.py (stdlib + PyYAML only)
- Header Zotero-API-Version: 3; key via the Zotero-API-Key header.
- GET /users/14011169/items/top, limit=100, follow Link rel="next", respect
  Backoff and 429 Retry-After, sequential requests.
- Skip attachments and notes; skip trashed items; skip items added before 2019.
- Year = first 4 digits of data.dateAdded.
- DOI: data.DOI if present, else a "DOI: …" line in data.extra; normalise to
  bare 10.xxxx/… and validate with a regex.
- Use If-Modified-Since-Version with the stored library_version; on 304, leave
  the snapshot untouched.

AREAS (manual tags first, then a title-based classifier)
1. Manual: tags of type 0 starting with "area/" are authoritative
   (area_source: "tag"). count_each applies when an item has several.
2. Area list: collect all "area/…" tags in the library and propose
   area_labels (tag → display label). Show me the list; I approve or edit it
   before anything is published.
3. Classifier for untagged items: site/scripts/classify_zotero_areas.py
   (stdlib only, deterministic with the seed):
   - Lexicon in data/zotero_areas.yaml: per area, weighted keywords and
     phrases (lowercased, simple stemming, phrase matches weigh more than
     single words). Draft the initial lexicon from my tagged items' titles,
     mark it "DRAFT — review", and show it to me.
   - Score each untagged title against every area; assign every area whose
     score is >= min_score (count_each); otherwise "unassigned".
   - Metaheuristic tuning: use the manually tagged items as labelled data.
     Tune the keyword weights and min_score with simulated annealing (or a
     small genetic algorithm; state which one and why) to maximise macro-F1
     on a training split. Report macro-F1, per-area precision and recall on
     a held-out split (fixed seed, stratified by area), plus the confusion
     matrix. Write the tuned weights back to data/zotero_areas.yaml with a
     header comment giving the date, seed, split and scores.
   - If an area has fewer than 5 tagged examples, do not infer that area;
     list it in the report.
   - Never write tags back to Zotero (the key is read-only anyway). Instead,
     write migration/reports/zotero-area-suggestions.md (item author/year/DOI,
     suggested areas, score, top matched terms) so I can tag items in
     Zotero myself.
   - Inferred assignments carry area_source: "inferred" and their score.

INSTITUTION (in this order)
1. Zotero field: university (thesis) or institution (report).
2. OpenAlex work lookup by DOI: institution(s) of the FIRST author only. Read
   the OpenAlex API docs for the exact endpoint and fields; do not guess. Send
   <contact_email from data/zotero.yaml> as the polite-pool parameter and rate-limit politely.
   [SUPERSEDED by D-57: the OpenAlex docs (read 2026-11-25) no longer have a mailto/polite pool; no e-mail is sent.]
3. Otherwise null.
Cache OpenAlex results in site/src/data/openalex-cache.json, keyed by DOI.
Record institution_source per item.

SNAPSHOT: site/src/data/zotero-snapshot.json (deterministic, sorted)
  {schema_version, generated_at, source, library_version, classifier:
   {method, seed, macro_f1, tuned_at},
   counts:[{area, year, n, n_inferred}],
   items:[{area, area_source, score?, year, author, institution,
           institution_source, doi}],
   totals:{items, unassigned, with_doi, with_institution, inferred}}
NO titles, abstracts, notes, non-area tags, Zotero item keys or URLs in the
snapshot or on the site. Titles are used only in memory and in the local
suggestions report under migration/reports/ (gitignored: add it).

SITE
- src/lib/zotero.ts: Zod-validate the snapshot (absent file = chart hidden).
- src/components/charts/ResearchAreasChart.svelte with svelteplot. Read the
  installed svelteplot docs/types first; do not guess the API. Observable Plot
  fallback only if svelteplot cannot do it; record the choice in DECISIONS.md.
- Table fallback, always in the HTML: grouped by area, then year; one row per
  item with author, year, institution, DOI link and the "inferred" marker.
- Caption: "Items added to my Zotero library per year, by research area, since
  2019. Areas come from my tags; untagged items are classified from their
  titles (marked 'inferred', macro-F1 <value>). Institutions from Zotero or
  OpenAlex (first author, at publication). Data as of <date>."
- After cutover: add a weekly step to the snapshot workflow using secret
  ZOTERO_API_KEY. Note it in migration/cutover/CUTOVER.md.

VERIFY, THEN STOP
1. Run fetch + classifier locally and show me: per-area totals, unassigned
   count, items without DOI or institution, classifier scores and confusion
   matrix, and the proposed area_labels and DRAFT lexicon.
2. Check 3 area/year counts and 3 institutions against Zotero and doi.org by hand.
3. Test the popover with the mouse, keyboard only, and a phone-width viewport.
4. npm run build passes; the privacy auditor confirms no titles, Zotero keys or
   API keys in dist/ or in the snapshot.
5. Show me 10 sample items exactly as they will appear publicly. Wait for my
   "publish" before committing the snapshot.

## To settle with the user when P4.7 starts (added when recording)

Settled on 2026-11-25 (D-29): 1 yes, 2 yes, 3 the email stays in data/zotero.yaml (private repository) and
is never rendered into the built site.

1. **People and affiliations (CLAUDE.md rule 2).** The chart publishes other people's names (Zotero
   creatorSummary) and their first-author institution at publication. These are facts about published
   works, not claims of a relationship with the user. Rule 2, though, forbids adding affiliations the user
   has not confirmed. Ask the user to confirm this reading. The user's "publish" step then approves the
   items, and the privacy auditor checks that nothing suggests a collaboration.
2. **Number source (CLAUDE.md rule 3).** The chart's counts come from a new committed snapshot,
   `site/src/data/zotero-snapshot.json`. Rule 3 names only `github-snapshot.json` and `data/*.yaml`
   (for the software map). Record the extension in DECISIONS.md at the start.
3. **Email in tracked files.** `data/zotero.yaml` will hold `contact_email`, so it becomes public in the
   repository. The address is already on the site as the Email link. Confirm the user wants it there,
   or read it from an environment variable instead.

No new dependencies are expected. The plan uses svelteplot (installed), stdlib and PyYAML.
