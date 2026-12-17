/**
 * Controlled vocabularies. These values come from data/projects.yaml and the old
 * Ruby validators (as of 2026-11). Change them only together with the data, and
 * record the change in docs/DECISIONS.md.
 */

export const RESEARCH_TAGS = [
  'ODE/PDE',
  'Bayesian',
  'Optimization',
  'Proteomics',
  'Networks',
  'HPC',
  'Workflow',
] as const;
export type ResearchTag = (typeof RESEARCH_TAGS)[number];

/** Catalogue themes, in display order. Also the rows of the software map. */
export const THEMES = [
  'Dynamic Signalling & Regulatory Systems',
  'Mechanistic Cancer & Drug-Response Modelling',
  'Proteomics & Multi-Omics Inference',
  'Scientific Computing & Research Infrastructure',
  'Earlier Work',
] as const;
export type Theme = (typeof THEMES)[number];

/** Short row labels for the software map (monospace, uppercase in CSS). */
export const THEME_SHORT: Record<Theme, string> = {
  'Dynamic Signalling & Regulatory Systems': 'Signalling',
  'Mechanistic Cancer & Drug-Response Modelling': 'Cancer & drug response',
  'Proteomics & Multi-Omics Inference': 'Proteomics & multi-omics',
  'Scientific Computing & Research Infrastructure': 'Scientific computing',
  'Earlier Work': 'Earlier work',
};

export const PROJECT_STATUSES = [
  'Flagship Research',
  'Active Research',
  'Research Model',
  'Research Prototype',
  'Research Software',
  'Released',
  'Archived / Earlier Work',
  'Educational / Earlier Work',
  'Thesis / Earlier Work',
] as const;
export type ProjectStatus = (typeof PROJECT_STATUSES)[number];

/** Four colour groups for the map legend. */
export const STATUS_GROUPS = ['Flagship & active', 'Released software', 'Prototype & model', 'Earlier work'] as const;
export type StatusGroup = (typeof STATUS_GROUPS)[number];

export const STATUS_GROUP_OF: Record<ProjectStatus, StatusGroup> = {
  'Flagship Research': 'Flagship & active',
  'Active Research': 'Flagship & active',
  Released: 'Released software',
  'Research Software': 'Released software',
  'Research Model': 'Prototype & model',
  'Research Prototype': 'Prototype & model',
  'Archived / Earlier Work': 'Earlier work',
  'Educational / Earlier Work': 'Earlier work',
  'Thesis / Earlier Work': 'Earlier work',
};

export const CONFERENCE_SECTIONS = ['upcoming', 'submitted', 'attended'] as const;
export const CONFERENCE_STATUSES = [
  'Planning to attend',
  'Registered',
  'Abstract submitted',
  'Accepted',
  'Presenting',
  'Attended',
] as const;
/** Fields that must never be published for a conference (from check_site_data.rb). */
export const PRIVATE_TRAVEL_FIELDS = [
  'booking_reference',
  'ticket_number',
  'hotel',
  'flight',
  'itinerary',
  'portal_credentials',
  'invitation_link',
] as const;

/** Row order of the methods transit map on /software/ (user spec, P3.3b). */
export const MAP_LINES = ['ODE/PDE', 'Optimization', 'Bayesian', 'Proteomics', 'Networks', 'HPC', 'Workflow'] as const satisfies readonly ResearchTag[];

/** Colour token per research tag (tokens.css --line-*). */
export const LINE_TOKEN: Record<ResearchTag, string> = {
  'ODE/PDE': '--line-ode',
  Optimization: '--line-opt',
  Bayesian: '--line-bay',
  Proteomics: '--line-prot',
  Networks: '--line-net',
  HPC: '--line-hpc',
  Workflow: '--line-wf',
};

/** Output kinds (PAGE-DESIGNS "Global"), mapped from `type` in data/outputs.yaml; colours in tokens.css. */
export const OUTPUT_KIND_OF: Record<string, 'Article' | 'Thesis' | 'Model' | 'Software'> = {
  'Peer-reviewed publication': 'Article',
  Preprint: 'Article',
  Thesis: 'Thesis',
  'Model / Zenodo output': 'Model',
  'Research software': 'Software',
};
/** Only these are "Publications" (user, 2026-12-17); every other output is listed apart. Same split in scripts/cv_pdf.py. */
export const PUBLICATION_TYPES: readonly string[] = ['Peer-reviewed publication', 'Preprint'];
export const OUTPUT_GROUPS = [
  { id: 'publications', heading: 'Publications', publication: true },
  { id: 'other-outputs', heading: 'Theses, software and models', publication: false },
] as const;

/** Kind of an output; an unknown `type` fails the build and says where to add it. */
export function outputKindOf(id: string, type: string): 'Article' | 'Thesis' | 'Model' | 'Software' {
  const kind = OUTPUT_KIND_OF[type];
  if (!kind) throw new Error(`outputs.yaml: ${id}: type "${type}" has no kind; add it to OUTPUT_KIND_OF in src/lib/taxonomy.ts`);
  return kind;
}
export const KIND_TOKEN: Record<string, string> = {
  Article: '--kind-article',
  Thesis: '--kind-thesis',
  Model: '--kind-model',
  Software: '--kind-software',
  Post: '--color-muted',
  Award: '--kind-model',
  Event: '--area-9', // upcoming conferences in the home feed (D-74); AA on light and dark surfaces
};


/** Kinds of CV entries (data/cv.yaml, P3.7b); `teaching` added at the user's request (CV-DECISIONS.md). */
export const CV_KINDS = ['education', 'research', 'community', 'award', 'teaching'] as const;
export type CvKind = (typeof CV_KINDS)[number];
/** Filter-chip and timeline-dot colour per kind (existing AA tokens; teaching is neutral). */
export const CV_KIND_TOKEN: Record<CvKind, string> = {
  education: '--color-accent',
  research: '--kind-software',
  community: '--line-bay',
  award: '--kind-model',
  teaching: '--kind-thesis',
};
export const CV_KIND_LABEL: Record<CvKind, string> = {
  education: 'Education',
  research: 'Research',
  community: 'Community',
  award: 'Award',
  teaching: 'Teaching',
};
