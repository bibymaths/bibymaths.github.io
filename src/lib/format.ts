/** Small formatting helpers shared by pages and components. */
const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

/** 2026-11-25 → "25 Nov 2026" (UTC, no locale surprises at build time). */
export function formatDate(value: Date | string): string {
  const d = typeof value === 'string' ? new Date(value) : value;
  return `${d.getUTCDate()} ${MONTHS[d.getUTCMonth()]} ${d.getUTCFullYear()}`;
}

const MONTHS_LONG = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];

/** 2026-10-05 → "5 October 2026" (as Hugo's blog list printed dates). */
export function formatLongDate(value: Date | string): string {
  const d = typeof value === 'string' ? new Date(value) : value;
  return `${d.getUTCDate()} ${MONTHS_LONG[d.getUTCMonth()]} ${d.getUTCFullYear()}`;
}

/** 2026-10-05 → "05 Oct" (blog list rows). */
export function formatDayMonth(value: Date | string): string {
  const d = typeof value === 'string' ? new Date(value) : value;
  return `${String(d.getUTCDate()).padStart(2, '0')} ${MONTHS[d.getUTCMonth()]}`;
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

/** 1772160 → "1.8 MB", 34120 → "34 kB", 390 → "390 B" (decimal units, as GitHub's byte counts). */
export function formatBytes(n: number): string {
  if (n >= 1e6) return `${(n / 1e6).toFixed(1)} MB`;
  if (n >= 1e3) return `${Math.round(n / 1e3)} kB`;
  return `${n} B`;
}

/**
 * Heading id as Hugo's `anchorize` built it (GitHub style): lower case, every whitespace
 * character becomes "-", everything except letters, digits, "-" and "_" is dropped.
 * "Dynamic Signalling & Regulatory Systems" → "dynamic-signalling--regulatory-systems".
 * Keep it this way: links to /projects/#<id> from the old site (now redirected to /software/index/#<id>, D-72) depend on these ids.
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
    .replace(/^\s*>\s?/gm, '') // blockquote markers
    .replace(/[*_`]/g, ''); // emphasis and code markers
  // Blocks are separated by blank lines; a heading runs into the next block, as in Hugo's output.
  const blocks = plain
    .split(/\n\s*\n/)
    .map((b) => ({ heading: /^\s*#{1,6}\s/.test(b), text: b.replace(/^\s*#{1,6}\s+/gm, '').replace(/\s+/g, ' ').trim() }))
    .filter((b) => b.text);
  const full = blocks.map((b) => b.text + (b.heading ? ' ' : '\n')).join('').trim();

  // Hugo (≥ 0.134) keeps whole paragraphs: every block up to and including the one in which the
  // word count reaches `words`.
  let count = 0;
  const kept: typeof blocks = [];
  for (const block of blocks) {
    kept.push(block);
    count += block.text.split(/\s+/).filter(Boolean).length;
    if (count >= words) break;
  }
  const text = kept.map((b) => b.text + (b.heading ? ' ' : '\n')).join('').trim();
  return { text, truncated: text.length < full.length };
}

/**
 * Plain-text summary on one line (used for the description when a page has none, as Hugo did).
 */
export function plainSummary(body: string, words = 70): string {
  return hugoSummary(body, words).text.replace(/\s+/g, ' ');
}

const SHORT_MONTHS = MONTHS;
/**
 * Conference date range from ISO dates, short month names (same rules as Hugo's conference-date.html):
 * "9 Dec 2026", "9–11 Dec 2026", "30 Nov – 2 Dec 2026", "30 Dec 2026 – 2 Jan 2027".
 */
export function formatDateRange(start: string, end?: string): string {
  const a = new Date(`${start}T00:00:00Z`);
  const b = new Date(`${end ?? start}T00:00:00Z`);
  const d = (x: Date) => x.getUTCDate();
  const m = (x: Date) => SHORT_MONTHS[x.getUTCMonth()];
  const y = (x: Date) => x.getUTCFullYear();
  if (a.getTime() === b.getTime()) return `${d(a)} ${m(a)} ${y(a)}`;
  if (y(a) === y(b) && a.getUTCMonth() === b.getUTCMonth()) return `${d(a)}–${d(b)} ${m(b)} ${y(b)}`;
  if (y(a) === y(b)) return `${d(a)} ${m(a)} – ${d(b)} ${m(b)} ${y(b)}`;
  return `${d(a)} ${m(a)} ${y(a)} – ${d(b)} ${m(b)} ${y(b)}`;
}
