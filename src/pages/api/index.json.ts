/** /api/index.json — every machine-readable endpoint with a one-line description (D-76), and the build's provenance
 * ("source": commit, build time, snapshot times; D-81). */
import type { APIRoute } from 'astro';
import { ENDPOINTS, abs, envelope } from '../../lib/machine';
import { provenance } from '../../lib/provenance';

export const GET: APIRoute = async () =>
  new Response(
    JSON.stringify(
      {
        ...envelope(ENDPOINTS.map((e) => ({ id: e.path.replace(/^\//, ''), url: abs(e.path), type: e.type, description: e.description }))),
        source: provenance(),
      },
      null,
      2,
    ),
    { headers: { 'Content-Type': 'application/json; charset=utf-8' } },
  );
