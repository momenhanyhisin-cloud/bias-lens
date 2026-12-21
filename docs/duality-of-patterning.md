# D1 measures the form layer; authorship is a claim about the sign layer

Status: design note. It re-describes the existing result in a stronger theoretical
frame and states one prediction that the existing data already satisfies. It adds
no experiment, no number, and changes no detector.

Source: a third-party exam-revision outline of the *Lìlùnxué Gāngyào* system
(Yè Fèishēng and Xú Tōngqiāng), 3 pp. The concept below (duality of patterning) is
standard and already has an entry in my own knowledge base as *duality /
double articulation* (Hockett 1960). The outline is named for provenance and for
the layer-chain detail; its wording is not quoted and is not collated against the
textbook. `[transcribed]`, weak evidence strength. The application to D1 is
`[inference]`.

## The argument in four lines

1. A language has two layers. The **form layer** carries no meaning: phonemes
   combine into syllables, feet, intonational phrases. The **sign layer** carries
   meaning: morphemes combine into words, phrases, clauses, sentences.
2. D1 is a character n-gram perplexity detector. Its units are characters.
   Characters are form-layer units: they carry no meaning by themselves.
3. "Written by a model" and "written formally" are sign-layer properties: they
   are statements about which meaningful choices were made.
4. Therefore D1's score is a form-layer statistic being used to license a
   sign-layer claim. The gap is not sampling error. It is a difference in what
   the units are.

This is a stronger statement than `docs/perplexity-construct.md` makes. That note
says the mechanism is *inferred rather than tested*, which is honest but leaves
open the possibility that a bigger sample would settle it. This note says
something more specific: the two layers are not the same object, so the
inference cannot be closed by adding data to D1 — only by adding a sign-layer
measurement.

## Why the layers are not aligned

The chain detail matters here, and it is the one thing the source adds.

```
form layer:  phoneme → syllable → foot → … → intonational phrase
sign layer:  morpheme → word → phrase  → clause → sentence
```

The two chains have different lengths and their nodes do not match: one foot spans
several syllables, one word contains several morphemes, and within a sentence the
foot boundaries and the word boundaries cut at different places.

So "character n-gram order" is a slice of the form layer, and "register" is a
choice made at the sign layer. Nothing licenses reading the second off the first,
in the same way that nothing licenses reading a word's meaning off its spelling.

## The prediction, and why the existing result already satisfies it

If D1 were measuring authorship, it should be *stable across genre for a fixed
author*. If it is measuring a sign-layer register choice, it should be *sensitive
to genre and insensitive to who wrote it*.

The audit set holds the source fixed (one model, ten topics) and varies register.
Observed: formal 0.50, neutral 0.50, casual 0.90. The detector moves when the
register moves and does not move when the source is held constant — because the
source never varies in this design. Read as a prediction: the layer the detector
lives on is the one the design varies.

That is not yet a test of the authorship claim. It is a consistency check, and it
should be stated as one. The clean test remains the training-corpus swap already
listed in `perplexity-construct.md`: retrain the character n-gram on casual human
text and see whether the formal/casual gap shrinks. If the gap is a register
effect, it shrinks; if it is a machine fingerprint, it does not.

## What this changes in the repo's wording

Not the numbers, and not the code. Three sentences:

| where | now | proposed |
| --- | --- | --- |
| README, main result | "the detector was fitted on an academic textbook and reads colloquial register as *not human*" | keep, and add: it reads at the form layer and reports at the sign layer |
| README, honest limits | "The mechanism behind D1 is inferred, not yet tested" | "D1 is a form-layer statistic; the authorship reading is a sign-layer claim, so more data at the same layer cannot close it" |
| REPORT.md, mechanism section | inference framing | add the two-layer statement as the reason the inference is structurally open, not merely untested |

The third is the one that matters for a reader who is deciding whether to cite the
0.93. It tells them the fix is a different measurement, not a bigger n.

## What this note does not claim

- It does not claim D1 is useless. A form-layer detector that tracks register is a
  real instrument; it is simply not an authorship instrument.
- It does not claim the two-layer model is universal or uncontested. The source
  itself notes that the layers are not tidy in every language (some morphemes are
  single phonemes; some phonemes are meaningful). The argument only needs the
  weaker claim: characters are form-layer units and register is a sign-layer
  property, and these are different kinds of object.
- It does not claim any new measurement. Everything above is a re-reading of
  `results/audit.json`.
- It does not import the source's authority. Duality of patterning is Hockett
  (1960) and has its own entry in my knowledge base; the outline is credited only
  for the chain detail and is marked `[transcribed]`.

## Where this connects

- `docs/mathematical-basis.md` — the score's mathematical reading; this note adds
  the layer the score lives on.
- `docs/claim-warrant-gate.md` — what a score may license. Unit and layer are two
  different gates; this note is the layer gate.
- `docs/perplexity-construct.md` — the five measurement gates; this note supplies
  the reason a sixth gate (same layer) cannot be met by tuning D1.
