/**
 * Research network (data/research_network.yaml): only publicly confirmed people and
 * relationships. Validated here (old rules R14–R18) and called from integrity.ts.
 * Never infer supervision, affiliation or collaboration from any other source.
 */
import fs from 'node:fs';
import path from 'node:path';
import { z } from 'astro/zod';
import { parse as parseYaml } from 'yaml';
import { DATA_DIR, resolveAsset, resolvePublicFile } from './paths';

const Person = z
  .object({
    id: z.string().min(1),
    name: z.string().min(1),
    title: z.string().optional(),
    affiliation: z.string().optional(),
    affiliation_at_time: z.string().optional(),
    current_affiliation: z.string().optional(),
    image: z.string().optional(),
    url: z.string().url().optional(),
  })
  .strict();

const Network = z
  .object({
    center: z
      .object({ id: z.string().min(1), name: z.string().min(1), role: z.string().min(1), image_asset: z.string().min(1) })
      .strict(),
    people: z.array(Person).default([]),
    relationships: z
      .array(
        z
          .object({
            source: z.string().min(1),
            target: z.string().min(1),
            label: z.string(),
            project: z.string().optional(),
            period: z.string().optional(),
            description: z.string().optional(),
          })
          .strict(),
      )
      .default([]),
  })
  .strict();

export type ResearchNetwork = z.infer<typeof Network> & { centerImagePath: string | null };

/** Returns the parsed network plus a list of problems (empty when valid). */
export function loadNetwork(): { network: ResearchNetwork | null; problems: string[] } {
  const file = path.join(DATA_DIR, 'research_network.yaml');
  const problems: string[] = [];
  const parsed = Network.safeParse(parseYaml(fs.readFileSync(file, 'utf8')));
  if (!parsed.success) {
    for (const issue of parsed.error.issues) {
      problems.push(`research_network.yaml: ${issue.path.join('.')}: ${issue.message}`);
    }
    return { network: null, problems };
  }
  const net = parsed.data;

  const ids = [net.center.id, ...net.people.map((p) => p.id)];
  const dupes = ids.filter((id, i) => ids.indexOf(id) !== i);
  if (dupes.length) problems.push(`research_network.yaml: duplicate node IDs: ${[...new Set(dupes)].join(', ')}`);

  const centerImagePath = resolveAsset(net.center.image_asset);
  if (!centerImagePath) {
    problems.push(`research_network.yaml: center image_asset "${net.center.image_asset}" does not exist (src/assets/ or Hugo assets/)`);
  }
  for (const person of net.people) {
    if (person.image && (!person.image.startsWith('/') || !resolvePublicFile(person.image))) {
      problems.push(`research_network.yaml: ${person.name}: local image "${person.image}" does not exist`);
    }
  }
  net.relationships.forEach((rel, i) => {
    if (!ids.includes(rel.source)) problems.push(`research_network.yaml: relationship ${i + 1}: unknown source "${rel.source}"`);
    if (!ids.includes(rel.target)) problems.push(`research_network.yaml: relationship ${i + 1}: unknown target "${rel.target}"`);
    if (rel.label.trim() === '') problems.push(`research_network.yaml: relationship ${i + 1}: missing label`);
  });

  return { network: { ...net, centerImagePath }, problems };
}
