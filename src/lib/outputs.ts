/**
 * Resource links of one output in data/outputs.yaml, in the order of Hugo's partial
 * `output-actions.html`: DOI, PDF, Code, Data, Documentation, PyPI (only those present).
 * Shared by the /publications/ list (OutputCatalog) and the detail pages (OutputDetail).
 * A code link to a protected or private repository is never returned (CLAUDE.md rule 2).
 */
import { getCollection, type CollectionEntry } from 'astro:content';
import type { IconName } from '../components/ui/Icon.astro';
import { isHiddenRepo } from './privacy';

export interface OutputResource {
  label: string;
  href: string;
  icon: IconName;
}

let privateIdsCache: string[] | null = null;

/** Ids and slugs of private projects (their names must never appear as repository links). */
export async function privateProjectIds(): Promise<string[]> {
  privateIdsCache ??= (await getCollection('projects', (e) => e.data.repo_visibility === 'private')).flatMap((e) => [
    e.id,
    e.data.slug,
  ]);
  return privateIdsCache;
}

export function outputResources(o: CollectionEntry<'outputs'>['data'], privateIds: string[]): OutputResource[] {
  return [
    o.doi ? { label: 'DOI', href: `https://doi.org/${o.doi}`, icon: 'link' } : null,
    o.pdf ? { label: 'PDF', href: o.pdf, icon: 'article' } : null,
    o.code && !isHiddenRepo(o.code, privateIds) ? { label: 'Code', href: o.code, icon: 'code' } : null,
    o.data ? { label: 'Data', href: o.data, icon: 'download' } : null,
    o.docs ? { label: 'Documentation', href: o.docs, icon: 'book' } : null,
    o.pypi ? { label: 'PyPI', href: o.pypi, icon: 'package' } : null,
  ].filter((r): r is OutputResource => r !== null);
}
