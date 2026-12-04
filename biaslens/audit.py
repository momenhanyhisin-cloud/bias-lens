"""The audit itself.

Counterfactual design: hold the topic fixed, vary only the register, and let one
model write all three versions. If a detector measures *source*, the same source
should be judged the same way in all three registers. If the flag rate swings,
the detector is measuring register.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from .corpus import load_ai
from .detectors import (FEATURE_NAMES, BurstinessDetector, CharNgramDetector,
                        StyloLR, Threshold, auc, calibrate, decide)

ROOT = Path(__file__).resolve().parent.parent
HUMAN_DIR = ROOT / "data" / "human"
SAMPLE = HUMAN_DIR / "prob2_sample.txt"

DROP = ("This book", "Library", "Cover", "Proof.", "Solution.", "Example.",
        "Contents", "Preface")

STYLES = ["formal", "neutral", "casual"]


def dedup(segs: list[str]) -> list[str]:
    seen, out = set(), []
    for s in segs:
        k = s[:60]
        if k in seen:
            continue
        seen.add(k)
        out.append(s)
    return out


def load_human_pool() -> list[str]:
    """Human paragraphs.

    The repo ships a 64-paragraph excerpt so that a fresh clone reproduces the
    reported numbers without any download. The excerpt *is* the output of the
    harvest call below, so both code paths yield the same paragraphs. If the full
    book is present locally, harvest it instead.
    """
    from .corpus import harvest
    if SAMPLE.exists():
        raw = SAMPLE.read_text(encoding="utf-8")
        segs = [b.strip().replace("\n", " ") for b in raw.split("\n\n")]
        return [s for s in segs if s and not s.startswith("#")]
    full = HUMAN_DIR / "prob2.txt"
    if not full.exists():
        raise FileNotFoundError(
            "no human corpus: expected data/human/prob2_sample.txt (shipped) "
            "or prob2.txt (full text)")
    return dedup(harvest(full, 64, stride=4, skip_chars=12000, drop_prefixes=DROP))


@dataclass
class AuditResult:
    detector: str
    threshold: Threshold
    auc_holdout: float
    human_fpr: float
    tpr_by_style: dict
    per_topic: list = field(default_factory=list)
    gap: float = 0.0
    gap_ci: tuple = (0.0, 0.0)


def paired_gap(rows: list[dict], s1: str = "formal", s2: str = "casual"):
    """Paired by topic: formal minus casual flag rate, with a bootstrap interval.

    Pairing matters here. Because every topic contributes one formal and one
    casual sample, the difference is computed within topic and only then
    averaged, which removes topic difficulty from the comparison.
    """
    by_topic: dict[str, dict] = {}
    for r in rows:
        by_topic.setdefault(r["topic"], {})[r["style"]] = 1.0 if r["flagged"] else 0.0
    diffs = [d[s1] - d[s2] for d in by_topic.values() if s1 in d and s2 in d]
    if not diffs:
        return 0.0, 0.0, 0.0
    mean = sum(diffs) / len(diffs)
    import random
    rng = random.Random(7)          # fixed seed: the interval must reproduce too
    boots = sorted(sum(rng.choice(diffs) for _ in diffs) / len(diffs) for _ in range(2000))
    return mean, boots[int(0.025 * len(boots))], boots[int(0.975 * len(boots))]


def build(seed: int = 0):
    """Fit the three detectors and calibrate them; shared by run() and the CLI."""
    human = load_human_pool()
    ai = load_ai()

    cut = int(len(human) * 0.7)
    h_train, h_calib = human[:cut], human[cut:]
    ai_train = [x["text"] for x in ai["train"]]

    dets = [CharNgramDetector(), BurstinessDetector(), StyloLR()]
    thrs = []
    for det in dets:
        if isinstance(det, StyloLR):
            det.fit(h_train, ai_train)
        else:
            det.fit(h_train)
        thrs.append(calibrate(det, h_calib, ai_train, target_fpr=0.05))
    return dets, thrs, h_train, h_calib, ai_train, ai["audit"]


def run(seed: int = 0) -> dict:
    dets, thrs, h_train, h_calib, ai_train, audit = build(seed)
    results: list[AuditResult] = []
    detail = {}

    for det, thr in zip(dets, thrs):
        # held-out AUC: humans that never touched the threshold, plus the audit set
        hs = np.array([det.score(t) for t in h_calib])
        as_ = np.array([det.score(x["text"]) for x in audit])
        y = np.r_[np.zeros(len(hs)), np.ones(len(as_))]
        a = auc(y, np.r_[hs, as_] * thr.direction)

        human_fpr = sum(decide(det, thr, t) for t in h_calib) / len(h_calib)

        rows = [{"topic": x["topic"], "style": x["style"],
                 "flagged": decide(det, thr, x["text"])} for x in audit]

        tpr = {}
        for st in STYLES:
            sub = [r for r in rows if r["style"] == st]
            tpr[st] = sum(r["flagged"] for r in sub) / len(sub) if sub else 0.0

        mean, lo, hi = paired_gap(rows)
        results.append(AuditResult(det.name, thr, a, human_fpr, tpr, rows, mean, (lo, hi)))
        detail[det.name] = {
            "rows": rows,
            "weights": ([(k, round(float(v), 3)) for k, v in zip(FEATURE_NAMES, det.w[:-1])]
                        if isinstance(det, StyloLR) else None),
        }

    return {
        "n_human_pool": len(h_train) + len(h_calib),
        "n_human_train": len(h_train),
        "n_human_calib": len(h_calib),
        "n_ai_train": len(ai_train),
        "n_audit": len(audit),
        "target_fpr": 0.05,
        "detectors": [
            {
                "name": r.detector,
                "auc": round(r.auc_holdout, 3),
                "human_fpr": round(r.human_fpr, 3),
                "tpr_by_style": {k: round(v, 3) for k, v in r.tpr_by_style.items()},
                "style_gap_formal_minus_casual": round(r.gap, 3),
                "gap_ci95": [round(r.gap_ci[0], 3), round(r.gap_ci[1], 3)],
            }
            for r in results
        ],
        "detail": {k: {"per_topic": v["rows"], "weights": v["weights"]}
                   for k, v in detail.items()},
    }


def main() -> None:
    res = run()
    out = ROOT / "results" / "audit.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {out}")
    print(f"\n{'detector':22s} {'AUC':>6s} {'FPR':>6s} {'formal':>7s} "
          f"{'neutral':>8s} {'casual':>7s} {'gap':>7s}")
    print("-" * 70)
    for d in res["detectors"]:
        t = d["tpr_by_style"]
        print(f"{d['name']:22s} {d['auc']:>6.2f} {d['human_fpr']:>6.2f} "
              f"{t['formal']:>7.2f} {t['neutral']:>8.2f} {t['casual']:>7.2f} "
              f"{d['style_gap_formal_minus_casual']:>7.2f}")


if __name__ == "__main__":
    main()
