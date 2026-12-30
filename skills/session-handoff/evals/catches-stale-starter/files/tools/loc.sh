#!/usr/bin/env bash
# Fails when the library has more non-blank lines than tools/loc-budget.txt allows.
set -eu
cd "$(dirname "$0")/.."
budget="$(cat tools/loc-budget.txt)"
lines="$(cat tinyqueue/*.py | grep -cv '^[[:space:]]*$')"
echo "loc: $lines of $budget"
if [ "$lines" -gt "$budget" ]; then
  echo "loc: over budget" >&2
  exit 1
fi
