# D1 is a log score: bounded scores, skill, and dependence

Status: design note. It re-describes the D1 score in the vocabulary of proper
scoring rules and proposes two reporting changes. Proposal B1 is implemented as
a separate diagnostic (`python -m biaslens skill`, `results/skill.json`); its
numbers are reported in section 7 and do not change `results/audit.json`.

Source: Hyndman & Athanasopoulos, *Forecasting: Principles and Practice*, 3rd ed.,
Chinese translation (372 pp., PDF; preface: online edition updated 2026-11-19,
accessed 2026-12-07). I read the translation, not collated page by page against
the English original. Book claims are `[transcribed]`; the reading of D1 is
`[inference]`. `K…` are entries in my own knowledge log. Page numbers are PDF
pages (printed page = PDF page − 11).

## 1. What kind of number D1 is

`docs/mathematical-basis.md` already says D1 is a mean negative log-likelihood
per character. In forecasting's terms that is a **log score**: a proper scoring
rule evaluated on held-out text. The book's chapter 5 is a systematised answer
to the question "what is a score good for and what is it not", and three of its
points bear on how D1's number is currently read.

## 2. The log score is unbounded, and that is a property, not a bug

The book compares MAE and RMSE through the forecast they reward: the MAE is
minimised by the median, the RMSE by the mean, which is why one is robust and
the other is dragged by large errors (K214, p.120). The same contrast exists
between scoring rules. The Brier score is bounded in [0, 1]; the log score is
not, and one low-probability item can dominate a whole average.

Mapping. D1 averages per-character negative log-likelihood over a paragraph. A
single rare token — a typo, a number, a name, a stray CJK character — carries a
very large per-character cost, and in a 100-character paragraph a handful of
such characters can move the mean. This is not a defect of the detector; it is
what a log score does. Two consequences for reporting:

- report the **median** per-character NLL next to the mean, or a trimmed mean;
  if the two disagree, say so instead of quoting only the mean;
- do not read a D1 difference of, say, 0.1 nats as "a 10% shift in style". The
  score is in nats per character, not on a ratio scale.

## 3. A score without a benchmark cannot be compared across corpora

The book's benchmark rule (K207, p.100): a new method is compared with the
simple benchmarks, and if it is not better than them it is not worth
considering. The skill score makes that comparison a number (K220, p.127):

```
skill = (S_baseline − S_method) / S_baseline      (S = loss; higher is better)
```

and the same idea for scaled errors: MASE divides by the naive error so that
"below 1" has a meaning (K216, p.121).

Mapping — **proposal B1 (reporting only).** D1 is fitted on one reference corpus
(the probability textbook excerpt). Its absolute NLL on any other text therefore
contains two things: how predictable that text is at all, and how far it is from
the reference. Define

```
skill_D1(text) = 1 − NLL_D1(text) / NLL_uni(text)
```

where `NLL_uni` is an order-0 (character unigram) model fitted on the same
reference corpus and evaluated on the same held-out text. 0 means "no better
than letter frequencies", 1 would be perfect, negative means worse than a
unigram. The unigram baseline absorbs the average hardness of the vocabulary, so
the remainder is closer to a pure "distance from the reference" — the register
gap the audit is about.

This was a proposal; the computation is reported in section 7. It did not
preserve the raw formal/casual gap as a clear skill gap.

## 4. Dependence and the bootstrap interval that touches zero

The audit's headline gap has a paired bootstrap interval of [−0.80, 0.00] over
10 topics. The book is unusually clear that the bootstrap's validity rests on an
assumption — residuals uncorrelated and homoscedastic; when they are dependent,
resampling must be done in blocks (K212, p.110, K242, p.331) — and that a
non-significant interval is not evidence of "no effect" when n is small.

Mapping. The resampling unit in bias-lens is already the right one: topics, not
sentences or paragraphs. Three sentences from the same topic in the same
register are not three independent draws. Two things follow:

- keep the topic as the unit; never bootstrap paragraphs or sentences within a
  topic — that would shrink the interval arbitrarily;
- with n = 10 the percentile bootstrap has only 10 atoms of granularity per
  side; an interval that touches zero is a statement about n = 10 more than
  about the detector. The binding constraint is the sample size, and only more
  topics relax it.

## 5. Locating a register shift instead of averaging over it

The book's feature set contains one recipe that is a direct match for a register
audit: `shift_kl_max`, the maximum Kullback–Leibler divergence between adjacent
sliding windows of a series (K204, p.84; the same family as `shift_level_max`,
`shift_var_max`).

Mapping — **proposal B2 (diagnostic only).** Take the per-sentence D1 score
along a text, cut it into sliding windows, and compute the KL divergence
between the histograms of adjacent windows. The window where it peaks is where
the style changes — rather than a whole paragraph being flagged. This would
turn "this text scores high" into "this paragraph shifts at sentence 7". It is a
diagnostic, not a detector: no threshold is proposed here, and the windows are
small enough that a smoothed histogram is required.

