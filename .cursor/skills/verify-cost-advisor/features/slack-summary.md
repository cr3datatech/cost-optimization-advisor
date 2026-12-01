# Slack summary payload

An operator-facing Slack report lists anomalies by severity with a dated header and a totals footer. Verification proves the payload shape without sending HTTP to Slack.

## Sub-features

- `slack-header` includes the moneybag Cost Anomaly Report title.
- `slack-sections` include service, region, team, actual vs baseline.
- `slack-footer` totals high/medium/low counts.

## How to get to it (user POV)

- After anomalies exist, the Lambda/advisor path calls `post_summary`, which POSTs Block Kit JSON to `SLACK_WEBHOOK_URL`.

## Driving it with verify-cost-advisor helpers

Preconditions:

- Doctor passes.
- Unique `VERIFY_RUN_ID`.
- No real webhook URL is used.

- **Drive payload.**  
  `mkdir -p .cursor/skills/verify-cost-advisor/artifacts/$VERIFY_RUN_ID`  
  `.venv/bin/python .cursor/skills/verify-cost-advisor/helpers/drive_slack_payload.py .cursor/skills/verify-cost-advisor/artifacts/$VERIFY_RUN_ID/slack-payload.json`
- **Confirm header.** Payload `blocks[0].text.text` contains `Cost Anomaly Report`.
- **Confirm ordering cue.** First anomaly section text mentions `EC2` before later `S3` (high before medium).
- **Confirm footer.** Final context text includes `Total anomalies: 2` and `High: 1 | Medium: 1 | Low: 0`.
- **Proof.** Keep `slack-payload.json` and the helper stdout JSON summary.

## Gotchas

- A live webhook post is not proof for this map entry and must not be used.
- Empty anomaly lists are out of scope here; `post_summary` is only called when anomalies exist in the Lambda path.
- Mocking must stay at `requests.post`. Do not stub `post_summary` itself and claim Slack formatting was verified.
