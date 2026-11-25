/**
 * Research software tools for /software/ (methods transit map) and /software/index/ (full index).
 * Built only from the projects collection (data/projects.yaml). Privacy: `repo` is set only for
 * public repositories that are not protected (src/lib/privacy.ts); a private project has no `docs` and
 * its `id` is its alias "private-<n>" (D-42).
 */
import { getCollection } from 'astro:content';
import { isHiddenRepo, privateAliases, publicTitle } from './privacy';
import { THEMES, type ResearchTag, type Theme } from './taxonomy';

export interface Tool {
  id: string;
  title: string;
  status: string;
  summary: string;
  methods: string;
  tags: ResearchTag[];
  theme: Theme;
  order: number;
  private: boolean;
  pypi?: string;
  doi?: string;
  docs?: string;
  detail_url?: string;
  repo?: string;
}

/** All projects, grouped by theme (THEMES order), then by `order`. */
export async function getTools(): Promise<Tool[]> {
  const projects = await getCollection('projects');
  const privateIds = projects.filter((p) => p.data.repo_visibility === 'private').flatMap((p) => [p.id, p.data.slug]);
  const aliases = await privateAliases(); // private projects: "private-<n>", never their id (D-42)
  return projects
    .map(({ id, data: p }) => ({
      id: aliases.get(id) ?? id,
      title: publicTitle(p.title, p.theme, p.repo_visibility === 'private'), // D-46
      status: p.status,
      summary: p.summary,
      methods: p.methods,
      tags: p.research_tags,
      theme: p.theme,
      order: p.order,
      private: p.repo_visibility === 'private',
      ...(p.pypi && { pypi: p.pypi }),
      ...(p.doi && p.repo_visibility === 'public' && { doi: p.doi }), // no DOI for private projects (D-58)
      ...(p.docs && p.repo_visibility === 'public' && { docs: p.docs }), // no docs link for private projects (D-42)
      ...(p.detail_url && { detail_url: p.detail_url }),
      ...(p.repo_visibility === 'public' && p.repo && !isHiddenRepo(p.repo, privateIds) && { repo: p.repo }),
    }))
    .sort((a, b) => THEMES.indexOf(a.theme) - THEMES.indexOf(b.theme) || a.order - b.order);
}

/** Counts shown on /software/index/, computed from the data. */
export function toolCounts(tools: Tool[]) {
  return {
    projects: tools.length,
    pypi: tools.filter((t) => t.pypi).length,
    doi: tools.filter((t) => t.doi).length,
    docs: tools.filter((t) => t.docs).length,
  };
}
