# Research-software map — specification

Inspiration: the research map on Microsoft Research's Quine "Our Research Journey" page
(rows = research domains, columns = years, one circle per item). Here, every circle is one of
Abhinav's research software projects. Each one links to its write-up, docs or repository.

## Placement

- `/software/index/`: full map at the top of the full package index, with the static table below it.
  (Moved from `/software/` on 2026-11-25: `/software/` is now the methods transit map, P3.3b, D-23.)
- Home page: optional compact teaser (P4.6, user decides).

## Data contract

`site/src/lib/software.ts` exports `getSoftwareMapData(): Promise<SoftwareMapData>`
(the template implements this; the types below are a summary):

```ts
type SoftwarePoint = {
  id: string;               // project id
  title: string;
  theme: Theme;             // full theme name (catalogue)
  row: string;              // short row label (THEME_SHORT[theme])
  status: ProjectStatus;
  statusGroup: 'Flagship & active' | 'Released software' | 'Prototype & model' | 'Earlier work';
  date: string;             // 'YYYY-MM-01'
  dateSource: 'started' | 'github-created';
  stars: number | null;     // null = not on GitHub / private
  commitsTotal: number | null;   // default branch only
  commits12m: number | null;     // default branch, last 365 days before snapshot
  lastPush: string | null;       // ISO date
  language: string | null;
  latestRelease: string | null;  // tag name
  doi: string | null;
  href: string | null;      // detail_url > docs > repo > https://doi.org/<doi>; null for private
  internal: boolean;        // href starts with '/'
  archived: boolean;
  linked: boolean;          // false for private/unlinked
};
type SoftwareMapData = { points: SoftwarePoint[]; rows: string[]; generatedAt: string | null };
```

Inclusion rules:
1. Public project with `repo` and a snapshot entry → included, date from `started` if set, else the
   GitHub `createdAt` month.
2. Public project without `repo`, but with `started` → included without GitHub numbers.
3. Private project → included only if `show_on_map: true` **and** `started` is set; no link, no
   numbers (D-U6 default: hidden).
4. Anything else → excluded; `integrity.ts` prints a warning naming the project.

## Encodings

| Channel | Encoding |
|---|---|
| y (rows) | `row`, in THEMES order (signalling → cancer & drug response → proteomics & multi-omics → scientific computing → earlier work) |
| x | `date`, UTC time scale, year ticks, domain = [min date − 3 months, generatedAt + 3 months] |
| overlap | dodge within each row (points from the same months stack vertically inside the row band) |
| radius | sqrt scale of `stars` (null → 0), range ≈ [4, 18] px |
| fill | `statusGroup`, 4 colours from tokens (`--map-1` … `--map-4`), with a legend |
| opacity | `commits12m > 0` → 0.9; otherwise 0.35 (shows recent activity) |
| stroke | thin text-colour ring; **thicker muted ring** for `archived` (dashed if the plotting library supports a per-point dash; Observable Plot does not) |
| link | `href` (same tab); circles without `href` are not links |
| tooltip | title, row, started/created month (with source), ★ stars, commits (default branch), commits last 12 months, last push, language, latest release, DOI |
| caption | "GitHub data as of <generatedAt, D MMM YYYY>. Commit counts cover each repository's default branch." |

Typography: row labels and axis ticks in the monospace token, small caps/uppercase like the
Quine map. Gridlines are faint. No chart title inside the SVG; the section heading is outside.

## Behaviour

- Island: `client:visible`. The SVG is drawn on the client; the server renders the container
  (with fixed min-height to avoid layout shift) plus `SoftwareList`.
- Width follows the container (ResizeObserver); minimum drawing width 600 px. Below that, the
  container scrolls horizontally (`overflow-x: auto`). The page itself never scrolls sideways.
- `prefers-reduced-motion`: no transitions.
- Theme switch: colours come from CSS variables, so the map re-themes without redrawing.

## Static fallback (`SoftwareList.astro`)

