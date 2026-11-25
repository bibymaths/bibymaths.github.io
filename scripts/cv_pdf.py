#!/usr/bin/env python3
"""Generate the CV PDF of /portfolio/ with RenderCV from the site's data (P5.1, D-62).

Sources (nothing else is added; CLAUDE.md rules 2–3):
  - data/cv.yaml            timeline entries and selected outputs (wording from CV-CONTEXT §3–§9, D-40)
  - data/outputs.yaml       citation and DOI of each selected output (cv.yaml may override, as on the page)
  - src/content/pages/sections/portfolio.md   "Research profile" paragraph and the five competency groups
  - header facts that are already public on the site (name, email, website, GitHub, LinkedIn, ORCID); the script
    stops if one of them is no longer found in src/lib/site.ts or src/pages/portfolio/index.astro

Output: public/files/Abhinav_Mishra_CV_03_04_2026.pdf (the existing CV URL, user decision: replace the content
at the old path; the file is committed, so the deploy needs no RenderCV). Intermediate files go to .cv-build/.
Theme: ModernCV with its own fonts and colours; English only (D-62). `--theme <name> --out <file>` renders a sample.

After rendering, the PDF text (pdftotext) is checked: every title, organisation, date label, detail line,
citation, note, the research profile and every competency item must appear (whitespace normalised), and none
of the CV forbidden strings (config/cv-forbidden.local.txt or CV_FORBIDDEN, as the privacy scan) may appear.

  python3 scripts/cv_pdf.py            # render + check
  python3 scripts/cv_pdf.py --check    # check the committed PDF only

Needs: rendercv (uv tool install "rendercv[full]", version in DECISIONS.md D-62), pdftotext (poppler).
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

SITE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SITE_ROOT / "scripts"))
from check_public_build import REPO_ROOT, forbidden_strings  # noqa: E402

BUILD = SITE_ROOT / ".cv-build"
PDF = SITE_ROOT / "public" / "files" / "Abhinav_Mishra_CV_03_04_2026.pdf"
SECTION = SITE_ROOT / "src" / "content" / "pages" / "sections" / "portfolio.md"
SITE_URL = "https://bibymaths.github.io"

# Header facts, all public on the site already; each must still be found in one of these files.
HEADER = {
    "name": "Abhinav Mishra",
    "email": "mishraabhinav36@gmail.com",
    "website": f"{SITE_URL}/",
    "social_networks": [
        {"network": "GitHub", "username": "bibymaths"},
        {"network": "LinkedIn", "username": "bibymaths"},
        {"network": "ORCID", "username": "0009-0005-3179-7408"},
    ],
}
HEADER_SOURCES = [SITE_ROOT / "src" / "lib" / "site.ts", SITE_ROOT / "src" / "pages" / "portfolio" / "index.astro"]

# Design (user: ModernCV, chosen from samples without the site's fonts and colours; English only, D-62): the
# theme's own fonts, colours and layout. Only two templates are set, both to keep the data's text unchanged:
#   - a bare year ("2018") is parsed as a date by RenderCV; print it as the year only, never with an invented month
#   - the degree title is printed as written ("M.Sc. Bioinformatics"), without RenderCV's "DEGREE in AREA" phrase
# No locale: RenderCV locales translate only its own fixed words (month names, "present", "Last updated"),
# never the CV content (checked 2026-11-25 with german/french renders), and the user keeps the CV in English.
THEME = "moderncv"


def design(theme: str = THEME) -> dict:
    return {
        "theme": theme,
        "page": {"size": "a4"},
        "templates": {
            "single_date": "YEAR",
            "education_entry": {"main_column": "**INSTITUTION**, AREA -- LOCATION\nSUMMARY\nHIGHLIGHTS"},
        },
    }


KIND_SECTION = {"research": "Research experience", "teaching": "Teaching", "community": "Open science & community", "award": "Awards & honours"}


def load_yaml(path: Path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def absolute(href: str) -> str:
    return href if href.startswith("https://") else f"{SITE_URL}{href}"


def research_profile(body: str) -> str:
    m = re.search(r"^## Research profile\s*\n+([^\n#][^\n]*)", body, re.M)
    if not m:
        raise SystemExit(f"{SECTION}: no paragraph under '## Research profile'")
    return m.group(1).strip()


def competencies(body: str) -> list[tuple[str, list[str]]]:
    groups = re.findall(r"<section><h3>(.*?)</h3><p>(.*?)</p></section>", body)
    if not groups:
        raise SystemExit(f"{SECTION}: no competency groups found")
    unescape = lambda s: s.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")  # noqa: E731
    return [(unescape(t), [i.strip() for i in unescape(items).split(" · ") if i.strip()]) for t, items in groups]


def sorted_entries(entries: list[dict]) -> list[dict]:
    # newest first by sort_date, undated last, ties keep the file order (as the page's timeline)
    return sorted(entries, key=lambda e: e.get("sort_date") or "", reverse=True)


def detail_lines(entry: dict) -> list[str]:
    lines = list(entry.get("detail") or [])
    if entry.get("link"):
        lines.append(f"[{entry['link']['label']}]({absolute(entry['link']['href'])})")
    return lines


def build_input(theme: str = THEME) -> tuple[dict, list[str], list[str]]:
    """RenderCV input, the strings the PDF must contain, and the date labels."""
    cv = load_yaml(REPO_ROOT / "data" / "cv.yaml")
    outputs = {o["id"]: o for o in load_yaml(REPO_ROOT / "data" / "outputs.yaml")}
    body = SECTION.read_text(encoding="utf-8")
    expected: list[str] = []

    for src in [HEADER["email"], HEADER["website"].rstrip("/"), "bibymaths", HEADER["social_networks"][2]["username"]]:
        if not any(src in p.read_text(encoding="utf-8") for p in HEADER_SOURCES):
            raise SystemExit(f"header fact {src!r} is no longer on the site ({', '.join(str(p) for p in HEADER_SOURCES)})")

    sections: dict[str, list] = {}
    profile = research_profile(body)
    sections["Research profile"] = [profile]
    expected.append(profile)

    entries = sorted_entries(cv["entries"])
    edu = []
    for e in entries:
        if e["kind"] != "education":
            continue
        # the title as written ("M.Sc. Bioinformatics") in AREA; no degree field (see design())
        edu.append({"institution": e["org"], "area": e["title"], "date": e.get("date_label"), "highlights": detail_lines(e)})
        expected += [e["org"], e["title"], e.get("date_label", ""), *e.get("detail", [])]
    sections["Education"] = edu

    for kind, title in KIND_SECTION.items():
        items = []
        for e in entries:
            if e["kind"] != kind:
                continue
            row = {"date": e.get("date_label")}
            if kind in ("research", "community"):  # every entry has an organisation: RenderCV experience entries
                if not e.get("org"):
                    raise SystemExit(f"cv.yaml: {e['id']}: a {kind} entry needs org for the CV PDF")
                row |= {"company": e["org"], "position": e["title"]}
            else:  # teaching, awards: normal entries (one type per section), organisation as the summary line
                row |= {"name": e["title"], **({"summary": e["org"]} if e.get("org") else {})}
            if detail_lines(e):
                row["highlights"] = detail_lines(e)
            items.append(row)
            expected += [e["title"], e.get("org", ""), e.get("date_label", ""), *e.get("detail", [])]
        if items:
            sections[title] = items

    selected = []
    for s in cv.get("selected_outputs", []):
        o = outputs[s["id"]]
        citation = s.get("citation") or o.get("citation")
        doi = s.get("doi") or o.get("doi")
        text = citation + (f" [doi:{doi}](https://doi.org/{doi})" if doi else "")
        if not doi:
            links = [f"[GitHub]({o['code']})"] if o.get("code") else []
            links += [f"[PyPI]({o['pypi']})"] if o.get("pypi") else []
            text += " " + " · ".join(links) if links else ""
        if s.get("note"):
            text += f" {s['note']}"
        selected.append(text)
        expected += [citation, *([f"doi:{doi}"] if doi else []), *([s["note"]] if s.get("note") else [])]
    sections["Selected outputs"] = selected

    comps = competencies(body)
    sections["Technical competencies"] = [{"label": t, "details": " · ".join(items)} for t, items in comps]
    for t, items in comps:
        expected += [t, *items]

    order = ["Research profile", "Education", "Research experience", "Selected outputs", "Technical competencies",
             "Teaching", "Open science & community", "Awards & honours"]
    data = {
        "cv": {**HEADER, "sections": {k: sections[k] for k in order if k in sections}},
        "design": design(theme),
    }
    dates = [e["date_label"] for e in cv["entries"] if e.get("date_label")]
    return data, [x for x in expected if x], dates


def plain(md: str) -> str:
    """Text of a markdown snippet as it appears in the PDF (emphasis markers and link targets removed)."""
    md = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", md)
    return md.replace("**", "").replace("*", "")


def norm(text: str) -> str:
    text = text.replace("­", "").replace("ﬁ", "fi").replace("ﬂ", "fl").replace("’", "'")
    return re.sub(r"\s+", " ", text).strip()


def check_pdf(expected: list[str], dates: list[str], pdf: Path = PDF) -> list[str]:
    if not shutil.which("pdftotext"):
        raise SystemExit("pdftotext not found (Fedora: poppler-utils)")
    text = subprocess.run(["pdftotext", "-enc", "UTF-8", str(pdf), "-"], check=True, capture_output=True, text=True).stdout
    flat = norm(text)
    # pdftotext drops the hyphen of a word broken at a line end ("multi-\nomics" → "multiomics") and keeps a line
    # break after "/"; the fallback compares without hyphens and whitespace
    squash = lambda t: re.sub(r"[\s\-]", "", norm(t))  # noqa: E731
    flat_squashed = squash(text)
    # pdftotext puts the right-hand date column between the two lines of a wrapped organisation: a third
    # comparison removes the date labels (the dates themselves are matched against the unmodified text)
    without_dates = flat_squashed
    for d in sorted({squash(x) for x in dates}, key=len, reverse=True):
        without_dates = without_dates.replace(d, "")
    problems = [f"missing in PDF: {plain(s)!r}" for s in expected
                if norm(plain(s)) not in flat and squash(plain(s)) not in flat_squashed and squash(plain(s)) not in without_dates]
    words = forbidden_strings()
    if words is None:
        print("warning: no CV forbidden-string list (config/cv-forbidden.local.txt or CV_FORBIDDEN); check skipped", file=sys.stderr)
    else:
        problems += [f"PDF contains forbidden string #{i}" for i, w in enumerate(words, 1) if w in text]
    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="only check the committed PDF")
    ap.add_argument("--theme", default=THEME, help=f"RenderCV theme, for samples (default: {THEME})")
    ap.add_argument("--out", type=Path, help="write the PDF here instead of the committed path (samples)")
    args = ap.parse_args()
    data, expected, dates = build_input(args.theme)
    target = args.out.resolve() if args.out else PDF
    if not args.check:
        rendercv = shutil.which("rendercv")
        if not rendercv:
            raise SystemExit('rendercv not found: uv tool install "rendercv[full]" (version: DECISIONS.md D-62)')
        BUILD.mkdir(exist_ok=True)
        src = BUILD / "Abhinav_Mishra_CV.yaml"
        src.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=1000), encoding="utf-8")
        out = BUILD / "Abhinav_Mishra_CV.pdf"
        subprocess.run([rendercv, "render", str(src), "--pdf-path", str(out), "--typst-path", str(BUILD / "Abhinav_Mishra_CV.typ"),
                        "-nomd", "-nohtml", "-nopng", "--quiet"], check=True)
        PDF.parent.mkdir(parents=True, exist_ok=True)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(out, target)
        print(f"cv_pdf: rendered {target}")
    problems = check_pdf(expected, dates, target)
    if problems:
        print("cv_pdf: check failed:\n  " + "\n  ".join(problems), file=sys.stderr)
        return 1
    print(f"cv_pdf: {len(expected)} strings from the data found in the PDF; no forbidden strings")
    return 0


if __name__ == "__main__":
    sys.exit(main())
