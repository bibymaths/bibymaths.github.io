/**
 * getCollection() returns data/*.yaml entries sorted by id, not in file order. Pages that must list
 * entries in the order the user wrote them (as Hugo's `range` did) sort with this helper.
 */
import fs from 'node:fs';
import path from 'node:path';
import { parse as parseYaml } from 'yaml';
import { DATA_DIR } from './paths';

const cache = new Map<string, Map<string, number>>();

function positions(fileName: string, listKey?: string): Map<string, number> {
  const key = `${fileName}#${listKey ?? ''}`;
  let pos = cache.get(key);
  if (!pos) {
    const doc = parseYaml(fs.readFileSync(path.join(DATA_DIR, fileName), 'utf8')) as Record<string, unknown> | unknown[];
    const list = (listKey ? (doc as Record<string, unknown>)[listKey] : doc) as Array<{ id: string }>;
    pos = new Map(list.map((e, i) => [e.id, i]));
    cache.set(key, pos);
  }
  return pos;
}

/** Entries sorted as they appear in data/<fileName> (list under `listKey`, if given). */
export function inDataOrder<T extends { id: string }>(entries: T[], fileName: string, listKey?: string): T[] {
  const pos = positions(fileName, listKey);
  return [...entries].sort((a, b) => (pos.get(a.id) ?? Infinity) - (pos.get(b.id) ?? Infinity));
}
