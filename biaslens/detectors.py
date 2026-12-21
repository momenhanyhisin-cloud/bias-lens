"""Three baseline detectors, one per family of mechanism in current use.

  D1 char n-gram perplexity   <- the perplexity half of GPTZero
  D2 sentence-length burstiness <- the burstiness half of GPTZero
  D3 stylometric features + LR  <- the academic classifier line

All three depend on numpy only, all three return a score, and all three can say
what they looked at.
"""

from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass

import numpy as np

from .text import sentences, tokenize


def cv(xs: list[float]) -> float:
    """Coefficient of variation: sd / mean."""
    if len(xs) < 2:
        return 0.0
    m = sum(xs) / len(xs)
    if m == 0:
        return 0.0
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1)) / m


def auc(y_true: np.ndarray, scores: np.ndarray) -> float:
    """Rank-based AUC with average ranks for ties."""
    y_true = np.asarray(y_true)
    scores = np.asarray(scores, float)
    pos = scores[y_true == 1]
    neg = scores[y_true == 0]
    if len(pos) == 0 or len(neg) == 0:
        return 0.5
    combined = np.r_[pos, neg]
    order = np.argsort(combined, kind="mergesort")
    ranks = np.empty(len(order), float)
    ranks[order] = np.arange(1, len(order) + 1)
    for v in np.unique(combined):
        idx = np.where(combined == v)[0]
        if len(idx) > 1:
            ranks[idx] = ranks[idx].mean()
    r_pos = ranks[:len(pos)].sum()
    return float((r_pos - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


class CharNgramDetector:
    """Character 5-gram language model fitted on human text.

    Score = negative mean log-likelihood. The lower the likelihood under a model
    of human prose, the more "machine" the detector thinks the text is.
    """

    name = "D1_char_ngram"

    def __init__(self, n: int = 5, alpha: float = 0.1):
        self.n = n
        self.alpha = alpha
        self.counts: Counter = Counter()
        self.contexts: Counter = Counter()
        self.vocab: set[str] = set()

    def fit(self, texts: list[str]) -> "CharNgramDetector":
        for t in texts:
            s = " " + " ".join(t.lower().split()) + " "
            self.vocab.update(s)
            for i in range(len(s) - self.n + 1):
                g = s[i:i + self.n]
                self.counts[g] += 1
                self.contexts[g[:-1]] += 1
        return self

    def per_char_nlls(self, text: str) -> list[float]:
        """Negative log-likelihood for each predicted character (ngram step)."""
        if not self.vocab:
            raise RuntimeError("CharNgramDetector.score() called before fit()")
        s = " " + " ".join(text.lower().split()) + " "
        V = max(len(self.vocab), 1)
        out: list[float] = []
        for i in range(len(s) - self.n + 1):
            g = s[i:i + self.n]
            p = (self.counts[g] + self.alpha) / (self.contexts[g[:-1]] + self.alpha * V)
            out.append(-math.log(p))
        return out

    def score(self, text: str) -> float:
        vals = self.per_char_nlls(text)
        if not vals:
            return 0.0
        return sum(vals) / len(vals)


class BurstinessDetector:
    """Sentence-length variation. AI prose is often flatter, so score = 1 / CV."""

    name = "D2_burstiness"

    def fit(self, texts: list[str]) -> "BurstinessDetector":
        return self

    def score(self, text: str) -> float:
        lens = [len(tokenize(s)) for s in sentences(text)]
        c = cv([float(x) for x in lens])
        return 1.0 / c if c > 1e-9 else 1e9


def mtld(tokens: list[str], threshold: float = 0.72) -> float:
    """Mean segmental type-token ratio; less length-sensitive than raw TTR."""
    if len(tokens) < 10:
        return float(len(tokens))

    def one(seq):
        factors, types, n = 0.0, set(), 0
        for t in seq:
            n += 1
            types.add(t)
            if len(types) / n <= threshold:
                factors += 1
                types, n = set(), 0
        if n > 0:
            left = len(types) / n
            if left < 1.0:
                factors += (1 - left) / (1 - threshold)
        return len(seq) / factors if factors else float(len(seq))

    return 0.5 * (one(tokens) + one(tokens[::-1]))


FEATURE_NAMES = [
    "mean_sent_len", "sd_sent_len", "mtld", "nominalization",
    "hedge_rate", "first_person", "comma_rate", "semicolon_rate",
    "clause_rate", "long_word_rate", "digit_rate", "type_len",
]

HEDGES = {"may", "might", "could", "possibly", "probably", "perhaps",
          "seem", "appears", "suggest", "likely", "generally", "somewhat",
          "relatively", "approximately", "often", "usually"}
FIRST_PERSON = {"i", "we", "my", "our", "me", "us", "i'm", "we're"}
CLAUSE = {"that", "which", "who", "because", "although", "while", "if",
          "when", "unless", "whereas", "since"}
NOMINAL_SUFFIX = ("tion", "sion", "ment", "ness", "ity", "ance", "ence")


def featurize(text: str) -> np.ndarray:
    sents = sentences(text)
    toks = tokenize(text)
    w = [t for t in toks if t.isalpha()]
    n_w = max(len(w), 1)
    lens = [len(tokenize(s)) for s in sents]
    return np.array([
        np.mean(lens) if lens else 0.0,
        np.std(lens) if len(lens) > 1 else 0.0,
        mtld(w) / 100.0,
        sum(1 for x in w if len(x) > 5 and x.endswith(NOMINAL_SUFFIX)) / n_w,
        sum(1 for x in w if x in HEDGES) / n_w,
        sum(1 for x in w if x in FIRST_PERSON) / n_w,
        text.count(",") / n_w,
        text.count(";") / n_w,
        sum(1 for x in w if x in CLAUSE) / max(len(sents), 1),
        sum(1 for x in w if len(x) >= 8) / n_w,
        sum(1 for x in w if x.isdigit()) / n_w,
        np.mean([len(x) for x in w]) if w else 0.0,
    ], dtype=float)


class StyloLR:
    """12 stylometric features + hand-written L2 logistic regression.

    Written by hand rather than imported from sklearn so that the weights can be
    read out and used for attribution.
    """

    name = "D3_stylo_lr"

    def __init__(self, l2: float = 0.05, lr: float = 0.5, epochs: int = 800):
        self.l2, self.lr, self.epochs = l2, lr, epochs
        self.w: np.ndarray | None = None
        self.mu: np.ndarray | None = None
        self.sd: np.ndarray | None = None

    def fit(self, human: list[str], ai: list[str]) -> "StyloLR":
        X = np.array([featurize(t) for t in human] + [featurize(t) for t in ai])
        y = np.r_[np.zeros(len(human)), np.ones(len(ai))]
        self.mu = X.mean(0)
        self.sd = X.std(0)
        self.sd[self.sd == 0] = 1.0
        Xs = (X - self.mu) / self.sd
        Xs = np.c_[Xs, np.ones(len(Xs))]
        w = np.zeros(Xs.shape[1])
        for _ in range(self.epochs):
            p = 1 / (1 + np.exp(-Xs @ w))
            g = Xs.T @ (p - y) / len(y) + self.l2 * np.r_[w[:-1], 0.0]
            w -= self.lr * g
        self.w = w
        return self

    def score(self, text: str) -> float:
        assert self.w is not None
        x = (featurize(text) - self.mu) / self.sd
        x = np.r_[x, 1.0]
        return float(1 / (1 + np.exp(-x @ self.w)))

    def contributions(self, text: str, top: int = 3) -> list[tuple[str, float]]:
        """Local attribution for a linear model: w_i * z_i, positive pushes to AI."""
        assert self.w is not None
        x = (featurize(text) - self.mu) / self.sd
        contrib = self.w[:-1] * x
        order = np.argsort(-np.abs(contrib))[:top]
        return [(FEATURE_NAMES[i], float(contrib[i])) for i in order]


@dataclass
class Threshold:
    value: float
    direction: int      # +1 means higher score = more like AI


def calibrate(detector, human_calib: list[str], ai_calib: list[str],
              target_fpr: float = 0.05) -> Threshold:
    """Pick a threshold so that roughly target_fpr of human text is flagged.

    Direction comes from AUC, so a detector whose polarity is backwards still
    works. The k-th largest value is used rather than an interpolated quantile:
    with 5 calibration items an interpolated 0.95 quantile yields a 20% false
    positive rate, which is not what "5%" should mean.
    """
    hs = np.array([detector.score(t) for t in human_calib])
    as_ = np.array([detector.score(t) for t in ai_calib])
    y = np.r_[np.zeros(len(hs)), np.ones(len(as_))]
    a = auc(y, np.r_[hs, as_])
    d = 1 if a >= 0.5 else -1
    hs = np.sort(hs * d)
    k = max(1, int(round(target_fpr * len(hs))))
    thr = float(hs[-k - 1]) if len(hs) > k else float(hs[0]) - 1e-9
    return Threshold(thr, d)


def decide(detector, thr: Threshold, text: str) -> bool:
    return detector.score(text) * thr.direction > thr.value
