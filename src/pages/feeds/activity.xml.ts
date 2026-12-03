/**
 * /feeds/activity.xml — Atom 1.0 (RFC 4287) of posts, news (conference participation, user 2026-11-26) and
 * publications, newest first, at most 50 entries (D-76). Each entry: id (its permalink), updated, title, link,
 * summary and a category (post | news | publication).
 * updated: posts — their `updated` or date; news and publications — when the entry was added to the site (first commit
 * of its id in data/, src/lib/added.ts), for news falling back to the conference's start date. An entry with no real
 * date is left out; a date is never invented.
 */
import type { APIRoute } from 'astro';
import { SITE } from '../../lib/site';
import { abs, conferences, isoNow, posts, publications } from '../../lib/machine';

const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const stamp = (day: string) => `${day}T00:00:00Z`;

interface Entry {
  id: string;
  updated: string;
  title: string;
  link: string;
  summary: string;
  category: 'post' | 'news' | 'publication';
}

export const GET: APIRoute = async () => {
  const [ps, cs, pubs] = await Promise.all([posts(), conferences(), publications()]);
  const entries: Entry[] = [
    ...ps.filter((p) => !p.archive).map((p) =>({ id: p.url, updated: stamp(p.updated ?? p.date), title: p.title, link: p.url, summary: p.summary, category: 'post' as const })),
    ...cs.map((c) => ({
      id: c.url,
      updated: stamp(c.added ?? c.start_date),
      title: `${c.status}: ${c.name}`,
      link: c.url,
      summary: `${c.status} · ${c.city}, ${c.country} · ${c.start_date}${c.end_date && c.end_date !== c.start_date ? ` to ${c.end_date}` : ''}`,
      category: 'news' as const,
    })),
    ...pubs
      .filter((p) => p.added)
      .map((p) => ({
        id: p.url,
        updated: stamp(p.added!),
        title: p.title,
        link: p.url,
        summary: p.citation ?? `${p.authors.join(', ')} (${p.year}). ${p.title}.`,
        category: 'publication' as const,
      })),
  ]
    .sort((a, b) => b.updated.localeCompare(a.updated))
    .slice(0, 50);

  const updated = entries[0]?.updated ?? isoNow();
  const xml = `<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <id>${esc(abs('/feeds/activity.xml'))}</id>
  <title>${esc(SITE.title)}: activity</title>
  <subtitle>${esc('Posts, conference news and publications')}</subtitle>
  <updated>${updated}</updated>
  <link rel="self" type="application/atom+xml" href="${esc(abs('/feeds/activity.xml'))}"/>
  <link rel="alternate" type="text/html" href="${esc(abs('/'))}"/>
  <author><name>${esc(SITE.author)}</name><uri>${esc(abs('/'))}</uri></author>
${entries
  .map(
    (e) => `  <entry>
    <id>${esc(e.id)}</id>
    <title>${esc(e.title)}</title>
    <updated>${e.updated}</updated>
    <link rel="alternate" type="text/html" href="${esc(e.link)}"/>
    <summary>${esc(e.summary)}</summary>
    <category term="${e.category}"/>
  </entry>`,
  )
  .join('\n')}
</feed>
`;
  return new Response(xml, { headers: { 'Content-Type': 'application/atom+xml; charset=utf-8' } });
};
