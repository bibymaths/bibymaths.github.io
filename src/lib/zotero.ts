/**
 * Zotero research-areas data for /about/ (P4.7, D-57): the committed snapshot
 * src/data/zotero-snapshot.json (written by scripts/fetch_zotero_snapshot.py), Zod-validated.
 * An absent file hides the chart. No network access here. The snapshot holds no titles, Zotero keys or URLs.
 */
import { z } from 'astro/zod';

const Item = z
  .object({
    area: z.string().min(1),
    area_source: z.literal('openalex'),
    topic: z.string().min(1).nullable(),
    quarter: z.string().regex(/^\d{4}-Q[1-4]$/),
    author: z.string().min(1).nullable(),
    institution: z.string().min(1).nullable(),
    institution_source: z.enum(['zotero', 'openalex']).nullable(),
    doi: z.string().regex(/^10\.\d{4,9}\/\S+$/).nullable(),
  })
  .strict();

const Snapshot = z
  .object({
    schema_version: z.literal(1),
    generated_at: z.string(),
    source: z.string(),
    library_version: z.string().nullable(),
    area_method: z.literal('openalex_primary_topic_subfield'),
    counts: z.array(z.object({ area: z.string(), quarter: z.string(), n: z.number().int().positive() }).strict()),
    items: z.array(Item),
    totals: z
      .object({
        items: z.number().int(),
        duplicates_merged: z.number().int(),
        assigned: z.number().int(),
        unassigned: z.number().int(),
        with_doi: z.number().int(),
        with_institution: z.number().int(),
      })
      .strict(),
  })
  .strict();

export type ZoteroItem = z.infer<typeof Item>;
export type ZoteroSnapshot = z.infer<typeof Snapshot>;

const modules = import.meta.glob('../data/zotero-snapshot.json', { eager: true, import: 'default' });

export function loadZoteroSnapshot(): ZoteroSnapshot | null {
  const raw = Object.values(modules)[0];
  if (raw === undefined) return null;
  const parsed = Snapshot.safeParse(raw);
  if (!parsed.success)
    throw new Error(
      `src/data/zotero-snapshot.json does not match the expected shape: ${parsed.error.issues
        .map((i) => `${i.path.join('.')}: ${i.message}`)
        .join('; ')}. Regenerate it with python3 scripts/fetch_zotero_snapshot.py.`,
    );
  return parsed.data;
}

/** "2025-Q4" → "Q4 2025" */
export const quarterLabel = (q: string) => `${q.slice(5)} ${q.slice(0, 4)}`;
/** anchor of an area/quarter group in the table, e.g. "zotero-signalling-regulatory-networks-2025-q4" */
export const groupAnchor = (area: string, q: string) =>
  `zotero-${area.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '')}-${q.toLowerCase()}`;
