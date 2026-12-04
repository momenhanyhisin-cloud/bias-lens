"""Three figures: flag rate by register, D3's weights, and the burstiness overlap."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["svg.fonttype"] = "none"   # keep text as text: searchable, small
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "figures"
STYLES = ["formal", "neutral", "casual"]


def _save(fig, stem: str):
    for ext in ("png", "svg"):
        fig.savefig(OUT / f"{stem}.{ext}", dpi=180 if ext == "png" else None)
    plt.close(fig)
    return OUT / f"{stem}.png"


def fig_flagrate(res: dict):
    dets = res["detectors"]
    labels = [d["name"].replace("_", " ") for d in dets]
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    x = np.arange(len(dets))
    w = 0.26
    for i, st in enumerate(STYLES):
        ax.bar(x + (i - 1) * w, [d["tpr_by_style"][st] for d in dets], w, label=st)
    ax.axhline(0.05, ls="--", lw=1, color="grey")
    ax.text(len(dets) - 0.5, 0.07, "human FPR = 5%", fontsize=8, color="grey", ha="right")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylabel("flagged as AI")
    ax.set_ylim(0, 1.12)
    ax.set_title("Same source, three registers: detection rate swings with style", fontsize=11)
    ax.legend(title="register", fontsize=8, ncol=3, loc="upper left")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    return _save(fig, "flag_rate_by_style")


def fig_weights(res: dict):
    w = res["detail"]["D3_stylo_lr"]["weights"]
    if not w:
        raise RuntimeError("no weights in results; run `python -m biaslens audit` first")
    names = [k for k, _ in w]
    vals = [v for _, v in w]
    order = np.argsort(np.abs(vals))[::-1]
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    ax.barh([names[i] for i in order][::-1], [vals[i] for i in order][::-1],
            color=["#c44" if vals[i] > 0 else "#48a" for i in order][::-1])
    ax.axvline(0, color="k", lw=0.8)
    ax.set_xlabel("logistic weight  (+ pushes toward 'AI')")
    ax.set_title("What D3 actually keys on", fontsize=11)
    ax.tick_params(labelsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    return _save(fig, "stylo_weights")


def fig_burstiness():
    """Human vs three AI registers: the distributions overlap, which is why D2 fails."""
    from .audit import load_human_pool
    from .corpus import load_ai
    from .detectors import cv
    from .text import sentences, tokenize

    def one(t):
        return cv([float(len(tokenize(s))) for s in sentences(t)])

    groups = {"human": [one(t) for t in load_human_pool()]}
    for st in STYLES:
        groups[st] = [one(x["text"]) for x in load_ai()["audit"] if x["style"] == st]

    fig, ax = plt.subplots(figsize=(7.0, 3.4))
    keys = ["human"] + STYLES
    ax.boxplot([groups[k] for k in keys], tick_labels=["human"] + [f"AI-{k}" for k in STYLES])
    ax.set_ylabel("sentence-length CV")
    ax.set_title("Burstiness overlaps everywhere - why D2 cannot separate", fontsize=11)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    return _save(fig, "burstiness")


def main() -> None:
    OUT.mkdir(exist_ok=True)
    res = json.loads((ROOT / "results" / "audit.json").read_text(encoding="utf-8"))
    for p in (fig_flagrate(res), fig_weights(res), fig_burstiness()):
        print("wrote", p)


if __name__ == "__main__":
    main()
