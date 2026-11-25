# Astro migration kit for bibymaths.github.io

A Claude Code kit that rebuilds the Hugo + PaperMod site as an Astro + Svelte site, one verified
task at a time. It keeps every URL, every fact and your privacy rules. The new site is built in
`site/` next to the live Hugo site, which keeps deploying from `main` until you approve the cutover.

## What's inside

```
MIGRATION-KIT.md                   this guide (deleted at cutover)
CLAUDE.md                          project rules Claude Code loads every session
.claude/
  settings.json                    permissions (no push, no force, no rm -rf) + hooks
  hooks/guard_paths.py             blocks edits to Hugo files until you approve cutover
  hooks/session_status.py          prints the current phase at session start
  commands/                        /migrate-status /migrate-next /migrate-verify /url-parity
                                   /refresh-snapshot /add-project /add-post /cutover
  agents/                          phase-reviewer, url-parity-auditor, privacy-auditor, content-porter
  skills/                          astro-site-conventions, content-porting, software-map
docs/migration/
  PLAN.md                          phases 0–7, tasks, acceptance criteria, phase gates
  PROGRESS.md                      checklist + pending decisions + session log (Claude keeps it current)
  DECISIONS.md                     architecture decisions (Astro, site/, plain CSS, snapshot, …)
  CONTENT-MODEL.md                 schemas + table mapping each old Ruby rule to its new check
  SOFTWARE-MAP-SPEC.md             the Quine-style research-software map
  URL-PARITY.md                    how no URL gets lost
migration/
  tools/url_parity.py              URL inventory + comparison against the Hugo baseline
  tools/text_parity.py             proves ported pages keep your wording
  tools/import_hugo_content.py     raw import of content/ into Astro collections
  tools/validation_parity.py       proves every old Ruby validation rule still fails the build
  site-template/                   reference Astro files copied into site/ in P0.4
  cutover/                         cutover checklist, deploy + weekly snapshot workflows, Dependabot,
                                   post-cutover CLAUDE.md and settings
.github/workflows/astro-ci.yml     branch CI for site/ (builds and checks; never deploys)
```

## Install

On your Fedora machine, in the website repository:

```bash
cd ~/path/to/bibymaths.github.io
git switch main && git pull
git switch -c astro-migration
unzip ~/Downloads/bibymaths-astro-migration-kit.zip -d /tmp/kit
cp -r /tmp/kit/bibymaths-astro-migration-kit/. .  # adds CLAUDE.md, .claude/, docs/, migration/, workflow
git add -A && git commit -m "migration: add Claude Code migration kit"
```

The repo has no `CLAUDE.md`, `.claude/`, `docs/`, `migration/` or `MIGRATION-KIT.md` yet, and the
workflow file name is new, so the kit overwrites nothing.

Prerequisites (P0 checks them):

```bash
sudo dnf install hugo nodejs python3-pyyaml librsvg2-tools   # or your preferred Node LTS install
# Hugo must be the extended edition; CI used 0.146.0 for the live site
# optional: lychee (link checker) — CI runs it anyway
```

## Use

```bash
claude            # in the repo root
```

Then:

| You type | Claude Code does |
|---|---|
| `/migrate-status` | where things stand, what's next, what's waiting on you |
| `/migrate-next` | one task: implement → verify → log → commit (no push) |
| `/migrate-next P1.3` | a specific task |
| `/migrate-verify` | full phase gate with an independent reviewer; advances the phase only if all pass |
| `/url-parity` | which old URLs are not yet covered, and proposed redirects |
| `/refresh-snapshot` | refresh GitHub stars/commits for the map |
| `/add-project`, `/add-post` | content workflows (they keep working after the migration) |
| `/cutover` | Phase 7, only after **you** run `touch .claude/cutover-approved` |

You push (`git push -u origin astro-migration`) whenever you want CI to run. Claude Code is not
allowed to push.

## Your decisions along the way

These are listed in `docs/migration/PROGRESS.md` under "Pending user decisions":
`/signal` (keep, port or retire), where the ~180 MB of PDFs and images should live, the X link,
tag/category pages, optional extras (Quarto slides, RenderCV CV), private projects on the map,
the visual design (P2.4) and SveltePlot vs Observable Plot (P4.4).

## Safety rails

- `git push`, `reset --hard`, `clean`, `rebase`, `rm -rf` and submodule removal are denied to Claude Code.
- Edits to Hugo files are blocked by a hook until you create `.claude/cutover-approved`.
- `config/private-repositories.txt` can never be edited by Claude, and names from it are never written anywhere.
- Every phase has a gate checked by an agent that did not do the work.
- Rollback at any time: the Hugo site on `main` is untouched until you merge the cutover PR,
  and reverting that merge restores it.
