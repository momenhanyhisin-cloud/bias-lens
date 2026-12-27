# Flexibility, stability and certificate boundaries

Source: Mehryar Mohri, Afshin Rostamizadeh and Ameet Talwalkar,
*Foundations of Machine Learning* (2nd ed., Chinese translation), ch. 4–5,
7, 14; and Philipp Petersen and Jakob Zech, *Mathematical Theory of Deep
Learning* (Chinese translation), ch. 14–16. PDF pages; knowledge units K1099,
K1102, K1109, K1160, K1227, K1229–K1232. Supporting: K1091, K1101, K1217.

Status: design note only. It adds no detector, no measurement, and no number
to `REPORT.md`. B-FS1–B-FS4 are reporting proposals, not implemented gates.

## Three different claims

A detector audit uses three kinds of sentences that are easy to merge:

1. **Capacity claim.** “The model can fit this kind of distinction.”
   Approximation theory and overparameterization speak here. A large network
   can fit the training texts (K1206) and still fail on new topics; an
   approximation theorem does not say SGD finds the fit (K1178).
2. **Estimate claim.** “On these ten topics the flag-rate gap is −0.40,
   with a paired bootstrap interval [−0.80, 0.00].” This is a statement about
   the observed sample and a resampling model (K1087, K1101).
3. **Certificate claim.** “The error is at most ε with probability at least
   1−δ for every hypothesis in this class.” This needs a fixed hypothesis
   class, i.i.d. or exchangeable sampling, a bounded loss, and an explicit
   complexity measure (K1093, K1097, K1225). The PAC/VC/Rademacher upper
   bound is not a confidence interval for the observed audit number.

## Why “more flexible” is not a monotone argument

- In the classical regime, increasing capacity lowers approximation error but
  raises the estimation-error term (K1099). With a fixed m, the sum can rise
  before it falls.
- In the interpolating regime, the minimum-norm interpolant’s test error can
  peak near the interpolation threshold and fall again as capacity grows
  (K1230). The peak is accompanied by a peak in weight norm, not by a free
  lunch (K1231).
- The generalization bound in the overparameterized regime is a minimum of a
  capacity term and a norm/regularity term (K1232). It assumes a controlled
  Lipschitz constant near the interpolation threshold; that assumption often
  fails exactly where the peak is (K1233).
- NTK theory describes a lazy regime in which features barely move (K1217).
  Natural-language detectors fine-tuned on a small corpus are usually not in
  that regime. A “kernel approximation” sentence therefore needs a regime
  check, not just a citation.

## Proposed reporting fields (B-FS1–B-FS4)

| Field | Question | Example answer |
|---|---|---|
| **B-FS1 capacity and selection** | What was the model family, fitting procedure and selection rule? Was the reported model selected on the same data used for the score? | “TF-IDF + logistic regression selected on 3-fold CV over 30 topics; final score on held-out 10” |
| **B-FS2 stability under one-unit replacement** | If one topic pair (or one document) is replaced, how much does the reported score move? Is that a stability estimate or a coincidence? | “leave-one-topic-out range 0.86–0.96; median 0.92” |
| **B-FS3 interpolation / overparameterization regime** | Is the model in the under-, near-threshold, or overparameterized regime? What is the effective sample size? | “30 paired topics, 31 features: near-threshold; norm and seed sensitivity must be reported” |
| **B-FS4 certificate type** | Is the sentence a sample statistic, a CI, a power estimate, a stability bound, or a PAC/VC bound? If a bound, list δ, ε, class and assumptions. | “paired bootstrap 95% interval; not a PAC bound; no certificate” |

## Worked readings

- “AUC = 0.93” is a descriptive statistic on fixed human paragraphs and fixed
  AI samples. It is not a certificate and does not say what AUC another model
  family would obtain (B-FS4).
- “A larger model should do better” is a capacity claim. On 30 topics it can
  be false in the near-interpolation regime; report weight norm and selection
  (B-FS3, K1231–K1232).
- “The result is stable” should be an operational check: replace one topic,
  refit the whole pipeline, report the range. Reusing the same fitted model and
  only perturbing a sentence is not the same stability (B-FS2, K1160).
- “PAC theory proves n = 30 is too small” is a category error unless the
  hypothesis class, loss bound, sampling model, ε and δ are specified. The
  audit has one model family and ten convenience topics, not a class of all
  detectors (K1091).

## What not to do

- Do not call a bootstrap interval a “distribution-free guarantee”.
- Do not use a test-set-selected threshold as if it were fixed before the data.
- Do not cite an approximation theorem (K1183, K1199) as evidence about
  optimization or generalization; the three are separate (K1178).
- Do not claim a model “learned the bias category” because it fits the
  training texts; fit is K1206, not a construct claim.

No number in the repository changes because of this note.