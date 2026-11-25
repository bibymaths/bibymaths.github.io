/**
 * Blog helpers (P3.6): URL, reading time and <head> props of a post. Posts live in the `blog`
 * collection; a legacy post keeps its Hugo URL through front-matter `path` (/posts/<slug>/).
 */
import type { CollectionEntry } from 'astro:content';
import type { ArticleMeta, Crumb } from './seo';
import { plainSummary } from './format';
import { termTitle } from './feeds';

export type Post = CollectionEntry<'blog'>;

export function postPath(post: Post): string {
  return post.data.path ?? `/blog/${post.id}/`;
}

/** "blog" or "posts": the first path segment, as Hugo's section. */
export function postSection(post: Post): 'blog' | 'posts' {
  return postPath(post).startsWith('/posts/') ? 'posts' : 'blog';
}

/** Words of the visible text: MDX imports, component tags, Markdown syntax and link URLs removed. */
export function wordCount(body: string): number {
  const text = body
    .replace(/^\s*(import|export)\s.*$/gm, '')
    .replace(/<[A-Z][\s\S]*?\/>/g, ' ') // self-closing MDX components (figures, video)
    .replace(/<[^>]+>/g, ' ')
    .replace(/```[\s\S]*?```/g, ' ')
    .replace(/!?\[([^\]]*)\]\([^)]*\)/g, '$1')
    .replace(/https?:\/\/\S+/g, ' ')
    .replace(/[#>*_`|-]+/g, ' ');
  return text.split(/\s+/).filter((w) => /[\p{L}\p{N}]/u.test(w)).length;
}

/** Reading time in minutes: ceil(words / 220) (PAGE-DESIGNS "Blog"), at least 1. */
export function readingMinutes(post: Post): number {
  return Math.max(1, Math.ceil(wordCount(post.body ?? '') / 220));
}

/** <head> props per HEAD-PARITY.md "P3.6". */
export function postHead(post: Post): {
  title: string;
  description: string;
  image?: string;
  breadcrumbs: Crumb[];
  article: ArticleMeta;
} {
  const section = postSection(post);
  const path = postPath(post);
  return {
    title: post.data.title,
    description: post.data.description ?? plainSummary(post.body ?? ''),
    image: post.data.image,
    breadcrumbs: [
      { name: section === 'posts' ? 'Posts' : 'Blog', path: `/${section}/` },
      { name: post.data.title, path },
    ],
    article: {
      section,
      published: post.data.date,
      modified: post.data.updated ?? post.data.date,
      tags: post.data.tags.map(termTitle),
      keywords: post.data.tags,
    },
  };
}
