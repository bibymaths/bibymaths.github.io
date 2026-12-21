/**
 * Content collections: the single place where per-entry data rules live.
 * Cross-file rules (references, uniqueness across fields, file existence) live in
 * src/lib/integrity.ts. See docs/CONTENT-MODEL.md for the full model and the
 * mapping from the old Ruby validators.
 */
import fs from 'node:fs';
import path from 'node:path';
import { defineCollection } from 'astro:content';
import { file, glob, type Loader } from 'astro/loaders';
import { z } from 'astro/zod';
import { parse as parseYaml } from 'yaml';
import { DATA_DIR, dataFileForLoader } from './lib/paths';
import {
  CONFERENCE_SECTIONS,
  CONFERENCE_STATUSES,
  PRIVATE_TRAVEL_FIELDS,
  PROJECT_STATUSES,
  RESEARCH_TAGS,
  THEMES,
  CV_KINDS,
} from './lib/taxonomy';

// ---------- shared field types ----------

const httpsUrl = z
  .url()
  .refine((u) => u.startsWith('https://'), { message: 'must use HTTPS (https://…)' });
const doi = z.string().regex(/^10\.\d{4,9}\/\S+$/, { message: 'doi must look like 10.xxxx/… (no https://doi.org/ prefix)' });
const isoDate = z.string().regex(/^\d{4}-\d{2}-\d{2}$/, { message: 'date must be ISO YYYY-MM-DD' });
const yearMonth = z.string().regex(/^\d{4}-(0[1-9]|1[0-2])$/, { message: 'must be YYYY-MM' });
const sitePath = z.string().regex(/^\/[A-Za-z0-9\-._~/]*\/$/, { message: 'must be a site path with leading and trailing slash, e.g. /about/' });
const idList = z.array(z.string().min(1)).default([]);

/**
 * YAML list parser for the file() loader. Rejects missing and duplicate ids, which the
 * loader would otherwise silently overwrite (old rule R19).
 */
function yamlList(fileName: string, listKey?: string) {
  return (text: string) => {
    const doc = (parseYaml(text) ?? {}) as Record<string, unknown> | unknown[];
    const list = listKey ? ((doc as Record<string, unknown>)[listKey] ?? []) : doc;
    if (!Array.isArray(list)) {
      throw new Error(`${fileName}: expected a list${listKey ? ` under "${listKey}:"` : ''}`);
    }
    const seen = new Set<string>();
    list.forEach((entry, index) => {
      const id = (entry as { id?: unknown })?.id;
      if (typeof id !== 'string' || id.trim() === '') {
        throw new Error(`${fileName}: entry ${index + 1} has no id (every entity needs a stable id)`);
      }
      if (seen.has(id)) throw new Error(`${fileName}: duplicate id "${id}"`);
      seen.add(id);
    });
    return list as Array<Record<string, unknown>>;
  };
}

/**
 * file() loader for a data/*.yaml list that fails the build on a bad file. Astro's file()
 * loader catches parser errors, logs "Error reading data" and leaves the collection empty
 * with exit code 0, so the file is checked here first, where a throw stops the build.
 */
function yamlDataFile(fileName: string, listKey?: string): Loader {
  const parser = yamlList(fileName, listKey);
  const inner = file(dataFileForLoader(fileName), { parser });
  return {
    name: `yaml-data:${fileName}`,
    load: async (context) => {
      parser(fs.readFileSync(path.join(DATA_DIR, fileName), 'utf8'));
      await inner.load(context);
    },
  };
}

// ---------- data collections (data/*.yaml, shared with Hugo until cutover) ----------

const projects = defineCollection({
  loader: yamlDataFile('projects.yaml'),
  schema: z
    .object({
      id: z.string().min(1),
      title: z.string().min(1),
      slug: z.string().min(1),
      theme: z.enum(THEMES),
      status: z.enum(PROJECT_STATUSES),
      summary: z.string().min(1),
      methods: z.string().min(1),
      repo_visibility: z.enum(['public', 'private']),
      repo: httpsUrl.optional(),
      docs: httpsUrl.optional(),
      publication: httpsUrl.optional(),
      report: httpsUrl.optional(),
      pypi: z.string().min(1).optional(),
      crate: z.string().min(1).optional(), // crates.io crate name
      doi: doi.optional(),
      featured: z.boolean().default(false),
      archived: z.boolean().default(false),
      order: z.number().int(),
      // at least one: a project without a tag gets no stop on the /software/ map but is still counted
      research_tags: z.array(z.enum(RESEARCH_TAGS)).min(1, 'give the project at least one research tag (its line on the /software/ map)'),
      detail_url: z
        .string()
        .regex(/^\/research\/[a-z0-9-]+\/$/, { message: 'detail_url must be /research/<id>/' })
        .optional(),
      // additive fields introduced by the migration (Hugo ignores them)
      started: yearMonth.optional(),
      show_on_map: z.boolean().optional(),
    })
    .strict()
    .superRefine((p, ctx) => {
      if (p.repo_visibility === 'private' && p.repo) {
        ctx.addIssue({
          code: 'custom',
          path: ['repo'],
          message: `private project "${p.id}" must not contain a repo URL (repo_visibility: private)`,
        });
      }
    }),
});

