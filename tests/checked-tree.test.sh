#!/bin/bash
# Tests checked-tree.sh in a throwaway git repository. usage: checked-tree.test.sh <script>
set -u
script="$1"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_SYSTEM=/dev/null
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t
bad=0
ok() { echo "ok    $1"; }
no() { echo "WRONG $1"; bad=1; }

cd "$work" && git init -q -b main && echo a > a.txt && git add -A && git commit -qm base
git checkout -q -b exp/E1-thing
echo msg > "$work/../msg.$$"; msg="$work/../msg.$$"; trap 'rm -rf "$work" "$msg"' EXIT

echo b > b.txt; echo a2 >> a.txt
before="$(git status --porcelain)"
id="$("$script" id)"
[ "$(git status --porcelain)" = "$before" ] && ok "id leaves the index alone" || no "id changed the index"
"$script" same "$id" >/dev/null 2>&1 && ok "same: unchanged tree" || no "same: unchanged tree"

echo later > c.txt
"$script" same "$id" >/dev/null 2>&1 && no "same: changed tree passes" || ok "same: changed tree is refused"
head_before="$(git rev-parse HEAD)"
"$script" commit "$id" "$msg" >/dev/null 2>&1 && no "commit: changed tree was committed" || ok "commit: changed tree is refused"
[ "$(git rev-parse HEAD)" = "$head_before" ] && ok "commit: refused commit leaves HEAD" || no "commit: HEAD moved"

rm c.txt
"$script" commit "$id" "$msg" >/dev/null 2>&1 && ok "commit: checked tree is committed" || no "commit: checked tree refused"
[ "$(git rev-parse 'HEAD^{tree}')" = "$id" ] && ok "commit: HEAD holds the checked tree" || no "commit: wrong tree"
[ -z "$(git status --porcelain)" ] && ok "commit: nothing left over" || no "commit: leftovers"

# A commit made after the id was recorded must not be undone by committing the old id.
echo d > d.txt; id2="$("$script" id)"
git add -A && git commit -qm "another commit" && echo e > e.txt
"$script" commit "$id2" "$msg" >/dev/null 2>&1 && no "commit: stale id was committed" || ok "commit: stale id is refused"
[ -f d.txt ] && git cat-file -e HEAD:d.txt 2>/dev/null && ok "commit: the later commit is intact" || no "commit: later commit lost"
rm e.txt

# A failing pre-commit hook stops the commit.
mkdir -p .git/hooks && printf '#!/bin/sh\nexit 1\n' > .git/hooks/pre-commit && chmod +x .git/hooks/pre-commit
echo f > f.txt; id3="$("$script" id)"; h="$(git rev-parse HEAD)"
"$script" commit "$id3" "$msg" >/dev/null 2>&1 && no "commit: ran past a failing hook" || ok "commit: a failing hook stops it"
[ "$(git rev-parse HEAD)" = "$h" ] && ok "commit: hook failure leaves HEAD" || no "commit: HEAD moved past the hook"
rm .git/hooks/pre-commit

# The default branch is refused unless allowed.
git checkout -q main 2>/dev/null; echo g > g.txt; id4="$("$script" id)"
"$script" commit "$id4" "$msg" >/dev/null 2>&1 && no "commit: committed on main" || ok "commit: main is refused"
ALLOW_DEFAULT_BRANCH=1 "$script" commit "$id4" "$msg" >/dev/null 2>&1 && ok "commit: main allowed when asked" || no "commit: main refused when allowed"

"$script" >/dev/null 2>&1; [ $? -eq 2 ] && ok "no arguments: usage, exit 2" || no "no arguments"
exit $bad
