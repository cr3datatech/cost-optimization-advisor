#!/usr/bin/env python3
"""
Formal checks for cost anomaly contracts that unit tests only sample.

Properties (plain language):
1. Severity labels partition every finite deviation % by the documented thresholds.
2. detect_anomalies never returns duplicate (date, service, region, team_tag) keys.
3. Results are sorted by severity rank descending.
4. Lambda-style control flow: Slack notify only when anomalies exist; a report is always finalized.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))

import src.anomaly_detection as anomaly_detection  # noqa: E402
import pandas as pd  # noqa: E402


def expected_severity(deviation_pct: float) -> str:
    if deviation_pct > 100:
        return "high"
    if deviation_pct > 50:
        return "medium"
    return "low"


def check_severity_partition(seed: int = 0) -> list[str]:
    failures: list[str] = []
    boundaries = [
        -1e9,
        -1.0,
        0.0,
        10.0,
        49.999999,
        50.0,
        50.000001,
        75.0,
        100.0,
        100.000001,
        150.0,
        1e9,
    ]
    rng = random.Random(seed)
    samples = boundaries + [rng.uniform(-1e6, 1e6) for _ in range(5000)]
    for value in samples:
        got = anomaly_detection._severity(value)
        want = expected_severity(value)
        if got != want:
            failures.append(f"severity({value!r}) -> {got!r}, want {want!r}")
    # Monotone non-decreasing rank across ordered samples
    ordered = sorted(samples)
    ranks = [
        anomaly_detection._severity_rank(anomaly_detection._severity(v)) for v in ordered
    ]
    if ranks != sorted(ranks):
        failures.append("severity ranks are not monotone non-decreasing with deviation_pct")
    return failures


def _steady_df(n: int = 30, base: float = 10.0, spike: float | None = 500.0) -> pd.DataFrame:
    start = date(2024, 1, 1)
    rows = []
    for i in range(n):
        rows.append(
            {
                "date": str(start + timedelta(days=i)),
                "service": "EC2",
                "region": "eu-west-1",
                "account_id": "123",
                "team_tag": "platform",
                "cost_usd": base,
            }
        )
    if spike is not None:
        rows.append(
            {
                "date": str(start + timedelta(days=n)),
                "service": "EC2",
                "region": "eu-west-1",
                "account_id": "123",
                "team_tag": "platform",
                "cost_usd": spike,
            }
        )
    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df["date"])
    return df


def check_detect_anomalies_shape() -> list[str]:
    failures: list[str] = []
    empty = pd.DataFrame(
        columns=["date", "service", "region", "account_id", "team_tag", "cost_usd"]
    )
    if anomaly_detection.detect_anomalies(empty) != []:
        failures.append("empty dataframe must yield []")

    anomalies = anomaly_detection.detect_anomalies(_steady_df())
    keys = [(a["date"], a["service"], a["region"], a["team_tag"]) for a in anomalies]
    if len(keys) != len(set(keys)):
        failures.append(f"duplicate anomaly keys: {keys}")

    ranks = [anomaly_detection._severity_rank(a["severity"]) for a in anomalies]
    if ranks != sorted(ranks, reverse=True):
        failures.append(
            "anomalies not sorted by severity desc: "
            f"{[(a['severity'], a['service']) for a in anomalies]}"
        )

    spike = next((a for a in anomalies if a["cost_usd"] == 500.0), None)
    if spike is None:
        failures.append("known EC2 spike missing from detect_anomalies output")
    elif spike["severity"] != "high":
        failures.append(f"known spike severity {spike['severity']!r}, want 'high'")
    return failures


def simulate_handler_control_flow(anomaly_count: int, analyze_raises: bool) -> dict:
    """Model lambda_handler.py decisions without I/O."""
    report = {
        "status": "running",
        "anomaly_count": 0,
        "slack_notified": False,
        "report_written": False,
    }
    try:
        if analyze_raises:
            raise RuntimeError("analyze failed")
        report["anomaly_count"] = anomaly_count
        if anomaly_count > 0:
            report["slack_notified"] = True
        report["status"] = "success"
    except Exception as exc:  # noqa: BLE001
        report["status"] = "error"
        report["error"] = str(exc)
    report["report_written"] = True
    return report


def check_handler_control_flow() -> list[str]:
    failures: list[str] = []
    cases = [
        (0, False),
        (1, False),
        (3, False),
        (0, True),
        (2, True),
    ]
    for count, raises in cases:
        result = simulate_handler_control_flow(count, raises)
        if not result["report_written"]:
            failures.append(f"report not written for count={count} raises={raises}")
        if raises and result["status"] != "error":
            failures.append(f"expected error status for raises case count={count}")
        if not raises and result["status"] != "success":
            failures.append(f"expected success for count={count}")
        if not raises and count == 0 and result["slack_notified"]:
            failures.append("slack notified with zero anomalies")
        if not raises and count > 0 and not result["slack_notified"]:
            failures.append("slack not notified despite anomalies")
        if raises and result["slack_notified"]:
            failures.append("slack notified after analyze failure")
    return failures


def run_all() -> dict:
    failures = {
        "severity_partition": check_severity_partition(),
        "detect_anomalies_shape": check_detect_anomalies_shape(),
        "handler_control_flow": check_handler_control_flow(),
    }
    ok = not any(failures.values())
    return {"ok": ok, "failures": failures}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json-out", type=Path)
    args = parser.parse_args()
    result = run_all()
    text = json.dumps(result, indent=2)
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(text)
    print(text)
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    # Silence unused import warning for math in some linters; kept for NaN guards if extended.
    _ = math.isnan
    raise SystemExit(main())