const outputs = defineCollection({
  loader: yamlDataFile('outputs.yaml'),
  schema: z
    .object({
      id: z.string().min(1),
      type: z.string().min(1),
      schema_type: z.string().min(1),
      title: z.string().min(1),
      authors: z.array(z.string().min(1)).min(1),
      year: z.number().int(),
      journal: z.string().optional(),
      volume: z.string().optional(),
      issue: z.string().optional(),
      doi: doi.optional(),
      // pdf and data: read by Hugo's layouts/partials/output-actions.html; unused in the data today
      pdf: z.string().regex(/^(https:\/\/|\/)\S+$/, { message: 'pdf must be an https:// URL or a site path' }).optional(),
      code: httpsUrl.optional(),
      data: httpsUrl.optional(),
      docs: httpsUrl.optional(),
      pypi: httpsUrl.optional(),
      project: z.string().optional(),
      canonical: sitePath.optional(),
      citation: z.string().optional(),
      bibtex: z.string().optional(),
    })
    .strict(),
});

const conferences = defineCollection({
  loader: yamlDataFile('conferences.yaml', 'conferences'),
  schema: z
    .object({
      id: z.string().min(1),
      name: z.string().min(1),
      start_date: isoDate,
      end_date: isoDate.optional(),
      city: z.string().min(1),
      country: z.string().min(1),
      status: z.enum(CONFERENCE_STATUSES),
      section: z.enum(CONFERENCE_SECTIONS),
      notes: z.string().min(1),
      conference_url: httpsUrl.optional(),
      // additive optional fields (CBC 3.0 entry, 2026-11-25; Hugo's conference-card already reads both)
      venue: z.string().min(1).optional(),
      short_name: z.string().min(1).optional(),
    })
    .catchall(z.unknown())
    .superRefine((e, ctx) => {
      for (const field of PRIVATE_TRAVEL_FIELDS) {
        if (field in e) {
          ctx.addIssue({ code: 'custom', path: [field], message: `private travel field "${field}" is not allowed on a public page` });
        }
      }
      const known = new Set([
        'id', 'name', 'start_date', 'end_date', 'city', 'country', 'status', 'section', 'notes', 'conference_url',
        'venue', 'short_name',
        ...PRIVATE_TRAVEL_FIELDS,
      ]);
      for (const key of Object.keys(e)) {
        if (!known.has(key)) ctx.addIssue({ code: 'custom', path: [key], message: `unknown field "${key}"` });
      }
      if (e.end_date && e.end_date < e.start_date) {
        ctx.addIssue({ code: 'custom', path: ['end_date'], message: 'end_date precedes start_date' });
      }
      if (e.section === 'attended' && e.status !== 'Attended') {
        ctx.addIssue({ code: 'custom', path: ['status'], message: 'attended entries must use status "Attended"' });
      }
      if (e.section !== 'attended' && e.status === 'Attended') {
        ctx.addIssue({ code: 'custom', path: ['status'], message: 'upcoming/submitted entries cannot use status "Attended"' });
      }
      for (const d of [e.start_date, e.end_date]) {
        if (d && Number.isNaN(Date.parse(d))) ctx.addIssue({ code: 'custom', message: `invalid ISO date ${d}` });
      }
    }),
});

const conferenceOutputs = defineCollection({
  loader: yamlDataFile('conference_outputs.yaml', 'outputs'),
  schema: z
    .object({
      id: z.string().min(1),
      type: z.string().min(1),
      title: z.string().min(1),
      url: z.string().regex(/^\/[^\s]*$/, { message: 'url must be a site path' }),
      file: z.string().min(1).optional(),
      conference: z.string().min(1).optional(),
      project: z.string().min(1).optional(), // must name an existing project (integrity.ts)
      // where and when it was presented (shown on /presentations/); from the user only, never inferred
      event: z.string().min(1).optional(),
      location: z.string().min(1).optional(),
      year: z.number().int().optional(),
      award: z.string().min(1).optional(), // a prize this output won, as worded on the certificate
    })
    .strict(),
});

