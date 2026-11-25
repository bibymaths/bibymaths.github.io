/**
 * The part of the CV page that stays in its section entry (src/content/pages/sections/portfolio.md, the
 * Hugo content/portfolio/_index.md): the five "Technical competencies" groups, verbatim (PAGE-DESIGNS "CV").
 * The timeline comes from data/cv.yaml. The helper throws with the fix when the markdown no longer has the
 * expected shape. ("Research profile" is no longer on the page, D-64; site/scripts/cv_pdf.py reads it itself.)
 */

const FILE = 'src/content/pages/sections/portfolio.md';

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
