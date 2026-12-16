# Course authoring conventions

Audience: final-year undergraduates who know tensor products, linear algebra, and introductory commutative algebra. Explain all p-adic norms, heights, Witt vectors, curves, and analytic number theory that you use. Their familiarity with the statements of famous conjectures is not familiarity with their proofs or background machinery.

Write substantial, connected teaching prose, complete elementary proofs, worked numerical examples, and 4--6 exercises per lecture. Mark deep research results as `deepinput` and cite exact sections/theorems. Mark illustrative arguments as `example` or explicit heuristic; never present a model as the actual proof. Do not imply these notes independently verify the full preprints or Lean code. All important hypotheses, limits, and exceptional sets must remain visible.

Output each assigned lecture as `chapters/NN_title.tex` beginning with `\chapter{...}\label{chap:...}`. Output matching solutions as `solutions/NN_title.tex`, beginning with `\section{...}` and using `\begin{solution}[Exercise~\ref{ex:...}]...\end{solution}`. Main document supplies the preamble. Include no `\documentclass`, `\begin{document}`, bibliography, or package loading. Do not edit another agent's files.

Available standard packages: amsmath, amssymb, amsthm, mathtools, tikz, graphicx, booktabs, longtable, array, enumitem, hyperref, cleveref, microtype, xcolor.

Available macros: `\Q,\Z,\R,\C,\F,\N,\OO,\PP,\eps,\rad,\rank,\Mat,\diag,\ord,\Spec,\Gal,\Hom,\Span,\id,\Tr,\GL,\SL,\Sym,\Tor,\coker,\im`. Use standard commands otherwise. Write `\operatorname{...}` for additional operators. Use `\lVert...\rVert`, not unprovided norm macros.

Available numbered environments (shared theorem counter within chapter): theorem, proposition, lemma, corollary, deepinput, definition, example, remark. Exercises have their own chapter-based counter. Solutions are unnumbered with optional headings. `proof` is standard amsthm.

Use ASCII text with LaTeX escapes for accents. Use natural logarithms everywhere in the notes; explain that the original ATG paper often uses binary logarithms. Never silently switch bases. Distinguish the global structural functional Phi from ordinary height h; local arithmetic functionals P_v may involve distributions, not a canonical choice. Distinguish auxiliary primes from primes dividing integers.

Bibliography keys: atg, adelic, abc, erh, vojta, beal, absolute, simultaneous, Elkies, Faltings, Belyi, Northcott, BombieriGubler, Dwork, ArtinHasse, Strassen. Cite source theorem/section numbers or descriptive section headings when numbering is uncertain.

Each lecture should include an opening paragraph saying what it accomplishes, complete definitions before use, worked examples, and a closing sources/proof-boundary paragraph before exercises. Avoid 'register', 'wire', 'information', 'pressure', or 'momentum' without an ordinary algebraic translation. Exact examples are preferable to analogies. No unproved claim that arbitrary tensor rank is multiplicative; no claim the geometric invariant is a usual degree, Smith length, or Shannon entropy.

Put each newly introduced mathematical object in a named, numbered `definition` environment. State its domain, the fixed data, nonzero or finiteness assumptions, and any dependence on bases or auxiliary choices. Give a short example immediately after the definition when it helps. A display followed by 'this is a definition' is not a substitute for the environment. Use established mathematical vocabulary: a finite family of coefficients, a tensor factor, a linear map, a chosen index, a system of inequalities. Source-specific terms may be quoted once with their algebraic meaning; do not use them as unexplained replacements for the objects. Prefer explicit equations and quantifiers to language about information, scores, packages, decoders, or mechanisms. Preserve standard technical terms when they have been defined precisely.

Target around 2,000--3,000 words per lecture when substantive, with 4--6 fully solved exercises. These are lecture notes, not a short outline. Source files are in the parent directory. Output should be ready for a mathematical and pedagogical review.
