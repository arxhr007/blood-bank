#!/bin/sh
# Packs bin/ into a release archive. Run build.sh and official.sh first. Usage: ./package.sh VERSION
set -eu
cd "$(dirname "$0")"
name="blood-bank-$1-linux-x86_64"
rm -rf "dist/$name"
mkdir -p "dist/$name"
cp -r bin licenses README.md "dist/$name/"
tar -czf "dist/$name.tar.gz" -C dist "$name"
(cd dist && sha256sum "$name.tar.gz" > SHA256SUMS.txt)
ls -l "dist/$name.tar.gz"
