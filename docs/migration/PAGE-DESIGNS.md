# Page designs (chosen 2026-11-25)

Approved visual direction for every page of the new site. The design canvas is
https://claude.ai/artifact/WBWWSvbjFo4maR7ty3s6nB (the user can open it; you cannot, so this file is the spec).
It belongs in `docs/migration/PAGE-DESIGNS.md`. Phase 3 tasks build these designs, and Phase 2 (P2.1) takes the shared parts from "Global".

Rules that apply to every page:
- Words come from the existing content (`text_parity.py`). Design labels marked *(draft label)* may be changed by the user. Nothing else is invented.
- Every fact comes from `data/*.yaml` or the content collections. No numbers or dates are made up.
- Every URL in `migration/urls/hugo.txt` keeps working, including anchors that are used in data (for example `/posters/#poster-ifa-2023-fm-index`).
- Pages work without JavaScript. Islands only enhance them (filtering, copy buttons, dialogs).
- WCAG AA contrast, visible focus (orange `#C2410C` on light pages, `#FDBA74` on dark pages), 44 px touch targets, `prefers-reduced-motion` respected, and pages work at 360 px.

## Global

**Type.** Four families, **self-hosted** (`@fontsource/*` packages; ask before installing, then record them in DECISIONS.md). Do not load them from Google's servers: the site has a German Impressum, and embedding Google Fonts from Google's servers is a GDPR risk in Germany.
- Space Grotesk 500/700: headings, big numbers
- Inter 400/500/600: body and UI
- JetBrains Mono 400/600: eyebrows, labels, dates, metadata (12 px, letter-spacing .08–.12em, uppercase)
- Newsreader (opsz) 400/500 and italic: long-form serif (home headline, citations, About prose, question lists)

**Colour** (`tokens.css`). Light pages: ground `#F3F4F1`, surface `#FFFFFF`, ink `#15171A`, muted `#4A4E55`, line `#D9DAD4`, accent `#1F5FBF`, warm accent `#C2410C`. Dark pages (Software map, Blog list): ground `#15171A`, surface `#1E2024`, text `#EDEEE9`, muted `#A9ADB4`, line `#2E3137`.
Status groups (pill background/text): Flagship & active `#DCE7F8/#174A96`; Released `#DDEEE3/#215C39`; Prototype & model `#F6E6D6/#8A4313`; Earlier `#E7E7EA/#45484F`.
Output kinds: Article `#1F5FBF`, Thesis `#45484F`, Model `#8A4313`, Software `#215C39`.

**Header** (one component, every page). On the left, an "AM" monogram (34 px rounded square) and the name. In the middle, the nav in the same order as `nav.ts`, with a 2 px accent underline on the current item and `aria-current="page"`. On the right, a search button with a `/` hint that goes to `/search/`; with JS, `/` focuses Pagefind search. The header has a light and a dark variant. On mobile the nav collapses into `<details>` (no JS).

**Layout.** Content max-width 1300 px (1100 px for list pages), padding 24 px. Each page starts with eyebrow → H1 (Space Grotesk 700, 52–60 px, letter-spacing −0.03em) → intro paragraph (17–18 px).

**Footer.** As in P2.1 (copyright, Impressum, back to top).

## Home `/`: "Index feed"

Two columns, `flex-wrap` so they stack on phones.
- **Left (sticky, max 420 px):** eyebrow "Computational Systems Biologist" · H1 "Abhinav Mishra" · the hero headline (serif 22 px) · the hero support paragraph · primary button "Explore research" (→ `/projects/`) · secondary buttons "Research software", "Publications & outputs", "CV" (`SITE.cvPath`) · a row of identity links (GitHub, LinkedIn, Conferences, Blog, Email, About). All text comes verbatim from the Hugo `layouts/index.html`.
- **Right column, sections in this order:**
  1. **Latest**: up to 5 items, newest first, merged from published blog posts (date) and `outputs` (year only; never invent a month). Row grid: date `86px`, kind `92px` (mono, coloured by kind), then title (Space Grotesk 18 px) and a one-line description. Then "All publications & outputs →".
  2. **Research focus**: the 4 existing focus items as a 2×2 grid of white cards (number, title, text verbatim). Heading "From biological mechanism to reproducible computation".
  3. **Selected work**: `featured: true` projects sorted by `order`, at most 4. Each row: title, summary, methods (mono) and a status pill. Then "View all research →".
  4. **Questions driving my research**: the 4 questions, numbered in the warm accent, set in the serif.
  5. **Working approach**: the 6 steps as a 6-column stepper; the last step ("Reproducible output") is inverted (ink background).
