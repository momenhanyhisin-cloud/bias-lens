"""Sentence and token splitting. Kept independent from other projects on purpose."""

from __future__ import annotations

import re

ABBREV = {"mr", "mrs", "ms", "dr", "prof", "st", "vs", "etc", "e.g", "i.e",
          "fig", "figs", "eq", "sec", "tab", "cf", "al", "no", "pp", "vol",
          "univ", "dept", "inst", "jr", "sr", "inc", "ltd", "est", "approx",
          "min", "max", "avg", "ref", "refs", "ch", "chs", "app", "assoc", "thm"}

_END = {".", "!", "?", "。", "！", "？"}
_CLOSERS = set(".!?\"'”’)")
_WORD = re.compile(r"[A-Za-z]+(?:['’-][A-Za-z]+)*|\d+(?:[.,]\d+)*|[\u4e00-\u9fff]")
_TAIL = re.compile(r"([A-Za-z][A-Za-z.]*)\s*$")


def sentences(text: str) -> list[str]:
    out, i, n = [], 0, len(text)
    start = 0
    while i < n:
        ch = text[i]
        if ch in _END:
            # 3.14 is not a sentence boundary
            if ch == "." and 0 < i < n - 1 and text[i - 1].isdigit() and text[i + 1].isdigit():
                i += 1
                continue
            if ch == ".":
                m = _TAIL.search(text[start:i])
                prev = m.group(1).lower().rstrip(".") if m else ""
                if prev in ABBREV or (len(prev) == 1 and prev.isalpha()):
                    i += 1
                    continue
            j = i + 1
            while j < n and text[j] in _CLOSERS:
                j += 1
            seg = text[start:j].strip()
            if seg:
                out.append(seg)
            start = j
            i = j
            continue
        i += 1
    tail = text[start:].strip()
    if tail:
        out.append(tail)
    return out


def tokenize(text: str) -> list[str]:
    return [t.lower() for t in _WORD.findall(text)]


def words(text: str) -> list[str]:
    return [t.lower() for t in _WORD.findall(text) if t.isalpha()]
