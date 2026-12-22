# Softmax temperature, logit scale, and loss definitions

Source: Robert Ghrist, *The Mathematics of Machine Intelligence* (Chinese translation, 2026-12-22), ch. 31–33, ch. 40. PDF page numbers.

## Why this matters for bias-lens

bias-lens compares model behaviour across models, topics, or prompts. If the comparison uses any probability-derived quantity (NLL, cross-entropy, perplexity, entropy of output), three choices can move the number without changing the ranking of candidates.

1. **Temperature and logit scale.** For `p = softmax(z/T)`, multiplying every logit by `d` is equivalent to dividing `T` by `d`. The book shows that larger logits = colder softmax = sharper distribution and smaller gradients (pp. 234–235; p. 295 for the `sqrt(d)` scaling in attention). A model whose logits are larger will look more confident and can have lower NLL on easy items and much higher NLL on its mistakes.
2. **Loss.** Cross-entropy loss is average negative log-likelihood (pp. 240–241). For a softmax output with correct class `c`, `L = log(sum_j exp(z_j)) - z_c`, and `dL/dz = p_hat - y` (pp. 241–243). Squared error on probabilities has a different gradient (an extra `p(1-p)` factor under sigmoid) and is not interchangeable with cross-entropy when reporting model skill.
3. **Perplexity.** `PPL = exp(L)`. It is interpretable as the number of equally likely options that would produce the same average surprise (p. 241). Perplexity is sensitive to tokenisation and vocabulary size; do not compare perplexities across different tokenisers.

## What the book does not say

The book does not claim that temperature-tuned softmax is calibrated. It derives the algebra of softmax and cross-entropy and states that cross-entropy is minimised by the true distribution; how well a trained network's probabilities match frequencies is an empirical question (our note, section 6.2).

## Recommended reporting in bias-lens

- For each model, record whether a temperature or sampling setting was used, and whether NLL was computed on raw logits or post-temperature probabilities.
- If a rerun changes `T`, report the original and adjusted numbers side by side; do not silently retune.
- Do not change existing `results/audit.json` or historical outcomes for this documentation note. This file only fixes the reporting vocabulary.
