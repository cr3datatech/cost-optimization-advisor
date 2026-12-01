#!/usr/bin/env bash
# Drive local analyze against a fixture CSV. Does not call Slack or S3.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../../../.." && pwd)"
cd "$ROOT"

RUN_ID="${VERIFY_RUN_ID:-$(date +%Y%m%dT%H%M%S)}"
ART_DIR="${VERIFY_ARTIFACT_DIR:-$ROOT/.cursor/skills/verify-cost-advisor/artifacts/$RUN_ID}"
mkdir -p "$ART_DIR"

PYTHON="${VERIFY_PYTHON:-}"
if [[ -z "$PYTHON" ]]; then
  if [[ -x "$ROOT/.venv/bin/python" ]]; then
    PYTHON="$ROOT/.venv/bin/python"
  else
    PYTHON="python3"
  fi
fi

CSV="${1:-}"
if [[ -z "$CSV" ]]; then
  CSV="$ROOT/.cursor/skills/verify-cost-advisor/fixtures/spike_billing.csv"
  "$PYTHON" "$ROOT/.cursor/skills/verify-cost-advisor/helpers/make_spike_csv.py" --out "$CSV"
fi

REPORT_JSON="$ART_DIR/analyze-report.json"
STDOUT_LOG="$ART_DIR/analyze-stdout.txt"

# Fake profile so manage.py resolve_profile succeeds without touching AWS.
export AWS_PROFILE="${AWS_PROFILE:-verify-local}"
export AWS_CONFIG_FILE="$ART_DIR/fake-aws-config"
cat >"$AWS_CONFIG_FILE" <<EOF
[profile verify-local]
region = eu-west-1
EOF

set +e
"$PYTHON" scripts/manage.py analyze --local "$CSV" --output "$REPORT_JSON" \
  >"$STDOUT_LOG" 2>&1
STATUS=$?
set -e

cp "$CSV" "$ART_DIR/input.csv"
echo "$STATUS" >"$ART_DIR/exit_code.txt"
echo "artifact_dir=$ART_DIR"
echo "exit_code=$STATUS"
exit "$STATUS"
