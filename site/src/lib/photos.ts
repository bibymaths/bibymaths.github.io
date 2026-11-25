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

export interface GalleryPhoto {
  src: string;
  /** "City, Country" from the photo's GPS metadata, or supplied by the user (D-43) */
  place?: string;
}

/**
 * The gallery photos with their place: src/data/gallery-places.json (written by scripts/gallery_places.py from
 * the photos' GPS metadata; no coordinates are stored), overridden by src/data/gallery-places.user.json (places
 * the user supplied for photos without GPS; edited by hand). Same order as galleryPhotos().
 */
export function galleryItems(): GalleryPhoto[] {
  type Places = Record<string, { city: string; country: string }>;
  const read = (name: string): Places => {
    const file = path.join(SITE_ROOT, 'src', 'data', name);
    return fs.existsSync(file) ? (JSON.parse(fs.readFileSync(file, 'utf8')) as Places) : {};
  };
  const places: Places = { ...read('gallery-places.json'), ...read('gallery-places.user.json') };
  return galleryPhotos().map((src) => {
    const meta = places[path.basename(src)];
    return { src, ...(meta?.city && meta.country && { place: `${meta.city}, ${meta.country}` }) };
  });
}
