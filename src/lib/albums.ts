/** Conference photos: src/assets/conferences/<conference id>/*.jpg (metadata already stripped). */
import type { ImageMetadata } from 'astro';

const files = import.meta.glob<{ default: ImageMetadata }>('../assets/conferences/*/*.jpg', { eager: true });

/** URL of the photo page of a conference (a `pages` entry), or undefined when it has no photos. */
export function albumPath(conference: string): string | undefined {
  return Object.keys(files).some((f) => f.startsWith(`../assets/conferences/${conference}/`)) ? `/conferences/${conference}/` : undefined;
}

export function photo(conference: string, name: string): ImageMetadata {
  const file = files[`../assets/conferences/${conference}/${name}.jpg`];
  if (!file) throw new Error(`[albums] no photo src/assets/conferences/${conference}/${name}.jpg`);
  return file.default;
}
