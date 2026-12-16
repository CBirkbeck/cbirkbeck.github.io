#!/usr/bin/env python3
"""Build the static course from the same LaTeX sources as the two PDFs.

Requirements: Python 3, lxml, PyMuPDF, Pandoc, and Tectonic.
Compile both PDFs first: their .aux file supplies authoritative reference numbers.
Run: python build_site.py --output site
MathJax 3.2.2 is downloaded once from its official npm distribution and then cached.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import urllib.request
from collections import Counter

import fitz
from lxml import etree
from lxml import html as lh

ROOT = Path(__file__).resolve().parent
DATE = "16 December 2026"
REPO = "https://github.com/CBirkbeck/cbirkbeck.github.io/tree/main/atg-source"
BASE_URL = "https://cbirkbeck.github.io/atg/"
ENV_NAMES = {
    "theorem": "Theorem", "proposition": "Proposition", "lemma": "Lemma",
    "corollary": "Corollary", "deepinput": "Imported theorem",
    "definition": "Definition", "example": "Example", "remark": "Remark",
    "exercise": "Exercise", "solution": "Solution",
}


def run(args, **kwargs):
    result = subprocess.run(args, capture_output=True, text=True, **kwargs)
    if result.returncode:
        raise RuntimeError(f"Command failed: {' '.join(args)}\n{result.stderr[-6000:]}")
    return result.stdout


def uncomment(text):
    return re.sub(r"(?<!\\)%[^\n]*", "", text)


def brace_arg(text, start):
    """Read one balanced TeX argument, including escaped literal braces."""
    assert text[start] == "{"
    depth = 1
    i = start + 1
    begin = i
    while depth:
        if text[i] == "\\" and i + 1 < len(text) and text[i + 1] in "{}":
            i += 2
            continue
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
        i += 1
    return text[begin:i - 1], i


def title_from_tex(text, command="chapter"):
    m = re.search(r"\\" + command + r"\*?\{", text)
    return brace_arg(text, m.end() - 1)[0] if m else ""


def plain_tex(text):
    return run(["pandoc", "--from=latex", "--to=plain", "--wrap=none"], input=text).strip()


def load_labels(aux):
    labels = {}
    for line in aux.splitlines():
        m = re.match(r"\\newlabel\{([^}]+)\}\{", line)
        if not m or m.group(1).endswith("@cref"):
            continue
        key = m.group(1)
        fields, _ = brace_arg(line, m.end() - 1)
        number, _ = brace_arg(fields, 0)
        labels[key] = {"number": number}
    for m in re.finditer(r"\\newlabel\{([^}]+)@cref\}\{\{\[([^]]+)\]", aux):
        if m.group(1) in labels:
            labels[m.group(1)]["type"] = m.group(2)
    return labels


class Builder:
    def __init__(self, output):
        self.output = output
        self.work = ROOT / "tmp" / "site-build"
        self.work.mkdir(parents=True, exist_ok=True)
        self.output.mkdir(parents=True, exist_ok=True)
        self.labels = load_labels((ROOT / "output/pdf/ATG_Lecture_Notes.aux").read_text())
        self.bib = (ROOT / "bibliography.tex").read_text()
        self.bibkeys = re.findall(r"\\bibitem\{([^}]+)\}", self.bib)
        self.bibnums = {key: i + 1 for i, key in enumerate(self.bibkeys)}
        self.macros = "\n".join(line for line in (ROOT / "preamble.tex").read_text().splitlines()
                                 if line.startswith((r"\newcommand", r"\DeclareMathOperator")))
        # Pandoc expands macros before MathJax reads accents. Preserve each
        # shorthand as one grouped atom: \overline\Q must become
        # \overline{\mathbb{Q}}, not \overline\mathbb Q.
        for name, font, letter in [("Q", "mathbb", "Q"), ("Z", "mathbb", "Z"),
                ("R", "mathbb", "R"), ("C", "mathbb", "C"), ("F", "mathbb", "F"),
                ("N", "mathbb", "N"), ("OO", "mathcal", "O"), ("PP", "mathbb", "P")]:
            slash = chr(92)
            old = slash + "newcommand{" + slash + name + "}{" + slash + font + " " + letter + "}"
            new = slash + "newcommand{" + slash + name + "}{{" + slash + font + "{" + letter + "}}}"
            self.macros = self.macros.replace(old, new)
        self.chapters = []
        part = ""
        main = (ROOT / "ATG_Lecture_Notes.tex").read_text()
        for m in re.finditer(r"\\part\{([^}]+)\}|\\input\{(chapters/[^}]+)\}", main):
            if m.group(1):
                part = m.group(1)
            else:
                path = ROOT / (m.group(2) + ".tex")
                num = len(self.chapters) + 1
                # A lecture number describes its place in the course, not its
                # identity. Topic URLs remain stable when that order changes.
                slug = re.sub(r"^(?:ch)?\d+_", "", path.stem).replace("_", "-")
                if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
                    raise ValueError(f"Invalid chapter URL slug: {slug}")
                self.chapters.append({"number": num, "part": part, "path": path,
                    "title": plain_tex(title_from_tex(path.read_text())),
                    "url": slug + ".html", "solutions": "solutions-" + slug + ".html"})
        self.pages = []
        self.search = []
        self.warnings = []
        self.redirects = json.loads((ROOT / "site_src/legacy_urls.json").read_text())
        self.legacy_anchors = json.loads((ROOT / "site_src/legacy_anchors.json").read_text())
        for chapter in self.chapters:
            self.map_labels(chapter["path"], chapter["url"])
            self.map_labels(ROOT / "solutions" / chapter["path"].name, chapter["solutions"])
        for file, page in [("notation.tex", "notation.html"), ("teaching_guide.tex", "teaching.html")]:
            self.map_labels(ROOT / file, page)
        self.labels["app:solutions"] = {"number": "C", "type": "chapter", "page": "solutions.html"}
        self.definitions = []
        for chapter in self.chapters:
            source = uncomment(chapter["path"].read_text())
            pattern = r"\\begin\{definition\}(?:\[((?:[^\[\]]|\[[^\[\]]*\])*)\])?(.*?)\\end\{definition\}"
            for match in re.finditer(pattern, source, flags=re.S):
                name, body = match.groups()
                keys = re.findall(r"\\label\{([^}]+)\}", body)
                key = next((key for key in keys if self.labels.get(key, {}).get("type") == "definition"), None)
                if key is None or not name:
                    raise ValueError(f"A definition needs a name and label in {chapter['path'].name}")
                self.definitions.append({"key": key, "name": plain_tex(name),
                    "number": self.labels[key]["number"], "url": chapter["url"],
                    "chapter": chapter["number"], "chapter_title": chapter["title"]})

    def map_labels(self, path, page):
        for label in re.findall(r"\\label\{([^}]+)\}", uncomment(path.read_text())):
            self.labels.setdefault(label, {})["page"] = page

    def ref(self, kind, keys):
        links = []
        for key in keys.split(","):
            key = key.strip()
            if key not in self.labels or "number" not in self.labels[key]:
                raise ValueError(f"Missing compiled reference: {key}")
            info = self.labels[key]
            label = info["number"]
            if kind == "eqref":
                label = "(" + label + ")"
            elif kind in ("cref", "Cref"):
                typ = info.get("type", key.split(":")[0])
                names = {"chapter": "Lecture", "equation": "equation", "deepinput": "Imported theorem",
                    "section": "Section", "figure": "Figure", "exercise": "Exercise"}
                name = names.get(typ, ENV_NAMES.get(typ, typ.capitalize()))
                if info["page"] in ("notation.html", "teaching.html", "solutions.html"):
                    name = "Appendix"
                if kind == "Cref":
                    name = name[0].upper() + name[1:]
                label = name + "~" + label
            links.append(r"\href{" + info["page"] + "#" + key + "}{" + label + "}")
        return ", ".join(links)

    def citations(self, match):
        locator, keys = match.groups()
        links = []
        for key in keys.split(","):
            key = key.strip()
            if key not in self.bibnums:
                raise ValueError(f"Missing bibliography item: {key}")
            display = str(self.bibnums[key])
            if locator:
                display += ", " + locator
            links.append(r"\href{references.html#bib-" + key + "}{[" + display + "]}")
        return ", ".join(links)

    def figures(self, text, slug):
        counter = 0
        def render(match):
            nonlocal counter
            counter += 1
            stem = f"{slug}-{counter:02}"
            target = self.output / "assets" / "figures" / (stem + ".svg")
            target.parent.mkdir(parents=True, exist_ok=True)
            source = (r"\documentclass[tikz,border=9pt]{standalone}" + "\n"
                + r"\usepackage[T1]{fontenc}\usepackage{lmodern,amsmath,amssymb,mathtools}" + "\n"
                + r"\usetikzlibrary{arrows.meta,positioning,calc,patterns}" + "\n"
                + r"\definecolor{courseblue}{RGB}{25,64,91}" + "\n"
                + self.macros + "\n" + r"\begin{document}" + "\n" + match.group(0)
                + "\n" + r"\end{document}" + "\n")
            digest = hashlib.sha256(source.encode()).hexdigest()
            cached = self.work / (stem + ".sha256")
            if not target.exists() or not cached.exists() or cached.read_text() != digest:
                texfile = self.work / (stem + ".tex")
                texfile.write_text(source)
                run(["tectonic", "-X", "compile", str(texfile), "--outdir", str(self.work), "--keep-logs"])
                with fitz.open(self.work / (stem + ".pdf")) as pdf:
                    target.write_text(pdf[0].get_svg_image(text_as_path=True))
                cached.write_text(digest)
            # These SVGs contain outlined TeX glyphs and literal TikZ colors.
            # Recolor only paint attributes, retaining every path, transform,
            # identifier, and transparent area. Always derive this copy from
            # the current normal SVG, including when the TeX result is cached.
            dark_target = target.with_name(stem + "-dark.svg")
            svg = etree.fromstring(target.read_bytes())
            colors = {
                "#19405b": "#9ed9ee", "#c6c6c6": "#7f96a3", "#7f807f": "#a7b8c3",
                "#000": "#e2e8ec", "#000000": "#e2e8ec", "black": "#e2e8ec",
                "rgb(0,0,0)": "#e2e8ec",
                "#fff": "#141e25", "#ffffff": "#141e25", "white": "#141e25",
            }
            if svg.get("fill") is None:
                svg.set("fill", "#e2e8ec")
            for element in svg.iter():
                for attribute in ("fill", "stroke"):
                    paint = element.get(attribute)
                    if paint is not None:
                        normalized = re.sub(r"\s+", "", paint.lower())
                        if normalized in colors:
                            element.set(attribute, colors[normalized])
                style = element.get("style")
                if style:
                    element.set("style", re.sub(
                        r"(?i)(\b(?:fill|stroke)\s*:\s*)([^;]+)",
                        lambda m: m.group(1) + colors.get(
                            re.sub(r"\s+", "", m.group(2).lower()), m.group(2)), style))
            dark_content = etree.tostring(svg, encoding="unicode")
            if not dark_target.exists() or dark_target.read_text() != dark_content:
                dark_target.write_text(dark_content)
            return r"\includegraphics{assets/figures/" + stem + ".svg}"
        return re.sub(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", render, text, flags=re.S)

    def preprocess(self, text, number, slug, solutions=False):
        text = uncomment(text)
        # The PDF's custom L columns encode widths and ragged-right typography.
        # HTML uses responsive CSS widths, so expose ordinary alignment columns.
        starts = list(re.finditer(r"\\begin\{(?:tabular|longtable)\}(?:\[[^]]*\])?\{", text))
        for match in reversed(starts):
            specification, end = brace_arg(text, match.end() - 1)
            specification = re.sub(r"[Lpmb]\{[^}]*\}", "l", specification)
            text = text[:match.end()] + specification + text[end - 1:]
        text = self.figures(text, slug)
        counters = Counter()
        def env(match):
            kind, title = match.groups()
            base = r"\begin{" + kind + "}\n"
            if kind == "solution":
                heading = title or "Solution"
            else:
                counter = "exercise" if kind == "exercise" else "theorem"
                counters[counter] += 1
                heading = ENV_NAMES[kind] + " " + str(number) + "." + str(counters[counter])
                if title:
                    heading += " (" + title + ")"
            return base + r"\textbf{" + heading + ".}\n\n"
        pattern = r"\\begin\{(" + "|".join(ENV_NAMES) + r")\}(?:\[((?:[^\[\]]|\[[^\[\]]*\])*)\])?"
        text = re.sub(pattern, env, text)
        text = re.sub(r"\\cite(?:\[([^]]*)\])?\{([^}]+)\}", self.citations, text)
        text = re.sub(r"\\(cref|Cref|eqref|ref)\{([^}]+)\}", lambda m: self.ref(*m.groups()), text)
        # A LaTeX hyperref can point into another lecture. Resolve it through
        # the same label map as numbered references, retaining the author's
        # mathematical wording as the link text.
        for match in reversed(list(re.finditer(r"\\hyperref\[([^\]]+)\]\{", text))):
            key = match.group(1)
            display, end = brace_arg(text, match.end() - 1)
            info = self.labels.get(key, {})
            if "page" not in info:
                raise ValueError(f"Missing hyperlink destination: {key}")
            link = r"\href{" + info["page"] + "#" + key + "}{" + display + "}"
            text = text[:match.start()] + link + text[end:]
        # Number actual sections using their LaTeX counters; starred headings stay unnumbered.
        if not solutions:
            def section(match):
                kind = match.group(1)
                if kind == "section":
                    counters["section"] += 1
                    counters["subsection"] = 0
                    prefix = f"{number}.{counters['section']}"
                else:
                    counters["subsection"] += 1
                    prefix = f"{number}.{counters['section']}.{counters['subsection']}"
                return "\\" + kind + "{" + prefix + " "
            text = re.sub(r"\\(section|subsection)\{", section, text)
        def equation(match):
            body = match.group(1)
            labels = re.findall(r"\\label\{([^}]+)\}", body)
            if labels and r"\tag" not in body:
                body += r"\tag{" + self.labels[labels[0]]["number"] + "}"
            return r"\[" + body + r"\]"
        text = re.sub(r"\\begin\{equation\}(.*?)\\end\{equation\}", equation, text, flags=re.S)
        return text

    def convert(self, text, number, slug, solutions=False, strip_title=True):
        text = self.preprocess(text, number, slug, solutions)
        output = run(["pandoc", "--from=latex", "--to=html5", "--mathjax", "--wrap=none"],
                     input=self.macros + "\n" + text)
        root = lh.fragment_fromstring(output, create_parent="div")
        for wrapper in root.xpath('.//*[@class="samepage"]'):
            heading = next(iter(wrapper.xpath("./h2 | ./h3")), None)
            if wrapper.get("id") and heading is not None and not heading.get("id"):
                heading.set("id", wrapper.get("id"))
            wrapper.drop_tag()
        if strip_title:
            title = next(iter(root.xpath("./h1")), None)
            if title is not None:
                title.tag = "span"
                title.set("class", "chapter-anchor")
                for child in list(title):
                    title.remove(child)
                title.text = ""
        for node in root.xpath(".//h5"):
            node.tag = "p"
            node.set("class", "paragraph-heading")
            strong = etree.Element("strong")
            strong.text = node.text
            node.text = None
            for child in list(node):
                strong.append(child)
            node.append(strong)
        for node in root.xpath(".//div"):
            if node.get("class") in ENV_NAMES:
                first = node.find("p")
                if first is not None:
                    first.set("class", "env-heading")
            if node.get("class") == "solution":
                node.tag = "details"
                heading = node.find("p")
                if heading is not None:
                    heading.tag = "summary"
                    backlinks = heading.xpath(".//a[@href]")
                    if backlinks:
                        target = backlinks[0].get("href")
                        for link in backlinks:
                            link.drop_tag()
                        backlink = etree.Element("p", {"class": "solution-backlink"})
                        etree.SubElement(backlink, "a", href=target).text = "Read the exercise statement"
                        node.insert(1, backlink)
        for node in root.xpath('.//span[contains(concat(" ",normalize-space(@class)," ")," math ")]'):
            value = node.text or ""
            labels = re.findall(r"\\label\{([^}]+)\}", value)
            for label in labels:
                anchor = etree.Element("span", id=label)
                anchor.set("class", "equation-anchor")
                node.addprevious(anchor)
            node.text = re.sub(r"\\label\{[^}]+\}", "", value)
        for table in root.xpath(".//table"):
            wrapper = etree.Element("div", {"class": "table-scroll", "tabindex": "0", "role": "region", "aria-label": "Scrollable table"})
            table.addprevious(wrapper)
            wrapper.append(table)
        for image in root.xpath(".//img"):
            caption = image.xpath("ancestor::figure/figcaption")
            image.set("alt", " ".join(caption[0].itertext()).strip() if caption else "Mathematical diagram described in the surrounding text")
            image.set("loading", "lazy")
            image_source = image.get("src", "")
            if image_source.startswith("assets/figures/") and image_source.endswith(".svg"):
                pair = etree.Element("div", {"class": "diagram"})
                pair.tail, image.tail = image.tail, None
                image.addprevious(pair)
                image.set("class", "diagram-light")
                pair.append(image)
                dark_image = etree.SubElement(pair, "img", dict(image.attrib))
                dark_image.set("src", image_source[:-4] + "-dark.svg")
                dark_image.set("class", "diagram-dark")
        if root.xpath('.//span[@class="citation"] | .//a[@data-reference]'):
            raise ValueError(f"Unresolved citation or reference in {slug}")
        # Preserve previously published heading links when an editorial change
        # gives a section a clearer title. Explicit theorem labels never change.
        for old, current in self.legacy_anchors.get(slug + ".html", {}).items():
            if root.xpath('.//*[@id=$key]', key=old):
                continue
            targets = root.xpath('.//*[@id=$key]', key=current)
            if len(targets) != 1:
                raise ValueError(f"Missing destination for historical anchor {slug}#{old}: {current}")
            targets[0].addprevious(etree.Element("span", id=old, **{"class": "equation-anchor", "aria-hidden": "true"}))
        # On-page navigation uses the same visible headings as the document.
        headings = root.xpath(".//h2")
        if headings and not solutions:
            nav = etree.Element("nav", {"class": "toc", "aria-label": "On this page"})
            title = etree.SubElement(nav, "p")
            etree.SubElement(title, "strong").text = "In this lecture" if isinstance(number, int) and number > 0 else "On this page"
            listing = etree.SubElement(nav, "ol")
            for heading in headings:
                li = etree.SubElement(listing, "li")
                link = etree.SubElement(li, "a", href="#" + heading.get("id"))
                link.text = " ".join(heading.itertext()).strip()
            root.insert(1 if len(root) and root[0].get("class") == "chapter-anchor" else 0, nav)
        return "".join(lh.tostring(child, encoding="unicode") for child in root)

    def sidebar(self, current):
        out = ['<nav aria-label="Course contents"><a class="nav-overview" href="index.html">Course overview</a>']
        groups = []
        for c in self.chapters:
            if not groups or groups[-1][0] != c["part"]:
                groups.append((c["part"], []))
            groups[-1][1].append(c)
        romans = ["I", "II", "III", "IV", "V", "VI"]
        for i, (part, chapters) in enumerate(groups):
            out.append(f'<section class="nav-group"><h2>Part {romans[i]} · {html.escape(part)}</h2><ol>')
            for c in chapters:
                active = ' class="current" aria-current="page"' if current == c["url"] else ""
                out.append(f'<li><a href="{c["url"]}"{active}><span class="nav-number">{c["number"]:02}</span><span>{html.escape(c["title"])}</span></a></li>')
            out.append("</ol></section>")
        out.append('<section class="nav-group"><h2>Reference and teaching</h2><ol>')
        for url, name in [("about.html", "How to use the notes"), ("definitions.html", "Definitions"), ("notation.html", "Notation"), ("solutions.html", "Exercise solutions"), ("teaching.html", "Teaching guide"), ("references.html", "Bibliography")]:
            active = ' class="current" aria-current="page"' if current == url else ""
            out.append(f'<li><a href="{url}"{active}>{name}</a></li>')
        out.append("</ol></section></nav>")
        return "\n".join(out)

    def write_page(self, url, title, content, kind="reference", prev_next=""):
        template = (ROOT / "site_src/template.html").read_text()
        math_config = '<script>window.MathJax={tex:{inlineMath:[["\\\\(","\\\\)"]],displayMath:[["\\\\[","\\\\]"]],tags:"none"},svg:{fontCache:"local"},options:{enableMenu:false}};</script>'
        values = {"PAGE_TITLE": html.escape(title), "META_DESCRIPTION": html.escape(f"{title}. Undergraduate lecture notes on arithmetic tensor geometry, with examples, proofs and exercises."),
            "SIDEBAR": self.sidebar(url), "CONTENT": content, "PREV_NEXT": prev_next,
            "PAGE_KIND": kind, "MATH_CONFIG": math_config,
            "MATH_SCRIPT": '<script src="assets/mathjax/tex-svg.js" defer></script>',
            "UPDATED_DATE": DATE, "REPO_URL": REPO}
        for key, value in values.items():
            template = template.replace("{{" + key + "}}", value)
        template = template.replace("</head>", f'  <link rel="canonical" href="{BASE_URL}{url}">\n</head>', 1)
        if not prev_next:
            template = re.sub(r'<nav class="page-navigation"[^>]*>\s*</nav>', "", template)
        if re.search(r"\{\{[A-Z_]+\}\}", template):
            raise ValueError(f"Unfilled template in {url}")
        template = re.sub(r"[ \t]+\n", "\n", template)
        (self.output / url).write_text(template)
        self.pages.append(url)
        fragment = lh.fragment_fromstring(content, create_parent="div")
        for node in fragment.xpath('.//nav[@class="toc"]'):
            node.drop_tree()
        searchable = re.sub(r"\s+", " ", fragment.text_content()).strip()
        self.search.append({"title": title, "url": url, "text": searchable})

    def navigation(self, index):
        links = []
        for offset, klass, label in [(-1, "prev", "← Previous lecture"), (1, "next", "Next lecture →")]:
            n = index + offset
            if 0 <= n < len(self.chapters):
                chapter = self.chapters[n]
                links.append(f'<a class="nav-card {klass}" rel="{klass}" href="{chapter["url"]}"><span class="nav-label">{label}</span><strong>{chapter["number"]}. {html.escape(chapter["title"])}</strong></a>')
        return "\n".join(links)

    def bibliography(self):
        items = re.split(r"\\bibitem\{([^}]+)\}", self.bib)[1:]
        output = ['<p>The repository links refer to the source version checked on 16 December 2026. Specific passages are linked beside the statements in the lectures; the entries below link to the complete papers and their LaTeX sources.</p>', '<ol class="bibliography">']
        for key, item in zip(items[::2], items[1::2]):
            item = item.replace(r"\end{thebibliography}", "")
            body = self.convert(item, 0, "bib-" + key, strip_title=False)
            output.append(f'<li id="bib-{key}">{body}</li>')
        output.append("</ol>")
        self.write_page("references.html", "Bibliography", "\n".join(output))

    def definition_index(self):
        output = ['<p>Each link opens the numbered definition in its lecture. Later uses of a term also link back to the relevant definition. The <a href="notation.html">notation reference</a> collects the symbols used throughout the course.</p>']
        current = None
        for entry in self.definitions:
            if entry["chapter"] != current:
                if current is not None:
                    output.append("</ul></section>")
                current = entry["chapter"]
                output.append(f'<section><h2>Lecture {current}. {html.escape(entry["chapter_title"])}</h2><ul>')
            output.append(f'<li><a href="{entry["url"]}#{entry["key"]}">Definition {entry["number"]}. {html.escape(entry["name"])}</a></li>')
        if current is not None:
            output.append("</ul></section>")
        self.write_page("definitions.html", "Definitions", "\n".join(output))
        for entry in self.definitions:
            title = f'Definition {entry["number"]}. {entry["name"]}'
            self.search.append({"title": title, "url": entry["url"] + "#" + entry["key"],
                "text": f'{title}. Lecture {entry["chapter"]}: {entry["chapter_title"]}.'})

    def home(self):
        part_count = len({c["part"] for c in self.chapters})
        exercise_count = sum(c["path"].read_text().count(r"\begin{exercise}") for c in self.chapters)
        out = ['<div class="intro"><p class="lead">Tensor invariants, local norms, and the product formula in number theory.</p>',
            '<p>A course for students who know linear algebra, tensor products, and introductory commutative algebra. Part I develops arithmetic tensor geometry, constructs its functionals, and explores connections with cluster pictures. Part II applies these tools to number-theory problems. Heights, local absolute values, Witt coordinates, and the comparison theorems are introduced as they are needed.</p></div>',
            f'<div class="course-facts"><span><strong>{len(self.chapters)}</strong> lectures</span><span><strong>{exercise_count}</strong> exercises with solutions</span><span><strong>{part_count}</strong> parts</span></div>',
            '<div class="hero-actions"><a class="button primary" href="arithmetic-size.html">Start with Lecture 1 <span aria-hidden="true">→</span></a><a class="button secondary" href="witt-and-jets.html">Start the applications</a></div>',
            '<section class="callout"><h2>A concrete starting point</h2><p>If a nonzero integer is divisible by both 32 and 27, it is divisible by 864. It cannot also have absolute value smaller than 864. The notes begin with this familiar conflict between divisibility and size, then explain why matrices and tensors let us organize more complicated versions of it.</p></section>',
            '<h2 id="lectures">The course, in order</h2>',
            '<p>First learn the ATG language and how the functionals are constructed in Lectures 1–12. Then study their number-theory applications in Lectures 13–20.</p>']
        part = None
        part_number = 0
        for c in self.chapters:
            if c["part"] != part:
                if part is not None:
                    out.append("</ol></section>")
                part = c["part"]
                part_number += 1
                roman = ["I", "II", "III", "IV", "V", "VI"][part_number - 1]
                out.append(f'<section class="lecture-group"><h3>Part {roman} · {html.escape(part)}</h3><ol start="{c["number"]}">')
            out.append(f'<li><a href="{c["url"]}">{html.escape(c["title"])}</a></li>')
        out.append("</ol></section>")
        out.extend(['<h2 id="routes">Reading routes within the two parts</h2><div class="route-grid">',
            '<section class="route-card"><h3>The ATG language</h3><p>Lectures 1–5 build the arithmetic and tensor language from examples, through geometric and local comparison functionals.</p><a href="arithmetic-size.html">Begin with arithmetic size →</a></section>',
            '<section class="route-card"><h3>Constructing the functionals</h3><p>Lecture 6 gives the roadmap. Lectures 7–11 develop spectral assignments, geometric and arithmetic constructions, local functionals, and simultaneous selection.</p><a href="constructing-functionals.html">Begin the construction sequence →</a></section>',
            '<section class="route-card"><h3>Cluster connections</h3><p>Lecture 12 completes Part I with Plücker relations, tensor diagrams, valuated matroids, and p-adic root clusters.</p><a href="clusters-and-tensors.html">Explore the connections →</a></section>',
            '<section class="route-card"><h3>Diophantine equations</h3><p>In Part II, Lectures 13–15 develop the arithmetic preparation and abc argument. Lecture 18 treats Mordell, and Lecture 20 brings together further consequences.</p><a href="witt-and-jets.html">Begin the arithmetic applications →</a></section>',
            '<section class="route-card"><h3>Prime counts and ERH</h3><p>With the ATG framework from Part I in place, Lectures 16–17 explain the analytic input, coefficient tensors, and competing estimates.</p><a href="prime-counting.html">From zeros to prime counts →</a></section>',
            '<section class="route-card"><h3>Transcendence</h3><p>Lecture 19 applies the comparison framework developed in Part I to the cited Schanuel argument.</p><a href="schanuel.html">The Schanuel application →</a></section></div>'])
        out.extend(['<h2 id="downloads">Download and teach</h2><div class="download-grid">',
            '<a class="download-card" href="downloads/ATG_Student_Notes.pdf"><strong>Student notes</strong><span>All lectures and exercises · PDF</span></a>',
            '<a class="download-card" href="downloads/ATG_Lecture_Notes.pdf"><strong>Complete notes</strong><span>Teaching guide and full solutions · PDF</span></a>',
            '<a class="download-card" href="downloads/ATG_Lecture_Notes_Source.zip"><strong>LaTeX sources</strong><span>Editable sources for both editions · ZIP</span></a></div>',
            '<p>The HTML lectures and both PDFs use the same source files. Use the <a href="definitions.html">definition index</a> to revisit a mathematical term. The <a href="teaching.html">teaching guide</a> suggests board work and course lengths; the <a href="solutions.html">solutions</a> are available separately so students can try the exercises first.</p>',
            '<section class="callout"><h2>What is proved here?</h2><p>Elementary arguments are proved in full. Deeper results are labelled <strong>Imported theorem</strong>, with hypotheses and source references. The notes explain deductions from the cited research theorems; they do not independently verify every preprint proof or the associated Lean code. Worked examples and proposed connections are identified explicitly.</p><p><a href="about.html">Read the scope and teaching schedule</a> · <a href="references.html">Consult the bibliography</a></p></section>'])
        self.write_page("index.html", "Arithmetic Tensor Geometry", "\n".join(out), "overview")

    def write_redirects(self):
        """Keep previously shared numbered URLs attached to their original topics."""
        canonical_pages = set(self.pages)
        for old, target in self.redirects.items():
            if not re.fullmatch(r"(?:lecture|solutions)-\d{2}\.html", old):
                raise ValueError(f"Invalid legacy URL: {old}")
            if old in canonical_pages or target not in canonical_pages:
                raise ValueError(f"Invalid legacy redirect: {old} -> {target}")
            # The destination is a fixed local page from the manifest. Retain
            # fragments so links to an exercise, theorem, or section still work.
            page = f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex">
  <title>Updated course address · Arithmetic Tensor Geometry</title>
  <link rel="canonical" href="{BASE_URL}{target}">
  <script>window.location.replace({json.dumps(target)} + window.location.search + window.location.hash);</script>
</head>
<body>
  <h1>This course page has a new address</h1>
  <p>The lectures now begin with arithmetic tensor geometry and continue with its applications to number theory.</p>
  <p><a href="{target}">Continue to the same topic in the reorganized course.</a></p>
</body>
</html>
'''
            (self.output / old).write_text(page)

    def assets(self):
        shutil.copytree(ROOT / "site_src/assets", self.output / "assets", dirs_exist_ok=True)
        vendor = self.output / "assets/mathjax"
        vendor.mkdir(parents=True, exist_ok=True)
        cache = ROOT / "tmp/site_vendor"
        cache.mkdir(parents=True, exist_ok=True)
        for source, target in [("es5/tex-svg.js", "tex-svg.js"), ("LICENSE", "MathJax-LICENSE.txt")]:
            cached = cache / target
            if not cached.exists():
                url = "https://cdn.jsdelivr.net/npm/mathjax@3.2.2/" + source
                with urllib.request.urlopen(url, timeout=45) as response:
                    cached.write_bytes(response.read())
            shutil.copy2(cached, vendor / target)
        downloads = self.output / "downloads"
        downloads.mkdir(exist_ok=True)
        for name in ["ATG_Lecture_Notes.pdf", "ATG_Student_Notes.pdf"]:
            shutil.copy2(ROOT / "output/pdf" / name, downloads / name)
        shutil.copy2(ROOT / "output/ATG_Lecture_Notes_Source.zip", downloads / "ATG_Lecture_Notes_Source.zip")

    def build(self):
        self.assets()
        self.home()
        for i, c in enumerate(self.chapters):
            content = self.convert(c["path"].read_text(), c["number"], c["url"][:-5])
            content += f'<p class="lecture-tools"><a href="{c["solutions"]}">Solutions to Lecture {c["number"]}</a> · <a href="downloads/ATG_Student_Notes.pdf">Student PDF</a></p>'
            self.write_page(c["url"], f'Lecture {c["number"]}. {c["title"]}', content, "lecture", self.navigation(i))
            source = (ROOT / "solutions" / c["path"].name).read_text()
            heading = re.search(r"\\section\{", source)
            if heading:
                _, end = brace_arg(source, heading.end() - 1)
                source = source[:heading.start()] + source[end:]
            content = f'<p>Try the <a href="{c["url"]}">exercises in Lecture {c["number"]}</a> before opening a solution.</p>'
            content += self.convert(source, c["number"], c["solutions"][:-5], solutions=True)
            self.write_page(c["solutions"], f'Solutions to Lecture {c["number"]}', content, "solutions")
            print(f'Built lecture {c["number"]}: {c["title"]}', flush=True)
        for name, url, title, number in [("notation.tex", "notation.html", "Notation reference", "A"),
                ("teaching_guide.tex", "teaching.html", "Teaching guide and proof dependencies", "B")]:
            content = self.convert((ROOT / name).read_text(), number, url[:-5])
            self.write_page(url, title, content)
        front = (ROOT / "frontmatter.tex").read_text()
        front = front[front.index(r"\chapter*{How to use these notes}"):]
        front = re.sub(r"\\(?:addcontentsline|markboth)\{[^}]*\}\{[^}]*\}(?:\{[^}]*\})?", "", front)
        front = front.replace(r"\tableofcontents", "")
        self.write_page("about.html", "How to use these notes", self.convert(front, "", "about"))
        solution_index = '<span id="app:solutions"></span><p>Solutions are grouped by lecture. Each solution is folded closed until you choose to open it.</p><ol>'
        solution_index += "".join(f'<li><a href="{c["solutions"]}">{html.escape(c["title"])}</a></li>' for c in self.chapters)
        self.write_page("solutions.html", "Exercise solutions", solution_index + "</ol>")
        self.definition_index()
        self.bibliography()
        self.write_redirects()
        (self.output / "search-index.json").write_text(json.dumps(self.search, ensure_ascii=False, separators=(",", ":")))
        sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        sitemap += "\n".join(f"<url><loc>{BASE_URL}{page}</loc></url>" for page in self.pages) + "\n</urlset>\n"
        (self.output / "sitemap.xml").write_text(sitemap)
        self.validate()

    def validate(self):
        ids = {}
        errors = []
        all_pages = self.pages + list(self.redirects)
        for page in all_pages:
            doc = lh.fromstring((self.output / page).read_text())
            found = doc.xpath("//@id")
            duplicates = [key for key, count in Counter(found).items() if count > 1]
            if duplicates:
                errors.append(f"{page}: duplicate IDs {duplicates}")
            ids[page] = set(found)
            if len(doc.xpath("//h1")) != 1:
                errors.append(f"{page}: expected a single page title")
            if doc.xpath('.//div[@class="tabular" or @class="longtable"]'):
                errors.append(f"{page}: a LaTeX table was not converted")
        from urllib.parse import urlsplit, unquote
        for page in all_pages:
            doc = lh.fromstring((self.output / page).read_text())
            for value in doc.xpath("//@href | //@src"):
                parsed = urlsplit(value)
                if parsed.scheme or parsed.netloc:
                    continue
                target = unquote(parsed.path) or page
                if not (self.output / target).is_file():
                    errors.append(f"{page}: missing file {value}")
                elif parsed.fragment and target in ids and unquote(parsed.fragment) not in ids[target]:
                    errors.append(f"{page}: missing anchor {value}")
        # Ensure the site preserves all exercise statements and all full solutions.
        exercises = sum((ROOT / "chapters" / c["path"].name).read_text().count(r"\begin{exercise}") for c in self.chapters)
        rendered_exercises = sum(len(lh.fromstring((self.output / c["url"]).read_text()).xpath('.//div[@class="exercise"]')) for c in self.chapters)
        rendered_solutions = sum(len(lh.fromstring((self.output / c["solutions"]).read_text()).xpath('.//details[@class="solution"]')) for c in self.chapters)
        if exercises != rendered_exercises or exercises != rendered_solutions:
            errors.append(f"Exercise mismatch: sources {exercises}; statements {rendered_exercises}; solutions {rendered_solutions}")
        rendered_definitions = 0
        definition_references = 0
        source_passages = 0
        definition_keys = {entry["key"] for entry in self.definitions}
        for chapter in self.chapters:
            doc = lh.fromstring((self.output / chapter["url"]).read_text())
            rendered_definitions += len(doc.xpath('.//div[@class="definition"]'))
            for href in doc.xpath('//article//a/@href'):
                parsed = urlsplit(href)
                if not parsed.scheme and unquote(parsed.fragment) in definition_keys:
                    definition_references += 1
                if parsed.netloc == "github.com" and parsed.path.startswith("/openai/math/blob/") and re.fullmatch(r"L\d+(?:-L\d+)?", parsed.fragment):
                    source_passages += 1
        if rendered_definitions != len(self.definitions):
            errors.append(f"Definition mismatch: sources {len(self.definitions)}; rendered {rendered_definitions}")
        index = lh.fromstring((self.output / "definitions.html").read_text())
        indexed = index.xpath('//article//li/a/@href')
        expected_index = [entry["url"] + "#" + entry["key"] for entry in self.definitions]
        if indexed != expected_index:
            errors.append("Definition index does not match the numbered definitions")
        for entry in self.search:
            parsed = urlsplit(entry["url"])
            if parsed.path not in ids or (parsed.fragment and unquote(parsed.fragment) not in ids[parsed.path]):
                errors.append(f'Invalid search destination: {entry["url"]}')
        report = {"pages": len(self.pages), "lectures": len(self.chapters), "exercises": rendered_exercises,
                  "solutions": rendered_solutions, "definitions": rendered_definitions,
                  "definition_references": definition_references, "source_passage_links": source_passages,
                  "redirects": len(self.redirects), "errors": errors}
        (self.work / "validation.json").write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps(report, indent=2))
        if errors:
            raise SystemExit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "site")
    args = parser.parse_args()
    Builder(args.output.resolve()).build()
