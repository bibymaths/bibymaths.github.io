---
description: Run the full verification gate for the current phase and close it only if everything passes
---

Run the phase gate. Do not fix anything in this command. Report only. The exception is
updating `PROGRESS.md` when the gate passes.

1. Read the current phase and its "Phase gate" in `docs/migration/PLAN.md`.
2. Run, inside `site/` (skip a check only if the plan says it does not apply yet to this phase):
   - `npx astro check`
   - `npm run build` (includes Pagefind and the privacy scan in postbuild)
   - `python3 ../migration/tools/validation_parity.py` (from Phase 1 onward)
   - `npm run parity` (from Phase 3 onward. It must report 0 missing URLs)
   - `lychee --offline --root-dir "$PWD/dist" 'dist/**/*.html'` when lychee is installed
     (otherwise note "lychee not installed locally; runs in CI")
3. Dispatch the `phase-reviewer` agent with the phase number. It checks each acceptance
   criterion independently and has not seen how the work was done.
4. From Phase 3 onward, also dispatch `privacy-auditor` and `url-parity-auditor`.

Report a table: check | result | evidence (one line). Then:

- If every check passes and every reviewer verdict is PASS, set `Current phase:` in
  `PROGRESS.md` to the next phase, log the gate result with the date, and commit
  `migration(P<n>): phase gate passed`.
- Otherwise, list the failures, and add an open task to the current phase in `PROGRESS.md` for
  each failure (IDs `P<n>.fix-<k>`). Do not advance the phase.
