/**
 * Places on the /portfolio/ map (user, 2026-11-26: "put the dotted map there with my locations"; the user chose
 * Berlin, Solan and Hyderabad from the places in data/cv.yaml). Coordinates are the city centres. Each place lists
 * institutions that must appear in an `org` of data/cv.yaml; `placesFromCv` throws if one does not, so the map
 * never names an institution the CV data does not.
 * (The "Technical competencies" grid was removed from the page the same day; the section markdown keeps its text
 * because scripts/cv_pdf.py reads it for the PDF.)
 */

export interface CvPlace {
  /** marker label */
  label: string;
  /** shown in the caption */
  where: string;
  lat: number;
  lng: number;
  institutions: string[];
}

const PLACES: CvPlace[] = [
  {
    label: 'Berlin',
    where: 'Berlin, Germany',
    lat: 52.52,
    lng: 13.405,
    institutions: ['Freie Universität Berlin', 'Humboldt-Universität zu Berlin'],
  },
  {
    label: 'Solan',
    where: 'Solan, India',
    lat: 30.9045,
    lng: 77.0967,
    institutions: ['Jaypee University of Information Technology (JUIT)'],
  },
  {
    label: 'Hyderabad',
    where: 'Hyderabad, India',
    lat: 17.385,
    lng: 78.4867,
    institutions: ['International Institute of Information Technology Hyderabad'],
  },
];

/** The map's places, each institution checked against the `org` fields of data/cv.yaml. */
export function placesFromCv(orgs: string[]): CvPlace[] {
  for (const p of PLACES) {
    for (const inst of p.institutions) {
      if (!orgs.some((o) => o.includes(inst))) {
        throw new Error(`src/lib/cv.ts: "${inst}" (map place ${p.label}) is not in any org of data/cv.yaml; fix the name or remove it.`);
      }
    }
  }
  return PLACES;
}
