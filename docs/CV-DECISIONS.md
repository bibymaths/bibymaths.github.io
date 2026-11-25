# CV decisions — /portfolio/ (P3.7b)

Built 2026-11-25 from `docs/migration/CV-CONTEXT.md` §3–§9 (canonical text, copied exactly). Every line
marked **DECIDE** there uses the §12 default. **For your review: nothing is committed until you reply "approved".**

The page lives at **`/portfolio/`**, the URL the Hugo site and the header "CV" link already use. No `/cv/` URL
was added, because adding a URL is your decision. "Source CVs" are the CVs listed in the untracked CV-CONTEXT file (kept off the repository); WEB is the old
site's CV page (`content/portfolio/_index.md`).

## 1. DECIDE items (CV-CONTEXT §12)

| # | Item | Default used | Sources | Alternative |
|---|------|--------------|---------|-------------|
| 1 | Internship dates (R2) | **Jan–Mar 2025** | most source CVs; all that give months say Jan–Mar | Jan–Feb 2025 (WEB) |
| 2 | Thesis dates (R3) | **May 2024 – Apr 2025** | most source CVs | May 2024 – Jan 2025 (WEB) |
| 3 | Grades | **omitted** (degree and thesis grades) | several source CVs | show the grades |
| 4 | City | **omitted** | most source CVs | print the city in the header |
| 5 | BioBaes role | **Co-founder, administrator & mentor** | the newest source CVs | "Administrator and mentor" (some source CVs); "Administrator" (some source CVs, WEB) |
| 6 | R1 title | **Independent Research & Open-Source Scientific Software Development** | some source CVs | "Open-Source Scientific Software Development" (most source CVs); "Independent Research & Scientific Software Development" (one source CV) |
| 7 | Molecular-docking poster venue | **not rendered on /portfolio/** (the page has no poster list); the award row says "Third Prize, Scientific Poster · NSCSB, JUIT" (§8) | §6, §8 | Follow-up F3 changes /posters/ |
| 8 | JIB "joint first authors" | **shown**, as a note under J1: "Joint first authors: N. Asati, A. Mishra and A. Shukla." The wording of this note is mine; please confirm it. | see §2, check 3 | omit the note |
| 9 | PhosKinTime and tirzepatide DOIs | **concept DOIs**: PhosKinTime `10.5281/zenodo.15334702`, tirzepatide `10.5281/zenodo.14976788` | see §2, check 2 | version DOIs 15351017 / 14984688 |
| 10 | Tirzepatide repo link | **upstream** `github.com/matthiaskoenig/tirzepatide-model` (on the R2 row) | see §2, check 4 | `bibymaths/tirzepatide-model` (a fork) |
| 11 | acthermal-tumor in Selected outputs | **yes** (W4) | three source CVs | leave it out |
| 12 | `teaching` kind and entry | **yes**: kind added, Apr–Sep 2019 entry, grey chip (`--kind-thesis`, the neutral token already used for theses) | several source CVs | no teaching entry |
| 13 | Languages | **omitted** | one source CV | list the languages |
| 14 | Competency additions | **none rendered**; candidates in §4 below | §10 | add some of §4 |
| 15 | ISCB membership | **kept**, WEB wording ("Member · International Society for Computational Biology · one-year membership"), undated because the year is not known, so it sorts last | WEB | add the year, or drop it |
| 16 | CV PDF | **kept**: `/files/Abhinav_Mishra_CV_03_04_2026.pdf`, "Updated 3 Apr 2026" (`SITE.cvUpdated`) | — | a new general-purpose PDF from you |

## 2. Checks run (2026-11-25)

1. **Repository visibility.** I checked each name against `config/private-repositories.txt` first, and queried GitHub only for names not on that list:
   `gh api repos/bibymaths/<name> --jq .private`. The results were bachelor_thesis `false`, phoskintime `false`, liver_prediction `false`,
   poster_nscb16 `false`, acthermal_tumor `false` and tirzepatide-model `false`. None of these names is on the protected list. Every repository link on the page is one of these.
   KinOpt, curvefit-stats, CasTuner, metastatic-footprints and Clinical-Trials-Stats-R are not linked anywhere. "KinOpt" appears only as plain text inside R3.
2. **Zenodo** (`https://zenodo.org/api/records/<id>`):
   - 15351017 → v0.4.0, published 2025-05-06, concept DOI **10.5281/zenodo.15334702**.
   - 20746306 → v0.5.0, published 2026-06-18, concept DOI **10.5281/zenodo.15334702**. This is the latest version: the concept record redirects to 20746306.
   - 14984688 → v0.9.3, published 2025-03-07, concept DOI **10.5281/zenodo.14976788**.
   - 14976788 → this is the concept record. It redirects to 23618491, v0.10.0, published 2026-10-24.
   - **Year used.** PhosKinTime shows **2026**: the concept DOI resolves to v0.5.0 (2026), which agrees with the canonical W1 text.
     Tirzepatide keeps **2025**, from the citation already in `outputs.yaml` (v0.9.3 and the first release are both 2025). The concept DOI now resolves to v0.10.0 (2026).
     **Please confirm** whether you want "(2025)" or "(2026)" there.
3. **JIB, doi:10.1515/jib-2018-0080.** The De Gruyter article page refused automated access: `doi.org` → degruyterbrill.com returned HTTP 202 with an empty body, then HTTP 405.
   I read the article from its PMC copy instead, which is the JATS XML the publisher deposited (NCBI efetch, PMC6798856, and https://pmc.ncbi.nlm.nih.gov/articles/PMC6798856/).
   - Asati, Mishra and Shukla each carry `<xref ref-type="aff" rid="j_jib-2018-0080_aff_a"/>`, and that affiliation reads:
     > <sup>a</sup>Joint First Authors.
   - Singh has no such mark; he is the corresponding author.
   - If you want the claim only after you have seen it on the De Gruyter page itself, reply "omit J1 note".
4. **Tirzepatide repository.** `gh api repos/matthiaskoenig/tirzepatide-model` returned `private=false fork=false`. `bibymaths/tirzepatide-model` returned `fork=true`, with parent `matthiaskoenig/tirzepatide-model`. So I linked the upstream repository.
   - `data/outputs.yaml` still lists the fork as `code:`. That field is not shown on /portfolio/, because a DOI is shown instead, and I did not change it (additive edits only).
5. **acthermal-tumor on PyPI.** `https://pypi.org/pypi/acthermal-tumor/json` lists releases 0.1.0 to 0.4.0, and its homepage is `github.com/bibymaths/acthermal_tumor`.

## 3. Choices of form (not DECIDE items)

| Item | Used | Note |
|------|------|------|
| `date_label` spacing | spaced en dash when either end contains a space: "Mar 2025 – present", "May 2024 – Apr 2025", "Feb 2016 – Mar 2017", "Aug 2015 – Mar 2016"; closed otherwise: "Jan–Mar 2025", "Apr–Sep 2022", "2020–2025", "2020–present", "2018–19" | follows your example "Mar 2025 – present". CV-CONTEXT writes all ranges closed |
| Undated `sort_date` | year-only dates use `-01`: 2020 → 2020-01, 2013 → 2013-01, 2018 → 2018-01, 2016 → 2016-01 | the sort key is not shown |
| Thesis DOI on the M.Sc. row | link text "DOI 10.5281/zenodo.17290716", as written in §3 | WEB used "Archived thesis" |
| Repository link labels | WEB's labels: "Project repository", "Public model repository", "PhosKinTime", "Poster materials" | §3–§4 name the repo but give no label |
| R4 link | `github.com/bibymaths/liver_prediction` (public, check 1) | §4 names it as the related repo |
| Source notes left out | the ECTS note, "(union across CVs; the first four appear most often)", the "Lab URL" and "Supervisor" notes | these are notes about the sources, not copy. The supervisor's name is not added to R2 |
| Selected outputs citations | from `outputs.yaml` where present (J1, W2, W3). The `outputs.yaml` J1 citation reads "Singh, T." and has no article number. §5 has "Singh, T. R." and "20180080" | I did not change `outputs.yaml` |
| W1 citation | §5 text without italics, with the concept DOI: "Mishra, A. PhosKinTime: Framework for Modelling Phosphorylation Dynamics and Signalling Networks. Versioned open-source research software (2026)." | `outputs.yaml` has no citation for it. Its `year: 2025` is unchanged |
| W4 | added to `data/outputs.yaml` as `acthermal-tumor-software`: type Research software, the §5 citation, code and PyPI links, no DOI | **Side effect:** it now also appears on `/publications/` and the home page "Latest" feed in the new site, and in the Hugo output catalogue, because `data/` is shared |
| Kept from WEB | header intro "A concise record of my education, research experience and outputs.", "Research profile" paragraph, the line "See Publications & Outputs and the curated Software portfolio for resource-level links.", the five competency groups (now chip lists) and the portrait links (GitHub, LinkedIn, X, ORCID, ResearchGate) | read from `src/content/pages/sections/portfolio.md` |
| Replaced WEB wording | WEB's Education, Research experience, Open science & community and Awards bullets | replaced by the §3–§9 text in the timeline (text_parity lists them as "only in old") |

## 4. Competency candidates (CV-CONTEXT §10): **not rendered**

| Group | Candidate additions | Evidence |
|---|---|---|
| Statistical inference | NumPyro (NUTS), PyMC, Gaussian processes, profile likelihood, bootstrap | PhosKinTime, a private project, curvefit-stats, CETSAx |
| Scientific computing | Diffrax, JAXopt, Rust/PyO3, MPI/OpenMP/SIMD | PhosKinTime, fastdpplot, SequenceAligner |
| Bioinformatics | R/Bioconductor, thermal proteome profiling (CETSA), protein language-model features (ESM-2) | bachelor thesis, CETSAx |
| Reproducible computing | Snakemake, Docker/Singularity, SLURM, pytest, PEtab | CETSAx, CNA-ResistDynamics, nf-*, ode2sbml |

Excluded: FEniCSx, PyTorch, SQL, Stan (CV-CONTEXT §1).

## 5. Follow-ups: talks, posters and conferences (§6–§7 compared with `data/`). **Nothing was edited**

Compared against `data/conference_outputs.yaml` (18 entries with id, type, title, url and file, but no year or venue fields), `data/conferences.yaml`, and the venues printed on /posters/ in `src/content/pages/posters/index.mdx`.

| # | CV-CONTEXT | Site today | Difference |
|---|------------|------------|------------|
| F1 | Posters 2023, *Deep Learning-based Cancer Patient Stratification*, "Course: Data Science in Life Sciences, FU Berlin" and *FM-Index for Error-Tolerant Sequence Search*, "Course: Advanced Algorithms, FU Berlin" | ids `poster-ifa-2023-multiomics` and `poster-ifa-2023-fm-index`, venue "Introduction to Focus Areas 2023 (FU Berlin)". Files `*_IFA_2023.pdf`, repo `IFA-2022` | **"IFA 2023" venue label.** §6 says to use the course venues. Changing the ids or file names would touch URLs and anchors (`/posters/#poster-ifa-2023-…`), so only the displayed venue would change |
| F2 | Talk 2024, *Brainstorming Ideas*, MATH+ Day-related internal research seminar, Berlin | not in `conference_outputs.yaml` | **MATH+ 2024 talk missing** |
| F3 | Poster 2016, *Molecular Docking for Schizophrenia*, default "Course project; presented at NSCSB 2016, JUIT (third prize)" | venue "16th NSCB Symposium (JUIT, Solan)" | different venue wording, and "third prize" is not shown on /posters/ |
| F4 | Talk 2026, *Decoding Complex Dynamics from Sparse Data: An Optimization Framework for Cell Signaling* (venue: see the untracked CV-CONTEXT §6) | not in `conference_outputs.yaml` | **talk missing** |
| F5 | Talk 2023-09-29, *SARS-CoV-2 Genome Assembly from Illumina Reads*, SARS-2 Bioinformatics & Data Science course, FU Berlin (course presentation) | `talk-sars-cov-2-assembly`, "SARS-CoV-2 Genome Assembly", no date or venue | title shorter; no date or venue |
| F6 | Talk 2022, *Bayesian Neural Networks for Cancer Classification*, Computational Cancer Research seminar, FU Berlin (course presentation) | `talk-bayesian-cancer-classification`, "Bayesian Cancer Classification using Machine Learning" | **different title**; no year or venue |
| F7 | 2026 CBC 3.0, RCB Faridabad, 9–11 Dec, poster accepted | `cbc-2026`, status Accepted, 2026-12-09 to 2026-12-11, no travel data | matches; status stays "Accepted" |
| F8 | 2020 RECOMB 2020 (attendance) | not in `conferences.yaml` | missing; would be attendance only, no presentation |
| F9 | 2016 IEEE–JUIT Research and Development Expo, JUIT | not in `conferences.yaml` | missing |
| F10 | 2016 NSCSB, JUIT: poster, third prize | not in `conferences.yaml`. The poster is on /posters/ (F3) | missing as a conference entry |

## 6. What the build checks now

- `site/scripts/check_public_build.py` (postbuild) fails if `dist/portfolio/index.html` is missing or contains any of
  the nine strings you listed (contact details, city, personal framing, grades). The strings are kept out of git:
  `config/cv-forbidden.local.txt` (gitignored) or the CI secret `CV_FORBIDDEN` (D-44).
- `integrity.ts` fails if any `selected_outputs` id is not in `outputs.yaml`, or if an output has no citation in either file.
