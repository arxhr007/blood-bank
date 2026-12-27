#!/bin/sh
# Checks, tests and builds the tools in tools/ into bin/. Name tools to build only those.
# Runs on Linux, and in Git Bash on Windows, where it leaves out the tools that need Linux.
set -eu
cd "$(dirname "$0")"
. scripts/system.sh
mkdir -p bin
$py scripts/catalog.py --check
blood pkg fetch
blood check
blood lint
blood test
# shellcheck disable=SC2046 # one word for each tool
[ $# -gt 0 ] || set -- $(ls tools)
# One at a time: Blood refuses parallel builds in one workspace.
for t in "$@"; do
    if grep -q "\"$os\"" "tools/$t/tool.json"; then blood build "$t.main" -o "bin/$t$exe"; else echo "skipped $t: not for $os"; fi
done
