"""CLI: python -m biaslens <audit|plots|score|skill>."""

from __future__ import annotations

import argparse
import json
import sys


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="biaslens",
                                 description="Counterfactual style audit for AI-text detectors.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("audit", help="run the audit and write results/audit.json")
    sub.add_parser("plots", help="render figures to figures/")
    sub.add_parser("skill", help="report D1 skill against a char-unigram baseline")

    mf = sub.add_parser("manifest", help="write or verify results/manifest.json")
    mf.add_argument("--root", default=".")
    mf.add_argument("--out", default="results/manifest.json")
    mf.add_argument("--check")

    sc = sub.add_parser("score", help="score one text with all three detectors")
    sc.add_argument("text", nargs="?", help="text to score; omit to read stdin")
    sc.add_argument("--json", action="store_true", help="emit JSON instead of a table")

    args = ap.parse_args(argv)

    if args.cmd == "audit":
        from .audit import main as run
        run()
        return 0

    if args.cmd == "plots":
        from .plots import main as run
        run()
        return 0

    if args.cmd == "skill":
        from .skill import main as run
        run()
        return 0

    if args.cmd == "manifest":
        from .manifest import main as run
        return run(["--root", args.root, "--out", args.out] + (["--check", args.check] if args.check else []))

    if args.cmd == "score":
        from .audit import build
        from .detectors import decide
        text = args.text if args.text is not None else sys.stdin.read()
        if not text.strip():
            print("empty input", file=sys.stderr)
            return 2
        dets, thrs, *_ = build()
        rows = []
        for d, t in zip(dets, thrs):
            s = d.score(text)
            rows.append({"detector": d.name, "score": round(float(s) * t.direction, 4),
                         "flagged": bool(decide(d, t, text))})
        if args.json:
            print(json.dumps(rows, ensure_ascii=False, indent=2))
        else:
            print(f"{'detector':18s} {'score':>8s}  flagged")
            for r in rows:
                print(f"{r['detector']:18s} {r['score']:8.3f}  {'AI' if r['flagged'] else '-'}")
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
