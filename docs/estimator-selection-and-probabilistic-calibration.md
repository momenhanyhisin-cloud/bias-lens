# Estimator selection and probabilistic calibration: a reporting protocol

**Status:** reporting protocol and design note. It adds no detector, no
measurement, and no new result. It does not change any number in `REPORT.md`.

## Why this note exists

`bias-lens` currently reports AUC, flag rates at a fixed false-positive rate,
bootstrap intervals, ECE, and Brier scores. Those are descriptive summaries.
The moment a report makes a probabilistic claim — "the posterior probability
that this text is AI is 0.8", "the 95% interval excludes zero", "the detector
is 95% accurate" — a second layer of statistical choices becomes visible:
which estimator, which standard error, which loss, which prior, and which
coverage claim.

This note records the minimum vocabulary and reporting checklist. It is
deliberately a checklist, not a derivation; derivations and page references are
in the knowledge archive (K395–K404, K424–K429, K454–K458).

## 1. Estimators and their assumptions

- **Maximum likelihood (MLE).** Maximizes the likelihood (or log-likelihood).
  Under regularity conditions it is consistent, asymptotically normal, and
  asymptotically efficient; a one-to-one transform of the parameter has the MLE
  as its transform. Those are asymptotic claims, not finite-sample guarantees.
- **Fisher information.** For one observation,
  `I₁(θ) = E[(∂ log f/∂θ)²] = −E[∂² log f/∂θ²]`; for n iid observations,
  `I_n = n I₁`. The asymptotic variance of the MLE is `1/(n I₁)`.
- **Delta method.** If `√n(θ̂ − θ) → N(0, σ²)`, then for differentiable g,
  `√n(g(θ̂) − g(θ)) → N(0, σ² [g′(θ)]²)`; in several dimensions the variance
  is `∇gᵀ Σ ∇g`. This is how a standard error on a transformed scale is
  obtained.
- **Wald interval.** `θ̂ ± z_{α/2} · SE(θ̂)`. It is symmetric on the scale
  used and can leave the parameter space (for example, a probability interval
  below 0 or above 1); a transform or a profile-likelihood interval may be
  preferable.
- **Bayes estimators.** Under squared loss the Bayes estimate is the posterior
  mean; under absolute loss it is the posterior median; under 0–1 loss it is
  the posterior mode. The result is only as meaningful as the prior and the loss.
- **Conjugate updates.** For a normal mean with known variance, a normal prior
  gives a normal posterior; for a normal variance with known mean, an inverse
  gamma prior; for a binomial proportion, a Beta prior gives a Beta posterior.
  Conjugacy is a computational convenience, not a claim that the prior is true.
- **MSE decomposition.** `MSE(θ̂) = Bias(θ̂)² + Var(θ̂)`. An unbiased estimator
  need not have the smallest MSE; a biased shrinkage estimator can trade bias
  for a larger reduction in variance.

## 2. Inequalities and limits

- **Markov:** for nonnegative X, `P(X ≥ a) ≤ E[X]/a`.
- **Chebyshev:** `P(|X − μ| ≥ ε) ≤ Var(X)/ε²`; for a sample mean of n iid
  observations, `P(|X̄ − μ| ≥ ε) ≤ σ²/(n ε²)`, which proves the weak law.
- **CLT:** for iid X with mean μ and finite variance σ²,
  `√n(X̄ − μ)/σ → N(0,1)` in distribution. The CLT gives the limiting shape,
  not a finite-sample guarantee.
- **Berry–Esseen:** with a finite third absolute moment, the sup gap between
  the standardized-sum CDF and Φ is bounded by `C E|X−μ|³/(σ³√n)`. The error is
  order `1/√n`; a distribution with large skew can converge slowly.
- **Uncorrelated is not independent.** Zero covariance only rules out a linear
  relationship. A zero correlation cannot be reported as evidence of
  independence.

## 3. What this means for bias-lens

The current report already respects several of these points: it reports a
paired bootstrap interval for the style gap, says the interval touches zero, and
does not treat the AUC as a causal claim. The protocol below extends that
discipline to any future probability or interval claim.

A concrete example: if a detector outputs a score and the report maps it to a
probability with Platt scaling, the report should say:

- the calibration sample and that it is disjoint from the evaluation sample;
- the number of calibration events and the ECE/Brier with a resampling interval;
- whether the probability is a marginal calibration on the audit corpus or a
  claim about a new register.

ECE is a diagnostic, not a proper score; Brier is a proper score. A lower ECE
does not by itself mean a better detector, and an AUC of 0.99 on 10 topics does
not license a 99% probability on a new topic.

## 4. Reporting checklist (B-ES)

- **B-ES1 — Name the estimator.** Say whether a number is an MLE, a method-of-
  moments estimate, a posterior mean, a posterior median, or a sample average.
- **B-ES2 — Report n and the uncertainty.** Report sample size, standard error,
  and the interval method (Wald, bootstrap, posterior interval). State the
  resampling unit (topic, document, annotator), not only the number of rows.
- **B-ES3 — State the loss and prior.** For a Bayes estimate, state the loss
  (squared, absolute, 0–1) and the prior. For a point estimate, state the
  target (mean, median, mode).
- **B-ES4 — Report calibration, not only discrimination.** If probabilities are
  reported, report ECE and Brier with a sample size or interval. Do not call
  ECE a proper score.
- **B-ES5 — Check the asymptotics.** If a Wald interval or CLT approximation is
  used, report why n is large enough, or use a bootstrap/permutation check. For
  a small audit, report the small-sample caveat.
- **B-ES6 — Do not translate p-values into posterior probabilities.** `p < .05`
  is not "the probability that H0 is true is below 5%", and a 95% interval is
  not "the parameter is in this interval with 95% probability" in frequentist
  use.

## Scope and limits

This note does not select one estimator for bias-lens and does not add a
calibration layer to the code. It also does not cover multiple testing
corrections, hierarchical models, or dependent observations beyond the
resampling-unit warning. Those are listed as gaps in the knowledge archive.

## Knowledge anchors

The corresponding entries are K395–K404 (test statistics, convergence, MLE,
Delta method, Bayes, MSE, conjugate priors) and K424–K429, K454–K458
(inequalities, CLT, characteristic functions, Berry–Esseen). See the archive's
`检索_概率统计.py` for lookup.