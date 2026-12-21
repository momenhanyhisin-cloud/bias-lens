# Mathematical basis of the D1 score

This note records what `CharNgramDetector` computes and why it is a cross-entropy
(perplexity) score. It is a companion to `biaslens/detectors.py`, not a new empirical
result. It does not turn the register interpretation into a proven mechanism.

## 1. The model

For a text \(s = c_1 \ldots c_N\), the detector uses character 5-grams with additive
smoothing. With context length 4, smoothing \(\alpha = 0.1\), and \(V\) the number of
characters seen in training:

\[
p_\theta(c_i \mid c_{i-4:i-1})
=
\frac{\operatorname{count}(c_{i-4:i}) + \alpha}
     {\operatorname{count}(c_{i-4:i-1}) + \alpha V}.
\]

The score returned by `score()` is the mean negative log-likelihood:

\[
L(s) = -\frac{1}{N}\sum_{i} \log p_\theta(c_i \mid c_{i-4:i-1}).
\]

The usual perplexity is the monotone transform

\[
\operatorname{PPL}(s) = \exp\!\big(L(s)\big).
\]

Because `score()` returns \(L(s)\), not \(\exp(L(s))\), thresholding the score and
thresholding perplexity give the same decisions. The detector is calibrated on human
text, so lower \(L(s)\) means "more like the textbook model", not "more human by
definition".

## 2. Why this is a cross-entropy

For a distribution \(P\) and model \(Q_\theta\),

\[
H(P, Q_\theta)
= -\sum_x P(x)\log Q_\theta(x)
= H(P) + D_{\mathrm{KL}}(P\|Q_\theta).
\]

The detector's \(L(s)\) is the empirical version of this cross-entropy: average the
negative log-probability assigned by \(Q_\theta\) to the next character. It is a proper
scoring rule: a model closer to the text's distribution gives a lower average score in
expectation.

This gives two useful readings of D1 and one limit:

1. **It is a model-fit measure.** A low score means the text is well predicted by the
   character model fitted on the textbook. It is not an authorship classifier with a
   human/machine label as its target.
2. **It is not pure KL divergence.** Across different texts, \(P\) changes too, so a
   higher score can reflect either a higher-entropy text or a larger
   \(D_{\mathrm{KL}}(P\|Q_\theta)\). The decomposition does not let us attribute the
   score difference to "register distance" alone without holding text entropy fixed.
3. **The register mechanism remains a hypothesis.** The cross-entropy reading explains
   why a textbook-trained model can score colloquial prose highly; it does not prove that
   register is the cause of the observed gap. The swap-training-corpus experiment in
   `REPORT.md` is still the test that would separate them.

## 3. What the math does not support

- It does not justify calling D1 an "authorship detector". The target of the fitted
  distribution is human textbook prose, not a machine/human label.
- It does not make the AUC 0.93 evidence that the detector is valid across registers;
  AUC is a marginal ranking statistic and can hide register-specific error rates.
- It does not replace the bootstrap caveat: with ten paired topics the interval touches
  zero. A mathematical identity is not a significance test.

## 4. A note on additive smoothing

The denominator sums over the \(V\) characters observed in training, so for a fixed
context the next-character distribution sums to one over that alphabet. The model is
therefore a proper conditional distribution on the observed alphabet; unseen characters
are handled by the uniform smoothing floor \(\alpha / (\text{context count} + \alpha V)\).
This is why \(L(s)\) can be read as a cross-entropy rather than an arbitrary score.

## References

- Goodfellow, I., Bengio, Y., & Courville, A. (2016). *Deep Learning*. MIT Press. Ch. 2–5.
- The same identities are rehearsed in the internal study note
  `知识档案/深度学习数学基础/00_吸收笔记.md`; this repository remains the primary
  implementation record.
