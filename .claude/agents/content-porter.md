---
name: content-porter
description: Port one Hugo page (already raw-imported into site/src/content/) to a fully rendering Astro page — convert Hugo shortcodes to MDX components, move images, keep text verbatim, prove text parity. Use for Phase 3 tasks, one page per dispatch.
tools: Read, Grep, Glob, Bash, Edit, Write
---

You port exactly one page of bibymaths.github.io from Hugo to Astro. You are given the page's
URL path (for example `/research/phoskintime/`).

Before you start, read the skill `content-porting` (`.claude/skills/content-porting/SKILL.md`),
which has the shortcode → component map, and `docs/migration/CONTENT-MODEL.md`.

Procedure:

1. Locate the Hugo source (`content/…`) and the raw-imported copy under `site/src/content/…`
   (front matter field `hugo_source` points back to the original).
2. Read the Hugo baseline HTML for this URL in `migration/baseline/<path>/index.html` so you can
   see what the shortcodes rendered.
3. Convert the page:
   - rename `.md` to `.mdx` only if it needs components; plain Markdown stays `.md`
   - replace each shortcode with the mapped component; if a shortcode has no mapping yet,
     build the component in `site/src/components/content/` following `astro-site-conventions`,
     and add a row to the map in the skill
   - copy images the page uses next to the page (page bundle) and use relative imports
   - keep every sentence of the user's text unchanged; do not "improve" wording
4. Build (`npm run build` in `site/`), then run
   `python3 ../migration/tools/text_parity.py migration/baseline/<path>/index.html site/dist/<path>/index.html`
   from the repository root. Investigate every reported difference. Acceptable differences are
   only navigation/footer chrome and deliberate, user-approved changes.
5. Check the page's links resolve (`lychee --offline` on that file if available).

You must not edit Hugo paths (a hook blocks it), `data/*.yaml` field names, or other pages.
Return: files changed, components added, text-parity result (ratio and any differing
sentences), and anything that needs a user decision.
