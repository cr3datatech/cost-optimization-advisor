# Local analyze

An operator analyzes a billing CSV on disk and gets a printed report plus optional JSON without calling S3 or Slack.

## Sub-features

- `analyze-local` runs `manage.py analyze --local <csv>`.
- `analyze-json` writes a JSON report with `--output`.
- `analyze-counts` prints row/total/anomaly summary lines.

## How to get to it (user POV)

- From the repo root, run `python scripts/manage.py analyze --local path/to/billing.csv`.
- Add `--output report.json` to persist the structured report.

## Driving it with verify-cost-advisor helpers

Preconditions:

- Doctor passes.
- `VERIFY_RUN_ID` is set to a unique value.
- No real `AWS_BILLING_BUCKET` access is required.

- **Run analyze.** Execute `VERIFY_RUN_ID=$VERIFY_RUN_ID bash .cursor/skills/verify-cost-advisor/helpers/run_local_analyze.sh`. Exit code is `0`.
- **Confirm artifacts.** Files exist under `.cursor/skills/verify-cost-advisor/artifacts/$VERIFY_RUN_ID/`: `analyze-stdout.txt`, `analyze-report.json`, `input.csv`, `exit_code.txt`.
- **Confirm stdout contract.** `analyze-stdout.txt` contains `Cost Analysis Report` and `Anomalies detected:`.
- **Confirm JSON contract.** `analyze-report.json` has keys `rows`, `total_cost_usd`, `anomaly_count`, `anomalies`.
- **Proof.** Keep the whole `artifacts/$VERIFY_RUN_ID/` directory.

## Gotchas

- `manage.py` still requires a resolvable `AWS_PROFILE`. The helper installs a disposable profile via `AWS_CONFIG_FILE` inside the artifact dir — do not point it at production credentials for this proof.
- `--with-narratives` needs `OPENAI_API_KEY` and is out of scope for this feature file.
- Passing a non-CSV or empty file is a failure for this journey, not a skip.
