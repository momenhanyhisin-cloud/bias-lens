# Correction: D1's character unit is not a form-layer unit

Status: correction note, 2026-12-22. Supersedes the theoretical framing of the
earlier version of this file. No number, result, detector or test changes.

Source: Yè Fèishēng and Xú Tōngqiāng, *Lìlùnxué Gāngyào*, 5th ed. (Peking
University Press, 2025), revision note PDF pp. 2–5; written units PDF
pp. 193–194 (print pp. 171–172). The earlier version relied on a 3-page exam
outline, not the textbook.

## What was wrong

1. **The two-layer chain is not in the textbook.** The fifth edition explicitly
   deletes "结构的二层性" (duality of the sign system) and the "韵律层级"
   section. Duality of patterning remains Hockett (1960), but cannot be cited to
   this textbook.
2. **A Chinese character is not a meaningless form unit.** The textbook
   distinguishes the 次小单位, which corresponds to a sound–meaning unit (Chinese
   方块字 ↔ morpheme/word; English written word ↔ word), from the smallest
   graphic unit, the 字符 (Chinese 字元/偏旁部首; English letter). A character
   n-gram over Chinese is an n-gram over 字 — morpheme-level units that carry
   sound and meaning — not over form-only units.

## What remains

The form-layer/sign-layer argument is **withdrawn**. What remains is a
construct-validity gap: a character n-gram captures orthographic/lexical
distribution; register is one thing that varies in it; authorship is not
identified by it. The data are unchanged (formal 0.50, neutral 0.50, casual
0.90 under a fixed source) and still fit a register-sensitive detector. The clean
test remains the training-corpus swap in `docs/perplexity-construct.md`.

## Wording to fix

Remove "D1 is a form-layer statistic; the authorship reading is a sign-layer
claim." Replace with: "D1 is a character n-gram statistic over 字, which in
Chinese are morpheme-level sound–meaning units. It tracks register; it does not
identify authorship. The gap is construct validity, not sampling error." Do not
cite the fifth edition for duality; cite Hockett (1960) if needed.

## Not claimed

No claim that D1 is useless, that the two-layer model is false in general, or
that any new measurement was run. All numbers are in `results/audit.json`.

## Connects

`docs/perplexity-construct.md` (gates), `docs/claim-warrant-gate.md` (warrant),
`docs/mathematical-basis.md` (score reading).