#!/usr/bin/env python3
"""Write a billing CSV with a steady baseline and one obvious EC2 spike."""

from __future__ import annotations

import argparse
from datetime import date, timedelta
from pathlib import Path


def build_rows(base: float = 10.0, days: int = 30, spike: float = 500.0) -> list[dict[str, object]]:
    start = date(2024, 1, 1)
    rows: list[dict[str, object]] = []
    for i in range(days):
        rows.append(
            {
                "date": str(start + timedelta(days=i)),
                "service": "EC2",
                "region": "eu-west-1",
                "account_id": "123456789012",
                "team_tag": "platform",
                "cost_usd": base,
            }
        )
    rows.append(
        {
            "date": str(start + timedelta(days=days)),
            "service": "EC2",
            "region": "eu-west-1",
            "account_id": "123456789012",
            "team_tag": "platform",
            "cost_usd": spike,
        }
    )
    rows.append(
        {
            "date": str(start + timedelta(days=days)),
            "service": "S3",
            "region": "eu-west-1",
            "account_id": "123456789012",
            "team_tag": "data",
            "cost_usd": 8.0,
        }
    )
    return rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--out",
        type=Path,
        required=True,
        help="Destination CSV path",
    )
    args = parser.parse_args()
    rows = build_rows()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    header = "date,service,region,account_id,team_tag,cost_usd\n"
    body = "".join(
        f"{r['date']},{r['service']},{r['region']},{r['account_id']},{r['team_tag']},{r['cost_usd']}\n"
        for r in rows
    )
    args.out.write_text(header + body)
    print(args.out)


if __name__ == "__main__":
    main()
