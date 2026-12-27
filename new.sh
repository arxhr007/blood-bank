#!/bin/sh
# Starts a new tool. Usage: ./new.sh NAME "What it does"
set -eu
cd "$(dirname "$0")"
name=${1-} about=${2-}
[ -n "$name" ] && [ -n "$about" ] || { sed -n 2p "$0" | cut -c3-; exit 2; }
case $name in
    b*[!a-z0-9]*|[!b]*|b) echo "new.sh: names start with b and use small letters and digits" >&2; exit 2 ;;
esac
[ ! -e "tools/$name" ] || { echo "new.sh: tools/$name already exists" >&2; exit 1; }
case $about in
    *[\"\\\&\|\<\>\`]*) echo 'new.sh: leave out " \ & | < > ` in the description' >&2; exit 2 ;;
esac
mkdir "tools/$name"
for f in main.blood package.blood tool.json; do
    sed -e "s|@NAME@|$name|g" -e "s|@ABOUT@|$about|g" "scripts/template/$f" > "tools/$name/$f"
done
python3 scripts/catalog.py
cat <<END
Made tools/$name. Next:
  1. Fill in tools/$name/tool.json: the group, and the command it is like.
  2. Write the tool in tools/$name/main.blood. It prints its input unchanged for now.
  3. Run ./build.sh $name, then try bin/$name --help.
END
