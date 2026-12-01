#!/usr/bin/env bash
# Read-only health check for a cost-advisor verification workspace.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../../../.." && pwd)"
cd "$ROOT"

PYTHON="${VERIFY_PYTHON:-}"
if [[ -z "$PYTHON" ]]; then
  if [[ -x "$ROOT/.venv/bin/python" ]]; then
    PYTHON="$ROOT/.venv/bin/python"
  else
    PYTHON="python3"
  fi
fi

echo "doctor: root=$ROOT"
echo "doctor: python=$PYTHON $($PYTHON --version 2>&1)"

"$PYTHON" - <<'PY'
import importlib
import sys

required = [
    "pandas",
    "sklearn",
    "requests",
    "dotenv",
    "src.analyze",
    "src.anomaly_detection",
    "src.slack_notifier",
    "lambda_handler",
]
missing = []
for name in required:
    try:
        importlib.import_module(name)
    except Exception as exc:  # noqa: BLE001
        missing.append(f"{name}: {exc}")
if missing:
    print("doctor: FAIL missing imports:")
    print("\n".join(missing))
    sys.exit(1)
print("doctor: imports ok")
PY

"$PYTHON" scripts/manage.py --help >/dev/null
echo "doctor: manage.py --help ok"

"$PYTHON" -m pytest tests/ -q --tb=line
echo "doctor: PASS"
