# Building the course website

Published at **https://cbirkbeck.github.io/atg/** from the `main` branch of
`CBirkbeck/cbirkbeck.github.io`.

The repository has two relevant directories:

- `atg/`: the generated static website, including the PDFs and source archive.
- `atg-source/`: the editable LaTeX, HTML template, styles, script, and builder.

The site is generated from the same LaTeX as the PDFs. Reference numbers come
from the complete edition's compiled `.aux` file. The builder preserves all
exercise statements and solutions, renders TikZ diagrams as SVG, and validates
local links and anchors. Search runs entirely in the browser against a local
JSON index. There is no account, database, analytics service, or server code.

## Definitions and source references

Every definition has a descriptive name, a number, and a stable LaTeX label.
The builder collects these into `definitions.html`, grouped by lecture, and
checks that the index points to the corresponding definition environments.
Definitions also appear as individual search results, linked to their labels.
Use `\hyperref[def:label]{mathematical term}` to link a later use of a term
back to its definition. Both the PDFs and website support these links;
ordinary `\ref`, `\cref`, and `\eqref` references are linked as well.

Research statements have citations and, where relevant, links to specific
source passages. The OpenAI repository links are pinned to the revision
recorded in `SOURCE_MANIFEST.json`, so a subsequent edit to a preprint does not
silently change the source of a statement in the notes. The bibliography gives
separate links to each paper's PDF and LaTeX source. `SOURCE_REVIEW.md` records
the scope of the mathematical checks and the corrections made in this edition.

## Colour themes

The header's theme switch follows the reader's device preference until they
choose light or dark mode. That choice is stored locally in the browser under
`atg-theme`; the footer's **Use system theme** control removes the override.
Dark colors apply only on screen, so printed notes retain their light palette.
The build creates matching dark SVG diagrams alongside the original figures.

## Course order and page addresses

The course has two parts. **Part I, Lectures 1–12**, develops arithmetic tensor
geometry: its arithmetic and tensor language, the construction of the
functionals, simultaneous selection, and the cluster connections. **Part II,
Lectures 13–20**, applies this framework to number theory, starting with Witt
coordinates and the abc argument and continuing with prime counts, ERH,
Mordell, Schanuel, and further consequences.

The order and part headings come from `ATG_Lecture_Notes.tex`. Each chapter's
page address comes from the descriptive portion of its source filename, for
example `chapters/14_abc_arithmetic.tex` produces `abc-arithmetic.html` and
`solutions-abc-arithmetic.html`. Renumbering a lecture therefore does not change
its address. The homepage, sidebar, next/previous links, search index, and
sitemap use these descriptive addresses.

`site_src/legacy_urls.json` preserves the original numbered addresses. Its
40 entries map each old lecture or solution URL to the **same original topic**,
regardless of the topic's new lecture number. The builder writes redirects
that retain query strings and fragments, with an ordinary fallback link for
readers who disable JavaScript. Keep the existing manifest entries unchanged
when reordering again. Redirect pages are checked by the link validator but
are excluded from the search index and sitemap.

`site_src/legacy_anchors.json` preserves earlier section-heading fragments
when a heading is rewritten. Each entry maps an old fragment to the current
fragment on the same page. Explicit labels on definitions, theorems, and
exercises should remain unchanged.

## Requirements

Install Python 3, Pandoc, and Tectonic, then:

```bash
python -m pip install lxml PyMuPDF
```

MathJax 3.2.2 is fetched on the first website build from its pinned npm
distribution. Its JavaScript and Apache 2.0 license are copied into the generated
site, so visitors do not depend on a CDN. Tectonic may fetch standard TeX packages
on its first run.

## Rebuild

Run these commands from `atg-source/`:

```bash
mkdir -p output/pdf
tectonic -X compile ATG_Lecture_Notes.tex --outdir output/pdf --keep-intermediates
tectonic -X compile ATG_Student_Notes.tex --outdir output/pdf --keep-intermediates
python package_sources.py
python build_site.py --output ../atg
```

To preview from the repository root:

```bash
python -m http.server 8000
```

Then open `http://localhost:8000/atg/`. Serving over HTTP is necessary for the
browser to load the search index.

Commit the source edits and the rebuilt `atg/` directory together. GitHub Pages
publishes the repository root through its existing Pages deployment. The root
`.nojekyll` file keeps these pages as ordinary static files.

The PDF source ZIP contains the TeX, bibliography, teaching guide, provenance,
source review, and exercise solutions. The website template and builder are
maintained here in GitHub alongside them.
