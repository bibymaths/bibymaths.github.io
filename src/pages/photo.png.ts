/**
 * /photo.png — Hugo published the portrait (assets/photo.png) at this URL through its portfolio-photo
 * shortcode and /about/. Served at build time from the committed copy src/assets/photo.png, so the URL
 * stays without a second copy of the file (P3.11, URL parity).
 */
import fs from 'node:fs';
import path from 'node:path';
import type { APIRoute } from 'astro';
import { SITE_ROOT } from '../lib/paths';

const PHOTO = path.join(SITE_ROOT, 'src', 'assets', 'photo.png');

export const GET: APIRoute = () => {
  if (!fs.existsSync(PHOTO)) throw new Error(`/photo.png: ${path.relative(SITE_ROOT, PHOTO)} is missing; restore the portrait there.`);
  return new Response(fs.readFileSync(PHOTO), { headers: { 'Content-Type': 'image/png' } });
};
