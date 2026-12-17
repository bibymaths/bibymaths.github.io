/**
 * /llms.txt (llmstxt.org format) and /llms-full.txt (D-76). Every line comes from the collections: page titles and
 * descriptions from src/content/pages, items from src/lib/machine.ts (same privacy rules), contact links from SITE.
 */
import { getCollection } from 'astro:content';
import { SITE } from './site';
import { ENDPOINTS, abs, conferences, cv, languages, posts, publications, software, talks } from './machine';
import { provenance } from './provenance';

async function pageNote(path: string): Promise<{ title: string; note: string }> {
  const page = (await getCollection('pages')).find((p) => p.data.path === path);
  return { title: page?.data.title ?? path, note: page?.data.description ?? '' };
}

const link = (title: string, url: string, note?: string) => `- [${title}](${url})${note ? `: ${note}` : ''}`;

export async function llmsTxt(): Promise<string> {
  const pages = await Promise.all(['/about/', '/portfolio/', '/software/', '/publications/', '/presentations/', '/posters/', '/conferences/', '/blog/'].map(pageNote));
  const [about, cvPage, sw, pubs, pres, post, conf, blog] = pages;
  const [tools, outs] = await Promise.all([software(), publications()]);
  const contact = SITE.social.map((s) => link(s.name, s.url));
  return [
    `# ${SITE.title}`,
    '',
    `> ${SITE.description}`,
    '',
    '## About',
    '',
    link(about.title, abs('/about/'), about.note),
    link(cvPage.title, abs('/portfolio/'), cvPage.note),
    link('CV (PDF)', abs(SITE.cvPath), 'The CV as a PDF.'),
    '',
    '## Research',
    '',
    link('Software index', abs('/software/index/'), 'Every public project with status, methods, links and the research-software map.'),
    link(blog.title, abs('/blog/'), blog.note),
    '',
    '## Software',
    '',
    link(sw.title, abs('/software/'), sw.note),
    ...tools.map((t) => link(t.title, t.url, t.summary)),
    '',
    '## Publications',
    '',
    link(pubs.title, abs('/publications/'), pubs.note),
    ...outs.map((p) => link(p.title, p.url, `${p.kind}, ${p.year}`)),
    '',
    '## Talks',
    '',
    link(pres.title, abs('/presentations/'), pres.note),
    link(post.title, abs('/posters/'), post.note),
    link(conf.title, abs('/conferences/'), conf.note),
    '',
    '## Contact',
    '',
    ...contact,
    '',
    '## Machine-readable data',
    '',
    ...ENDPOINTS.filter((e) => e.path !== '/llms.txt').map((e) => link(e.path, abs(e.path), e.description)),
    '',
    '## Source',
    '',
    ...sourceLines(),
    '',
  ].join('\n');
}

const SNAPSHOT_LABEL: Record<string, string> = { github: 'GitHub', zotero: 'Zotero', containers: 'Container image', metrics: 'Download statistics' };

/** provenance lines: the commit this build was made from and the snapshot dates (D-81) */
function sourceLines(): string[] {
  const p = provenance();
  return [
    p.commit ? link(`Commit ${p.commit.slice(0, 7)}`, p.commit_url!, `the version of the site and its data this build was made from${p.uncommitted_changes ? ', plus uncommitted changes' : ''}`) : link('Repository', p.repository),
    `- Built: ${p.built_at}`,
    ...Object.entries(p.snapshots).map(([name, at]) => `- ${SNAPSHOT_LABEL[name] ?? name} data: ${at}`),
  ];
}

/** Markdown/MDX body → plain text: imports, components and HTML dropped; links as "text (absolute url)". */
function plain(body: string): string {
  return body
    .replace(/^import .*$/gm, '')
    .replace(/<[^>]+>/g, '')
    .replace(/\[([^\]]+)\]\(([^)]+)\)/g, (_, t, u) => `${t} (${u.startsWith('/') ? abs(u) : u})`)
    .replace(/^#{1,6}\s*/gm, '')
    .replace(/\*\*([^*]+)\*\*/g, '$1')
    .replace(/\*([^*]+)\*/g, '$1')
    .replace(/\n{3,}/g, '\n\n')
    .trim();
}

export async function llmsFullTxt(): Promise<string> {
  const allPages = await getCollection('pages');
  const body = (path: string) => plain(allPages.find((p) => p.data.path === path)?.body ?? '');
  const [tools, outs, tk, confs, entries, ps, langs] = await Promise.all([software(), publications(), talks(), conferences(), cv(), posts(), languages()]);
  const section = (title: string, url: string, lines: string[]) => [`## ${title}`, `URL: ${url}`, '', ...lines, ''].join('\n');
  return [
    `# ${SITE.title}`,
    '',
    SITE.description,
    '',
    section('About', abs('/about/'), [body('/about/')]),
    section('Software', abs('/software/index/'), tools.map((t) => `- ${t.title} (${t.status}): ${t.summary} Methods: ${t.methods}. ${t.url}`)),
    section('Publications and outputs', abs('/publications/'), outs.map((p) => `- ${p.citation ?? `${p.authors.join(', ')} (${p.year}). ${p.title}.`}${p.doi_url ? ` ${p.doi_url}` : ''}`)),
    section('Talks and posters', abs('/presentations/'), tk.map((t) => `- ${t.type}: ${t.title}.${t.award ? ` ${t.award}.` : ''}${t.event ? ` ${[t.event, t.location, t.year].filter(Boolean).join(', ')}.` : ''} ${t.slides ?? t.url}`)),
    section('Conferences', abs('/conferences/'), confs.map((c) => `- ${c.name}, ${c.start_date}${c.end_date && c.end_date !== c.start_date ? ` to ${c.end_date}` : ''}, ${c.city}, ${c.country}. Status: ${c.status}.`)),
    section('CV', abs('/portfolio/'), [
      ...entries.map((e) => `- ${e.date ? `${e.date}: ` : ''}${e.title}${e.org ? `, ${e.org}` : ''}.${e.detail.length ? ` ${e.detail.join(' ')}` : ''}`),
      ...(langs.length ? [`Languages: ${langs.join(', ')}`] : []),
    ]),
    section('Blog', abs('/blog/'), ps.map((p) => `- ${p.date}: ${p.title}${p.archive ? ' (archive)' : ''}. ${p.summary} ${p.url}`)),
  ].join('\n');
}
