/**
 * Search data for the /software/ quick search, emitted at build time (no runtime API calls).
 * Fields per the P3.3b spec; `repo` only for public, non-protected repositories.
 */
import type { APIRoute } from 'astro';
import { getTools } from '../../lib/tools';

export const GET: APIRoute = async () => {
  const tools = (await getTools()).map(({ id, title, status, summary, methods, tags, pypi, doi, docs, detail_url, repo }) => ({
    id,
    title,
    status,
    summary,
    methods,
    tags,
    ...(pypi && { pypi }),
    ...(doi && { doi }),
    ...(docs && { docs }),
    ...(detail_url && { detail_url }),
    ...(repo && { repo }),
  }));
  return new Response(JSON.stringify(tools), { headers: { 'Content-Type': 'application/json' } });
};
