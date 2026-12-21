# Inductive bias, invariance, and the uncertainty a model cannot state

Status: design note. No new measurements, no code changes.

Source: MIT 6.S191 *Introduction to Deep Learning* (2026 course notes, Chinese
handout, 156 pp.). Page numbers are PDF pages. Claims tagged `[transcribed]`
are from the handout; the mapping to bias-lens is `[inference]`.

## 1. No free lunch, in one sentence

The handout quotes the no-free-lunch point plainly: one cannot learn from data
alone; one learns from data under assumptions (K288, p.101). It contrasts two
ends of the same axis `[transcribed]`:

- a large language model has enormous data and a light prior (attention is a
  general structural assumption whose weights are learned);
- a scientific model has scarce, expensive data and a heavy prior: equations,
  symmetries, conservation laws.

Bias-lens already measures a construct whose values depend on the measuring
instrument. The handout adds the modelling-side mirror: every model encodes a
prior, and the prior is visible in what the model gets right for free and
what it cannot represent at all.

## 2. Three kinds of prior and what each costs

| Prior | Example from the handout | Written into structure | Written into loss |
|---|---|---|---|
| Locality and weight sharing | convolution: each filter sees a small window, the same weights slide everywhere (K260-K261, pp.36-39) | fewer parameters, translation equivariance by construction | not applicable |
| Symmetry | scalar energy is invariant under rotation, `E(Rx)=E(x)`; a vector moment is equivariant, `m(Rx)=Rm(x)` (K288, p.102) | exact, but restricts the functions the model can express | soft penalty `λ Σ ||g_k(x)||²`, residual error remains |
| Conservation law | energy, mass, momentum, charge (K288, p.103) | same trade-off | same trade-off |

Two cautions from the same chapter are directly relevant to bias claims:

1. Treating a vector quantity as three independent scalars removes the
   equivariance prior; the unpredicted orientations come out wrong even when
   the training loss looks small (K288, p.103). `[transcribed]`
2. Augmenting data by rotating each input is a soft, sampled version of the
   same prior: it teaches the outputs seen, not the exact symmetry
   (exercise 8.5, p.110). `[transcribed]`

## 3. Where bias enters before any measurement

- **Privileged and missing features.** A model learns whatever correlates
  with the label in its training distribution; the handout's example is a
  network that colours a dog's tongue because training photographs happened
  to show pink tongues (K274-K275, pp.74-77). `[transcribed]`
- **Broken evaluation makes a model look right.** Random labels: training
  accuracy reaches 100% while test accuracy falls to chance (K274, p.74).
  `[transcribed]` Any claim that a feature set "captures" a construct needs a
  held-out check and a majority baseline beside it.
- **Generative shortcuts.** A GAN's generator maps noise to data and never
  sees a real sample; its failure mode is covering only part of the
  distribution. In the handout's words, the optimal discriminator is
  `D*(x)=p_data(x)/(p_data(x)+p_g(x))` and equals 1/2 only when the two
  distributions coincide (K268, p.60). `[transcribed]` Coverage of minority
  modes is therefore a bias question, not only a quality question.
- **Latent coordinates are learned, not given.** A VAE with a KL weight
  `β=250` disentangles a factor (changing one latent turns a head while the
  smile stays) at the cost of reconstruction quality (K267, p.55).
  `[transcribed]` Reading a latent axis as a concept is an interpretation that
  needs its own evidence.

## 4. Uncertainty a model cannot express

The handout separates two things that are often merged (K277-K279,
pp.80-84) `[transcribed]`:

- **Next-token probability** is a softmax over a fixed vocabulary; its
  average negative log-likelihood, exponentiated, is perplexity
  `PPL = exp( (1/T) Σ_t -log p(w_t | w_<t) )` (K277, p.80).
- **Calibration** compares predicted probabilities with observed
  frequencies. A model can have low perplexity on its test distribution and
  still be confidently wrong off it; the handout reports recent work arguing
  that a well-calibrated language model necessarily hallucinates sometimes
  (K279, p.83). `[transcribed]`

Consequences for bias-lens:

1. Perplexity is a distributional surprise score, not a truth score. It is
   comparable across models only under the same tokenizer, vocabulary and
   evaluation text; otherwise report it as a within-model diagnostic.
2. Probability ≠ confidence. If a pipeline turns model scores into reported
   certainty, that mapping needs its own calibration check (ECE, reliability
   diagram) on held-out data.
3. Out-of-distribution inputs get no guarantee. An emulator or a classifier
   can extrapolate smoothly and confidently; the handout recommends
   recording whether an input lies inside the training distribution and
   reporting uncertainty rather than a bare point value (K287, p.105).
   `[transcribed]`

## 5. Concrete proposals (documentation only)

- **P-B1, prior disclosure.** In any model or measure description, add one
  line: what structural assumption the method encodes (architecture,
  preprocessing, augmentation), and what it cannot represent.
- **P-B2, sanity pair.** Every headline metric gets a random-label /
  shuffled-target run and a held-out score beside it.
- **P-B3, probability reporting.** When a score is a probability, report the
  calibration sample and metric next to discrimination; when it is a
  perplexity, name tokenizer, vocabulary and text.
- **P-B4, coverage note.** For any generative or imputation component, state
  which subpopulations or modes are known to be under-covered.

None of these is wired into code here. They are reporting rules that fit the
existing design-note style of this repository.

## 6. Limits

- The handout is an introductory survey; its claim about calibration and
  hallucination is reported second-hand (`[transcribed]`), not a theorem this
  note relies on.
- Invariance to a transformation does not make a model fair; group-specific
  error rates still need group labels.
- The examples are image and science models; their transfer to text measures
  is an analogy, marked `[inference]`.

## References

- MIT 6.S191 (2026), *Introduction to Deep Learning*, Chinese handout, 156 pp.
  `[transcribed]`
- Internal: `K245–K291` knowledge log; `docs/proper-scoring-and-skill.md`;
  `docs/agentic-evaluation-threats.md`; `docs/mathematical-basis.md`.
