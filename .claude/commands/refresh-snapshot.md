---
description: Refresh the GitHub statistics snapshot that feeds the software map
---

1. At the repository root, run `npm run snapshot`.
   - Token: the script uses `GITHUB_TOKEN`, then `GH_TOKEN`, then `gh auth token`.
     If none is available, tell the user to run `gh auth login` and stop.
     Never ask the user to paste a token into the chat.
2. The script prints:
   - per-repository changes (stars, commits, last push)
   - **candidates**: public repositories of `bibymaths` that are not in `data/projects.yaml`
   - errors: repositories that could not be resolved (renamed, deleted, or not public)
3. Show the user a short summary of these three lists. Never add a candidate to
   `data/projects.yaml` on your own. Offer `/add-project <repo>` instead.
4. If the script reports an error for a curated repository, do not edit `data/projects.yaml` to
   hide it. Report it. The user decides.
5. Run `npm run build` to confirm the map still renders. Commit the snapshot only if the
   user's arguments say `commit`: `$ARGUMENTS`
   (message: `data: refresh GitHub snapshot`).
