#!/bin/bash
# Runs the tests of the scripts that the skills bundle. usage: tests/run.sh
set -u
here="$(cd "$(dirname "$0")" && pwd)"; skills="$here/../skills"; bad=0
run() { echo "== $1"; shift; "$@" || bad=1; }
run checked-tree      bash "$here/checked-tree.test.sh" "$skills/run-experiment/scripts/checked-tree.sh"
run check-allow-lists bash "$here/check-allow-lists.test.sh" "$skills/gates-before-code/scripts/check-allow-lists.sh"
run pick-checks       bash "$here/pick-checks.test.sh" "$skills/gate-ladder/scripts/pick-checks.sh"
run digest            python3 "$here/digest.test.py"
[ $bad -eq 0 ] && echo "all script tests passed" || echo "some script tests FAILED"
exit $bad
