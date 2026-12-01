#!/usr/bin/env python3
"""Drive Slack Block Kit formatting without posting to a real webhook."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))

from src.slack_notifier import post_summary  # noqa: E402


SAMPLE = [
    {
        "service": "EC2",
        "region": "eu-west-1",
        "team_tag": "platform",
        "cost_usd": 500.0,
        "baseline_usd": 10.0,
        "deviation_pct": 4900.0,
        "severity": "high",
        "narrative": "Terminate idle instances to save ~$490/month.",
    },
    {
        "service": "S3",
        "region": "eu-west-1",
        "team_tag": "data",
        "cost_usd": 15.0,
        "baseline_usd": 8.0,
        "deviation_pct": 87.5,
        "severity": "medium",
        "narrative": "Review replication rules.",
    },
]


def main() -> None:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("slack-payload.json")
    out.parent.mkdir(parents=True, exist_ok=True)

    os.environ["SLACK_WEBHOOK_URL"] = "https://hooks.slack.test/verify"
    response = MagicMock()
    response.raise_for_status.return_value = None

    with patch("src.slack_notifier.requests.post", return_value=response) as post:
        post_summary(SAMPLE)
        assert post.called
        _url, kwargs = post.call_args[0][0], post.call_args[1]
        payload = kwargs["json"]

    out.write_text(json.dumps(payload, indent=2))
    blocks = payload["blocks"]
    header = blocks[0]["text"]["text"]
    footer = blocks[-1]["elements"][0]["text"]
    print(json.dumps({"header": header, "footer": footer, "block_count": len(blocks), "path": str(out)}))


if __name__ == "__main__":
    main()
