/**
 * /bibtex.bib — every publication and research output (data/outputs.yaml) in one BibTeX file (D-76).
 * Citekeys: first author's family name + year + first word of the title, lower-case ASCII (e.g. asati2019…); a
 * letter suffix only if two keys would collide. Author order, DOI and URL exactly as stored; LaTeX special characters
 * escaped. Entry type by output type: @article / @software / @mastersthesis / @misc. Fields that are not in the data
 * (e.g. the school of a thesis) are left out, never guessed.
 */
import type { APIRoute } from 'astro';
import { publications } from '../lib/machine';

const TYPE: Record<string, string> = {
  'Peer-reviewed publication': 'article',
  'Research software': 'software',
  Thesis: 'mastersthesis',
};

const ascii = (s: string) => s.normalize('NFKD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]/g, '');
/** escape the LaTeX special characters (non-ASCII letters are kept; BibTeX files are UTF-8) */
const tex = (s: string) =>
  s.replace(/\\/g, '\\textbackslash{}').replace(/([&%$#_{}])/g, '\\$1').replace(/~/g, '\\textasciitilde{}').replace(/\^/g, '\\textasciicircum{}');
/** "N. Asati" → family name "Asati"; "Abhinav Mishra" → "Mishra" */
const family = (name: string) => name.trim().split(/\s+/).pop() ?? name;

export const GET: APIRoute = async () => {
  const used = new Set<string>();
  const entries = (await publications()).map((p) => {
    const base = `${ascii(family(p.authors[0]))}${p.year}${ascii(p.title.split(/[\s:]+/)[0] ?? '')}`;
    let key = base;
    for (let i = 0; used.has(key); i++) key = base + String.fromCharCode(97 + i);
    used.add(key);
    const type = TYPE[p.type] ?? 'misc';
    const fields: [string, string | undefined][] = [
      ['author', p.authors.map(tex).join(' and ')],
      ['title', `{${tex(p.title)}}`],
      ['year', String(p.year)],
      ['journal', p.journal && tex(p.journal)],
      ['volume', p.volume && tex(p.volume)],
      ['number', p.issue && tex(p.issue)],
      ['doi', p.doi],
      ['url', p.doi_url ?? p.code ?? p.url],
      ['note', type === 'misc' ? tex(p.type) : undefined],
    ];
    const body = fields
      .filter(([, v]) => v)
      .map(([k, v]) => `  ${k} = {${v}}`)
      .join(',\n');
    return `@${type}{${key},\n${body}\n}`;
  });
  return new Response(`% BibTeX of the publications and research outputs of https://bibymaths.github.io/\n% Generated from data/outputs.yaml at build time.\n\n${entries.join('\n\n')}\n`, {
    headers: { 'Content-Type': 'application/x-bibtex; charset=utf-8' },
  });
};
