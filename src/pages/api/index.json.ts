/** /api/index.json — every machine-readable endpoint with a one-line description (D-76). */
import type { APIRoute } from 'astro';
import { ENDPOINTS, abs, envelope } from '../../lib/machine';

export const GET: APIRoute = async () =>
  new Response(
    JSON.stringify(envelope(ENDPOINTS.map((e) => ({ id: e.path.replace(/^\//, ''), url: abs(e.path), type: e.type, description: e.description }))), null, 2),
    { headers: { 'Content-Type': 'application/json; charset=utf-8' } },
  );