- Text parity against the Hugo home page must be 1.00. The only exception is the new "Latest" section, which has no Hugo counterpart.

## Software `/software/` and `/software/index/`

Already specified in task P3.3b (methods transit map + quick-search dialog with a blurred backdrop + full-index page). Unchanged.

## Research `/projects/`: "Dossier spreads"

- **Header:** eyebrow "Research dossiers", H1 *(draft label)* "Two deep dives, N more projects" (N computed), intro from the section's `_index.md`.
- **One spread per project with `detail_url`**, alternating sides:
  - **Visual panel** (min-height 340 px, radius 18 px, tinted with the status-group background): "Dossier 0n", the first word of the title as a 96 px wordmark in the status colour, and a figure slot. Use the research entry's `image` if it has one; otherwise show the wordmark only. No placeholder text in production.
  - **Text side:** status eyebrow, title (40 px), summary in the serif (21 px), `research_tags` as outline chips, button "Read the dossier →" (`detail_url`) and a "DOI …" link if a DOI exists.
- **"All other projects" table:** columns Project · Theme · Methods · Status pill. Project names link to `/software/index/#<id>`. The table scrolls inside its own box on small screens. Keep the old `ResearchFilter` (method chips above the table, JS filters rows, all rows visible without JS).
- `/projects/earlier-work/` stays as ported. Link to it from the table's Earlier Work rows.

## Publications `/publications/`: "References"

- **Header:** eyebrow "Publications & outputs", H1 "References" in Newsreader 64 px *(draft label)*, intro from the section's `_index.md`.
- **Numbered list** `[1]…[n]`, newest first. The number is in the output kind's colour (Space Grotesk 28 px). The citation is serif 22 px: use the output's `citation` field verbatim. If there is no `citation`, show the title, kind and DOI only. **Never generate a citation.**
- **Format buttons** (`aria-pressed` toggle group): "Text" (`citation`) and "BibTeX" (`bibtex`, shown in a `<pre>`). Show only the formats present in the data (no RIS unless it is added to the data). "Copy citation" copies the currently shown format. On the right, in mono: kind · `doi:…`.
- Each entry links to its canonical `/publications/<id>/` page. Those pages keep `OutputDetail` and `RelatedCommentary`.
- Footnote: "Citation text and BibTeX appear only when the bibliographic record is complete."

## Conferences `/conferences/`: "Boarding passes"

- **Header:** eyebrow "Conferences", H1 *(draft label)* "Boarding passes", intro from `_index.md`.
- Group the entries under **Upcoming · Submitted · Attended** (`section`), dates ascending within each group.
- **Pass card** (white, radius 16 px, two parts with a dashed tear line):
  - **Main part:** status in mono, coloured (Registered/Accepted/Presenting = accent, Abstract submitted = `#8A4313`, Attended = `#45484F`, Planning to attend = muted) · name · three fields: DATES (start–end, formatted), CITY (city, country), PRESENTING (titles of the `conference_outputs` with this `conference` id, or "—").
  - **Stub:** the section label and an "Official site ↗" link when `conference_url` is set. **No event codes** (they are not in the data).
- **Empty state** (the data is empty today, so this is what goes live now): a white panel with a calendar icon, the heading "Upcoming meetings appear here once participation is confirmed." *(draft label)*, a one-line explanation, buttons "Posters & talks archive →" (`/presentations/`) and "Get in touch" (`/about/`), then a "Posters presented" list from `conference_outputs` with type Poster.
- Never render travel or booking fields (the schema already forbids them).

## Blog `/blog/`: "Lab notebook" (dark page)

