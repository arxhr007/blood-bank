#!/bin/sh
# Packs bin/ into dist/, with the installers and checksums. Run build.sh and official.sh first.
set -eu
cd "$(dirname "$0")"
. scripts/system.sh
name=blood-bank-$system
rm -rf dist
mkdir -p "dist/$name"
for t in $($py scripts/catalog.py --json | $py -c "
import json, sys
print(*(t['name'] for t in json.load(sys.stdin) if '$os' in t['systems']))"); do
    [ -f "bin/$t$exe" ] || { echo "package.sh: bin/$t$exe is missing" >&2; exit 1; }
    mkdir -p "dist/$name/bin"
    cp "bin/$t$exe" "dist/$name/bin/"
done
cp -r VERSION LICENSE README.md licenses "dist/$name/"
$py scripts/catalog.py --aliases "$os" > "dist/$name/names"
if [ "$os" = windows ]; then
    cp scripts/share/blood-bank.cmd "dist/$name/bin/"
    cp scripts/share/blood-bank.ps1 "dist/$name/"
    $py -c "import shutil; shutil.make_archive('dist/$name', 'zip', 'dist', '$name')"
else
    cp scripts/share/blood-bank "dist/$name/bin/"
    chmod 755 "dist/$name"/bin/*
    tar -czf "dist/$name.tar.gz" --owner=0 --group=0 -C dist "$name"
fi
cp install.sh install.ps1 dist/
$py scripts/catalog.py --json > dist/tools.json
cd dist
for f in *; do [ ! -f "$f" ] || sha256sum "$f"; done > ../SHA256SUMS.tmp
mv ../SHA256SUMS.tmp SHA256SUMS.txt
cat SHA256SUMS.txt
