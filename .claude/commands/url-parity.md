---
description: Compare every Hugo URL with the new Astro build and triage the gaps
---

1. Inside `site/`, run `npm run build`, then `npm run parity`.
   The report is written to `migration/reports/url-parity.md`.
2. If there are missing URLs, dispatch the `url-parity-auditor` agent and give it the report path.
3. Show the user the auditor's grouped table:
   - **Port**: the page should exist and is not yet built. Name the task that will build it.
   - **Redirect**: the content moved. Give the proposed `from → to` entry for `site/src/redirects.json`.
   - **Drop?**: needs a user decision. Add it under "Pending user decisions" in `PROGRESS.md`.
4. Do not edit `redirects.json` in this command unless the user's arguments say `apply`:
   `$ARGUMENTS`. With `apply`, add only the **Redirect** rows, rebuild, re-run parity and
   report the new count.
