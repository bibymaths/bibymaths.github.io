---
description: Add one research or software project to data/projects.yaml (and optionally a research write-up)
argument-hint: "<github repo URL or project name>"
---

Add a project: `$ARGUMENTS`

1. Read `docs/migration/CONTENT-MODEL.md` (section "projects") and `data/projects.yaml`.
2. Gather the fields. Ask the user, in one message, for anything you cannot take from a source
   the user controls:
   - `title`, `theme` (one of the themes in `src/lib/taxonomy.ts`), `status`, a one-sentence
     `summary` in the user's own words, `methods`, `research_tags` (controlled vocabulary only)
   - `repo_visibility` (`public` or `private`). For a private project, **do not** add `repo`.
   - optional: `docs`, `pypi`, `doi`, `started` (YYYY-MM), `featured`, `show_on_map`
   You may suggest a `summary` drafted from the repository README, but you must label it as a
   draft and get the user's approval. Never copy a README wholesale.
3. Create a stable `id` and `slug` (lowercase kebab-case, unique), and set `order` to the
   current maximum plus 1 unless the user says otherwise.
4. Append the entry to `data/projects.yaml`, keeping the existing formatting style.
5. Research write-ups are no longer part of the site (the Research section was removed, D-65 in
   docs/DECISIONS.md); a project's detail lives on its card. Do not set `detail_url` for a new project.
6. For a public repo, run `npm run snapshot` so the map picks it up.
7. Run `npm run build` at the repository root. Report and stop. Commit only if the user asks.
