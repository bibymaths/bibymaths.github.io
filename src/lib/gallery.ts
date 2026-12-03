/**
 * Data for /presentations/ and /posters/ (P3.5b, PAGE-DESIGNS "Gallery").
 *
 * Reports: the three report PDFs linked on Hugo's /posters/ page (content/posters/index.md), listed once
 * here so both pages show the same list. Titles name what each report covers (user request, D-32; the
 * PDFs' own titles are "Report: Implementing a search", "Report: Data Science", "Report: Complex Systems";
 * Hugo's heading for the third was "Report: Complex Systems in Bioinformatics").
 * `id` keeps Hugo's heading anchor where one existed (#report-complex-systems-in-bioinformatics).
 * `poster` links a report to the poster section it was attached to on Hugo's page.
 *
 * Thumbnails: first-page images generated once from the poster PDFs (D-U25) and committed as
 * src/assets/posters/<conference output id>.png:
 *   pdftoppm -png -f 1 -l 1 -singlefile -scale-to 720 static/images/posters/<file>.pdf src/assets/posters/<id>
 */
import type { ImageMetadata } from 'astro';

export interface Report {
  id: string;
  title: string;
  url: string;
  poster?: string;
  event: string;
  location: string;
  year: number;
}

/** All three reports are from the same place and year (user, 2026-12-03). */
const FOCUS_AREA = { event: 'Focus Area', location: 'FU Berlin', year: 2023 };

export const REPORTS: Report[] = [
  {
    id: 'report-implementing-a-search',
    title: 'Searching DNA for patterns: naive search, suffix arrays and the FM-index',
    url: '/files/Advanced_Algorithms_IFA_2023.pdf',
    poster: 'poster-ifa-2023-fm-index',
    ...FOCUS_AREA,
  },
  {
    id: 'report-data-science',
    title: 'Classifying coronary artery disease and breast cancer tissue with machine learning',
    url: '/files/Data_Science_IFA_2023.pdf',
    poster: 'poster-ifa-2023-multiomics',
    ...FOCUS_AREA,
  },
  {
    id: 'report-complex-systems-in-bioinformatics',
    title: 'Within-host viral infection dynamics: ODE and stochastic simulation with parameter estimation',
    url: '/files/Complex_Systems_IFA_2023.pdf',
    ...FOCUS_AREA,
  },
];

const thumbs = import.meta.glob<{ default: ImageMetadata }>('../assets/posters/*.png', { eager: true });

/** Committed first-page thumbnail of a poster, by conference output id; undefined if none. */
export function posterThumbnail(id: string): ImageMetadata | undefined {
  return thumbs[`../assets/posters/${id}.png`]?.default;
}
