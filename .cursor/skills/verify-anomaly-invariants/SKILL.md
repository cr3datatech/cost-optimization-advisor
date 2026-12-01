---
name: verify-anomaly-invariants
description: Formally check Cost Optimization Advisor anomaly severity thresholds, anomaly-result uniqueness/sort order, and Lambda notify/report control-flow invariants. Use when changing anomaly_detection.py, lambda_handler.py notify logic, or severity thresholds.
---

# Verify anomaly invariants

## What is verified (plain words)

**Property:** every finite deviation percentage maps to exactly the severity label the product documents (`>100` high, `>50` medium, otherwise low), anomaly results never duplicate a `(date, service, region, team_tag)` key and stay severity-sorted, and the Lambda control flow notifies Slack only when anomalies exist while still finalizing a report even on failure.

**Harm if broken:** Slack pages the wrong urgency, duplicate anomalies spam operators, or a failed run skips the S3 report / posts Slack after a hard analyze failure.

## Why this tool

Python property checks in `helpers/check_invariants.py` (stdlib + the repo's pandas/sklearn stack). Chosen because the promises live in Python functions and a small control-flow model of `lambda_handler.py`; a separate model checker would restate the same thresholds without executing the code under test. No TLA+/TLC install required.

## Coverage record

| Check | Code under guard |
|---|---|
| Severity partition + monotone ranks | `src/anomaly_detection.py` → `_severity`, `_severity_rank` |
| Unique keys + sort + known spike | `src/anomaly_detection.py` → `detect_anomalies` |
| Slack-only-if-anomalies; always finalize report | Model of `lambda_handler.py` `handler` decisions (no I/O) |

Sync commit (last confirmed match to code): `97fd340fee1087cb0cbf89db8db33657976bfa84`

Move this sync commit forward only after you re-run the checks and confirm they still describe the covered functions at the new commit.

## When to run

Run before merging changes that touch:

- `src/anomaly_detection.py`
- `lambda_handler.py` anomaly/Slack/report sequencing
- severity threshold docs in `README.md`

## Commands

From repo root:

```bash
.venv/bin/python .cursor/skills/verify-anomaly-invariants/helpers/check_invariants.py \
  --json-out .cursor/skills/verify-anomaly-invariants/artifacts/invariants.json
```

Exit `0` means all properties held on this run. Exit `1` means at least one failed — read `failures` in the JSON.

Catch a break (must stay red on a sabotaged severity function):

```bash
.venv/bin/python .cursor/skills/verify-anomaly-invariants/helpers/prove_break.py
```

Expect `caught_severity_break: true`.

## Reading a failure

- `severity_partition`: a concrete `deviation_pct` mapped to the wrong label, or ranks went non-monotone. Fix `_severity` / thresholds; do not loosen the checker.
- `detect_anomalies_shape`: empty input returned data, keys duplicated, sort order wrong, or the known `$500` EC2 spike was missing/mislabeled.
- `handler_control_flow`: the model disagrees with intended Lambda sequencing. Re-open `lambda_handler.py` and either fix the product code (if the user asked) or update the model only when the product behavior intentionally changed — then advance the sync commit.

For state-machine style traces of richer concurrency models, use pstack `/statechart` on a TLA+ result. This skill's checker is not TLA+.

## Bounds and honesty

- Severity is checked on fixed boundaries plus 5000 seeded random finite floats — not every IEEE float.
- `detect_anomalies` shape checks use a synthetic steady+spike frame, not every possible CUR shape.
- Handler checks verify a **decision model** aligned to `lambda_handler.py`, not live AWS/Slack I/O.
- Isolation Forest randomness is pinned (`random_state=42`) in product code; this skill does not prove statistical false-positive rates.

## Maintenance

After intentional threshold or control-flow changes, update the checker expectations and run `/maintain-formal-verification-skill`. Do not weaken properties to hide a counterexample in current code — report the finding instead.
