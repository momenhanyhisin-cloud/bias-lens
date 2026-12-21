# Agentic evaluation threats: what changes when the object is a system

Status: design note. It records threats that an agentic evaluation adds to the
bias-lens audit. It reports no new numbers and changes no detector.

Source: van Duijn, van der Meer, Plaat and van Stein, *Agentic Large Language
Models* (arXiv:2610.13455v1), chapters 1, 3, 4, 6, 9, 15, 16, 19 and 22. Page
numbers below are PDF pages.

## Why this note exists

bias-lens audits a detector on text: one model writes, the detector scores, the
source is held constant. The audit is clean at that layer. The book shows that
once a model is placed in a harness and allowed to use tools, memory or other
agents, the measured object is no longer the bare model. An unknown share of
the score then belongs to the system, not to the model's "authorship" or
"style". This note lists the threats to keep out of bias-lens claims.

## 1. The object is model + harness

An agentic LLM is a language model plus a harness that builds prompts, calls
tools, keeps state and decides when to stop (pp. 15–18, 199–200). What counts
as behaviour depends on the system's affordances: for a bare model it is the
token output, for an agent it includes the intermediate actions (p. 288).

For bias-lens: the current audit measures text only. Any conclusion must stay
at that layer, stated as "this detector, on these samples, flags this register".
It is not evidence about the model's inner style or about an agent that wrote
the text through a multi-step pipeline.

## 2. Prompt, hyper-parameter and seed fragility

Small changes in prompt wording, example order, hyper-parameters or random
seeds can move LLM results substantially; the book asks for repeated runs and
reported variation (pp. 139–141). Dynamic harnesses add another source: prompt
and training targets change with feedback, and stable convergence is still an
open area (pp. 199–201).

Audit clause to adopt: any detector or judge score reported in the repository
must state how many seeds or prompt variants it was run with. A single run is
a demonstration, not an estimate.

## 3. Emergence may be a metric artefact

Claims of "emergent abilities" can come from discontinuous scoring rules such as
exact match rather than from an abrupt change in capability (pp. 89–90).
If bias-lens ever compares flag rates across model sizes, the metric's
continuity is itself a variable to check first.

## 4. Construct validity of behaviour

Experiments imported from human psychology assume an embodied subject with a
continuous self. LLMs do not obviously have one, so observable outcomes and
underlying mechanisms must be argued separately (pp. 288–289). The book
distinguishes three levels of evidence: behavioural (test scores), representational
(probes) and mechanistic (ablation, patching, steering), and treats only the
third as strong evidence for a cognitive claim (p. 425).

For bias-lens: AUC and flag rate are behavioural evidence. Reading them as
"the detector knows authorship" or "the model has a style" would be a claim at
a higher level than the data can carry.

## 5. Synthetic text amplifies whatever the generator already over-represents

Synthetic data can collapse diversity, amplify the teacher's biases and
contaminate benchmarks if the generator has seen them (pp. 374–376). If the
audit corpus is ever expanded with model-generated text, the generation seed,
prompt, model and filtering rule must be logged and the corpus must keep a
real-text anchor.

## What would count as a useful next check

1. Rerun the existing audit under at least three seeds or prompt orderings and
   report the spread of the D1 register gap. If the interval still touches
   zero, keep the current wording.
2. Add a system-description block to the audit report template: bare model or
   harness, interaction style, tools and memory on or off (pp. 197, 228).
3. If a human-spoken comparison is added later, record it as a separate corpus
   and do not pool it with the textbook sample.

None of these is implemented here. They are proposals for the next audit round.