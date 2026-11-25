/** Small formatting helpers shared by pages and components. */
const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

/** 2026-11-25 → "25 Nov 2026" (UTC, no locale surprises at build time). */
export function formatDate(value: Date | string): string {
  const d = typeof value === 'string' ? new Date(value) : value;
  return `${d.getUTCDate()} ${MONTHS[d.getUTCMonth()]} ${d.getUTCFullYear()}`;
}

/** 2026-11-01 → "Nov 2026". */
export function formatMonth(value: Date | string): string {
  const d = typeof value === 'string' ? new Date(value) : value;
  return `${MONTHS[d.getUTCMonth()]} ${d.getUTCFullYear()}`;
}

/** 1234 → "1,234"; null → "—". */
export function formatCount(n: number | null | undefined): string {
  return n === null || n === undefined ? '—' : n.toLocaleString('en-US');
}

/**
 * Heading id as Hugo's `anchorize` built it (GitHub style): lower case, every whitespace
 * character becomes "-", everything except letters, digits, "-" and "_" is dropped.
 * "Dynamic Signalling & Regulatory Systems" → "dynamic-signalling--regulatory-systems".
 * Keep it this way: links to /projects/#<id> from the old site depend on these ids.
 */
export function anchorize(text: string): string {
  return text
    .trim()
    .toLowerCase()
    .replace(/[^\p{L}\p{M}\p{N}\s_-]/gu, '')
    .replace(/\s/gu, '-');
}

/**
 * Plain-text summary of a Markdown/MDX body, as Hugo's automatic `.Summary` (used for the
 * description when a page has none): markup removed, the first `words` words, extended to the
 * end of that sentence.
 */
export function plainSummary(body: string, words = 70): string {
  const text = body
    .replace(/^\s*(import|export)\s.*$/gm, '') // MDX imports/exports
    .replace(/\{\{[<%][\s\S]*?[>%]\}\}/g, '') // Hugo shortcodes left in raw imports
    .replace(/<[^>]+>/g, ' ') // HTML/JSX tags
    .replace(/^#{1,6}\s+/gm, '') // heading markers
    .replace(/!\[([^\]]*)\]\([^)]*\)/g, '$1') // images → alt
    .replace(/\[([^\]]*)\]\([^)]*\)/g, '$1') // links → text
    .replace(/[*_`]/g, '') // emphasis and code markers
    .replace(/\s+/g, ' ')
    .trim();
  const tokens = text.split(' ');
  if (tokens.length <= words) return text;
  const head = tokens.slice(0, words).join(' ');
  const rest = tokens.slice(words).join(' ');
  const end = rest.search(/[.!?](\s|$)/);
  return end === -1 ? text : `${head} ${rest.slice(0, end + 1)}`;
}
