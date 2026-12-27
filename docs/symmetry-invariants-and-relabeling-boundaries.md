# Symmetry, invariants, and relabeling boundaries

Source: Ramji Lal, *Algebra 4: Lie Algebras, Chevalley Groups, and their
Representations* (Chinese translation, 2026-12-27), ch. 2, 3, 5. PDF pages;
knowledge units K948, K957, K962, K980, K983. Supporting: K956, K984.

Status: design note only. It adds no detector, no measurement, and no number to
`REPORT.md`. The check prefixes below are proposals for future reporting, not
implemented gates.

## The transferable idea

Bias audits ask whether a reported difference is a property of the object or
an artefact of how the object was labelled and represented. Representation
theory gives a precise three-level vocabulary for that question:

1. **Group action / relabeling.** An external symmetry acts on objects; the
   Weyl group W(Phi) acts on a root system by reflections and permutes simple
   systems and Weyl chambers (K948). The group is part of the claim: changing
   the allowed relabeling group changes what counts as invariant.
2. **Weights are coordinates.** A weight lambda is a linear functional on a
   Cartan subalgebra H, not an absolute number attached to a vector (K957).
   Even in a fixed representation, weights depend on the choice of H and on
   the root basis. Coefficients that look "large" or "small" in one Cartan
   basis need not be large or small in another.
3. **Characters are invariants.** The formal character
   Ch_V = sum_mu dim(V_mu) e^mu is unchanged by the Weyl group: the Weyl group
   permutes weights and preserves multiplicities (K962). So the character is
   the right level at which to say "this is the same representation", whereas
   individual weight coordinates are not.

The same distinction applies to labels in an audit: a class label, a head
index, a feature order, a seed, or a subgroup name is a coordinate. Some
statistics should be invariant under a declared relabeling; others are
inherently coordinate-dependent. Mixing them produces two familiar errors:

- **Calling a coordinate artefact "bias".** If permuting the category labels
  changes a detector score, the score is not a function of the unordered class
  set; it depends on the label order. That may be an implementation bug or a
  construct choice, but it should not be reported as an effect of the text.
- **Calling an invariant "the whole story".** An invariant can be constant
  across groups and still be unhelpful; character equality classifies
  representations only because a theorem says it does (K984). Invariance is a
  declared property under a declared group, not evidence of fairness.

## Boundary conditions are part of the claim

- **Complete reducibility has a characteristic condition.** Maschke's theorem
  needs the field characteristic not to divide |G|; in modular characteristic
  a module can be indecomposable without being irreducible (K983). A theorem
  about decomposing a score or representation into independent components
  inherits a similar condition; if the analogous condition fails, do not
  assume a clean decomposition.
- **Simplicity has four small exceptions.** The adjoint Chevalley group is
  simple except A1(q) for q = 2, 3, B2(2), and G2(2) (K980). "For all finite
  groups of this family" is false at small parameters. In an audit, small
  strata (rare classes, short documents, a handful of annotators) are the
  analogue of small q: the generic theorem may not apply.
- **Characters are class functions.** For a finite group they are constant on
  conjugacy classes and form an orthonormal basis of class functions
  (K984). A score that is not class-invariant cannot be treated as a character
  analogue, even if it is called an "invariant".

## Proposed reporting fields (B-SYM1–B-SYM4)

These are proposals, not existing schema. They follow the style of B-DL and
B-ML: state what was permuted and what was held fixed.

| Field | Question | Example answer |
|---|---|---|
| **B-SYM1 relabeling group** | What is the group of allowed relabelings or symmetries for this claim? | "all permutations of the 6 topic labels"; or "within-document sentence order, not across documents" |
| **B-SYM2 invariant statistic** | Which reported number is invariant under B-SYM1? Is it averaged over the orbit or computed on an orbit representative? | "macro-F1 over label permutations"; "character-like class function" |
| **B-SYM3 coordinate view** | Which display or table is coordinate-dependent (label order, head index, seed, basis)? | "per-label precision table in alphabetic order" |
| **B-SYM4 boundary check** | Which small-stratum or conditional assumption could make the generic theorem fail? | "rare class n = 4; check exact permutation distribution" |

The fields are deliberately qualitative. A paper can fill them without running
any new model.

## What not to do

- Do not report a permutation-sensitive score as a bias measurement unless the
  permutation itself is the treatment being studied.
- Do not report a Weyl-invariant quantity (or a class-function analogue) as
  evidence that two *samples* are similar; characters classify
  representations, not datasets.
- Do not lift a theorem past its characteristic or small-parameter exceptions
  without saying so (K980, K983).
- Do not use this note as a claim that representation theory measures bias. It
  supplies a vocabulary; the empirical claim still needs its own data and
  controls.

## Minimal reading checklist

1. Is there a group action on the labels or features? Is it stated?
2. Is the headline number invariant under that action? If not, why is that
   acceptable?
3. Are per-label/coordinate tables marked as such?
4. Are small strata or modular/degenerate cases flagged as outside the generic
   theorem?

No number in the repository changes because of this note.
