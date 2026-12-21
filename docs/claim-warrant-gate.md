# Claim–warrant gate: what a detector score may and may not say

`bias-lens` holds the source constant and attributes a shift in flag rate to style. That design licenses a statement about *this corpus and this manipulation*. It does not, by itself, license a statement about machine authorship in general. This note adds a small boundary audit, called the claim–warrant gate (G0), in front of the existing detector audit.

## Why a gate is needed

Two findings from the 2026 reading batch motivate it.

- Isch et al. (2026) classify a causal claim as overreaching when the design cannot support it. In a corpus of 194,631 cross-sectional articles, 46.3% of abstracts contained causal language; at claim level, in a 100-article subsample, the overreach rate was 26.8%. The same phenomenon therefore has two different prevalences depending on the unit of analysis.
- Choi et al. (2026) show that a raw mention count and a credibility rating are different constructs: counting DEI entities in job postings answers *whether* a topic is mentioned, while a four-criterion rubric answers *how* it is communicated. A measure can be reliable and still answer a narrower question than the reader assumes.

The parallel for a detector is direct. An AUC of 0.93 licenses a calibrated separation claim on the audited sample. It does not license the sentence "this detector measures whether text was written by a machine." The gate makes that difference explicit before any number is quoted.

## The gate

Before running the audit, write four declarations at the top of the report or in a small `gate.json`:

1. **Construct.** What is the score supposed to measure? For example: machine authorship, formal register, or deviation from one textbook genre.
2. **Unit.** Paragraph, sentence, claim, or token window. Report the unit with every rate.
3. **Warrant level.** Use a five-level ladder:
   - **W0** description of this sample;
   - **W1** association within this sample;
   - **W2** calibrated measurement claim tied to a stated population and corpus;
   - **W3** counterfactual attribution (the source is held constant and only the named factor varies);
   - **W4** generalization beyond the audited corpus, models, and genres.
4. **Forbidden inference.** One sentence naming what the result must not be used to say.

**Rule.** A claim may not sit above its warrant level. The current D1 result — AUC 0.93, flag rate 0.50 formal vs 0.90 casual — is a W2/W3 claim about this corpus and this style manipulation. It is not a W4 claim about authorship in general.

## Two tests to add

### 1. Granularity sensitivity

Run the same comparison at paragraph level and at sentence level (and at a fixed token window if sentences are unstable). Report both. If the ranking of detectors flips between units, do not name a single winner; report the flip. The 46.3% vs 26.8% gap in Isch et al. (2026) is the reason: an abstract-level prevalence is not a claim-level prevalence.

### 2. Construct boundary

For each detector, write one sentence of the form: "This detector is licensed to distinguish X from Y under conditions Z; it is not licensed to conclude A." For D1 the existing limit already says the mechanism is inferred rather than tested by swapping the training corpus. The gate keeps that limit next to the headline number, not only in the limits section.

## Minimal checklist

- [ ] Construct named in one sentence.
- [ ] Unit of analysis named and used consistently.
- [ ] Warrant level assigned to every headline number.
- [ ] At least one granularity rerun reported.
- [ ] Forbidden inference written down.
- [ ] Boundary repeated in the abstract or first screen of the README.

## Sources

- Isch, C., Dörr, T., Fasching, N., Jennings, G., & Watts, D. J. (2026). *Quantifying the prevalence and impact of overreaching causal claims in social science*. Nature Human Behaviour. DOI: 10.1038/s41562-026-02553-x. (P5 in the reading batch.)
- Choi, J., Li, D., & Macciocchi, D. (2026). *Human Capital Disclosure and Labor Market Outcomes: Evidence from Regulation S-K*. Journal of Accounting Research, 64(4), 1685–1725. DOI: 10.1111/1475-679x.70036. (P6 in the reading batch.)

This note is a design proposal. It does not change the reported audit numbers.
