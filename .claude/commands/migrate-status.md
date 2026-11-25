---
description: Report where the Hugo → Astro migration stands, without changing anything
---

Report the migration status. Do not edit any file in this command.

1. Read `docs/migration/PROGRESS.md` and `docs/migration/PLAN.md`.
2. Run `git status --short` and `git log --oneline -10`, and `git branch --show-current`.
   - If the current branch is not `astro-migration`, say so prominently.
3. If `site/` exists, run `npm run build` inside `site/` only when the user passed `--build`
   as an argument: `$ARGUMENTS`. Otherwise do not build.

Reply with, in this order:

- **Phase:** current phase number and name, and how many of its tasks are done (for example 3/5).
- **Last completed:** the last 3 completed task IDs with one line each.
- **Next:** the next open task ID, its goal and its acceptance criteria quoted from `PLAN.md`.
- **Blocked on the user:** every open item under "Pending user decisions" and every task marked
  `USER` that is not done.
- **Repository state:** uncommitted changes, if any, and whether they belong to the current task.

Keep it short. No recommendations beyond the next step.
