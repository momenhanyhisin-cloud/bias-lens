# Model complexity, mixtures and evaluation boundaries

A design note for reading detector and classifier results when the pipeline uses
resampling, regularisation, latent-class models or dimensionality reduction.
It adds no measurement, changes no number in `REPORT.md`, and proposes six
reporting checks (B-ML1–B-ML6).

Source for the statistical points below: A. C. Faul, *A Concise Introduction to
Machine Learning*, 2nd ed. (2025), chapters 2–5 and 7–8. Page numbers are PDF
pages of the copy read for this note (printed page plus 29).

## 1. Pooled rates need a stratum table

The book's smoking-mortality example (pp. 38–40) shows the same data giving
different directions: the pooled mortality of smokers is 23.9% and of
non-smokers 31.4%, but after stratifying into seven age bands, smokers are
higher in five bands, non-smokers are slightly higher in the 25–34 band
(3.2% vs 2.4%), and both reach 100% in the oldest band. Age composition, not
smoking alone, drives the pooled difference.

For a detector report, any pooled comparison across groups (genre, source,
model family, human/AI) should show the stratum table beside the pooled
number. A pooled rate is not evidence of a uniform effect. This is a
confounding warning, not a causal claim.

## 2. A maximum statistic needs its search space

The book presents p-values as P(data or more extreme | H0), not P(H0 | data),
and notes that a 5σ two-sided tail is about 3×10⁻⁷ (pp. 44–45). It also gives
the large hadron collider convention: 3×10⁻³ is called evidence and 3×10⁻⁷ is
called discovery, because many hypotheses are searched. The look-elsewhere
effect applies directly to detector development: selecting the best rule,
threshold, window, layer or prompt across a large grid and then reporting its
p-value or F1 is an optimistic maximum.

Report the search space and how it was controlled: pre-registered primary
metric, held-out set untouched until the end, nested selection, or a stated
multiple-comparison correction. A small p-value from one selected slice is not
a posterior probability that the detector works.

## 3. Accuracy hides imbalance and threshold choices

The book uses a 9:1 class ratio (p. 178): predicting the majority class
already yields 90% accuracy. The confusion matrix separates sensitivity,
specificity, false-positive rate and false-negative rate; a cascade uses a
high-sensitivity first stage and a high-specificity later stage.

A detector report should give the confusion matrix, per-class recall and FPR,
the decision threshold, and the uncertainty of each. A single accuracy number
or a single F1 is not enough when the false-positive and false-negative costs
differ. If a score is thresholded, say whether the threshold was chosen on
training, validation or the test set.

## 4. Resampling must mirror deployment

The bias–variance decomposition (pp. 261–265) is an expectation over
datasets: squared bias, variance and irreducible error. A single train/test
split gives one noisy draw from that expectation. Cross-validation (p. 266)
reuses data but still assumes the validation fold resembles deployment, and
every fold must be fitted from scratch.

Three practical consequences:

- Any preprocessing learned from data (scaling, feature selection, PCA,
  threshold tuning) belongs inside the training fold.
- Scores from the same document, author, conversation or near-duplicate must
  not be split across folds. Use grouped, document-level or time-based splits.
- Report the mean and the dispersion across folds, and the split unit. One
  cross-validation mean with no fold information is a point estimate, not a
  stability result.

## 5. Complexity, regularisation and feature scaling

In the linear model, OLS assumes Gaussian homoscedastic errors when the
likelihood is used for standard errors (pp. 256–257). L2 regularisation
corresponds to a Gaussian prior and has a closed form; L1 (soft thresholding,
p. 273) is unstable under exact collinearity; L0 is combinatorial; Elastic Net
mixes L1 and L2 (pp. 271–274). PCA maximises projection variance, not
prediction of the outcome, and kernel PCA needs a standardised input scale
(pp. 223–247).

Report whether features were standardised, the regularisation grid and how it
was selected, the train/validation gap, and the number of retained components
with the variance explained. Do not read PC1 as an “AI-ness” axis merely
because it has the largest eigenvalue, and do not compare raw-coefficient
magnitudes across differently scaled features.

## 6. Mixtures and clusters are not ground-truth classes

K-means alternates hard assignments and means; it is local and depends on
initialisation (pp. 182–184). A Gaussian mixture gives soft responsibilities
through EM, but its likelihood is unbounded when a component collapses onto
an outlier (p. 188), EM guarantees only a non-decreasing lower bound and a
local solution (pp. 193–197), and component labels are exchangeable. The book
also introduces the Chinese restaurant process and Dirichlet process as
priors over partitions (pp. 209–220), not as tests that recover the “true”
number of types.

For bias-lens this blocks a common over-claim: a cluster of flagged texts is
not a discovered bias type. Before naming latent groups, report K selection,
multiple initialisations, stability under resampling, label alignment and an
external validation criterion. A mixture component is a modelling convenience
until validated against independent labels.

## Reporting checks (proposal)

- **B-ML1 Stratify.** Show pooled and stratum-level numbers for any group
  comparison; state the confounders that motivated the strata.
- **B-ML2 Search.** State the search space for the reported best rule or
  hyperparameter and how selection was separated from the final test.
- **B-ML3 Confusion.** Report confusion matrix, per-class recall/FPR,
  threshold and class base rates.
- **B-ML4 Resample.** Report split unit (document/author/time), fold count,
  whether preprocessing was inside the fold, and fold dispersion.
- **B-ML5 Complexity.** Report scaling, regularisation grid and selection,
  retained components and train/validation gap.
- **B-ML6 Latent.** For clustering or mixtures, report K selection,
  initialisation restarts, stability, label alignment and external validation;
  do not present components as true bias categories.

## Limits

This note is a reading checklist. It does not claim that every detector result
in this repository violates it, and it does not add a scoring rule. The
proposed checks overlap with `docs/estimator-selection-and-probabilistic-
calibration.md` on calibration and with `docs/temporal-validity-and-
lookahead-bias.md` on temporal splits; this note adds the mixture/latent-class
and pooled-vs-stratified boundary, not a replacement for them.