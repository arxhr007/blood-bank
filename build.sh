#!/bin/sh
# Checks, tests and builds the tools in tools/ into bin/. Name tools to build only those.
# One at a time: Blood refuses parallel builds in one workspace.
set -eu
cd "$(dirname "$0")"
mkdir -p bin
blood pkg fetch
blood check
blood lint
blood test
[ $# -gt 0 ] || set -- $(ls tools)
for t in "$@"; do blood build "$t.main" -o "bin/$t"; done
