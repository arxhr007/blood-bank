#!/bin/sh
# Puts Anomaly's own Blood tools into bin/: published binaries where they exist (official.txt), the
# rest built from the pinned official source. Everything downloaded is checked against a SHA-256.
set -eu
cd "$(dirname "$0")"
. scripts/system.sh
ver=0.0.25
src_sha=26bbe6ab2fc277aca02817b9020e592d89e1af0b32552dfbc6a0aa7e460205ca
from_source="bbat:bbat bbench:bbench bfzf:bfzf bhash:bhash bmd:bmd bsed:bsed bwc:bwc blood-loc:blood_loc blood-sd:blood_sd"
cache="${XDG_CACHE_HOME:-$HOME/.cache}/blood-bank"
mkdir -p bin licenses/blood "$cache"

get() { # address, SHA-256, file
    [ -f "$3" ] && echo "$2  $3" | sha256sum -c --status && return
    curl -fsSL "$1" -o "$3.part"
    echo "$2  $3.part" | sha256sum -c --quiet
    mv "$3.part" "$3"
}

while read -r name version for sha url; do
    [ "$for" = "$system" ] || continue
    file="$cache/$name-$version-$system.${url##*.}"
    get "$url" "$sha" "$file"
    case $url in
        *.zip) $py -c "import sys, zipfile; zipfile.ZipFile(sys.argv[1]).extract(sys.argv[2], 'bin')" "$file" "$name.exe" ;;
        *) tar -xzf "$file" -C bin "./$name" 2> /dev/null || tar -xzf "$file" -C bin "$name" ;;
    esac
    echo "fetched $name $version"
done < official.txt

get "https://codeload.github.com/anomalyco/blood/tar.gz/refs/tags/v$ver" "$src_sha" "$cache/blood-$ver.tar.gz"
src="$cache/blood-$ver"
if [ ! -d "$src" ]; then
    mkdir "$src.part"
    tar -xzf "$cache/blood-$ver.tar.gz" -C "$src.part" --strip-components=1
    mv "$src.part" "$src"
fi
cp "$src/LICENSE" "$src/UNICODE-LICENSE.txt" "$src/THIRD-PARTY-NOTICES.md" licenses/blood/
# Built once for each version, then kept.
built="$cache/built-$ver-$system"
mkdir -p "$built"
for t in $from_source; do
    tool=${t%:*}$exe
    if [ ! -f "$built/$tool" ]; then
        (cd "$src" && blood build "${t#*:}.main" -o "$built/new$exe")
        mv "$built/new$exe" "$built/$tool"
    fi
    cp "$built/$tool" "bin/$tool"
done