// CV (data/cv.yaml, new in P3.7b): timeline entries and the selected outputs of the CV page.
const cv = defineCollection({
  loader: yamlDataFile('cv.yaml', 'entries'),
  schema: z
    .object({
      id: z.string().min(1),
      kind: z.enum(CV_KINDS),
      date_label: z.string().min(1).optional(),
      sort_date: yearMonth.optional(), // YYYY-MM sort key; undated entries come last
      title: z.string().min(1),
      org: z.string().min(1).optional(),
      detail: z.array(z.string().min(1)).default([]),
      link: z
        .object({
          label: z.string().min(1),
          href: z.string().regex(/^(https:\/\/|\/)\S+$/, { message: 'link.href must be an https:// URL or a site path' }),
        })
        .strict()
        .optional(),
    })
    .strict()
    .refine((e) => !e.date_label === !e.sort_date, { message: 'date_label and sort_date go together (both or neither)' }),
});

const cvOutputs = defineCollection({
  loader: yamlDataFile('cv.yaml', 'selected_outputs'),
  schema: z
    .object({
      id: z.string().min(1), // an id in data/outputs.yaml (integrity.ts)
      citation: z.string().min(1).optional(), // only where outputs.yaml has no citation
      doi: doi.optional(), // replaces the outputs.yaml DOI on the CV page (concept DOI)
      note: z.string().min(1).optional(),
    })
    .strict(),
});

// ---------- Markdown collections ----------

const hugoTrace = {
  hugo_source: z.string().optional(), // e.g. content/about.md — provenance of the raw import
  hugo_extra: z.record(z.string(), z.unknown()).optional(), // unknown Hugo keys kept by the importer
};

const pages = defineCollection({
  loader: glob({ pattern: '**/*.{md,mdx}', base: './src/content/pages' }),
  schema: z
    .object({
      path: sitePath,
      title: z.string().min(1),
      headline: z.string().optional(), // page H1 when it differs from the title (e.g. /about/, P3.7a)
      description: z.string().optional(),
      date: z.coerce.date().optional(),
      updated: z.coerce.date().optional(),
      draft: z.boolean().default(false),
      tags: z.array(z.string()).default([]),
      categories: z.array(z.string()).default([]),
      image: z.string().optional(),
      languages: z.array(z.string().min(1)).optional(), // /portfolio/ only: the "Languages:" line
      ...hugoTrace,
    })
    .strict(),
});

const folderId = ({ entry }: { entry: string }) => entry.split('/')[0];


const publications = defineCollection({
  loader: glob({ pattern: '*/index.{md,mdx}', base: './src/content/publications', generateId: folderId }),
  schema: z
    .object({
      id: z.string().min(1),
      title: z.string().min(1),
      description: z.string().min(1),
      output_id: z.string().min(1),
      schema_type: z.string().default('CreativeWork'),
      image: z.string().optional(),
      draft: z.boolean().default(false),
      ...hugoTrace,
    })
    .strict(),
});

const blog = defineCollection({
  loader: glob({ pattern: '*/index.{md,mdx}', base: './src/content/blog', generateId: folderId }),
  schema: z
    .object({
      title: z.string().min(1),
      description: z.string().optional(),
      date: z.coerce.date(),
      updated: z.coerce.date().optional(),
      draft: z.boolean().default(false),
      tags: z.array(z.string()).default([]),
      categories: z.array(z.string()).default([]),
      kind: z.string().optional(),
      featured: z.boolean().default(false),
      // non-research post: listed under "Archive" on /blog/ and left out of the home "Latest" feed
      archive: z.boolean().default(false),
      image: z.string().optional(),
      path: sitePath.optional(), // legacy URL, e.g. /posts/<slug>/ ; default /blog/<id>/
      related_projects: idList,
      related_publications: idList,
      related_conferences: idList,
      related_talks: idList,
      conference: z.string().optional(),
      source: z
        .object({
          url: z.string().optional(),
          title: z.string().optional(),
          authors: z.array(z.string()).optional(),
          doi: z.string().optional(),
        })
        .nullable()
        .optional(),
      ...hugoTrace,
    })
    .strict(),
});

export const collections = { projects, outputs, conferences, conferenceOutputs, cv, cvOutputs, pages, publications, blog };
