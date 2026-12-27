# shellcheck shell=sh disable=SC2034
# Read by the other scripts: which system this is, and what differs on it.
case "$(uname -s) $(uname -m)" in
    "Linux x86_64") system=linux-x86_64 ;;
    "Linux aarch64") system=linux-arm64 ;;
    MINGW*x86_64 | MSYS*x86_64) system=windows-x86_64 ;;
    *) echo "blood-bank does not build on $(uname -s) $(uname -m) yet" >&2; exit 1 ;;
esac
exe=
case $system in windows*) exe=.exe ;; esac
os=${system%%-*}
if python3 -c '' 2> /dev/null; then py=python3; else py=python; fi
