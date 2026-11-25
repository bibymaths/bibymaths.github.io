---
description: Create a draft blog post in the new site
argument-hint: "<title>"
---

Create a blog post draft titled: `$ARGUMENTS`

1. Make a slug (lowercase kebab-case) and check it is not already used in
   `site/src/content/blog/` and does not collide with a URL in `migration/urls/hugo.txt`.
2. Create `site/src/content/blog/<slug>/index.mdx` with this front matter:

   ```yaml
   ---
   title: "<title>"
   description: ""
   date: <today, YYYY-MM-DD>
   draft: true
   tags: []
   categories: []
   kind: Blog            # eyebrow label on the social card, e.g. Commentary, Project note
   related_projects: []  # ids from data/projects.yaml
   related_publications: []  # ids from data/outputs.yaml
   source: null          # for commentary on third-party research: {title, authors, url, doi}
   ---
   ```

3. If `source` will be used, add `<BlogSource />` at the top of the body and remind the user to
   keep their commentary visibly separate from the cited authors' claims.
4. Do not write body text unless the user asked for a draft. If they did, mark AI-drafted
   paragraphs clearly so the user can rewrite them.
5. Run `npm run build` (drafts are excluded from the build; confirm the build still passes).
