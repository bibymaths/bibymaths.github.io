/**
 * /metrics/software.json: the distribution statistics, byte for byte as in data/metrics.json (D-30).
 * Hugo's deploy publishes the same file (scripts/update_metrics.py writes both from one string), and the
 * collector reads the live copy back as a fallback (`--deployed-snapshot`). In the deploy workflow the
 * collector refreshes data/metrics.json before the build; local builds publish the committed file.
 */
import fs from 'node:fs';
import path from 'node:path';
import type { APIRoute } from 'astro';
import { DATA_DIR } from '../../lib/paths';

export const GET: APIRoute = () =>
  new Response(fs.readFileSync(path.join(DATA_DIR, 'metrics.json'), 'utf8'), {
    headers: { 'Content-Type': 'application/json; charset=utf-8' },
  });
