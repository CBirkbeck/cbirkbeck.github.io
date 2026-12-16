# Arithmetic Tensor Geometry — undergraduate lecture notes

Teaching edition: 16 December 2026. Prepared for Chris Birkbeck's proposed undergraduate course.

This revision adds Lecture 20 on cluster connections and tensor pictures, following the five detailed construction lectures. The course now has twenty lectures. They work through algebraic spectral points, compactness and finite feasibility, compatible Euclidean geometry, arithmetic robustness, local regularization, and simultaneous selection. The original fourteen lecture numbers are retained, including the construction roadmap in Lecture 13 and the Schanuel application in Lecture 14. The earlier accessibility improvements and all application chapters remain in place.

## Deliverables

- **ATG_Lecture_Notes.pdf**: the complete edition, including a teaching guide and full exercise solutions.
- **ATG_Student_Notes.pdf**: the same twenty lectures, exercises, notation reference, and bibliography, without the teaching guide or solutions.
- This source archive contains the editable LaTeX for both editions. It does not bundle the original research papers.

The audience is assumed to know linear algebra, tensor products, and introductory commutative algebra. Local absolute values, coefficient heights, Witt vectors, curve heights, and the necessary analytic terminology are introduced in the notes. Deeper research results and classical background outside these prerequisites are explicitly labelled **Imported theorem**.

There are 118 exercises with complete solutions in the teaching edition. Lectures 15–19 contribute 30 construction exercises; Lecture 20 adds six on Plücker relations, tensor pairings, determinant valuations, and root clusters.

## Build

From the directory containing this README:

```bash
mkdir -p output/pdf
tectonic -X compile ATG_Lecture_Notes.tex --outdir output/pdf
tectonic -X compile ATG_Student_Notes.tex --outdir output/pdf
```

Tectonic resolves cross-references automatically and may download standard TeX packages on its first run. A full modern TeX Live installation also works: run `pdflatex ATG_Lecture_Notes.tex` and `pdflatex ATG_Student_Notes.tex` enough times to settle the contents and references. No shell escape, external images, bibliography processor, or custom font installation is required. The diagrams are drawn with TikZ.

For Overleaf, upload the source archive and choose either `ATG_Lecture_Notes.tex` or `ATG_Student_Notes.tex` as the main document.

## Source organization

- `ATG_Lecture_Notes.tex`: main complete-edition document and chapter order.
- `ATG_Student_Notes.tex`: defines the student-edition switch and inputs the same main document.
- `preamble.tex`: notation, theorem environments, typography, and packages.
- `frontmatter.tex`: title, concrete starting question, scope, teaching schedule, and contents.
- `chapters/`: the twenty lectures.
- `solutions/`: full solutions, in lecture order.
- `notation.tex`: notation and reference appendix, included in both editions.
- `teaching_guide.tex`: teaching suggestions and proof dependencies, included in the complete edition.
- `bibliography.tex`: research and classical references with links.
- `SOURCE_MANIFEST.json`: URLs and hashes of the retrieved research-source text used for this edition.

The `ch07_`, `ch08_`, and `ch11_` filename prefixes are simply filenames; the main document determines their lecture numbers. Cross-references use labels, so later insertions do not require manual renumbering.

## Course outline

1. Arithmetic size and the product formula.
2. Matrices, tensors, separate linear maps, and labelled matrix families.
3. Geometric functionals, placement, and the distinction between direct sums and stacks.
4. Arithmetic stability with a divisible error and a small ordinary error.
5. Local norms, Smith normal form, and the adelic tensor comparison.
6. Witt vectors, carries, and arithmetic jets.
7. The arithmetic behind abc and the integral Taylor probes.
8. The finite obstruction, common polynomial certificates, and the selected-position tensor argument.
9. Zeta functions, prime counts, and auxiliary determinants.
10. The ERH argument: Dwork multiplicity, independent digits, and the two incompatible bounds.
11. Mordell from Vojta and from number-field abc through Belyi's theorem.
12. Generalized Fermat consequences, the relation to Beal, and a synthesis of the method.
13. Construction of the functionals: asymptotic spectra, compatible geometry, arithmetic amplification, local regularization, and simultaneous selection.
14. Schanuel's conjecture: algebraic independence, field differentials, exponential periods, and the arithmetic bound on vanishing orders.
15. Building spectral points: semiring operations, flattening constructions, compactness, and finite feasibility.
16. Building compatible Euclidean geometry: wire distances, interpolation, flats, and Gaussian finite constructions.
17. Making comparison arithmetic: two error estimates, bounded blocks, minimality, amplification, and field trace.
18. Building local functionals: decomposition costs, tensor-power regularization, and additive supporting functionals.
19. Choosing all places together: convex separation, probability distributions, shared labels, and the sharp direct-sum rule.
20. Cluster connections and tensor pictures: Plücker exchange, a square-tensor calculation, valuated matroids, and p-adic root clusters.

Lecture 13 can be read immediately after Lecture 5. For the detailed construction, then read Lectures 15–19 in order. A route focused on transcendence is Lectures 1–5 and 13–14; it does not require the detailed abc construction. The new construction sequence is designed for roughly 10–15 hours of teaching or a separate reading seminar.

## Mathematical conventions and scope

All logarithms are natural. The global structural functional is written Phi, while ordinary height is written h. Matrix entries retain their ordinary arithmetic norms; the geometric functional is a different measurement. Euclidean placement points are not arithmetic places.

The notes contain complete proofs of elementary results and complete deductions from the stated imported inputs. They do not claim an independent verification of every research theorem in the December 2026 preprints or of the associated Lean formalizations. Exact theorem and section references identify the research dependencies. Classical Mordell finiteness is attributed to Faltings, and the Belyi route to Elkies.

The construction sequence distinguishes the classical asymptotic-spectrum framework, the compatible Euclidean geometry in the November preprint, and the December arithmetic stability and adelic comparison. It proves the elementary constructions and explains precisely where deeper research inputs remain. In particular, compactness combines feasible finite requirements; it does not prove their feasibility. A pointwise envelope need not be additive, and local choices made separately for each tensor need not give a simultaneous global system. The Schanuel chapter distinguishes algebraic field differentials from analytic differentiation and states precisely which period estimates are imported.

The statement called GRH is carefully scoped: the main new argument treated here is ERH for Dedekind zeta functions, with the consequences for Dirichlet and finite-order Hecke characters explained. The notes do not identify this with every possible automorphic version of GRH, or with Artin holomorphy.

The manuscript and exercise solutions were checked for consistency, references, and the stated proof boundaries; both editions were typeset and visually reviewed before delivery. This editorial review should not be read as a new certification of the imported research proofs.

## Online edition

Read the complete course at https://cbirkbeck.github.io/atg/. The website provides searchable HTML lectures, linked references, separate expandable solutions, and downloads of both PDFs and this source archive. The site and its build scripts are maintained in https://github.com/CBirkbeck/cbirkbeck.github.io. Lecture 20 separates the explicit determinant and valuated-matroid connection from proposed links with general cluster mutation.