Always in the HTML, below the map: a `<table>` (caption "Research software, by domain and
start date") with columns Project (link if `href`), Domain, Started, Stars, Commits (12 mo), Last
push, Status. Grouped by row, sorted by date. Numbers right-aligned. With JS the table stays
visible, with a collapsible "Table view" `<details open>`.

## Snapshot script (`site/scripts/fetch_github_snapshot.py`)

- Token: `GITHUB_TOKEN` → `GH_TOKEN` → `gh auth token`. Never written to disk.
- Curated repos: public projects with a `repo` URL `https://github.com/<owner>/<name>`, any owner
  (for example the BioVisForge org).
- One GraphQL request per batch of 20 repos: `createdAt`, `pushedAt`, `stargazerCount`,
  `forkCount`, `isArchived`, `isPrivate`, `primaryLanguage`, `latestRelease{tagName,publishedAt}`,
  default branch `history{totalCount}` and `history(since: now−365d){totalCount}`.
- Safety: abort without writing if any curated repo is reported private, or matches a name in
  `config/private-repositories.txt`, or does not resolve (unless `--allow-missing`, which records
  it under `errors`).
- Candidates: a second query lists `bibymaths`'s public, non-fork repos. Those not curated are
  printed (never written into the site).
- Output: `site/src/data/github-snapshot.json`, keys sorted, 2-space indent, keyed by project id;
  `generated_at` only changes when some other value changes (no churn commits).

## Acceptance checklist (P4.5)

- [ ] Every circle's numbers equal the snapshot values (spot-check 3 against github.com)
- [ ] No private project shows a link or a number; with default settings no private project is drawn
- [ ] Clicking each of 3 sample circles lands on the expected page (write-up / docs / repo)
- [ ] Tooltip shows all listed fields; missing values are omitted, not shown as 0
- [ ] Legend matches fill colours in both themes; contrast of circles against background ≥ 3:1
- [ ] 360 px width: map scrolls inside its box, page does not; table readable
- [ ] JS disabled: table and data-as-of caption present; no empty gap larger than the min-height
- [ ] Screen reader: map has an accessible name and points to the table; table has caption and headers
- [ ] `npm run build` green; privacy scan clean; `astro check` clean
- [ ] D-10 recorded (SveltePlot vs Observable Plot) with the reason

## Second view: "Lines of code" streamgraph (user request after P4.4, D-53)

- Data: the snapshot script also reads `GET /repos/{owner}/{name}/stats/code_frequency` for each curated public
  repository and stores `code_frequency: [["YYYY-MM", added, deleted], …]` (months with any change; `null` when GitHub
  has no statistics: 202 after all retries, 204, or 10,000+ commits). Never computed at build time.
- `software.ts` `streams.byProject` / `streams.byDomain`: monthly rows, zero-filled, counted from each project's map date
  (`started`, else the repository's creation month); earlier months are imported history and are left out.
- Drawing (svelteplot): `AreaY`, `stack { offset: 'diverging', order: 'inside-out' }`, `curve: 'monotone-x'`; lines added
  above the centre line, deleted below; one stream per project, coloured by domain; y = symlog (constant 1000) with true
  values on the axis; same x domain and height as the projects view. Hover tooltip: project, domain, month, exact added
  and deleted for that month (from the data).
- Switch: segmented control "Projects" | "Lines of code" (aria-pressed); the views scale into/out of the centre line with a
  fade (0 ms with prefers-reduced-motion). Hidden without JS.
- Text equivalent: `LinesList.astro` (`<details>` "Lines of code, table view"): per project lines added, deleted, months
  with changes, first–last month.
- Caveat shown under the chart: GitHub counts every file (data, notebooks, generated files); symlog areas are not
  proportional.

## Net change and code size (user request, D-54)

- Streamgraph tooltip and "Lines of code" table: net = added − deleted (month, or the project's period in the table).
  Not plotted: it can be negative (rewrites, clean-ups, imported history left out) and GitHub counts every file.
- Code size: the snapshot also stores `languages` (GET /repos/{owner}/{name}/languages: bytes per language, GitHub's
  linguist statistics without vendored, generated and data files). Projects tooltip: "Code: <lang> <size> · …" (top 3,
  "+n more"); table column "Code size": total · largest language. Current size only (GitHub keeps no history).
