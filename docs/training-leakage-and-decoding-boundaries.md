# Training and evaluation leakage in detector audits

A design and reporting checklist, 2026-12-23. It is grounded in *Dive into Deep Learning* (2nd ed., 2026), units K822–K934, and adds **no measurement** to bias-lens. The existing detector results, thresholds and D1–D3 scores are unchanged.

A detector is a trained classifier before it is an instrument. Its reported score can be inflated or deflated by the same training hygiene that affects any classifier. This note lists six places where an AI-text detector audit can go wrong, and the fields a reader needs in order to check them.

## B-DL1 — Fit every statistic on the training split only

The scaler, imputer, tokenizer, BPE vocabulary, feature selector and threshold are all learned from data. If any of them is fitted on the full corpus before splitting, or on the test split, information about the test texts enters training (D2L K823, K847; PDF pp. 99, 596). The audit should report the split unit (sentence, document, source), the number of documents per split, and a statement that fitting happened inside the training fold only.

## B-DL2 — Model selection is not a free step

If ten variants or ten thresholds are compared on the test set, the best reported score is a selected maximum. D2L makes the separation explicit: training fits parameters, validation selects, test is reported once (K827; p. 201). A detector audit that reports a single score should also report how many configurations were tried, how they were ranked, whether the test set was touched during selection, and the search budget for hyperparameters (D2L K929; p. 3052). If the test set has already been used for decisions, call it a validation result.

## B-DL3 — Training mode and evaluation mode are different models

Dropout is on during training and off at inference; batch normalization uses batch statistics in training and running statistics in evaluation (K834, K842; pp. 317, 498). The same weights therefore produce different scores in the two modes. A detector audit should state the mode, the batch size at evaluation, whether running statistics came from a different data distribution, and whether test-time augmentation was used. For a frozen model, it should state which normalization statistics were frozen.

## B-DL4 — Accuracy hides class imbalance and miscalibration

D2L's worked example is a 1% prevalence task where a predictor that calls every case negative reaches 99% accuracy while missing every positive case (p. 248). A detector audit should report the base rate, sensitivity and specificity at the operating threshold, precision at a fixed false-positive rate, and a calibration summary (ECE, Brier) alongside any overall accuracy or AUROC. Calibration is not a ranking property; a model can rank well and still output probabilities that are far from frequencies (D2L pp. 248–252; exponential-family and MLE background in K920–K921). The existing D1–D3 scores should not be read as calibrated probabilities unless that is stated.

## B-DL5 — Double descent means "smaller is safer" is not a valid audit rule

Classical bias–variance gives a U-shaped test-error curve, but D2L shows a second descent beyond the interpolation threshold (K828; p. 309). The practical audit consequence is narrow: do not infer that a more complex detector must overfit, and do not infer that a simple detector must be more faithful, without a size sweep. Report the model sizes or feature counts compared, and do not treat a single pair of models as evidence of a general complexity effect.

## B-DL6 — Decoding settings are part of the measured object

For any generated text that is scored — detector probes, paraphrases, counterfactual rewrites — changing temperature, top-k, top-p or beam width changes the sampling distribution (K850–K851; pp. 651, 658). Perplexity is comparable only across models that share a tokenizer and a text preprocessing pipeline, because BPE vocabulary changes the number of tokens (K848, K847). An audit should record the generator, decoding parameters, seed, number of samples, and which text was discarded. An unexplained filter on generated samples is a selection step (B-DL2).

## What this note does not establish

- It proposes B-DL1–B-DL6 as reporting prompts, not as evidence that bias-lens's current 30-sample audit is biased.
- It does not change D1–D3, the thresholds, or the human-side limitation already stated in the README.
- It does not claim that a detector passing all six is valid. It claims that failing any of them leaves the reported score open to a competing explanation.