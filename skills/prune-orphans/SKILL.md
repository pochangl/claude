---
name: prune-orphans
description: Find and delete orphan files (images and other assets no page, stylesheet or script references) in a web project without ever deleting an original/source file that a used asset was made from. Triggers on "orphan", "有 orphan 檔嗎", "刪 orphan", "清掉沒用到的圖", "unused images", "unused assets", "prune assets", "/prune-orphans".
user-invocable: true
---

# Prune Orphans

An orphan is a file in the project that nothing serves or loads. Deleting
orphans keeps the deploy small — but **an original (原檔) is never an orphan to
delete**, even when no page references it: it is the master the used asset was
exported from, and losing it means the asset can no longer be re-exported at a
better size or format.

## 1. Find candidates

Scope: the one project (site folder) being worked on. For every file under its
asset folders (`index_files/`, `images/`, `img/`, `assets/`, `css/`, `js/`, …),
search the project's text files for its basename:

- HTML: `src`, `srcset`, `href`, `poster`, `<meta property="og:image">`,
  inline `style="background:url(...)"`
- CSS: `url(...)`, `image-set(...)`
- JS / JSON: string literals, `manifest.json` icons, `sitemap.xml`, `robots.txt`

A file whose basename appears nowhere is a candidate. Also list the reverse —
references to files that do not exist — since a "missing" file can mean a
candidate was simply renamed.

Before calling anything an orphan, grep sibling projects for a path into this
project (e.g. `../other-site/index_files/x.jpg`); a match there means it is used.
A sibling's own file with the same basename does not count.

## 2. Classify each candidate: original or stale

Treat a candidate as an **original — keep it** when any of these hold:

- A used file shows the same picture at a smaller size or in a web format
  (`x.png` 2172px → used `x.webp` 800px; `logo.jpg` 1254px → used
  `logo-mark.webp` 192px). Check with dimensions, then a side-by-side render
  you actually look at — names alone can mislead in both directions.
- It is in a master format: `.psd`, `.ai`, `.fig`, `.sketch`, `.svg` behind a
  raster export, `.png`/`.tif` behind a `.webp`/`.jpg`.
- The commit that added it says so: "source", "original", "master", "原圖",
  "原檔" (`git log --format='%h %s' -- <file>`).
- Its name marks it: `-src`, `-source`, `-original`, `-master`, `@2x`/`@3x`
  without a used counterpart that replaced it.

Treat it as **stale — delete it** only when it is clearly none of the above:

- an older design replaced by a different picture,
- an asset of a section that was removed from the page,
- a byte-identical copy of a used file (`md5sum`) under another name,
- a smaller or lower-quality version of something now used at higher quality.

When unsure, keep it and say why in the report. A wrongly kept file costs a
few KB; a wrongly deleted original may be unrecoverable outside git history.

## 3. Delete and report

- `git rm` only the stale files; do not touch originals or other projects.
- Commit only if the user asked for it; use the `commit` skill's granularity
  (one commit: "chore: delete the N <project> images no page references").
- Report one table: every candidate, `deleted` or `kept (original of <used
  file>)` / `kept (unsure: <reason>)`. If every candidate was an original, say
  plainly that nothing was deleted.
- Mention originals that are deployed with the site (they are served though
  unused); moving them out of the deploy folder is the user's call, not
  something to do unasked.
