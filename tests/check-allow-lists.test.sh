#!/bin/bash
# usage: test.sh <script under test>. Prints one line per case; exits 1 if any case is wrong.
S="$1"; W="$(mktemp -d)"; bad=0
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_SYSTEM=/dev/null GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t
P='tests/compat/*/tests.allow'
new() { cd "$W"; rm -rf r; git init -q -b main r; cd r; mkdir -p tests/compat/a "tests/compat/b c"
  printf '# must pass\nput an object\nput twice   \n\n  list by prefix\n' > tests/compat/a/tests.allow
  printf 'T1\nT2\n' > "tests/compat/b c/tests.allow"; git add -A; git commit -qm one; }
want() { # want <exit> <text in output or -> <name> <args...>
  local e="$1" t="$2" n="$3"; shift 3; local out rc
  out="$("$S" "$@" 2>&1)"; rc=$?
  if [ $rc -eq "$e" ] && { [ "$t" = - ] || printf '%s' "$out" | grep -qF -- "$t"; }; then echo "ok    $n (exit $rc)"
  else echo "WRONG $n: wanted $e '$t', got $rc"; printf '%s\n' "$out" | sed 's/^/        /'; bad=1; fi; }
A=tests/compat/a/tests.allow

new; git switch -qc w; echo new >> $A;                      want 0 "no name was removed" "name added" "$P"
new; git switch -qc w; sed -i '' '/put twice/d' $A;         want 1 "  put twice" "removed, uncommitted" "$P"
git commit -qam rm;                                         want 1 "  put twice" "removed, committed on a branch" "$P"
cd tests;                                                   want 1 "  put twice" "run from a subfolder" "$P"
new; git switch -qc w; sed -i '' 's/^put twice/# &/' $A;    want 1 "  put twice" "name commented out" "$P"
new; git switch -qc w; sed -i '' 's/put an object/put any object/' $A; want 1 "  put an object" "names share a first word" "$P"
new; git switch -qc w; sort -r $A > x; sed 's/$/ /' x | awk '{printf "%s\r\n",$0}' > $A; want 0 "no name was removed" "reordered, spaces, CRLF" "$P"
new; git switch -qc w; git rm -q "tests/compat/b c/tests.allow"; want 1 "  T1" "allow-list deleted, path with a space" "$P"
new; git switch -qc w; rm "tests/compat/b c/tests.allow";   want 1 "  T2" "allow-list deleted, not staged" "$P"
new; git switch -qc w; git mv tests/compat/a tests/compat/z; want 1 "put an object" "allow-list renamed" "$P"
new; git switch -qc w; mkdir tests/compat/n; echo N > tests/compat/n/tests.allow
                                                            want 0 "every allow-list is new" "only a new, untracked list" tests/compat/n/tests.allow
new;                                                        want 2 "no file matches" "mistyped pattern" 'tests/compt/*/tests.allow'
new; : > $A; git commit -q --amend -am empty; git switch -qc w; echo first >> $A; want 0 "no name was removed" "list that starts empty" $A
new; git switch -qc w; git commit -q --allow-empty -m x; git switch -q main; echo later >> $A; git commit -qam later; git switch -q w
                                                            want 0 "no name was removed" "main moved on after the branch" "$P"
new; sed -i '' '/put twice/d' $A; git commit -qam rm;       want 1 "  put twice" "removal committed on main itself" "$P"
new; echo add >> $A; git commit -qam add; sed -i '' '/^add/d' $A; want 1 "  add" "on main, last commit's name removed again" "$P"
new;                                                        want 0 "no name was removed" "first commit of a repository" "$P"
new; git switch -qc w; sed -i '' '/put twice/d' $A; git commit -qam rm; echo y > y; git add y; git commit -qm y
                                                            want 0 - "--base after the removal" --base HEAD "$P"
                                                            want 1 "  put twice" "--base main" --base main "$P"
                                                            want 2 "is not a commit" "--base unknown" --base nope "$P"
                                                            want 2 "is not a commit" "--base unknown, with the skip flag" --base nope --skip-without-history "$P"
                                                            want 2 "usage" "--base empty" --base "" "$P"
                                                            want 2 "usage" "no pattern"
new; git branch -m trunk;                                   want 2 "found no main branch" "no main branch" "$P"
new; git switch -q --orphan w; git commit -q --allow-empty -m o; want 2 "share no commit" "unrelated history" "$P"
new; rm -rf .git; export GIT_CEILING_DIRECTORIES="$W";      want 2 "no repository" "copy without .git" "$P"
                                                            want 0 "SKIPPED" "copy without .git, told to skip" --skip-without-history "$P"
new; sed -i '' '/put twice/d' $A; git commit -qam rm; cd "$W"; rm -rf s; git clone -q --depth 1 "file://$W/r" s; cd s
                                                            want 2 "cut off at HEAD" "shallow clone of main" "$P"
cd "$W/r"; git switch -qc w; sed -i '' '/list by/d' $A; git commit -qam rm2; cd "$W"; rm -rf s; git clone -q --depth 1 -b w "file://$W/r" s; cd s
                                                            want 2 "found no main branch" "shallow clone of a branch" "$P"
new; git worktree add -q ../wt -b w; cd ../wt; sed -i '' '/put twice/d' $A; want 1 "  put twice" "in a linked worktree" "$P"
rm -rf "$W"; exit $bad
