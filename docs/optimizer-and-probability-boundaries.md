# Optimizer state, probability bounds, and what a detector claim can carry

This note records design boundaries from two 2025–2026 sources read for the
project knowledge file (2026-12-22):

- A. Jentzen, B. Kuckuck, P. von Wurstemberger, *Mathematical Introduction to
  Deep Learning* (arXiv:2310.20360v3), K686–K722.
- jshn9515, *Deep Learning Notes* (Chinese, 947 pp. PDF), K723–K765.

It adds no measurement and changes no number in `REPORT.md`. It is a checklist
for reading detector scores and training curves.

## 1. Training loss is an optimization number, not a validity number

A small training loss says an optimizer moved parameters to fit the training
objective. It does not say the fitted function is the construct the paper
names ("authorship", "AI style", "formality"). The source separates three
errors that are often collapsed into one:

1. **Approximation error** — can the model class represent the target at all?
2. **Optimization error** — has the training procedure reached a good member
   of that class?
3. **Generalization gap** — does the fitted member's advantage survive on new
   samples from the same distribution?

Jentzen et al. state an explicit upper bound of the form
`L² error ≤ approximation + 2 × generalization gap + optimization error`
(Proposition 14.2.1, p. 618, K718). The bound is loose and asymptotic; it is
useful here only because it prevents a single training-loss curve from being
quoted as evidence about all three.

## 2. Same weights, different function: train/eval switches

Batch normalization uses the current mini-batch's mean and variance during
training and stored running statistics at inference (K713, K742). Dropout is
stochastic in training mode and off (or rescaled) at inference (K741). PyTorch
records the switch as `model.train()` / `model.eval()`.

Practical consequence for this repository: two runs that differ only in
`model.eval()` timing, batch size, or a missing `running_mean`/`running_var`
in a checkpoint are not comparable. A model card that does not state the mode
and batch composition has not fixed the measurement instrument.

## 3. Optimizer choice changes the score distribution

The source notes that momentum, Nesterov, Adagrad, RMSprop, Adam and AdamW
change the trajectory, and that a constant-step SGD on a noisy quadratic does
not converge to the minimizer; the step size must go to zero, but not faster
than the noise can average (K695–K707). Adam's bias correction and AdamW's
decoupled weight decay are separate mechanisms (K699–K700, K734–K735).

For a detector audit this means: report optimizer, learning rate (and schedule),
batch size, initialization/seed count, and number of epochs. A lower training
loss under AdamW at a different schedule is not a comparison of detector
quality. Where we report small effects (for example the D1 register gap), the
interval already shown in `REPORT.md` is the primary evidence; a training-curve
difference cannot tighten it.

## 4. Probabilities, softmax and calibration are not the same object

A softmax output sums to 1 by construction; it is a normalized allocation,
not a calibrated probability (K747, K762). Temperature, top-k and top-p
change the sampled distribution without retraining (K762). The repository's
proper-scoring note already makes the related point for log scores; the
optimization literature adds a second warning: a lower loss can reflect a
different temperature or optimizer state, not better calibration.

## 5. A reading checklist for a reported score

1. What is the model class and parameter count? (K686–K687)
2. What loss, optimizer, learning-rate schedule and seed count? (K695–K707)
3. Is the reported number a training loss, validation loss, or a flag rate on a
   held-out register? (K718–K719)
4. Is the model in train or eval mode, and are normalization buffers stored?
   (K713–K714, K742)
5. If it is a probability-like number, is it calibrated, or only normalized?
   (K747, K762)
6. What does the number *not* license — construct validity, authorship, or
   generalisation beyond the sampled register?

Items 1–5 are provenance questions. Item 6 is the claim–warrant gate already
used elsewhere in this repository; this note only lists the optimizer-specific
facts that make a detector score reproducible.

## 7. Implemented: `manifest`

`python -m biaslens manifest` writes `results/manifest.json` with SHA-256
digests and byte sizes for `results/audit.json`, `data/ai_samples.json`,
`data/human/prob2_sample.txt` and `REPORT.md`, plus Python, platform and numpy
versions. `python -m biaslens manifest --check results/manifest.json` re-hashes
those files and exits 1 on a mismatch. Missing optional files are listed under
`missing_optional` rather than invented. This records which files a report was
built from; it does not by itself prove cross-machine reproducibility.
