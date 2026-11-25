# Large files: report and options (P6.1, 2026-11-25)

No file was moved, deleted or rewritten for this report (D-U2 / D-28: large files stay in git; no history rewrite).

## Numbers

Units: sizes are MiB (1 MiB = 1,048,576 bytes), as `du -k` and `git count-objects -H` report them; GitHub's limits
below are quoted in GitHub's own units. (Corrected in P6.fix-4: earlier versions labelled these MiB values "MB".)

- Tracked files: 3,217 plus the `themes/PaperMod` submodule. Disk usage 361.3 MiB (about 369,940 KiB on 2026-11-26; the KiB figure grows slightly as tracked docs change), summed in one pass:
  `git ls-files -z | grep -zv '^themes/PaperMod$' | xargs -0 du -k | awk -F'\t' '{s+=$1} END {print s}'`; the sum of
  the file sizes in bytes is 352.5 MiB. (An earlier version said "about 287 MB": `xargs` split the list into two `du -ck`
  runs and only the last run's total was read. Corrected in P6.fix-1.)
- Repository history (`git count-objects -vH`): 264.7 MiB packed. This does not shrink whatever happens to the
  working tree, because history is never rewritten (rule 7).
- Built site (`site/dist`): 210.1 MiB (`du -sk`; `du -sh` rounds it up to 211M). GitHub Pages allows a published site of up to 1 GB and files of up to 100 MB;
  the largest tracked file is 41.2 MiB.

## By folder (tracked files, largest first)

| Folder | Size | Files | What it is | At cutover (already decided) |
|---|---:|---:|---|---|
| `static/images/gallery/` | 95.4 MiB | 38 | Gallery photos, served at `/images/gallery/<file>` (38 URLs in hugo.txt); 23 are over 2 MB (2,000,000 bytes; 20 are over 2 MiB), the largest 6960×3904 px | moved to `site/public/images/gallery/` (D-U2) |
| `site/public/presentations/` | 85.8 MiB | 502 | The 14 SVG talk decks (P5.2) | stays |
| `static/presentations/` | 76.3 MiB | 14 | Old talk PDFs; approved drops (D-67) | deleted from the tree (CUTOVER.md step 2) |
| `signal/` | 75.1 MiB | 2,284 | /signal sub-site source (mostly the Blowfish theme and its example site) | deleted (D-28) |
| `assets/blog/` | 9.6 MiB | 7 | Blog media, incl. one 7.9 MiB demo video | moved with the blog |
| `site/public/posters/` | 6.7 MiB | 3 | Poster SVGs (P5.3) | stays |
| `static/files/` | 5.0 MiB | 9 | The old CV, 3 reports, the favicon and 4 logo images | moved; the old CV copy deleted (D-62) |
| `static/images/posters/` | 3.1 MiB | 3 | Old poster PDFs; replaced by stub PDFs (D-67) | deleted from the tree |
| `themes/` (PaperMod) | 0.8 MiB on disk | 1 submodule entry | Hugo theme (git submodule) | deleted (submodule removal is a USER step) |
| everything else | about 4 MiB | — | code, data, docs | — |

So after the cutover steps already decided, about **155 MiB leaves the working tree** (`static/presentations`,
`signal/`, `static/images/posters`, `themes/`). The largest group left is the gallery (95 MiB).

The 40 largest single files (submodule excluded): 19 gallery photos (2.2–8.3 MiB), 7 talk PDFs (2.4–41.2 MiB), 9 files
of the Blowfish theme under `signal/` (2.2–4.9 MiB), 3 SVG slides/posters (2.3–4.8 MiB), 1 report PDF (2.4 MiB) and the
blog demo video (7.9 MiB). (Counts corrected in P6.fix-2; the earlier text said 15 photos and 8 PDFs.)
History also holds 4 old `.pptx` files (9.7, 8.6, 8.0 and 2.4 MiB) that are no longer in the tree
(`git log --all --format= --raw --no-abbrev | grep -i pptx`, distinct blobs; corrected in P6.fix-3).

## Options per group, with URL impact

| Group | Keep in git (decided, D-U2) | Git LFS | Zenodo | GitHub Release assets |
|---|---|---|---|---|
| Gallery photos (95 MiB) | No URL change | No URL change on Pages only if the deploy checks out LFS files; needs git-lfs, uses LFS bandwidth on every CI checkout; existing history stays | URLs change to zenodo.org; the 38 `/images/gallery/*.jpg` URLs cannot be redirected (not HTML) → 38 drops | URLs change to github.com/…/releases/download/…; same 38 drops |
| Talk decks (86 MiB) | No URL change | As above | Not suitable: a deck is a web page of many small files | Not suitable, same reason |
| Blog media, `assets/blog/` (9.6 MiB: the 7.9 MiB video and 6 figures of 0.1–0.4 MiB) | No URL change | As above | The 7 `/blog/2026/funding-network-analysis/…` URLs (all in hugo.txt) change; images and video cannot be redirected → 7 drops; the post's image and video references must be edited (its wording is unchanged) | Same as Zenodo |
| Poster SVGs, `site/public/posters/` (6.7 MiB, 3 files) | No URL change | As above | `/posters/<id>.svg` changes. These URLs are new (not in hugo.txt or added.txt), so no old URL is lost, but the 6 links to them on /posters/ (each card's frame and its "Poster" link) would have to be changed; the 3 stub PDFs at the old poster URLs link to /posters/#<id>, not to the SVGs, so they would not change | Same as Zenodo |
| `static/files/` (5.0 MiB, 9 files) | No URL change | As above | All 9 `/files/…` URLs are in hugo.txt and are files, not HTML → 9 drops. Not suitable for the favicon and logos (the site loads them from its own origin) or for the CV (generated by site/scripts/cv_pdf.py at its URL, D-62) | Same as Zenodo |
| Everything else (about 4 MiB: code, data, docs) | No URL change | Not useful for small text files | Not applicable | Not applicable |
| Old talk/poster PDFs, signal/, themes/ | Deleted at cutover anyway | — | Could archive the talk PDFs as a dataset (no URL impact: they are already approved drops) | Same |

A further option that does not move anything: **re-encode the gallery photos in place** (same file names, so the same
URLs), e.g. to at most 2560 px on the long side at JPEG quality 85. Estimated working-tree saving: most of the 95 MiB
(not measured). History keeps the originals. This changes how the photos look at full size. **Decided (D-U38, D-69,
2026-11-26): "Keep the originals"**, so the photos are not re-encoded.

## Recommendation

Keep D-U2 as decided: nothing to move. The cutover steps already remove about 155 MiB from the working tree. No
question is open: the only optional one, D-U38 (re-encode the gallery photos), was decided "Keep the originals" (D-69).
