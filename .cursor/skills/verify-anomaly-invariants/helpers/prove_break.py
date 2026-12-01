#!/usr/bin/env python3
"""Prove check_invariants.py catches a broken severity threshold."""

from __future__ import annotations

import json
import sys
from pathlib import Path

HELPERS = Path(__file__).resolve().parent
ROOT = HELPERS.parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HELPERS))

import check_invariants as checker  # noqa: E402
import src.anomaly_detection as ad  # noqa: E402


def broken_severity(deviation_pct: float) -> str:
    # Moves the high boundary from >100 to >200 so a 150% spike is mislabeled.
    if deviation_pct > 200:
        return "high"
    if deviation_pct > 50:
        return "medium"
    return "low"


def main() -> int:
    healthy = checker.run_all()
    if not healthy["ok"]:
        print(json.dumps({"error": "baseline already failing", "healthy": healthy}, indent=2))
        return 2

    original = ad._severity
    ad._severity = broken_severity
    try:
        broken = checker.run_all()
    finally:
        ad._severity = original

    caught = (not broken["ok"]) and bool(broken["failures"].get("severity_partition"))
    print(
        json.dumps(
            {
                "baseline_ok": healthy["ok"],
                "broken_ok": broken["ok"],
                "caught_severity_break": caught,
                "broken_failures": broken["failures"],
            },
            indent=2,
        )
    )
    return 0 if caught else 1


if __name__ == "__main__":
    raise SystemExit(main())
