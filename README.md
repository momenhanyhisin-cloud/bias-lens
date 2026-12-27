# bias-lens

[![ci](https://github.com/momenhanyhisin-cloud/bias-lens/actions/workflows/ci.yml/badge.svg)](https://github.com/momenhanyhisin-cloud/bias-lens/actions/workflows/ci.yml)

**A counterfactual style audit of AI-text detectors.**

Most AI-text detectors report a single AUC. That number hides a question: does the
detector measure *"this was written by a machine"*, or does it measure *"this is
written formally"*?

`bias-lens` answers it by holding the source constant. One model writes the same ten
topics in three registers - formal, neutral, casual. The words change, the author
never does. Any shift in the flag rate is therefore attributable to style alone.

**Main result:** a character-n-gram perplexity detector with AUC 0.93 flags 50% of the
AI text when it is written formally and 90% when the same model writes casually. Same
source, same topic, nearly twice the flags - because the detector was fitted on an
academic textbook and reads colloquial register as "not human".

The paired bootstrap interval for that gap is [-0.80, 0.00], upper bound touching zero:
the direction is clear, the effect is not yet significant at n=10 topics. That caveat
is stated here, in the report, and in the code, because a number this quotable is
exactly the kind that gets quoted without it.

| detector | AUC | human FPR | formal | neutral | casual |
|---|---|---|---|---|---|
| D1 char n-gram | 0.93 | 0.05 | 0.50 | 0.50 | **0.90** |
| D2 burstiness | 0.67 | 0.05 | 0.00 | 0.00 | 0.00 |
| D3 style + LR | 0.99 | 0.05 | 1.00 | 1.00 | 0.90 |

Three different failure modes: one measures the wrong thing, one measures nothing,
one mostly works.

![flag rate by register](figures/flag_rate_by_style.svg)

Full write-up, including what the winning detector actually keys on and why its
top feature points the wrong way: **[REPORT.md](REPORT.md)**.

## Run it

```bash
python -m biaslens audit     # writes results/audit.json (~1s, CPU only)
python -m biaslens plots     # writes figures/
python -m biaslens manifest  # writes results/manifest.json (file hashes + versions)
python -m biaslens manifest --check results/manifest.json
python -m unittest discover -s tests
```

Python 3.12, numpy, matplotlib. No GPU, no model weights, no API keys.

## What is inside

```
biaslens/
  text.py        sentence & token splitting
  detectors.py   three detectors, AUC, FPR calibration, MTLD
  corpus.py      paragraph harvesting, sample loading
  audit.py       the experiment: paired topics, bootstrap CIs
  plots.py       figures
data/ai_samples.json        45 fixed AI samples (15 train / 30 audit)
data/human/prob2_sample.txt 64 human paragraphs, so a clone reproduces the numbers
results/audit.json          full output, including per-topic decisions and weights
```

The human side is an excerpt from Bertsekas, *Introduction to Probability* (2nd
ed.): 64 paragraphs of chapter body text. It ships with the repo so that a fresh
clone reproduces the report without downloading anything. It is included for
research reproduction only, not as a substitute for the book.

Every number in the report comes from `results/audit.json`; nothing is hand-typed.

The mathematical reading of the D1 score — mean negative log-likelihood, cross-entropy,
and why that is not the same as a claim of authorship — is written up in
[`docs/mathematical-basis.md`](docs/mathematical-basis.md).

Correction (2026-12-22): the fifth edition of Yè & Xú deletes duality of
patterning, and a Chinese character is a morpheme-level sound–meaning unit, not
a form-only unit. The earlier form/sign framing of D1 is withdrawn; what remains
is a construct-validity gap, stated in
[`docs/duality-of-patterning.md`](docs/duality-of-patterning.md). It adds no
measurement and changes no detector.

The claim–warrant boundary for any detector claim — what a score is and is not
licensed to say, and why the unit of analysis changes the answer — is in
[`docs/claim-warrant-gate.md`](docs/claim-warrant-gate.md).

The measurement conditions for D1 — tokenisation, normalisation, test-set
contamination, and why a register gap is not an authorship signal — are in
[`docs/perplexity-construct.md`](docs/perplexity-construct.md).

A short design note on what agentic evaluation adds to the threat list — the object is model + harness, prompt/seed fragility, construct validity of behaviour, and synthetic-text risks — is in [`docs/agentic-evaluation-threats.md`](docs/agentic-evaluation-threats.md). It reports no new numbers.

A note on **proper scoring rules and skill scores** — reading D1's mean
negative log-likelihood as a log score (unbounded, tail-sensitive), a skill
score against a character-unigram baseline so the score can travel across
registers, and why the bootstrap must resample topics — is in
[`docs/proper-scoring-and-skill.md`](docs/proper-scoring-and-skill.md). The
proposed diagnostic is implemented as `python -m biaslens skill` and writes
`results/skill.json`; it leaves `results/audit.json` and all flag rates
unchanged. On the shipped excerpt, `skill_D1` is slightly negative in all three
registers (−0.048 formal, −0.041 neutral, −0.054 casual), and the formal−casual
skill gap is +0.007 with a 95% bootstrap interval of [−0.011, 0.026].
An exact paired sign-flip test gives p = 0.561, a sign test gives p = 1.00, and
leave-one-topic-out estimates range from −0.001 to +0.011 (sign flips when the
largest positive topic is dropped). For planning the next sample, a normal
approximation puts 80% power at about 24 paired topics for the raw flag-rate gap
and about 191 for this continuous skill gap; these are sample-size estimates, not
new data.

A design note on **inductive bias and uncertainty** — why prior assumptions are
not optional, how invariance/equivariance priors are written into architecture
or loss, and why a low perplexity or high probability is not a confidence
statement — is in [`docs/inductive-bias-and-uncertainty.md`](docs/inductive-bias-and-uncertainty.md).
It proposes four reporting rules and adds no measurement.

A design note on **temporal validity and lookahead bias** — why a date prompt does not remove training leakage, how year-specific ChronoBERT/ChronoGPT vintages are built and checked with date facts and neologisms, and why lower perplexity or newer data need not improve a downstream result — is in
[`docs/temporal-validity-and-lookahead-bias.md`](docs/temporal-validity-and-lookahead-bias.md).
It states a five-point reporting protocol (T1–T5) and adds no temporal detector.

A reporting protocol on **estimator selection and probabilistic calibration** — MLE, Fisher information, the Delta method, Wald intervals, Bayes estimators and conjugate priors, MSE decomposition, Markov/Chebyshev, CLT and Berry–Esseen, and the difference between ECE and a proper score — is in
[`docs/estimator-selection-and-probabilistic-calibration.md`](docs/estimator-selection-and-probabilistic-calibration.md).
It adds no measurement and does not change any number in `REPORT.md`.

A checklist on **optimizer state and probability bounds** — why a lower training loss is not a validity result, how train/eval switches and running statistics change the same weights, and which reporting fields make a detector score reproducible — is in [`docs/optimizer-and-probability-boundaries.md`](docs/optimizer-and-probability-boundaries.md). It states six reading questions and adds no measurement.

A checklist on **model complexity, mixtures and evaluation boundaries** — why pooled rates need a stratum table, how a selected maximum inflates a p-value, why a 9:1 class ratio makes accuracy misleading, and why a GMM component is not a bias category — is in [`docs/model-complexity-mixtures-and-evaluation-boundaries.md`](docs/model-complexity-mixtures-and-evaluation-boundaries.md). It proposes B-ML1–B-ML6 and adds no measurement.

A checklist on **training and evaluation leakage in detector audits** — why preprocessing statistics must be fit on the training split only, why repeated test-set selection inflates a reported score, how train/eval mode, class imbalance, double descent and decoding settings change what a detector number means — is in [`docs/training-leakage-and-decoding-boundaries.md`](docs/training-leakage-and-decoding-boundaries.md). It proposes B-DL1–B-DL6 and adds no measurement.

A note on **symmetry, invariants and relabeling** — why a group action (such as Weyl reflections) must be declared before calling a score invariant, why weights depend on the chosen Cartan basis while characters do not, and why small strata are the analogue of the four Chevalley–Dickson exceptions — is in [`docs/symmetry-invariants-and-relabeling-boundaries.md`](docs/symmetry-invariants-and-relabeling-boundaries.md). It proposes B-SYM1–B-SYM4 and adds no measurement.

A note on **sample complexity and generalization claims** — why a sample statistic, a confidence interval, a power estimate and a PAC/VC bound are different objects, why paired topics are not i.i.d. rows, and what a report must state before saying a result "generalizes" — is in [`docs/sample-complexity-and-generalization-claims.md`](docs/sample-complexity-and-generalization-claims.md). It proposes B-SC1–B-SC4 and adds no measurement.

A checklist on **flexibility, stability and certificate boundaries** — how capacity and selection interact, why a single-unit replacement stability bound is not the same as refitting or small topic shifts, what interpolation and over-parameterization change in a reported gap, and what kind of certificate a number is — is in [`docs/flexibility-stability-and-certificate-boundaries.md`](docs/flexibility-stability-and-certificate-boundaries.md). It proposes B-FS1–B-FS4 and adds no measurement.

## Honest limits

- Human side is a single genre (an academic textbook). The audit can therefore show
  style effects *within* AI text, not human-colloquial-vs-AI-colloquial.
- 30 audit samples is small; part of D3's 0.99 is small-sample optimism.
- AI text comes from one model. Fingerprints differ across models.
- The mechanism behind D1 is inferred, not yet tested by swapping the training corpus.
- The D1 style gap has a bootstrap interval that touches zero. Treat it as a strong
  signal in need of a larger sample, not an established effect.

## Cite

Xi, Jin. *Detectors That Measure the Wrong Thing: A Counterfactual Style Audit of
AI-Text Detection.* 2026.

## License

MIT
