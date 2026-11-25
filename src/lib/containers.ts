/**
 * Public container images on GitHub's package registry (GHCR) per project (D-66), from the committed
 * src/data/ghcr-snapshot.json (scripts/fetch_ghcr_snapshot.py). Names and links only: GitHub's API has no
 * download count for container packages. Only public projects appear (the script checks; integrity.ts too).
 */
import { z } from 'astro/zod';

const Snapshot = z
  .object({
    generated_at: z.string(),
    packages: z.array(
      z
        .object({
          project: z.string().min(1),
          name: z.string().regex(/^[a-z0-9._/-]+$/),
          image: z.string().regex(/^ghcr\.io\/bibymaths\/[a-z0-9._/-]+$/),
          url: z.url().refine((u) => u.startsWith('https://github.com/users/bibymaths/packages/container/'), {
            message: 'must be a GitHub container package page of bibymaths',
          }),
        })
        .strict(),
    ),
  })
  .strict();

export type Container = z.infer<typeof Snapshot>['packages'][number];

const modules = import.meta.glob('../data/ghcr-snapshot.json', { eager: true, import: 'default' });

/** All container packages (empty when there is no snapshot). */
export function containers(): Container[] {
  const raw = Object.values(modules)[0];
  if (raw === undefined) return [];
  const parsed = Snapshot.safeParse(raw);
  if (!parsed.success) {
    throw new Error(
      `src/data/ghcr-snapshot.json: ${parsed.error.issues.map((i) => `${i.path.join('.')}: ${i.message}`).join('; ')}. ` +
        'Regenerate it with python3 scripts/fetch_ghcr_snapshot.py.',
    );
  }
  return parsed.data.packages;
}

/** Container packages of one project (by its real id). */
export function containersOf(projectId: string): Container[] {
  return containers().filter((c) => c.project === projectId);
}
