# Perplexity is a measurement, not a verdict

This note records what *Speech and Language Processing* (3rd ed. draft, Jurafsky & Martin, 2026-01-06) changes in how `bias-lens` should describe D1 and its style gap. It is a design note. It adds no experiment and no new number.

## What the textbook makes explicit

Perplexity is the exponent of mean negative log-likelihood on a test set. On one fixed test set, with one fixed tokenisation and normalisation, lower means "less surprised". It is a statement about prediction under a particular preprocessing pipeline, not about authorship, quality, or human-likeness (SLP3 ch. 3, PDF pp. 54–55; ch. 7, pp. 172–173).

The textbook also separates **intrinsic** evaluation (perplexity, accuracy on a held-out set) from **extrinsic** evaluation (the downstream task). It says an intrinsic improvement does not automatically become a downstream improvement (ch. 3, pp. 52, 55). `bias-lens` already treats D1 as a detector score, not as evidence of authorship. This note tightens the wording further.

## Five gates before any perplexity comparison

1. **Same tokenisation.** Two perplexities are comparable only when the tokenizer/vocabulary is the same. D1 uses character n-grams, so its "tokens" are characters; the remaining choices are case folding, punctuation handling, whitespace, and sentence/paragraph segmentation. Report them.
2. **Same normalisation and length rule.** Perplexity normalises by token count. Changing sentence boundaries or the unit that receives probabilities changes the denominator.
3. **Held-out, uncontaminated test set.** A test set that appears in the training corpus measures memorisation, not fit (ch. 3, p. 53; ch. 7, p. 174). For D1, report the split and any overlap check.
4. **Same genre/register target.** A model trained on an academic textbook and tested on casual text is a distribution-shift test. The textbook's own example is that a model trained on Shakespeare and one trained on the Wall Street Journal generate almost disjoint sentences even though both are English (ch. 3, pp. 53, 57–58). The D1 "casual" gap is therefore a register-shift finding, not a machine-author finding.
5. **One primary test, with uncertainty.** The test set should not be reused for repeated tuning without reporting that selection pressure. The paired bootstrap interval already in the repo is the right uncertainty language; keep the interval next to the point estimate (ch. 4, pp. 96–98).

## What this means for the D1 result

The reported pattern — same source, same topics, different registers, higher flag rate on casual text — is consistent with a **register/distribution-shift** explanation. It does not establish that the detector has a "machine fingerprint". The textbook gives no licence to convert a perplexity gap into an authorship claim, and `bias-lens` should continue to say that the mechanism is inferred rather than tested.

The cleanest next test is still a **training-corpus swap**: keep the same human/AI audit set, retrain the character n-gram on a casual human corpus, and check whether the formal/casual gap shrinks. A second gap-closing test is a **human-casual vs AI-casual** comparison; the current human side is a single academic textbook, so the audit cannot separate "AI casual" from "casual" (ch. 3, p. 52's intrinsic/extrinsic distinction applies here too).

## Reporting checklist

- [ ] Tokenisation: character n-gram order, case, punctuation, whitespace.
- [ ] Segmentation: sentence/paragraph boundary rule.
- [ ] Training corpus: source, genre, size, split.
- [ ] Audit corpus: model, prompt, register definition, topic set.
- [ ] Contamination: any overlap check between training and audit text.
- [ ] Uncertainty: paired bootstrap interval and the unit being resampled (topic, not sentence).
- [ ] Claim level: "flag-rate gap under register shift", not "authorship signal".

## Boundary

This note does not change `results/audit.json` and does not alter D1. It narrows the interpretation of the existing result. If the repo later adds cross-tokenizer comparisons, they should be labelled non-comparable rather than ranked.

## Source

Jurafsky, Daniel, and James H. Martin. *Speech and Language Processing*. 3rd ed. draft, 2026-01-06, ch. 3 (pp. 52–58), ch. 4 (pp. 96–98), ch. 7 (pp. 172–174). Page numbers are PDF pages of the draft supplied for this audit. Nature: `[original]` for textbook definitions; `[inference]` for the mapping to D1. Evidence strength: strong for definitions, moderate for the register-shift reading.