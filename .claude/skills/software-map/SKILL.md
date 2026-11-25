---
name: software-map
description: Build, change or debug the research-software map (domains × time, one circle per project, sized by GitHub stars, linked to write-ups/docs/repos) on bibymaths.github.io. Covers the GitHub snapshot script, the data merge, the SveltePlot and Observable Plot components and the no-JS fallback. Use for Phase 4 tasks or any later change to the map.
---

# Software map

The full specification is `docs/migration/SOFTWARE-MAP-SPEC.md`. Read it first. This skill is
the working procedure.

## Data flow

```
data/projects.yaml ──┐
                     ├─► site/src/lib/software.ts ─► SoftwarePoint[] ─► <SoftwareMap/> (island)
site/src/data/       │                                               └► <SoftwareList/> (static table)
 github-snapshot.json┘
     ▲
     └── site/scripts/fetch_github_snapshot.py  (manual: npm run snapshot; CI: weekly workflow after cutover)
```

- The snapshot is **committed**. Builds never call GitHub.
- Only `repo_visibility: public` projects with a `repo` URL are queried. The script aborts if
  GitHub reports a curated repo as private, or if a curated repo matches a protected name.
- `software.ts` validates the snapshot with Zod and merges it with project data. A project with no
  snapshot entry still appears if it has `started`; otherwise it is left out and an integrity
  warning is printed.

## Implementing (Phase 4)

1. `npm run snapshot` → inspect `src/data/github-snapshot.json` (deterministic, sorted keys).
2. Render `SoftwareMapPlot.svelte` (Observable Plot reference, provided by the kit) on
   `/software/` with `SoftwareList.astro` beneath it. Check it against the spec's acceptance list.
3. Build `SoftwareMap.svelte` with **svelteplot**:
   - read the installed package's own docs/types (`node_modules/svelteplot/`, the README and
     the example sources) before writing code. Do not guess component names or props from memory.
   - reproduce every encoding in the spec (rows, x = month, r = sqrt(stars), fill = status group,
     opacity = recent activity, marked ring = archived, dodge within row, link, tooltip, legend,
     data-as-of note).
   - keep the data in `software.ts`; the component only draws.
4. Compare both side by side (temporary page `/software/map-compare/`, excluded from the sitemap
   and deleted afterwards). Record the choice and reasons in `DECISIONS.md` (D-10). Remove the
   loser from the page, but keep `SoftwareMapPlot.svelte` in the repo as a fallback.

## Verifying

- Every point's numbers match the snapshot (spot-check 3 projects against GitHub manually, and
  note that commit counts are for the default branch only).
- Private projects: no link, no numbers; omitted unless `show_on_map: true` and `started` set.
- Clicking a circle goes to `detail_url`, else `docs`, else `repo`, else the DOI URL.
- Keyboard and screen-reader users get everything from `SoftwareList` (the table is always in the
  HTML, even with JS).
- Works at 360 px (horizontal scroll inside the map container, page does not scroll sideways).
- With JS disabled, the page still shows the table and "GitHub data as of <date>".
- `npm run build` passes; the privacy scan is clean.
