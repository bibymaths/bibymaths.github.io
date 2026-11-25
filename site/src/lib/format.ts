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

export interface Summary {
  /** plain text; blocks end with "\n" as in Hugo's `.Summary | plainify` (a heading runs into its paragraph) */
  text: string;
  /** true when the body continues after the summary (Hugo `.Truncated`; list pages then add "...") */
  truncated: boolean;
}

/**
 * Hugo's automatic summary of a Markdown/MDX body: markup removed, the first `words` words,
 * extended to the end of that sentence. The text keeps Hugo's line breaks between blocks, so a
 * list page can render it exactly as PaperMod did (`{text}...` when truncated).
 */
export function hugoSummary(body: string, words = 70): Summary {
  const plain = body
    .replace(/^\s*(import|export)\s.*$/gm, '') // MDX imports/exports
    .replace(/\{\{[<%][\s\S]*?[>%]\}\}/g, '') // Hugo shortcodes left in raw imports
    .replace(/<[^>]+>/g, ' ') // HTML/JSX tags
    .replace(/!\[([^\]]*)\]\([^)]*\)/g, '$1') // images → alt
    .replace(/\[([^\]]*)\]\([^)]*\)/g, '$1') // links → text
    .replace(/[*_`]/g, ''); // emphasis and code markers
  // Blocks are separated by blank lines; a heading runs into the next block, as in Hugo's output.
  const blocks = plain
    .split(/\n\s*\n/)
    .map((b) => ({ heading: /^\s*#{1,6}\s/.test(b), text: b.replace(/^\s*#{1,6}\s+/gm, '').replace(/\s+/g, ' ').trim() }))
    .filter((b) => b.text);
  const full = blocks.map((b) => b.text + (b.heading ? ' ' : '\n')).join('').trim();

  // word boundaries in the full text; cut after `words` words, at the next sentence end
  const tokens = [...full.matchAll(/\S+/g)];
  if (tokens.length <= words) return { text: full, truncated: false };
  const from = tokens[words].index; // start of word words+1
  const end = full.slice(from).search(/[.!?](\s|$)/);
  if (end === -1) return { text: full, truncated: false };
  const text = full.slice(0, from + end + 1);
  return { text, truncated: text.length < full.length };
}

/**
 * Plain-text summary on one line (used for the description when a page has none, as Hugo did).
 */
export function plainSummary(body: string, words = 70): string {
  return hugoSummary(body, words).text.replace(/\s+/g, ' ');
}