- **Header:** a mono prompt line "~/blog $ ls -lt" in green `#4ADE80` *(draft label)*, H1 "Lab notebook" *(draft label)*, intro from `blog/_index.md`, an RSS link, and a filter field styled `grep [ filter posts by word or #tag ]`. The field is a real `<input type="search">` with a `<label>`; an island filters the rows by title, description and tags, and all rows are visible without JS.
- **Grouped by year:** the year in mono 44 px `#3A3E45` on the left, rows on the right. Row grid: date (`05 Oct`) `84px` · title (Space Grotesk 22 px) with "category · #tags" below it · reading time on the right (`ceil(words / 220)` min, computed at build).
- Includes `/posts/…` entries; each links to its own `path`.
- **Post pages** (`/blog/<slug>/`, `/posts/<slug>/`) use the light "Article" layout from the canvas (Blog C): contents rail on the left (from the H2s), article column 720 px (serif body 21 px, Space Grotesk headings), right rail with tags, share links and "Next post". There is a reading-progress bar at the top; it only appears with JS and is decorative (`aria-hidden`). Figures have captions. *Confirm this choice with the user before building it.*

## Talks `/presentations/` and `/posters/`: "Gallery"

Both URLs and all their anchors must keep working (`conference_outputs.url` points to `/posters/#poster-…` and `/presentations/#talk-…`).
- **`/presentations/`:**
  - Header: eyebrow "Talks & presentations", H1 *(draft label)* "Gallery", intro verbatim from `presentations/index.md`.
  - A posters strip of three A0-ratio cards linking to `/posters/#<id>`.
  - Two columns: **Presentations** (14; title and "PDF ↓"; each `<li id="talk-…">`) and **Reports** (3; from the posters page's report links).
- **`/posters/`:** the poster gallery itself.
  - Each poster card (`id="poster-…"`): an A0-ratio frame (white, soft shadow), venue in mono, title, links "Poster PDF" and "GitHub ↗".
  - Frame content: a typographic tile (a colour bar and the title). Optional later: a first-page thumbnail generated once from the PDF with `pdftoppm` and committed. Ask the user first; it needs poppler installed.
  - Below the gallery: the reports list.
- PDFs keep their current URLs. No PDF re-encoding.

## About `/about/`: "Editorial"

- **Two columns:**
  - **Left, sticky 340 px:** portrait (`src/assets/photo.png` via `astro:assets`, radius 20 px), the greeting "Hi there." in italic serif (replaces the emoji wave image) and links (Email, LinkedIn, GitHub, CV).
  - **Right:** eyebrow "About" · H1 = the page's first H2 "I make biological dynamics computationally tractable" · paragraphs verbatim in the serif (22 px for the first, 20 px for the rest).
- The heading **"Reproducibility is part of the method"** is styled as a large pull quote (Space Grotesk 34 px, accent). It is still an `<h2>` underneath, so the outline and text parity hold.
- **Research connections:** the network component from `data/research_network.yaml` only (today: the centre plus Matthias König, "PBPK model output · 2025"), with the text fallback list always present. Caption: "Only publicly confirmed relationships are shown."
- **Then, verbatim:** "Beyond research" (BioBaes and gallery links) and "Collaboration" (with its email, LinkedIn and GitHub links). These were cut short in the canvas preview but must be on the page.

## CV `/portfolio/`: "Timeline"

- **Header:** eyebrow "Curriculum vitae", H1 "CV & Portfolio", intro, then on the right "Download CV (PDF)" (`SITE.cvPath`) and "Updated <date>". Add `SITE.cvUpdated: '2026-04-03'`; the user updates it with the PDF. The portrait stays, as in the Hugo `portfolio-photo`.
- **Data:** create `data/cv.yaml` (a new additive file plus a schema) with entries `{id, kind: education|research|community|award, date_label, sort_date (YYYY-MM), title, org, detail?, link?: {label, href}}`. Fill it **verbatim** from `content/portfolio/_index.md` (education, research experience, open science & community, awards). The markdown stays the source until the user approves the YAML. Run `text_parity` on the rendered page.
- **Filter chips** with coloured dots: All · Education (accent) · Research (`#2F7D4F`) · Community (`#7C3AED`) · Award (warm accent). Use `aria-pressed`; JS hides the other kinds; all entries are visible without JS.
- **Timeline rows:** date in mono, right-aligned (170 px) · a vertical line with a 14 px dot in the kind colour · kind in mono · title (Space Grotesk 20 px) · organisation · detail · link. Newest first by `sort_date`.
- **Below the timeline, verbatim:** "Research profile", "Selected outputs" (from `outputs`, with citation and DOI) and "Technical competencies" (5 groups as a grid of chip lists).

## Search `/search/`

Keep the Pagefind UI, styled with the tokens. The header's search button links here.
