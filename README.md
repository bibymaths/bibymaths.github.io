# Abhinav Mishra — academic website

Source of https://bibymaths.github.io/: a static [Astro](https://astro.build/) site with Svelte islands,
deployed to GitHub Pages. Facts live in small YAML files under `data/`; prose lives in `src/content/`.
Design decisions and their history: `docs/DECISIONS.md`.

## Run it locally

Node version: `.nvmrc`. Python 3 with the packages in `scripts/requirements.txt`, and `rsvg-convert`
(librsvg) for the social cards.

```bash
npm ci
npm run dev        # local server
npm run build      # social cards → astro check → build → Pagefind → privacy scan
npm run preview    # serve dist/
```

`npm run build` fails on schema errors (`src/content.config.ts`), on cross-file errors
(`src/lib/integrity.ts`, e.g. an unknown project id) and on privacy findings
(`scripts/check_public_build.py`).

## Layout

```
data/          projects, outputs, conferences, conference_outputs, research_network, cv, social_cards, zotero (YAML)
               metrics.json: distribution statistics, refreshed by scripts/update_metrics.py on every deploy
src/content/   pages/, publications/, blog/ (Markdown and MDX)
src/data/      generated snapshots, never edited by hand
src/redirects.json   legacy URLs that must keep working
public/        files served as is: CV PDF, gallery photos, talk decks, posters, blog media
talks/         Quarto sources of the talk decks
scripts/       Python build and maintenance scripts
config/private-repositories.txt   protected repository names: never edit, never copy the names elsewhere
```

## Add a project

Append an entry to `data/projects.yaml` (or use the Claude Code command `/add-project`). A project with
`repo_visibility: private` never gets a `repo` field, a GitHub link, GitHub statistics, a DOI or a Zenodo link
(its Zenodo download count is shown without a link, D-58). Use only these
research tags: `ODE/PDE`, `Bayesian`, `Optimization`, `Proteomics`, `Networks`, `HPC`, `Workflow`.

## Add a publication or scholarly output

Add a stable entry to `data/outputs.yaml`. DOI, PDF, code, data and documentation are independent
optional fields. Add `citation` and `bibtex` only when the bibliographic record is complete.
A page under `src/content/publications/<id>/` with a matching id gives the output its own URL.

## Add a blog post

Create `src/content/blog/<slug>/index.mdx` (or use `/add-post`) and keep `draft: true` while writing.
Link a post to existing entries with `related_projects` and `related_publications` (ids from `data/`).
For commentary on third-party research, fill `source` and keep your commentary visibly separate from
the cited authors' claims.

## Add a conference, talk or poster

Append the event to `data/conferences.yaml` with a stable `id`, dates, location, `section`
(`upcoming`, `submitted` or `attended`), status and official URL. A talk or poster in
`data/conference_outputs.yaml` references the event once with `conference: <id>`.

A talk is a Quarto deck: `python3 talks/new_talk.py <slug> "<title>"`, then follow `talks/README.md`
(`python3 talks/build_decks.py` renders the decks into `public/presentations/`).

## Generated data

| File | Made by | When |
|---|---|---|
| `src/data/github-snapshot.json` | `npm run snapshot` (`scripts/fetch_github_snapshot.py`) | monthly workflow, or by hand |
| `src/data/zotero-snapshot.json`, `openalex-cache.json` | `scripts/fetch_zotero_snapshot.py` (needs `ZOTERO_API_KEY`) | monthly workflow |
| `src/data/ghcr-snapshot.json` | `scripts/fetch_ghcr_snapshot.py` | by hand |
| `src/data/gallery-places.json` | `scripts/gallery_places.py` | by hand, after adding photos |
| `data/metrics.json`, `generated/stats.tex` | `scripts/update_metrics.py` | every deploy |
| `public/files/Abhinav_Mishra_CV_03_04_2026.pdf` | `scripts/cv_pdf.py` (RenderCV) from `data/cv.yaml` | by hand, then commit |
| `public/posters/*.svg` and the stub PDFs | `scripts/poster_svgs.py` | by hand |
| `public/images/social/` | `scripts/social_cards.py` | every build (not committed) |

## Deploys

`.github/workflows/deploy.yml` builds and deploys on every push to `main` and once a month, started by the last
step of the monthly snapshot workflow (`.github/workflows/github-snapshot.yml`, 1st of the month). It collects the
distribution statistics, builds the site, scans the repository with Gitleaks and checks links before
publishing. Repository secrets used: `CV_FORBIDDEN` (privacy scan of the CV), `ZOTERO_API_KEY`, and
optionally `GHCR_READ_TOKEN`.

## License

Content (text, images, photographs, talks, posters, CV): [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/),
see `LICENSE-CONTENT.md`. Source code: MIT, see `LICENSE`. Third-party material keeps its own license.
