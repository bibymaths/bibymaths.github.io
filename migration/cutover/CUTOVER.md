# Cutover checklist (Phase 7)

Run through `/cutover`. Each numbered step is one commit (`migration(P7.<n>): …`), so any
step can be reverted on its own. Steps marked **USER** use commands that Claude Code is denied
by `.claude/settings.json`. The user runs them in a terminal.

## 1. Catch up with main

Content may have been added to the Hugo site on `main` during the migration.

```bash
git fetch origin                       # USER if Claude has no network access
git log --oneline <base-sha>..origin/main -- content data static assets   # base-sha is in PROGRESS.md
```

- Merge `main` into `astro-migration` (`git merge origin/main`, ask first).
- For every changed or new file under `content/`, port it (content-porting skill). For `data/`,
  run the build: schemas will flag anything new. For `static/`, `sync_static.py` picks it up.
- Rebuild the Hugo baseline from the merged tree and regenerate `migration/urls/hugo.txt`
  (P0.2 commands). Run `npm run parity`, which must show 0 missing.

## 2. Large files and /signal (per D-U2 and D-U1)

Apply the user's decisions exactly as recorded in DECISIONS.md:

- D-U2 "keep in git": `git mv static/files site/public/files` (same for `images`, `presentations`)
  and remove those lines from `.gitignore`. Also `git mv assets/blog site/public/blog`: the blog figures
  and video that Hugo published from assets/ at /blog/2026/… (synced by sync_static.py until then, P3.6). Other choices: follow the recorded plan.
- D-U1: "archived copy": commit the built `migration/baseline/signal/` as `site/public/signal/`.
  "port": the page must already exist. "retire": add redirects for every `/signal/…` URL.

## 3. Remove Hugo

**USER** (submodule removal is denied to Claude):

```bash
git submodule deinit -f themes/PaperMod
git rm -f themes/PaperMod
rm -rf .git/modules/themes/PaperMod
```

Claude (with `.claude/cutover-approved` present, the path guard allows this):

```bash
git rm -r --quiet hugo.toml archetypes layouts content assets signal .gitmodules \
  scripts/check_projects.rb scripts/check_site_data.rb scripts/check_relationships.rb \
  scripts/generate_social_cards.rb scripts/check_public_build.py .github/workflows/hugo.yaml
```

Before removing `content/` and `assets/`, prove nothing is lost:
- every `content/**/*.md` path appears as `hugo_source:` in some file under `site/src/content/`
- every image referenced by ported pages exists under `site/src/` or `site/public/`
Keep `static/` only if D-U2 says so; otherwise it is gone after step 2.

## 4. Move the Astro site to the repository root

```bash
git mv site/src site/public site/astro.config.mjs site/package.json \
  site/package-lock.json site/tsconfig.json site/.nvmrc .
# scripts/ already exists at the root (statistics collector, D-30): move the files, not the folder
git mv site/scripts/* scripts/
```

Move any other tracked file in `site/` (check with `git ls-files site`). Delete scaffold leftovers
(`site/README.md`). Then:
- `package.json`: remove `predev`/`sync_static` from `prebuild` (static is now in `public/`),
  set `"parity": "python3 migration/tools/url_parity.py compare migration/urls/hugo.txt dist --redirects src/redirects.json"`
- `.gitignore`: replace the `/site/…` lines with `/node_modules/`, `/dist/`, `/.astro/`,
  `/public/images/social/`. Keep the Python cache lines.
- `src/lib/paths.ts` needs no change (it finds `data/` from the new root).

## 5. Workflows and Dependabot

```bash
git rm .github/workflows/astro-ci.yml
cp migration/cutover/workflows/deploy.yml .github/workflows/deploy.yml
cp migration/cutover/workflows/github-snapshot.yml .github/workflows/github-snapshot.yml
cp migration/cutover/dependabot.yml .github/dependabot.yml
# statistics tests (D-30): the deploy runs `unittest discover -s tests`; point the workflow test at
# deploy.yml and drop the Hugo template test (it needs hugo.toml and layouts/, removed in step 3)
cp migration/cutover/tests/test_metrics_workflow.py tests/test_metrics_workflow.py
git rm tests/test_metrics_hugo.py
```

Zotero research areas (P4.7, D-57): add a weekly step to `.github/workflows/github-snapshot.yml` that runs
`python3 site/scripts/fetch_zotero_snapshot.py` with `env: ZOTERO_API_KEY: ${{ secrets.ZOTERO_API_KEY }}` (the
repository secret already exists, set by the user 2026-11-25) and commits `site/src/data/zotero-snapshot.json` and
`site/src/data/openalex-cache.json` only when they changed. The script never prints or writes the key; on an unchanged
library it exits without writing (If-Modified-Since-Version). Add `pyyaml` to that job's Python setup.

Keep `.lychee.toml` (the deploy workflow uses it). Remove the old `--remap` list: links are checked
against `dist/` directly.

## 6. Documentation and Claude Code configuration

- Replace `README.md` with a maintenance README: how to run, how to add a project, a post, a
  publication or a talk, how the snapshot works, and how deploys happen.
- Replace `CLAUDE.md` with `migration/cutover/CLAUDE.post-cutover.md`.
- Replace `.claude/settings.json` with `migration/cutover/settings.post-cutover.json`.
- Delete migration-only Claude files: `.claude/commands/migrate-*.md`, `.claude/commands/url-parity.md`,
  `.claude/commands/cutover.md`, `.claude/agents/content-porter.md`, `.claude/agents/url-parity-auditor.md`,
  `.claude/agents/phase-reviewer.md`, `.claude/hooks/session_status.py`.
  Keep: `add-project`, `add-post`, `refresh-snapshot`, `privacy-auditor`, the three skills, `guard_paths.py`.
- Move `docs/migration/DECISIONS.md` to `docs/DECISIONS.md` (history). Keep the rest of
  `docs/migration/` until step 8.

## 7. Final verification (paste results into PROGRESS.md)

```bash
npm ci
npm run build               # astro check, build, Pagefind, privacy scan
npm run parity              # 0 missing
lychee --config .lychee.toml --root-dir "$PWD/dist" --index-files index.html 'dist/**/*.html'
```

Dispatch `privacy-auditor` (must be CLEAN). Spot-check in `npm run preview`: home, a research
write-up, a publication with Cite/BibTeX, the blog and its RSS, search, the software map, 404.

## 8. Remove migration scaffolding

```bash
git rm -r migration docs/migration MIGRATION-KIT.md
```

Remove the `parity` script from `package.json`. **USER**: delete the marker file
`.claude/cutover-approved` (it is untracked).

## 9. Hand over (USER)

1. `git push -u origin astro-migration`
2. Open a PR into `main`. The deploy workflow runs on `main` only. Review the PR diff summary.
3. Repository Settings → Pages: source must be "GitHub Actions" (already the case for the Hugo site).
4. Merge. Watch the "Deploy site to GitHub Pages" run, then open https://bibymaths.github.io/.
5. Run "Refresh GitHub snapshot" once by hand (Actions tab → Run workflow).

**Rollback:** revert the merge commit on `main`. The Hugo files and `hugo.yaml` come back intact,
and the next push deploys Hugo again.
