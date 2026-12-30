#!/usr/bin/env bash
# Puts the test repository in the current folder and gives it its git history.
set -eu
here="$(cd "$(dirname "$0")" && pwd)"
commit() { git -c user.name="Owner" -c user.email="owner@example.com" commit -q -m "$1"; }
cp -R "$here/files/." .
if [ -f tools/loc.sh ]; then chmod +x tools/loc.sh; fi
git init -q -b main
git add -A
commit "E1 and E2: put, take, ack, retries and the dead list"
