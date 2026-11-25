---
description: Do exactly one migration task (the next open one, or a given task ID), verify it, record it, commit it
argument-hint: "[task ID, e.g. P1.2]"
---

Do one migration task, end to end.

**Task to do:** `$ARGUMENTS`. If that is empty, take the first open (`- [ ]`) task in the
current phase in `docs/migration/PROGRESS.md`.

## Steps

1. **Load context.** Read the task in `docs/migration/PLAN.md` (goal, steps, acceptance criteria)
   and any spec or skill it names. Confirm you are on branch `astro-migration` and that the
   working tree has no unrelated uncommitted changes. If it does, stop and ask.
2. **Check preconditions.** If the task is marked `USER`, or depends on a pending user decision,
   do not implement it. Explain what the user needs to do or decide, then stop.
   If the task depends on an earlier open task, say so and stop.
3. **Implement.** Make the smallest change that meets the acceptance criteria. Follow the skills
   `astro-site-conventions`, `content-porting` and `software-map` where they apply.
   Do not start the next task.
4. **Verify.** Run every check the acceptance criteria name. The minimum is `npm run build`
   inside `site/` once `site/` exists. For porting tasks, also run `npm run parity` and
   `text_parity.py` on the affected pages. Never mark a criterion as met without the command
   output that shows it.
5. **Record.** In `docs/migration/PROGRESS.md`:
   - tick the task: `- [x] P<n>.<m> …`
   - append to the session log: date (YYYY-MM-DD), task ID, what changed (files), and the evidence
     (the commands and a one-line result for each)
   - add anything the user must decide under "Pending user decisions"
   If you made a design or dependency choice, add or update an entry in `docs/migration/DECISIONS.md`.
6. **Commit.** `git add` only the files of this task, then
   `git commit -m "migration(P<n>.<m>): <summary>"`. Do not push.
7. **Report** in at most 8 lines: what was done, the evidence, and the next task ID.

If any check fails and you cannot fix it within the task's scope, leave the task unticked, log
the failure with its output in `PROGRESS.md`, commit nothing that breaks the build, and report.
