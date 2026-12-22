"""Run manifest: bind reported numbers to the exact files that produced them.

The optimizer/calibration note asks which run configuration produced a score.
This module adds the complementary provenance half: a small JSON manifest with
SHA-256 digests of the checked-in inputs, report and audit output, plus the
Python/numpy versions.  It does not claim the run is reproducible on another
machine; it lets a reader tell whether the file they are reading is the one the
manifest was built from.

Usage:
    python -m biaslens manifest [--root .] [--out results/manifest.json]
    python -m biaslens manifest --check results/manifest.json
"""

from __future__ import annotations

import hashlib
import json
import platform
import sys
from pathlib import Path

VERSION = "0.1.0"
DEFAULT_FILES = (
    "results/audit.json",
    "data/ai_samples.json",
    "data/human/prob2_sample.txt",
    "REPORT.md",
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(65536), b""):
            h.update(block)
    return h.hexdigest()


def build(root: str | Path = ".", files=DEFAULT_FILES) -> dict:
    root = Path(root)
    entries = {}
    absent = []
    for rel in files:
        p = root / rel
        if p.exists():
            entries[rel] = {"sha256": sha256_file(p), "bytes": p.stat().st_size}
        else:
            absent.append(rel)
    try:
        import numpy as np  # type: ignore
        numpy_version = np.__version__
    except Exception:  # pragma: no cover - numpy is a runtime dependency
        numpy_version = None
    return {
        "schema": "biaslens.manifest.v1",
        "package_version": VERSION,
        "python": platform.python_version(),
        "platform": platform.platform(),
        "numpy": numpy_version,
        "files": entries,
        "missing_optional": absent,
    }


def check(manifest: dict, root: str | Path = ".") -> dict:
    root = Path(root)
    issues = []
    for rel, meta in manifest.get("files", {}).items():
        p = root / rel
        if not p.exists():
            issues.append({"path": rel, "kind": "missing"})
            continue
        digest = sha256_file(p)
        if meta.get("sha256") != digest:
            issues.append({"path": rel, "kind": "hash_mismatch",
                           "expected": meta.get("sha256"), "actual": digest})
    return {"ok": not issues, "issues": issues, "checked": len(manifest.get("files", {}))}


def main(argv: list[str] | None = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="biaslens manifest", description="write or verify a run manifest")
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default="results/manifest.json")
    ap.add_argument("--check", help="verify an existing manifest instead of writing one")
    args = ap.parse_args(argv)
    if args.check:
        try:
            manifest = json.loads(Path(args.check).read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            print(f"manifest: {exc}", file=sys.stderr)
            return 2
        rep = check(manifest, args.root)
        for issue in rep["issues"]:
            print(f"  [{issue['kind']}] {issue['path']}")
        print("MANIFEST OK" if rep["ok"] else "MANIFEST MISMATCH")
        return 0 if rep["ok"] else 1
    data = build(args.root)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"manifest -> {out} ({len(data['files'])} file(s))")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
