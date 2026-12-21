# Temporal validity and lookahead bias

**Status:** design note and reporting protocol. It adds no detector, no
measurement, and no new number. Model sizes, token counts, and Sharpe ratios
below are reported by He, Lv, Manela, and Wu (2026) and are not reproduced in
this repository.

## Why this note exists

`bias-lens` asks whether an AI-text detector measures style rather than source.
A closely related validity problem appears when the object being evaluated is
historical: an LLM trained on text published after the events it is asked about
can "know" outcomes it should not know. The score looks predictive, but the
information set is contaminated. He, Lv, Manela, and Wu (2026) call this
lookahead bias or training leakage and show that it cannot be removed by
prompting the model to ignore the future.

For `bias-lens`, the immediate lesson is narrower than "retrain a model": any
claim that a score, flag rate, or style gap is stable across time must state the
model's training cutoff and the vintage of the text it was evaluated on. A
register gap (formal versus casual) is not a temporal gap, and a temporal gap
is not evidence of authorship.

## 1. The contamination problem

If a model's pretraining corpus includes documents from after the event date,
then an evaluation on that event measures a mixture of prediction and memory.
The contamination term depends on how much of the evaluation sample was in
training data and how much more accurate the model is on familiar text. A date
instruction changes the prompt, not the weights. In the paper's
Congressional-bill exercise, GPT-4o exactly completed nearly the same number of
bill descriptions with and without a "do not use information after the
introduction date" prompt (330 versus 344). On 2019 financial headlines, exact
completion was 60 without the instruction and 73 with it. The direction is not
reliable; the leakage is still there.

## 2. The chronologically consistent alternative

The paper trains two families of year-specific models:

- **ChronoBERT** — an encoder based on a ModernBERT-style architecture (RoPE,
  flash attention), trained only with masked language modeling, no NSP. It uses
  FineWeb-Edu documents filtered at score > 2. ChronoBERT1999 is trained on 460B
  tokens for more than 70 epochs; the series runs to 2024 (about 525B tokens by
  2024). The 1999 model has 149M parameters and a 1024-token context.
- **ChronoGPT** — a decoder adapted from nanoGPT (RoPE, QK-Norm, skip
  connections, FlexAttention), initialized from 1999 with 70B tokens and then
  updated incrementally each year through 2024. The model has 1,552M parameters
  and a 1792-token context.

The point is not that these are the best possible models. The point is that each
vintage's information set is defined by the year, so a 2007 evaluation can be
run with a 2007 model rather than a 2024 model.

## 3. Two chronological consistency tests

The paper uses two probes that can be run without a downstream task:

1. **Date-specific facts.** Ask questions whose correct answer changes with the
   cutoff, or predict events before and after the cutoff. For U.S. presidential
   predictions, ChronoBERT hits 68/83 in pre-cutoff years and 1/73 in post-cutoff
   years; ChronoGPT shows a similar pattern.
2. **Neologisms.** Track the probability of 300 words before their first known
   use. A model that has seen the future assigns non-trivial probability to a
   word before it existed in the training period. A chronologically consistent
   model should stay near its pre-introduction baseline.

These are the temporal analogues of a leakage probe: they test whether the model
behaves as if it only knows what it should know. They are not a proof that every
downstream application is uncontaminated.

## 4. Language quality is not the same as downstream validity

The paper reports that chronological constraints do not destroy language
ability: ChronoBERT2024 reaches 85.54 on GLUE, ChronoBERT1999 84.71, above BERT
(84.52) and FinBERT (76.41) and near ModernBERT (88.40); ChronoGPT improves from
77.42 (1999) to 81.63 (2024). GLUE plateaus around the mid-80s, and ChronoGPT's
HellaSwag score at 40B tokens (37%) is below GPT-2 XL (48%), so there is a cost
in commonsense reasoning.

More importantly for evaluation, the downstream result need not move with
language-model loss. In the asset-pricing application, the authors build daily
news embeddings, run Fama–MacBeth plus ridge cross-sectional regressions, and
form decile long-short portfolios. Over 2008-01 to 2023-07, the H-L annualized
Sharpe ratio is 4.80 for ChronoBERT t−1, 4.64 for ChronoBERT t, 4.92 for
ChronoGPT t−1, 4.72 for ChronoGPT t, 4.90 for Llama 3.1, 4.57 for GPT-2 XL,
4.60 for ModernBERT, 4.18 for BERT, 3.86 for FinBERT, and 3.42 for StoriesLM.
A lower perplexity on 2007 news (ChronoGPT2024 16.07 versus ChronoGPT2007 18.44)
does not imply a better portfolio; the newer model can lose the "era context"
that the application needs.

The authors' conclusion is that lookahead bias is model- and application-specific
and can be modest, because a regression on top of embeddings can compensate for
weaker language understanding. That is a reason to measure the downstream
quantity, not a reason to ignore the cutoff.

## 5. What this means for bias-lens

`bias-lens` audits AI-text detectors on a fixed corpus and a fixed generator. It
does not currently make temporal claims. The temporal protocol is therefore a
guard for future claims and for the corpus itself:

- If the human or AI text in an audit was published before a generator's
  training cutoff, the generator may have memorized it. The audit must report
  the cutoff or say it is unknown.
- If an audit compares "older" and "newer" text, a difference in flag rate can
  be a change in topic, register, or model vintage. It cannot be read as a
  change in authorship without holding the generator and the sampling frame
  fixed.
- A detector's AUC on historical text is not a prediction result unless the
  detector was trained only on text available at that time.

## 6. Reporting checklist (T1–T5)

- **T1 — State the training cutoff.** For every model, report name, version,
  cutoff if known, and whether the cutoff is documented or inferred. "Unknown"
  is an acceptable entry; silence is not.
- **T2 — Define the vintage.** For a time-indexed evaluation, define the
  vintage (the set of documents available at time t) and verify that the model
  version used for time t does not contain later documents.
- **T3 — Run a chronology probe.** Report at least one date-fact probe and, if
  possible, a neologism probe. Report pre- and post-cutoff performance
  separately.
- **T4 — Do not accept a prompt as a fix.** A date instruction is a prompt
  setting, not a leakage control. Report the prompt and still report the probe.
- **T5 — Separate language quality from downstream validity.** Report the
  language-model metric and the downstream metric separately. A lower loss is
  not evidence that a downstream estimate is less biased.

## Scope and limits

The models discussed here are smaller than current frontier models, trained on
a restricted public corpus; the asset-pricing results depend on a specific
sample, portfolio construction, and embedding average. The paper itself reports
that the bias is model- and application-specific. This note adds no temporal
detector to `bias-lens`; it only states the conditions under which a temporal
claim would be licit.

## Reference

He, Songrun, Linying Lv, Asaf Manela, and Jimmy Wu. “Chronologically Consistent
Large Language Models.” *Journal of Financial Economics* 185 (2026) 104374.
https://doi.org/10.1016/j.jfineco.2026.104374.