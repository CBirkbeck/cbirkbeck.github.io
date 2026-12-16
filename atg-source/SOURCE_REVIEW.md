# Source and exposition review

Teaching edition checked on **16 December 2026**.

## Sources and scope

The OpenAI preprints were checked at repository revision
[`d8a83e95f2784780115951f4e26343f0de305676`](https://github.com/openai/math/tree/d8a83e95f2784780115951f4e26343f0de305676).
`SOURCE_MANIFEST.json` records the source paths, Git blob identifiers, and
SHA-256 hashes of the retrieved files. The bibliography provides separate
links to the PDFs and their LaTeX sources. Links beside the statements in the
lectures lead to the relevant passages at this fixed revision.

This review concerns the exposition in the notes: definitions, hypotheses,
normalizations, quoted comparison statements, and the deductions made from
them. The comparison theorems and other substantial research inputs remain
labelled **Imported theorem**. The review does not claim an independent
verification of every proof in the preprints or of the associated Lean code.

## Definitions and notation

Definitions are now named, numbered, and labelled before they are used.
Subsequent references link back to those labels in the website and both PDF
editions. The website's definition index is generated from the same LaTeX
environments and compiled reference numbers.

The following distinctions are made explicitly throughout the course.

- A **coefficient family** is a finite indexed family of scalars. Polynomial
  coefficients use monomials as indices; tensor coefficients use specified
  bases in every factor. Coefficient norms and heights depend on these bases.
- A **tensor restriction** applies a tensor product of linear maps, one at
  each specified factor or group of coincident factors. This is different from
  an arbitrary linear map on the whole tensor product.
- A **placement** specifies points and the grouping at coincident points.
  Distances also enter the normalization of the structural functional. These
  points are unrelated to arithmetic places.
- A **structural functional** is a function satisfying stated axioms. It is
  neither a linear functional nor an ordinary coefficient height. Homogeneity
  under dilation is a separate property, not part of every structural-family
  definition.
- The **direct sum** of tensors uses separate blocks at every factor. An
  ordinary sum or a label added at one factor is a different operation.
- A **local functional** depends on the arithmetic norm and its parameter.
  The global comparison involves probability averages at each place. An
  arbitrary choice of one local functional at each place need not satisfy
  the same comparison.

## Mathematical conventions clarified in this edition

| Topic | Convention used in the notes |
| --- | --- |
| Logarithms | Natural logarithms. Values stated in binary logarithms in a source are multiplied by $\log 2$. |
| Matrix normalization | For a nonzero matrix whose factors are at distance $d$, the structural value is $d\log\operatorname{rank}M$. |
| Spectral-point domain | Additive, multiplicative normalized spectral points require at least two factor labels. The singleton structural convention is treated separately. |
| Archimedean coefficient norm | Euclidean norm unless a particular application explicitly uses the maximum norm. The dimensions needed to compare the two norms are retained. |
| Direct-sum width zero | The scaled logarithmic-sum expression is interpreted as the maximum, without division by zero. |
| Local direct-sum width | The archimedean width has the additional $\lambda/2$ term arising from the Euclidean norm of a diagonal vector. |
| Probability support | Support is defined by positive measure in every neighbourhood; it does not mean an individual point must have positive mass. The selected measures are Radon on compact spaces, so their support has full mass. |
| Ordinary jets | A jet **through order $J$** is taken modulo $u^{J+1}$ in one variable, and modulo the $(J+1)$st power of the increment ideal in several variables. |
| Witt operations | Integral universal coordinate laws are constructed before reduction. Identities that require characteristic $p$ are stated in that setting. |
| Taylor matrices | Row and column bases and the transpose convention are specified. Coefficients are extracted formally, so the definition does not divide by factorials in a residue field. |
| Choice of index in the abc argument | The distinguished index is explicitly selected and used in the tensor formula. It is not an unspecified “target”. |

The construction lectures were also checked for the distinction between a
minimal and a least function, the uniform quantifiers in blocked comparison,
and the difference between subadditivity of a regularized upper bound and
additivity of its supporting functionals. The compactness arguments now state
their topological hypotheses. The countability argument first uses tensors in
standard coordinate spaces before passing to classes under mutual restriction.

In the cluster lecture, the rank-one seed is identified as the particular
example under discussion. The determinant expression in the simultaneous
comparison paper is used with its stated upper-bound and equality hypotheses;
it is not presented as a formula for every local tensor functional. The
four-index tropical Plücker condition is not asserted to suffice for arbitrary
higher Grassmannians.

## Application statements checked

- **abc:** the finite obstruction's order of quantifiers, the row and column
  spaces of the three Taylor matrices, the common polynomial identity, and
  the divisibility and archimedean estimates were compared with the source.
  The matrix-block index is now $\nu$, keeping $\ell$ available for a prime.
  A local minimum over different matrices is not treated as a scalar product
  formula.
- **ERH:** the analytic excess statement, local multiplicity comparison, and
  upper and lower bounds use the same parameters and structural functional.
  Exact integer values used as basis labels are distinguished from reduction
  of tensor coefficients modulo a prime. The full local admissibility
  condition remains an imported hypothesis, linked to its complete definition.
- **Mordell:** divisor degrees use closed-point residue degrees. The source's
  rational-$\varepsilon$ formulation is distinguished from the real-$\varepsilon$
  consequence. The Belyi deduction retains an adjustable error proportional
  to the height; it does not claim that every degree-zero height is bounded.
- **Schanuel:** a complex-linear functional on Kähler differentials induces
  a $\mathbb Q$-linear field derivation. The polynomial space in the mean-order
  argument is the image of polynomials in the specified coordinates of bounded
  total degree; inverse powers are not additional degree generators. The order
  of choices and independence of the comparison constant from the requested
  vanishing slope are retained.
- **Further consequences:** the elementary consequence of abc for fixed
  generalized Fermat exponents is finiteness. The source's stronger Beal
  conclusion requires its additional quantitative input. In the optional
  first-order lift discussion, division by a nonzero divisor $\xi$ gives a
  class modulo $\xi$, not a unique quotient modulo $\xi^2$.

Representative primary passages are linked below; the lectures give the
more detailed locators beside the statements.

| Material | Primary passage |
| --- | --- |
| Local upper bounds and regularization | [Adelic comparison, Section A7](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Adelic-comparison-for-tensors-and-Hodge-filtrations-December-11-2026/build/main.tex#L1503-L1650) |
| Simultaneous selection of local measures | [Adelic comparison, Section A8](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Adelic-comparison-for-tensors-and-Hodge-filtrations-December-11-2026/build/main.tex#L1786-L1840) |
| Finite obstruction for abc | [abc, Theorem 2.1](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/The-abc-conjecture-December-11-2026/build/main.tex#L769-L815) |
| The three Taylor matrices and their estimates | [abc, Section 4](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/The-abc-conjecture-December-11-2026/build/main.tex#L1504-L1646) |
| The two opposing ERH bounds | [ERH, Theorems 5.5 and 5.6](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/The-extended-Riemann-hypothesis-for-Dedekind-zeta-functions-December-11-2026/build/main.tex#L2977-L3002) |
| Vojta's inequality and finite presentations | [Vojta, Theorem A](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Vojtas-conjecture-and-strong-Bombieri-Lang-December-11-2026/build/main.tex#L253-L285) |
| Differential independence in the Schanuel argument | [Schanuel, Theorem 1.5](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Schanuels-conjecture-December-11-2026/build/main.tex#L401-L422) |
| Filtrations and mean vanishing order | [Schanuel, final comparison](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Schanuels-conjecture-December-11-2026/build/main.tex#L1378-L1469) |

## Reading the source links

The source links are intended to answer two questions at the point where they
arise: “where was this object defined?” and “which result from the paper is
being used here?” Definitions and internal cross-references answer the first;
citations and links to specific source passages answer the second. Bibliography
entries give the complete papers for further reading.

The course retains the order **ATG foundations and constructions first,
applications second**, together with the exercises and their full solutions.
Existing explicit reference labels remain stable. Earlier page addresses and
section fragments are retained where headings have been rewritten.
