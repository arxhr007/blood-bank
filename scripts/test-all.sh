#!/bin/sh
# Runs every test program at the same time and prints what failed. Usage: scripts/test-all.sh [SEED]
set -u
cd "$(dirname "$0")/.." || exit
seed=${1:-1}
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
go() { # name, command...
    name=$1
    shift
    { "$@" > "$out/$name" 2>&1; echo $? > "$out/$name.code"; } &
}
go compare python3 tests/compare.py bin "$seed"
go behave python3 tests/behave.py bin
go more python3 tests/more.py bin "$seed"
go many python3 tests/many.py bin
go danger python3 tests/danger.py bin
go pager python3 tests/pager.py bin
go files-1 python3 tests/filetools.py bin "$seed" 600
go files-2 python3 tests/filetools.py bin "$((seed + 1))" 600
wait
failed=0
for f in "$out"/*.code; do
    name=$(basename "$f" .code)
    if [ "$(cat "$f")" = 0 ]; then echo "ok   $name"; else echo "FAIL $name"; grep -v '^ok ' "$out/$name" | tail -n 60; failed=1; fi
done
exit $failed
