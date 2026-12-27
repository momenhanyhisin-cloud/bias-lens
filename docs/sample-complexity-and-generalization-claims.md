# Sample complexity and generalization claims

Source: Shai Shalev-Shwartz and Shai Ben-David, *Understanding Machine
Learning: From Theory to Algorithms* (Chinese translation, 2026-12-27),
ch. 2–6, 11, 26. PDF pages; knowledge units K995, K999, K1004, K1017, K1019,
K1069. Supporting: K1000, K1018, K1021, K1085.

Status: design note only. It adds no detector, no measurement, and no number
to `REPORT.md`. The check prefixes below are reporting proposals, not
implemented gates.

## The transferable idea

A detector audit reports numbers such as AUC 0.93, a flag rate of 0.90 on ten
casual topics, or a paired bootstrap interval [-0.80, 0.00]. The learning
theory in this book separates three questions that are often collapsed into
one:

1. **Description on the observed sample.** What happened on these ten topics,
   these thirty samples, this human excerpt? No distributional assumption is
   needed to report a sample mean.
2. **Generalization to a declared distribution.** If topics, models, or
   registers were sampled i.i.d. from a distribution D, how far can the sample
   number be from L_D? PAC-style bounds need (i) a fixed hypothesis before the
   data, (ii) an i.i.d. or exchangeable sampling model, (iii) a stated
   confidence δ and tolerance ε, and (iv) a complexity measure of the
   hypothesis class (K995, K999, K1004).
3. **Sample-size necessity.** A lower bound says that *no* learner in a class
   can succeed below some m with a certain probability. That is a different
   claim from "our n = 10 interval is wide" (K1004, K1075).

The bound is not a certificate for a particular audit. VC bounds are uniform
over a hypothesis class; the hypothesis class here includes model family,
preprocessing, prompt, decoding, and the analyst's decision rules. They are
also upper bounds with unspecified constants. A small reported interval does
not show the bound is tight, and a wide interval does not show no effect
exists (K1004, K1069).

## Why the audit's sampling design matters

The repository's paired design holds the source and topic fixed and varies
register. That is a strong design for a **within-sample contrast**, but it is
not an i.i.d. sample of topics. Two consequences:

- The effective sample size is the number of independent topics (ten), not the
  number of generated texts (thirty). The paired bootstrap resamples topics,
  which respects this dependence; a binomial interval over thirty texts would
  not.
- If the causal claim is "changing register changes the flag rate", the
  exchangeability unit is the topic pair. If the target is "AI detectors in
  general", the ten topics are a convenience sample and the model family is a
  single model; no PAC bound covers that target.

The README already reports a power estimate of about 24 paired topics for the
raw flag-rate gap and about 191 for the continuous skill gap. Those are
planning numbers from a normal approximation, not sample-complexity bounds.
Keeping the distinction is the point: a power calculation is a design tool, a
PAC bound is a worst-case guarantee over a class, and a bootstrap interval is
a confidence interval under a resampling model.

## Proposed reporting fields (B-SC1–B-SC4)

These are proposals, not existing schema. They follow the style of B-DL and
B-ML: state the sampling unit and the scope before quoting a number.

| Field | Question | Example answer |
|---|---|---|
| **B-SC1 sampling unit and effective n** | What is the independent unit: topic pair, document, model, sentence? What is n? | "10 paired topics; 30 generated texts are repeated measures within topic" |
| **B-SC2 target of generalization** | To what population, model family, or register range is the number meant to generalize? | "this model and these ten topics only; no population claim" |
| **B-SC3 bound or interval type** | Is the reported uncertainty a standard error, bootstrap interval, power estimate, or a PAC/VC bound? State δ and ε if a bound. | "paired bootstrap 95% interval; not a PAC bound" |
| **B-SC4 complexity and selection** | Which choices were fixed before looking at the audit (detector family, threshold, topic set)? Which were selected on the same data? | "D1 fitted on textbook; D3 tuned on audit; treat D3 as optimistic" |

A paper can fill these four fields without running a new model. If a claim
uses the word "guarantee", "enough samples", or "generalizes", B-SC1–B-SC4
should be answerable.

## Worked reading

- "AUC 0.93" is a sample statistic on 64 human paragraphs and 45 fixed AI
  samples. It is not an estimate of a PAC bound and does not say what sample
  size would be required for AUC 0.93 on another corpus (B-SC2, B-SC3).
- "The paired bootstrap interval is [-0.80, 0.00]" is a confidence interval
  for the paired topic contrast. It already states its uncertainty and its
  boundary; do not add "significant" language that the interval does not
  support.
- "n = 10 topics is too small" is a power/design concern, not a VC lower
  bound. The lower bound in the book is about a worst-case class; the audit
  has one model and ten topics, so the relevant question is the design's
  precision, not the book's minimax rate.

## What not to do

- Do not write "VC dimension proves n = 30 is insufficient" unless the
  hypothesis class, i.i.d. sampling model, ε, and δ are all specified.
- Do not quote a PAC bound as a confidence interval for the observed sample.
- Do not call a bootstrap interval a distribution-free guarantee; it depends
  on the resampling model and on exchangeability within pairs.
- Do not lift a bound past its assumptions: fixed hypothesis before data,
  bounded loss, i.i.d. or a symmetrization argument (K999, K1017, K1069).

## Minimal reading checklist

1. What is the independent unit, and is n the number of units or the number
   of rows?
2. Is the claim descriptive, distributional, or a sample-size necessity?
3. Is the uncertainty a CI, a power estimate, or a bound; if a bound, what
   are ε, δ, and the class?
4. Which choices were selected after seeing the same data (B-SC4)?

No number in the repository changes because of this note.
