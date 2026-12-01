# Anomaly spike

An operator feeding a CSV with a steady EC2 baseline and one large spike sees that spike reported as a high-severity anomaly.

## Sub-features

- `spike-fixture` builds the known CSV shape.
- `spike-detect` surfaces EC2 / eu-west-1 / platform at high severity.
- `spike-metrics` shows actual cost far above baseline.

## How to get to it (user POV)

- Generate or obtain a billing CSV with ~30 flat EC2 days near `$10` and one day at `$500`.
- Run local analyze on that CSV.

## Driving it with verify-cost-advisor helpers

Preconditions:

- Doctor passes.
- Unique `VERIFY_RUN_ID`.

- **Build fixture if needed.** `.venv/bin/python .cursor/skills/verify-cost-advisor/helpers/make_spike_csv.py --out .cursor/skills/verify-cost-advisor/fixtures/spike_billing.csv`
- **Analyze.** `VERIFY_RUN_ID=$VERIFY_RUN_ID bash .cursor/skills/verify-cost-advisor/helpers/run_local_analyze.sh .cursor/skills/verify-cost-advisor/fixtures/spike_billing.csv`
- **Assert spike.** In `artifacts/$VERIFY_RUN_ID/analyze-report.json`, some anomaly has `service=EC2`, `cost_usd=500`, `severity=high`, and `deviation_pct > 100`.
- **Proof.** Save the JSON report and stdout; cite the matching anomaly object.

## Gotchas

- Isolation Forest may add extra anomalies. Proof is the presence of the EC2 spike, not `anomaly_count == 1`.
- Flat-only data is the wrong fixture for this feature — use the spike helper.
- Do not weaken the journey to accept `medium`/`low` for the `$500` spike.
