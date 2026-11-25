---
description: Add one research or software project to data/projects.yaml (and optionally a research write-up)
argument-hint: "<github repo URL or project name>"
---

Add a project: `$ARGUMENTS`

1. Read `docs/migration/CONTENT-MODEL.md` (section "projects") and `data/projects.yaml`.
2. Gather the fields. Ask the user, in one message, for anything you cannot take from a source
   the user controls:
   - `title`, `theme` (one of the themes in `site/src/lib/taxonomy.ts`), `status`, a one-sentence
     `summary` in the user's own words, `methods`, `research_tags` (controlled vocabulary only)
   - `repo_visibility` (`public` or `private`). For a private project, **do not** add `repo`.
   - optional: `docs`, `pypi`, `doi`, `started` (YYYY-MM), `featured`, `show_on_map`
   You may suggest a `summary` drafted from the repository README, but you must label it as a
   draft and get the user's approval. Never copy a README wholesale.
3. Create a stable `id` and `slug` (lowercase kebab-case, unique), and set `order` to the
   current maximum plus 1 unless the user says otherwise.
4. Append the entry to `data/projects.yaml`, keeping the existing formatting style.
5. If the user wants a research write-up, create `site/src/content/research/<id>/index.md` from the
   sections listed in the Hugo README ("Overview, Scientific question, Model and method, Inputs,
   Outputs, My contribution, Provenance, Scope and limitations, Resources") with headings only,
   set `detail_url: /research/<id>/`, and leave the body for the user. Do not write a write-up
   until contribution and provenance can be backed by public material.
6. For a public repo, run `npm run snapshot` so the map picks it up.
7. Run `npm run build` inside `site/`. Report and stop. Commit only if the user asks.
