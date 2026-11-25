/**
 * Parts of the CV page that stay in its section entry (src/content/pages/sections/portfolio.md, the
 * Hugo content/portfolio/_index.md): the "Research profile" paragraph and the five "Technical
 * competencies" groups, both verbatim (PAGE-DESIGNS "CV"). The timeline and the selected outputs come
 * from data/cv.yaml. Each helper throws with the fix when the markdown no longer has the expected shape.
 */

const FILE = 'src/content/pages/sections/portfolio.md';

/** The paragraph under "## Research profile". */
export function researchProfile(body: string): string {
  const m = body.match(/^## Research profile\s*\n+([^\n#][^\n]*)/m);
  if (!m) throw new Error(`${FILE}: no paragraph under "## Research profile"; restore the heading and its paragraph.`);
  return m[1].trim();
}

export interface CompetencyGroup {
  title: string;
  items: string[];
}

const decode = (s: string) =>
  s.replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'");

/** The `<section><h3>…</h3><p>a · b · c</p></section>` groups of the competency grid, in file order. */
export function competencies(body: string): CompetencyGroup[] {
  const groups = [...body.matchAll(/<section><h3>(.*?)<\/h3><p>(.*?)<\/p><\/section>/g)].map((m) => ({
    title: decode(m[1]),
    items: decode(m[2])
      .split(' · ')
      .map((s) => s.trim())
      .filter(Boolean),
  }));
  if (groups.length === 0) throw new Error(`${FILE}: no competency groups (<section><h3>…</h3><p>…</p></section>) found.`);
  return groups;
}
