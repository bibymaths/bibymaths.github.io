# bibymaths.github.io

Abhinav Mishra's academic website: Astro (static) + Svelte islands, deployed to GitHub Pages by
`.github/workflows/deploy.yml` on every push to `main`. Design decisions: `docs/DECISIONS.md`.

## Layout

```
data/*.yaml            facts: projects, outputs, conferences, conference_outputs, research_network, cv, social_cards, zotero
data/metrics.json      distribution statistics (collected by scripts/update_metrics.py on every deploy)
src/content/           prose: pages/, publications/, blog/
src/content.config.ts  schemas (per-entry rules)   ·   src/lib/integrity.ts  cross-file rules
src/data/*.json        snapshots (never hand-edit): github-snapshot (weekly workflow), zotero-snapshot and
                       openalex-cache (weekly workflow), ghcr-snapshot (scripts/fetch_ghcr_snapshot.py, by hand)
src/redirects.json     legacy URLs that must keep working
public/                files served as is: CV PDF, gallery, talk decks, posters, blog media
talks/                 Quarto sources of the talk decks; talks/README.md explains how to add a talk
scripts/               Python: snapshots, social cards, CV PDF (cv_pdf.py), posters, privacy scan, statistics
config/private-repositories.txt   protected repo names — never edit, never copy names anywhere
```

## Rules

1. **Privacy.** `repo_visibility: private` ⇒ no `repo`, no GitHub link, no GitHub stats, no DOI or Zenodo link
   (a Zenodo download count without a link is allowed, D-58). Never add people,
   supervision, affiliation or collaboration that the user has not confirmed. No travel or booking data.
2. **No invented facts.** No made-up citations, DOIs, dates, numbers, versions or performance claims.
   Bibliographic `citation`/`bibtex` only from a complete record.
3. **The user's words.** Do not rewrite the user's prose unless asked. Drafts you write are marked as drafts.
4. **URLs are permanent.** Never change or remove a published URL without a redirect in `src/redirects.json`
   and the user's approval.
5. **Dependencies.** Ask before adding one; record it in `docs/DECISIONS.md`. Never type versions from memory.
6. **Git.** Never push or force-push. Commit only when asked.

## Commands

```bash
npm run dev        # local server
npm run build      # cards → astro check → build → Pagefind → privacy scan
npm run snapshot   # refresh GitHub stats locally (needs gh auth)
```

## Common tasks

- New project: `/add-project <repo or name>`
- New blog post: `/add-post <title>`
- Refresh map data: `/refresh-snapshot`
- Before any release-like change: dispatch `privacy-auditor`

Conventions: skills `astro-site-conventions`, `content-porting` (for importing old material),
`software-map`.
