#!/bin/bash
# Tests pick-checks.sh in a throwaway git repository. usage: pick-checks.test.sh <script>
set -u
script="$1"
work="$(mktemp -d)"
cd "$work" || exit 1
git init -q -b main
git config user.name Owner; git config user.email owner@example.com
mkdir -p server client docs tools
echo a >server/queue.py; echo a >client/send.py; echo a >docs/guide.md; echo a >docs/api-limits.md
echo a >README.md; echo a >poetry.lock
cat >tools/checks.txt <<'EOF'
# The checks, in the order they run.
check unit         the fast tests
check server-sim   the queue under 1,000 random schedules
check client-e2e   the client against a real server

path docs/api-limits.md   unit
path docs/*               none
path *.md                 none
path server/*             unit server-sim client-e2e
path client/*             unit   client-e2e
EOF
git add -A; git commit -q -m base

bad=0 n=0
# want NAME EXPECTED-STATUS EXPECTED-OUTPUT COMMAND...
want() {
  local name="$1" status="$2" expected="$3" got code
  shift 3
  got="$("$@" 2>&1)"; code=$?
  n=$((n + 1))
  if [ "$code" = "$status" ] && [ "$got" = "$expected" ]; then
    echo "ok   $name"
  else
    bad=$((bad + 1)); echo "FAIL $name: status $code, wanted $status"; echo "$got" | sed 's/^/     got  /'; echo "$expected" | sed 's/^/     want /'
  fi
}
branch() { git checkout -q main; git checkout -q -b "$1"; }
commit() { git add -A; git commit -q -m "$1"; }
pick() { bash "$script" tools/checks.txt "$@"; }

skip_unit="skip unit: no changed file can affect the fast tests"
skip_sim="skip server-sim: no changed file can affect the queue under 1,000 random schedules"
skip_e2e="skip client-e2e: no changed file can affect the client against a real server"

branch client-only; echo b >client/send.py; commit x
want "client change skips the server simulation" 0 "run unit: client/send.py changed
$skip_sim
run client-e2e: client/send.py changed" pick main

branch docs-only; echo b >docs/guide.md; echo b >README.md; commit x
want "documents only skip everything" 0 "$skip_unit
$skip_sim
$skip_e2e" pick main

branch read-doc; echo b >docs/api-limits.md; commit x
want "a document that a test reads runs that test" 0 "run unit: docs/api-limits.md changed
$skip_sim
$skip_e2e" pick main

branch rename; git mv server/queue.py client/queue.py; commit x
want "a rename counts under both names" 0 "run unit: client/queue.py changed
run server-sim: server/queue.py changed
run client-e2e: client/queue.py changed" pick main

branch lock; echo b >poetry.lock; commit x
want "a file no line matches runs everything" 0 "run unit: poetry.lock changed, and no path line matches it
run server-sim: poetry.lock changed, and no path line matches it
run client-e2e: poetry.lock changed, and no path line matches it" pick main

branch delete; git rm -q server/queue.py; commit x
want "a deleted file counts" 0 "run unit: server/queue.py changed
run server-sim: server/queue.py changed
run client-e2e: server/queue.py changed" pick main

branch odd-names; echo b >"client/größe a.py"; commit x
want "spaces and non-ASCII letters in a name" 0 "run unit: client/größe a.py changed
$skip_sim
run client-e2e: client/größe a.py changed" pick main

branch behind; echo b >client/send.py; commit x
git checkout -q main; git checkout -q -b newer; echo c >server/queue.py; commit y
git checkout -q behind
want "work on the base after the branch left is not counted" 0 "run unit: client/send.py changed
$skip_sim
run client-e2e: client/send.py changed" pick newer

want "a check that already passed on this commit" 0 "skip unit: it already passed on this commit
$skip_sim
run client-e2e: client/send.py changed" env PASSED="lint unit" bash "$script" tools/checks.txt newer
want "nightly ignores earlier passes" 0 "run unit: every check runs
run server-sim: every check runs
run client-e2e: every check runs" env PASSED="unit" bash "$script" tools/checks.txt all

git checkout -q main
want "no changed files runs everything" 0 "run unit: the list of changed files is empty
run server-sim: the list of changed files is empty
run client-e2e: the list of changed files is empty" pick main
want "all runs everything" 0 "run unit: every check runs
run server-sim: every check runs
run client-e2e: every check runs" pick all
want "names on standard input" 0 "$skip_unit
$skip_sim
$skip_e2e" bash -c 'printf "docs/guide.md\nREADME.md\n" | bash "$0" tools/checks.txt -' "$script"

git checkout -q client-only
git clone -q --depth 1 "file://$work" shallow 2>/dev/null
want "a shallow clone stops with an error" 2 "fatal: origin/main...HEAD: no merge base
pick-checks: git cannot compare this branch with origin/main; a shallow clone lacks the commit it left from" \
  bash -c 'cd shallow && git fetch -q --depth 1 origin main:refs/remotes/origin/main && bash "$0" tools/checks.txt origin/main' "$script"

table() { printf '%s\n' "$@" >bad.txt; bash "$script" bad.txt all; }
want "unknown check in a path line" 2 "pick-checks: the path line 'a/*' names 'unti', which has no check line" \
  table "check unit x" "path a/* unti"
want "a check that no path line names" 2 "pick-checks: no path line names the check 'load', so no pull request would run it" \
  table "check unit x" "check load y" "path a/* unit"
want "a path line that is never reached" 2 "pick-checks: the path line 'docs/api-limits.md' is never reached; move it above 'docs/*'" \
  table "check unit x" "path docs/* none" "path docs/api-limits.md unit"
want "a path line with no check" 2 "pick-checks: the path line 'a/*' names no check; write none if it affects none" \
  table "check unit x" "path a/*"
want "a line of another kind" 2 "pick-checks: a line starts with 'unit'; it must start with check, path or #" \
  table "unit x"
want "a table with no checks" 2 "pick-checks: the table has no check lines" table "# nothing"
want "a missing table" 2 "pick-checks: cannot read the table none.txt" bash "$script" none.txt all
want "a wrong call" 2 "pick-checks: usage: pick-checks.sh <table> <base>|-|all" bash "$script" tools/checks.txt
printf 'check unit x\npath a/* unit' >bad.txt
want "a last line without a newline" 0 "run unit: every check runs" bash "$script" bad.txt all
want "the names for a CI job list" 0 "unit
client-e2e" bash -c 'bash "$0" tools/checks.txt main | sed -n "s/^run \([^:]*\):.*/\1/p"' "$script"

echo "$((n - bad)) of $n passed, in $work, with $BASH_VERSION"
[ "$bad" = 0 ]
