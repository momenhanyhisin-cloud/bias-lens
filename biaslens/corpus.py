"""Corpus loading.

Human text is harvested from real documents only - never written by hand, never
rewritten. AI text comes from data/ai_samples.json, pinned to disk so that anyone
who clones this repo gets the same samples and therefore the same numbers.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"

_HEADER = re.compile(r"(?im)^\s*(CVPR\s+20\d\d.*|CONFIDENTIAL.*)\s*$")
_LINENO = re.compile(r"(?m)^\s*\d{1,3}\s{2,}")


def clean(text: str) -> str:
    text = _HEADER.sub("", text)
    text = _LINENO.sub("\n", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    return text


def _ok(seg: str, lo: int = 60, hi: int = 200) -> bool:
    if not (lo <= len(seg.split()) <= hi):
        return False
    if re.search(r"[\u4e00-\u9fff]", seg):
        return False
    letters = sum(c.isalpha() for c in seg)
    if letters / max(len(seg), 1) < 0.65:
        return False
    if seg.count("=") > 2 or seg.count("(") > 4:
        return False
    if not seg.rstrip().endswith((".", "。", "!", "?")):
        return False
    return True


def harvest(path: Path, limit: int, stride: int = 3, skip_chars: int = 0,
            drop_prefixes: tuple[str, ...] = ()) -> list[str]:
    """Cut paragraphs, then take every stride-th one so segments span the document."""
    text = clean(path.read_text(encoding="utf-8", errors="ignore"))[skip_chars:]
    blocks = re.split(r"\n\s*\n", text)
    segs: list[str] = []
    for b in blocks:
        if drop_prefixes and any(b.lstrip().startswith(p) for p in drop_prefixes):
            continue
        sents = re.split(r"(?<=[.!?])\s+", " ".join(b.split()))
        buf = ""
        for s in sents:
            buf = (buf + " " + s).strip()
            if _ok(buf):
                segs.append(buf)
                buf = ""
            elif len(buf.split()) > 200:
                buf = ""
    return segs[::stride][:limit]


def load_ai(name: str = "ai_samples.json") -> dict[str, list[dict]]:
    path = DATA / name
    if not path.exists():
        raise FileNotFoundError(f"missing AI samples: {path}")
    return json.loads(path.read_text(encoding="utf-8"))
