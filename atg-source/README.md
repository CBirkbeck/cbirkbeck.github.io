# Arithmetic Tensor Geometry — undergraduate lecture notes

Teaching edition: 16 December 2026. Prepared for Chris Birkbeck's proposed undergraduate course.

The course has twenty lectures in two parts. **Part I, Lectures 1–12, develops arithmetic tensor geometry:** its objects, comparison statements, construction of the functionals, and connections with cluster identities and pictures. **Part II, Lectures 13–20, applies the theory to number theory:** Witt coordinates and jets supply arithmetic preparation, followed by abc, ERH, Mordell, Schanuel, and further consequences. The detailed construction now comes before the application arguments. Lecture numbers, exercises, solutions, and reading routes follow this order.

## Deliverables

- **ATG_Lecture_Notes.pdf**: the complete edition, including a teaching guide and full exercise solutions.
- **ATG_Student_Notes.pdf**: the same twenty lectures, exercises, notation reference, and bibliography, without the teaching guide or solutions.
- This source archive contains the editable LaTeX for both editions. It does not bundle the original research papers.

The audience is assumed to know linear algebra, tensor products, and introductory commutative algebra. Local absolute values, coefficient heights, Witt vectors, curve heights, and the necessary analytic terminology are introduced in the notes. Deeper research results and classical background outside these prerequisites are explicitly labelled **Imported theorem**.

New mathematical objects are introduced in named, numbered Definition environments, with hypotheses and notation stated before use. Coefficient families and their norms are defined in Lecture 1; coordinate-dependent quantities are distinguished from invariant tensor functionals.

There are 118 exercises with complete solutions in the teaching edition. Lectures 7–11 contain 30 construction exercises; Lecture 12 contains six on Plücker relations, tensor pairings, determinant valuations, and root clusters.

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
- `SOURCE_REVIEW.md`: the scope of the source checks, mathematical qualifications, and representative source passages.

The numbered chapter and solution filenames follow the lecture order. The main document determines the actual typeset numbers. Existing label identifiers are retained so that references continue to identify the same mathematical statements when lecture numbers change.

## Course outline

### Part I — Arithmetic tensor geometry

1. Arithmetic size and the product formula.
2. Matrices, tensors, separate linear maps, and labelled matrix families.
3. Geometric functionals, placement, and the distinction between direct sums and stacks.
4. Arithmetic stability with a divisible error and a small ordinary error.
5. Local norms, Smith normal form, and the adelic tensor comparison.
6. Construction roadmap: asymptotic spectra, compatible geometry, arithmetic amplification, local regularization, and simultaneous selection.
7. Building spectral points: semiring operations, flattening constructions, compactness, and finite feasibility.
8. Building compatible Euclidean geometry: distances defined by identity tensors, interpolation, flats, and Gaussian finite constructions.
9. Making comparison arithmetic: two error estimates, bounded blocks, minimality, amplification, and field trace.
10. Building local functionals: decomposition costs, tensor-power regularization, and additive supporting functionals.
11. Choosing all places together: convex separation, probability distributions, shared labels, and the sharp direct-sum rule.
12. Cluster connections and tensor pictures: Plücker exchange, a square-tensor calculation, valuated matroids, and p-adic root clusters.

### Part II — Applications to number theory

13. Witt vectors, carries, and arithmetic jets.
14. The arithmetic behind abc and the integral Taylor matrices.
15. The finite obstruction, simultaneous polynomial identities, and the tensor argument with a distinguished index.
16. Zeta functions, prime counts, and auxiliary determinants.
17. The ERH argument: Dwork multiplicity, independent digits, and the two incompatible bounds.
18. Mordell from Vojta and from number-field abc through Belyi's theorem.
19. Schanuel's conjecture: algebraic independence, field differentials, exponential periods, and the arithmetic bound on vanishing orders.
20. Generalized Fermat consequences, the relation to Beal, and a synthesis of the method.

The recommended route is the printed order, with all of Part I before Part II. Part I can also stand alone as a foundations seminar. The construction roadmap in Lecture 6 prepares for the detailed sequence in Lectures 7–11, which is designed for roughly 10–15 hours of teaching. Lecture 12 then develops the cluster connections.

After Part I, a Diophantine route follows Lectures 13–15 and 18; a zeta-function route follows the preparation in 13 and then 16–17; and a transcendence route proceeds to 19 without needing the detailed abc construction. A shorter course can use Lectures 1–6 and selected arguments from 7–12 before starting the applications, importing the construction results not proved in class. The full twenty-lecture course should allow roughly 34–46 contact hours plus problem classes.

## Mathematical conventions and scope

All logarithms are natural. The global structural functional is written $\Phi$, while ordinary height is written $h$. Matrix entries retain their ordinary arithmetic norms; the structural invariant is defined by separate axioms. Euclidean placement points are not arithmetic places.

The notes contain complete proofs of elementary results and complete deductions from the stated imported inputs. They do not claim an independent verification of every research theorem in the December 2026 preprints or of the associated Lean formalizations. Exact theorem and section references identify the research dependencies. Classical Mordell finiteness is attributed to Faltings, and the Belyi route to Elkies.

The construction sequence distinguishes the classical asymptotic-spectrum framework, the compatible Euclidean geometry in the November preprint, and the December arithmetic stability and adelic comparison. It proves the elementary constructions and explains precisely where deeper research inputs remain. In particular, compactness combines feasible finite requirements; it does not prove their feasibility. A pointwise envelope need not be additive, and local choices made separately for each tensor need not give a simultaneous global system. The Schanuel chapter distinguishes algebraic field differentials from analytic differentiation and states precisely which period estimates are imported.

The statement called GRH is carefully scoped: the main new argument treated here is ERH for Dedekind zeta functions, with the consequences for Dirichlet and finite-order Hecke characters explained. The notes do not identify this with every possible automorphic version of GRH, or with Artin holomorphy.

The manuscript and exercise solutions were checked for consistency, references, and the stated proof boundaries; both editions were typeset and visually reviewed before delivery. This editorial review should not be read as a new certification of the imported research proofs.

## Online edition

Read the complete course at https://cbirkbeck.github.io/atg/. The website provides searchable HTML lectures, a [definition index](https://cbirkbeck.github.io/atg/definitions.html), links from later uses back to definitions, and direct links to source passages. Definitions also have individual search results. Separate expandable solutions and downloads of both PDFs and this source archive are included. The site and its build scripts are maintained in https://github.com/CBirkbeck/cbirkbeck.github.io. Lecture 12 separates the explicit determinant and valuated-matroid connection from proposed links with general cluster mutation.
