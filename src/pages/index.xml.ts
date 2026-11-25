/** /index.xml — the site feed (Hugo's home RSS): every published page, newest first. */
import type { APIRoute } from 'astro';
import { feedItems, feedResponse } from '../lib/feeds';

export const GET: APIRoute = async () => feedResponse({ path: '/', items: await feedItems() });
