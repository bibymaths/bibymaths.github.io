/**
 * Cross-file integrity checks (old rules R20–R27 plus the research network R14–R18).
 * Runs once per build (memoised) from BaseLayout. Collects every problem, then throws a
 * single error listing all of them, so one build shows everything that needs fixing.
 */
import { getCollection } from 'astro:content';
import { loadNetwork } from './network';
import { resolvePublicFile } from './paths';
import { privateAliases } from './privacy';
import { loadSnapshot } from './software';
import { containers } from './containers';
import { anchorize } from './format';
import { THEMES } from './taxonomy';
import REDIRECTS from '../redirects.json';

let checked: Promise<void> | null = null;

export function assertIntegrity(): Promise<void> {
  checked ??= run();
  return checked;
}

function duplicates(values: string[]): string[] {
  return [...new Set(values.filter((v, i) => values.indexOf(v) !== i))];
}

async function run(): Promise<void> {
  const problems: string[] = [];
  const warnings: string[] = [];

  const [projects, outputs, conferences, conferenceOutputs, publications, blog, pages] = await Promise.all([
    getCollection('projects'),
    getCollection('outputs'),
    getCollection('conferences'),
    getCollection('conferenceOutputs'),
    getCollection('publications'),
    getCollection('blog'),
    getCollection('pages'),
  ]);

  const projectIds = new Set(projects.map((p) => p.id));
  const outputIds = new Set(outputs.map((o) => o.id));
  const conferenceIds = new Set(conferences.map((c) => c.id));
  const conferenceOutputIds = new Set(conferenceOutputs.map((c) => c.id));

  // R20 slugs unique
  for (const slug of duplicates(projects.map((p) => p.data.slug))) problems.push(`projects.yaml: duplicate slug "${slug}"`);

  // R21/R22 detail_url unique and resolving. The research write-ups were removed (D-65); data/projects.yaml keeps
  // detail_url for Hugo until cutover, and each one must now be a redirect in src/redirects.json.
  const detailUrls = projects.flatMap((p) => (p.data.detail_url ? [p.data.detail_url] : []));
  for (const url of duplicates(detailUrls)) problems.push(`projects.yaml: duplicate detail_url "${url}"`);
  for (const p of projects) {
    if (!p.data.detail_url) continue;
    if (!(p.data.detail_url in REDIRECTS)) {
      problems.push(`projects.yaml: ${p.id}: detail page for ${p.data.detail_url} does not exist and has no redirect in src/redirects.json`);
    }
  }

  // R23 canonical unique; R24 output.project exists
  for (const url of duplicates(outputs.flatMap((o) => (o.data.canonical ? [o.data.canonical] : [])))) {
    problems.push(`outputs.yaml: duplicate canonical URL "${url}"`);
  }
  for (const o of outputs) {
    if (o.data.project && !projectIds.has(o.data.project)) problems.push(`outputs.yaml: ${o.id}: unknown project "${o.data.project}"`);
  }

  // R25 / R26 conference outputs
  for (const co of conferenceOutputs) {
    if (co.data.conference && !conferenceIds.has(co.data.conference)) {
      problems.push(`conference_outputs.yaml: ${co.id}: unknown conference "${co.data.conference}"`);
    }
    // N4: a conference output's project must exist
    if (co.data.project && !projectIds.has(co.data.project)) {
      problems.push(`conference_outputs.yaml: ${co.id}: unknown project "${co.data.project}"`);
    }
    // R26: a `file` must exist, unless the output has its slide deck (/presentations/<slug>/): since cutover the talk
    // PDFs are gone and the decks replace them (D-67); `file` stays in the data as the record of the source PDF
    const deck = `/presentations/${co.id.replace(/^talk-/, '')}/index.html`;
    if (co.data.file && !resolvePublicFile(`/presentations/${co.data.file}`) && !resolvePublicFile(deck)) {
      problems.push(`conference_outputs.yaml: ${co.id}: presentation file "${co.data.file}" does not exist in presentations/ and the output has no slide deck`);
    }
  }

  // R27 front-matter references resolve
  const refCheck = (where: string, kind: string, ids: string[], known: Set<string>) => {
    for (const id of ids) if (!known.has(id)) problems.push(`${where}: unknown ${kind} "${id}"`);
  };
  for (const p of publications) {
    refCheck(`publications/${p.id}`, 'output_id', [p.data.output_id], outputIds);
  }
  for (const b of blog) {
    const where = `blog/${b.id}`;
    refCheck(where, 'related_projects', b.data.related_projects, projectIds);
    refCheck(where, 'related_publications', b.data.related_publications, outputIds);
    refCheck(where, 'related_conferences', [...b.data.related_conferences, ...(b.data.conference ? [b.data.conference] : [])], conferenceIds);
    refCheck(where, 'related_talks', b.data.related_talks, conferenceOutputIds);
  }

  // page paths must be unique across pages and blog
  const allPaths = [
    ...pages.map((p) => p.data.path),
    ...blog.map((b) => b.data.path ?? `/blog/${b.id}/`),
  ];
  for (const p of duplicates(allPaths)) problems.push(`content: two entries render at the same path "${p}"`);

  // R14–R18 research network
  problems.push(...loadNetwork().problems);

  // Links to /software/index/#<anchor> (or the old /projects/#<anchor>, which redirects there keeping the anchor, D-72)
  // in content must hit a project row (public slug or private alias, D-42) or a theme heading
  const aliases = await privateAliases();
  const projectAnchors = new Set([
    ...projects.map((p) => aliases.get(p.id) ?? p.data.slug),
    ...THEMES.map((t) => anchorize(t)),
  ]);
  for (const e of [...pages, ...publications, ...blog]) {
    for (const m of (e.body ?? '').matchAll(/\/(?:projects|software\/index)\/#([A-Za-z0-9_-]+)/g)) {
      if (!projectAnchors.has(m[1]))
        problems.push(`content ${e.id}: link to #${m[1]} on /software/index/ has no target (a private project's anchor is its alias, e.g. ${[...aliases.values()][0] ?? 'private-1'})`);
    }
  }

  // D-66: container packages only for existing public projects
  for (const c of containers()) {
    const p = projects.find((x) => x.id === c.project);
    if (!p) problems.push(`ghcr-snapshot.json: ${c.name}: unknown project "${c.project}"`);
    else if (p.data.repo_visibility !== 'public') problems.push(`ghcr-snapshot.json: ${c.name}: project "${c.project}" is private`);
  }

  // CV (data/cv.yaml): every selected output exists in outputs.yaml and has a citation somewhere
  const cvOutputs = await getCollection('cvOutputs');
  for (const o of cvOutputs) {
    const output = outputs.find((x) => x.id === o.id);
    if (!output) problems.push(`cv.yaml: selected_outputs: unknown output "${o.id}" (not in data/outputs.yaml)`);
    else if (!o.data.citation && !output.data.citation) problems.push(`cv.yaml: selected_outputs: "${o.id}" has no citation (add one in outputs.yaml or here)`);
  }

  // Software map coverage (warnings only)
  for (const p of projects) {
    if (p.data.repo_visibility === 'private' && p.data.show_on_map && !p.data.started) {
      warnings.push(`projects.yaml: ${p.id}: show_on_map needs "started: YYYY-MM" for a private project; it will not be drawn`);
    }
  }

  // P4.2 snapshot coverage: every curated public GitHub project has an entry; entries match a public project
  const snapshot = loadSnapshot();
  if (!snapshot) {
    warnings.push('src/data/github-snapshot.json is missing: the software map has no GitHub numbers (run npm run snapshot)');
  } else {
    const byId = new Map(projects.map((p) => [p.id, p]));
    for (const p of projects) {
      const repo = p.data.repo_visibility === 'public' ? p.data.repo : undefined;
      if (!repo || !/^https:\/\/github\.com\/[^/]+\/[^/]+/.test(repo)) continue;
      const entry = snapshot.repos[p.id];
      if (!entry) {
        const err = snapshot.errors[p.id];
        warnings.push(`projects.yaml: ${p.id}: public repository not in src/data/github-snapshot.json${err ? ` (snapshot error: ${err})` : ''}; run npm run snapshot`);
      } else if (repo.replace(/\/$/, '').toLowerCase() !== entry.url.replace(/\/$/, '').toLowerCase()) {
        warnings.push(`projects.yaml: ${p.id}: repo is ${repo} but the snapshot has ${entry.url}; run npm run snapshot`);
      }
    }
    for (const id of Object.keys(snapshot.repos)) {
      const p = byId.get(id);
      if (p?.data.repo_visibility === 'private') problems.push(`src/data/github-snapshot.json: entry "${id}" belongs to a private project; delete it and run npm run snapshot`);
      else if (!p) warnings.push(`src/data/github-snapshot.json: entry "${id}" matches no project in projects.yaml (stale; run npm run snapshot)`);
    }
  }

  for (const w of warnings) console.warn(`[integrity] ${w}`);
  if (problems.length) {
    throw new Error(`Site integrity check failed (${problems.length} problem(s)):\n- ${problems.join('\n- ')}`);
  }
}
