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

The header's theme switch follows the reader's device preference until they
choose light or dark mode. That choice is stored locally in the browser under
`atg-theme`; the footer's **Use system theme** control removes the override.
Dark colors apply only on screen, so printed notes retain their light palette.
The build creates matching dark SVG diagrams alongside the original figures.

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
and exercise solutions. The website template and builder are maintained here in
GitHub alongside them.
