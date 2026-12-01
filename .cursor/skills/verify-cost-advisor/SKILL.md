---
name: verify-cost-advisor
description: Drive the Cost Optimization AI Advisor the way an operator does — local CLI analyze, anomaly spike detection, and Slack Block Kit payload shaping. Use when proving advisor behavior without deploying Lambda or posting to a real Slack channel.
---

# Verify cost-advisor

Primary surface: **CLI** via `python scripts/manage.py`. Secondary: library entry points (`src.analyze`, `src.slack_notifier`, `lambda_handler`) exercised by helpers. There is no GUI.

Never drive a live AWS account or a real Slack webhook from this skill. Local analyze uses `--local` CSV fixtures. Slack proof mocks `requests.post`.

## Launch

This is a short-lived CLI, not a long-running server.

1. From the repo root, use the project venv when present:
   ```bash
   VERIFY_PYTHON=.venv/bin/python
   ```
2. Ensure dependencies: `.venv/bin/pip install -r requirements.txt` and `pytest`.
3. Ready means: `helpers/doctor.sh` exits 0.
4. Teardown: none for the app process. Remove only scratch dirs you created under `.cursor/skills/verify-cost-advisor/artifacts/<run-id>/` if you want disk back — **keep** proof files you intend to cite.

Isolation: each run sets `VERIFY_RUN_ID` and writes under its own `artifacts/$VERIFY_RUN_ID`. Concurrent runs must use different `VERIFY_RUN_ID` values. Do not share a real `.env` Slack/AWS target for these proofs.

## Doctor

```bash
bash .cursor/skills/verify-cost-advisor/helpers/doctor.sh
```

Expect: Python imports for `src.*` / `lambda_handler`, `manage.py --help`, and `pytest tests/` all green. If doctor fails, fix the checkout before driving features.

## Drive

| Intent | Command |
|---|---|
| Local analyze with spike fixture | `bash .cursor/skills/verify-cost-advisor/helpers/run_local_analyze.sh` |
| Local analyze with a given CSV | `bash .cursor/skills/verify-cost-advisor/helpers/run_local_analyze.sh /path/to.csv` |
| Slack payload without network | `.venv/bin/python .cursor/skills/verify-cost-advisor/helpers/drive_slack_payload.py .cursor/skills/verify-cost-advisor/artifacts/$VERIFY_RUN_ID/slack-payload.json` |
| Regenerate spike CSV only | `.venv/bin/python .cursor/skills/verify-cost-advisor/helpers/make_spike_csv.py --out .cursor/skills/verify-cost-advisor/fixtures/spike_billing.csv` |

Prefer feature recipes under `features/` over inventing ad-hoc paths. Stable handles: CLI flags `--local`, `--output`; report keys `anomaly_count`, `anomalies[].severity`; Slack block types `header` / `section` / `context`.

## Evidence

Proof lives under:

`.cursor/skills/verify-cost-advisor/artifacts/<VERIFY_RUN_ID>/`

Minimum for a local-analyze proof:

- `input.csv` — fixture that was driven
- `analyze-stdout.txt` — full CLI transcript
- `analyze-report.json` — JSON report from `--output`
- `exit_code.txt` — must be `0`

Standards:

- Exercise the operator path (`manage.py analyze --local`), not internal test-only setters.
- Capture the action (command + input CSV) and resulting state (JSON + stdout).
- Verify side effects in the report file on disk, not only printed text.
- Mocks are allowed only at the Slack HTTP boundary (`requests.post`) and for a disposable AWS config profile used solely so `manage.py` profile checks pass offline.

## Cleanup

- Kill nothing by process name; these helpers are short-lived.
- Delete scratch AWS config only inside the run's artifact dir if desired.
- **Never delete** `artifacts/<run-id>/` proof files as part of cleanup after a successful proof.

## Helpers

All executable from repo root:

- `helpers/doctor.sh` — read-only readiness
- `helpers/run_local_analyze.sh` — offline analyze drive
- `helpers/make_spike_csv.py` — fixture generator
- `helpers/drive_slack_payload.py` — Slack Block Kit proof with mocked HTTP

## Feature map

See [features/README.md](features/README.md).
