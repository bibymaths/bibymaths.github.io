/**
 * Main menu, same order and URLs as the Hugo site (hugo.toml [[menu.main]]), except "Search":
 * the header search box takes its place next to CV (user request, P2.4). /search/ still exists.
 */
export const NAV = [
  { label: 'Research', href: '/projects/' },
  { label: 'Software', href: '/software/' },
  { label: 'Publications', href: '/publications/' },
  { label: 'Conferences', href: '/conferences/' },
  { label: 'Blog', href: '/blog/' },
  { label: 'Talks', href: '/presentations/' },
  { label: 'About', href: '/about/' },
  { label: 'CV', href: '/portfolio/' },
] as const;

/** True when `current` is the item's page or a page below it. */
export function isActive(href: string, current: string): boolean {
  if (href === '/') return current === '/';
  if (href === '/projects/' && current.startsWith('/research/')) return true;
  return current === href || current.startsWith(href);
}