## 6. Outliers and the 3 × IQR rule

For anomalous observations the book prefers a robust STL remainder and a
`3 × IQR` fence over the customary `1.5 × IQR` (K205, p.358): under normality
`1.5 × IQR` flags about 7 per 1,000 observations, `3 × IQR` about 1 per 500,000
— and it advises reporting results with and without an outlier rather than
deleting it silently (K232, p.155).

Mapping. If any paragraph is dropped as anomalous (a table pasted as text, an
OCR artefact), report the audit with and without it. A paragraph that is the
only source of a gap is a finding, not dirt.

## 7. What the B1 diagnostic found (2026-12-22)

Proposal B1 is now implemented as `python -m biaslens skill`, writing
`results/skill.json`. It fits a character-unigram model on the same human
training split as D1 (44 paragraphs, same lower-casing and whitespace
normalisation, alpha 0.1) and evaluates the 30 held-out audit paragraphs.
`results/audit.json` and every flag rate are unchanged.

| Style | mean NLL D1 | mean NLL unigram | `skill_D1` |
|---|---:|---:|---:|
| formal | 3.1430 | 3.0001 | −0.0477 |
| neutral | 3.0929 | 2.9708 | −0.0411 |
| casual | 3.2093 | 3.0443 | −0.0542 |

Three readings, all descriptive:

- **Skill is slightly negative in every register.** On these paragraphs the
  5-character model is worse than letter frequencies, by about 0.04–0.05 of
  the unigram loss. D1's held-out AUC of 0.93 therefore comes from *relative*
  ordering between human and AI text, not from the n-gram model being a better
  absolute predictor of these registers than a unigram. The heavy-tail warning
  in section 2 is visible: mean NLL is 3.09–3.21 while the per-character median
  is 4.22 for D1 and 2.86 for the unigram.
- **The formal–casual skill gap is +0.0066, 95% bootstrap CI [−0.0108, 0.0264]**
  (paired by topic, 10 topics, seed 7). It crosses zero. The raw audit's flag-rate
  gap (formal 0.50 vs casual 0.90 for D1) does not reappear as a clear gap once
  both scores are put on the unigram scale; the skill ordering is slightly the
  other way (formal less negative than casual), but the interval includes zero.
- **No conclusion is upgraded.** This is one diagnostic on ten topics; a skill
  difference near zero with n = 10 is a statement about sample size at least as
  much as about register. It does not license an authorship claim and does not
  replace D1.

### 7.1 How fragile is the null? (added 2026-12-22)

The same `results/skill.json` now records exact paired checks and a planning
calculation, all computed from the same ten topics without resampling away the
pairing:

- **Exact sign-flip permutation test** over all 1,024 sign assignments:
  two-sided p = 0.561.
- **Exact sign test** on the ten non-zero skill differences: five positive,
  five negative, two-sided p = 1.00.
- **Leave-one-topic-out:** estimates range from −0.001 to +0.011; dropping the
  largest positive topic (`sports_analytics`) flips the sign. The positive point
  estimate is therefore not robust to a single topic.
- **Planning, not results:** using the observed paired standard deviation
  (0.0325) and a normal approximation (two-sided α = .05, power .80), the
  current n = 10 design has a minimum detectable effect of about 0.029 skill
  units. Detecting the observed +0.0066 would need roughly **191 paired
  topics**. By contrast, the raw flag-rate gap (formal−casual = −0.40, sd 0.70)
  would need roughly **24 paired topics** under the same approximation. That is
  why the next study should enlarge the topic set and treat the raw flag-rate
  contrast as primary, with the skill diagnostic secondary.

The power numbers are normal-approximation planning aids; the flag-rate
differences are discrete and the exact sign test above is the better small-n
test. Neither changes the current audit or its flag rates.

## 8. What this note does not claim

- D1 is not replaced, refitted or recalibrated; `results/audit.json` and the
  reported flag rates are unchanged. The skill diagnostic is reported separately
  in `results/skill.json`.
- Skill relative to a unigram baseline does not turn D1 into a probability, nor
  license an authorship claim. That boundary is in
  `docs/duality-of-patterning.md` and `docs/perplexity-construct.md`.
- The forecasting models (ARIMA, ETS, decomposition, prediction intervals) are
  not relevant to bias-lens and are not imported. Only the scoring vocabulary
  is.

## References

- Hyndman, R. J., & Athanasopoulos, G. (2021). *Forecasting: Principles and
  Practice* (3rd ed.). OTexts. Chinese translation read, 372 pp. `[transcribed]`
- Internal: `K195–K244` knowledge log; `docs/mathematical-basis.md`;
  `docs/perplexity-construct.md`; `docs/duality-of-patterning.md`.
