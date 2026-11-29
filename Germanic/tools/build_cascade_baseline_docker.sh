#!/usr/bin/env bash
# Evaluate the two maintained models without rewriting migration baselines.
set -euo pipefail

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
REPO_ROOT=$(cd "$SCRIPT_DIR/../.." && pwd)
cd "$REPO_ROOT"
python3 Germanic/tools/adjudicate.py --refresh
for model in A B2; do
  echo "== Model $model selected outputs =="
  docker compose exec -T backend python3 tools/cascade_baseline.py --model "$model"
done
