"""D1 skill diagnostic against a character-unigram baseline.

Proposal B1 in ``docs/proper-scoring-and-skill.md``: report how much of D1's
score survives subtracting the difficulty of the text itself. The unigram
model is fitted on exactly the same reference corpus as D1, so the only
difference between the two losses is the 5-character context.

    skill_D1(text) = 1 - NLL_D1(text) / NLL_unigram(text)

0 means no better than letter frequencies, 1 would be perfect, negative means
worse than the unigram. This module writes ``results/skill.json`` and does not
touch ``results/audit.json`` or any flag rate.
"""

from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path

import numpy as np

from .audit import ROOT, STYLES, build
from .detectors import CharNgramDetector

DEFINITION = "skill_D1(text) = 1 - NLL_D1(text) / NLL_unigram(text)"


class CharUnigramBaseline:
    """Order-0 character model with the same normalisation and smoothing as D1."""

    def __init__(self, alpha: float = 0.1):
        self.alpha = alpha
        self.counts: Counter = Counter()
        self.vocab: set[str] = set()
        self.total = 0

    def fit(self, texts: list[str]) -> "CharUnigramBaseline":
        for t in texts:
            s = " " + " ".join(t.lower().split()) + " "
            self.vocab.update(s)
            self.counts.update(s)
            self.total += len(s)
        return self

    def per_char_nlls(self, text: str) -> list[float]:
        if self.total == 0:
            raise RuntimeError("CharUnigramBaseline.per_char_nlls() called before fit()")
        s = " " + " ".join(text.lower().split()) + " "
        V = max(len(self.vocab), 1)
        denom = self.total + self.alpha * V
        return [-math.log((self.counts[ch] + self.alpha) / denom) for ch in s]

    def score(self, text: str) -> float:
        vals = self.per_char_nlls(text)
        return sum(vals) / len(vals) if vals else 0.0


def _stats(det, baseline, texts: list[str]) -> dict:
    d1_means = np.array([det.score(t) for t in texts], dtype=float)
    uni_means = np.array([baseline.score(t) for t in texts], dtype=float)
    d1_chars = [v for t in texts for v in det.per_char_nlls(t)]
    uni_chars = [v for t in texts for v in baseline.per_char_nlls(t)]
    skill = 1.0 - float(d1_means.mean()) / float(uni_means.mean())
    return {
        "n": len(texts),
        "nll_d1_mean": round(float(d1_means.mean()), 4),
        "nll_unigram_mean": round(float(uni_means.mean()), 4),
        "skill_d1": round(skill, 4),
        "nll_d1_median_char": round(float(np.median(d1_chars)), 4),
        "nll_unigram_median_char": round(float(np.median(uni_chars)), 4),
    }, skill


def run(seed: int = 0) -> dict:
    dets, _thrs, h_train, _h_calib, _ai_train, audit = build(seed)
    det = next(d for d in dets if isinstance(d, CharNgramDetector))
    baseline = CharUnigramBaseline(alpha=det.alpha).fit(h_train)

    by_style = {}
    for st in STYLES:
        texts = [x["text"] for x in audit if x["style"] == st]
        by_style[st], _ = _stats(det, baseline, texts)

    per_topic = []
    for x in audit:
        d1 = det.score(x["text"])
        uni = baseline.score(x["text"])
        per_topic.append({
            "topic": x["topic"],
            "style": x["style"],
            "nll_d1": round(d1, 4),
            "nll_unigram": round(uni, 4),
            "skill_d1": round(1.0 - d1 / uni, 4),
        })

    by_key = {(r["topic"], r["style"]): r for r in per_topic}
    topics = sorted({r["topic"] for r in per_topic})
    gaps = [by_key[(t, "formal")]["skill_d1"] - by_key[(t, "casual")]["skill_d1"]
            for t in topics if (t, "formal") in by_key and (t, "casual") in by_key]
    # Same paired bootstrap as paired_gap(): resample topics, fixed seed.
    import random
    rng = random.Random(7)
    boots = sorted(sum(rng.choice(gaps) for _ in gaps) / len(gaps) for _ in range(2000))
    gap_est = sum(gaps) / len(gaps) if gaps else 0.0
    gap_ci = (boots[int(0.025 * len(boots))], boots[int(0.975 * len(boots))]) if boots else (0.0, 0.0)

    return {
        "definition": DEFINITION,
        "status": "diagnostic; does not change results/audit.json or flag rates",
        "reference_corpus": {
            "name": "human training split of data/human/prob2_sample.txt (first 70%)",
            "n_texts": len(h_train),
        },
        "smoothing": {"d1_n": det.n, "d1_alpha": det.alpha, "unigram_alpha": baseline.alpha},
        "n_audit": len(audit),
        "by_style": by_style,
        "skill_gap_formal_minus_casual": {
            "estimate": round(gap_est, 4),
            "ci95": [round(gap_ci[0], 4), round(gap_ci[1], 4)],
            "n_topics": len(gaps),
        },
        "per_topic": per_topic,
    }


def main() -> None:
    res = run()
    out = ROOT / "results" / "skill.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {out}")
    print(f"{'style':8s} {'NLL_D1':>9s} {'NLL_uni':>9s} {'skill':>8s}")
    for st in STYLES:
        r = res["by_style"][st]
        print(f"{st:8s} {r['nll_d1_mean']:>9.4f} {r['nll_unigram_mean']:>9.4f} {r['skill_d1']:>8.4f}")
    g = res["skill_gap_formal_minus_casual"]
    print(f"formal - casual skill: {g['estimate']:+.4f} "
          f"[{g['ci95'][0]:+.4f}, {g['ci95'][1]:+.4f}]")


if __name__ == "__main__":
    main()
