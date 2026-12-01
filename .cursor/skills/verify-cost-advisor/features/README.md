# Cost-advisor verification map

Maintained source for verifying operator-facing behavior of the Cost Optimization AI Advisor. Read this index, then the matching feature file.

## Baseline preconditions

- Repo root is the working directory.
- Prefer `VERIFY_PYTHON=.venv/bin/python` when `.venv` exists.
- `bash .cursor/skills/verify-cost-advisor/helpers/doctor.sh` passes.
- Set a unique `VERIFY_RUN_ID` (example: `proof-local-analyze`).
- Do not post to a real Slack webhook. Do not require a real billing S3 bucket for mapped local features.

## Driving conventions

- Start from doctor-green unless a feature lists extra preconditions.
- Treat CLI flags and paths as literal.
- Prefer `--local` CSV fixtures over S3.
- Record `VERIFY_RUN_ID` and the feature ID with every artifact set.
- Report an unmet precondition as a failure for that entry point; do not silently swap to another path and call it verified.

## Proof and skip reporting

- Capture command, stdout/stderr, exit code, and on-disk report JSON.
- Mutation/side-effect proof for Slack is the captured JSON payload after a mocked `requests.post`.
- Anomaly proof must show a known spike service/severity in `analyze-report.json`.

## Feature entry contract

Each feature file uses H1, one summary paragraph, then H2s: `Sub-features`, `How to get to it (user POV)`, `Driving it with verify-cost-advisor helpers`, `Gotchas`.

## Features

- [Local analyze](./local-analyze.md) — offline CSV analysis via `manage.py analyze --local`.
- [Anomaly spike](./anomaly-spike.md) — known EC2 spike fixture must surface as high severity.
- [Slack summary payload](./slack-summary.md) — Block Kit header/sections/footer without a live webhook.
