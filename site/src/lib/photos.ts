/**
 * Photos of /gallery/ (P3.7c), as Hugo's layouts/_default/gallery.html listed them: every file in
 * static/images/gallery/ (after cutover: public/images/gallery/), sorted by file name in byte order like
 * Hugo's readDir (photo1, photo10, photo11, …), served at /images/gallery/<file> unchanged.
 */
import fs from 'node:fs';
import path from 'node:path';
import { REPO_ROOT, SITE_ROOT } from './paths';

export function galleryPhotos(): string[] {
  const dirs = [path.join(REPO_ROOT, 'static', 'images', 'gallery'), path.join(SITE_ROOT, 'public', 'images', 'gallery')];
  const dir = dirs.find((d) => fs.existsSync(d));
  if (!dir) throw new Error('No gallery folder: expected static/images/gallery/ (before cutover) or public/images/gallery/.');
  return fs
    .readdirSync(dir)
    .filter((f) => /\.(jpe?g|png|webp)$/i.test(f))
    .sort((a, b) => (Buffer.from(a) < Buffer.from(b) ? -1 : 1))
    .map((f) => `/images/gallery/${f}`);
}
