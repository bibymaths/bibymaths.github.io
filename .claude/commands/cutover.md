---
description: Phase 7 — replace the Hugo site with the Astro site (only after the user approves)
---

This command changes the repository structure. Follow `migration/cutover/CUTOVER.md` exactly.

## Preconditions (check all; if any fails, report and stop)

1. The file `.claude/cutover-approved` exists. The user creates it by hand. You must not create it.
2. `docs/migration/PROGRESS.md` shows Phases 0–4 gate-passed and Phase 6 decisions recorded
   (Phase 5 may be skipped).
3. No open item under "Pending user decisions" in `PROGRESS.md` is marked "blocks cutover".
4. Branch is `astro-migration`, working tree is clean.
5. `npm run build` and `npm run parity` (0 missing) pass on the current commit.

## Then

Work through `migration/cutover/CUTOVER.md` step by step. Commit after each numbered step
(`migration(P7.<n>): …`) so that every step can be reverted on its own. Run the verification at
the end of the checklist and paste the results into `PROGRESS.md`.

Finish by telling the user exactly what they need to do themselves:
push the branch, open the PR, check the CI run, and merge. Do not push.
