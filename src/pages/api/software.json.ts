/** /api/software.json — generated at build time from the collections (src/lib/machine.ts, D-76). */
import type { APIRoute } from 'astro';
import { envelope, software } from '../../lib/machine';

export const GET: APIRoute = async () =>
  new Response(JSON.stringify(envelope(await software()), null, 2), { headers: { 'Content-Type': 'application/json; charset=utf-8' } });
