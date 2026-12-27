#!/bin/sh
# Installs or updates blood-bank for the current user on Linux. No root needed.
#   curl -fsSL https://arxhr007.github.io/blood-bank/install.sh | sh
#   curl -fsSL https://arxhr007.github.io/blood-bank/install.sh | sh -s -- --aliases
# --aliases also turns on the old names, so that ls runs bls. BLOOD_BANK_VERSION=v0.4.0 picks a release.
set -eu

main() {
    say() { printf '%s\n' "$*"; }
    die() { printf 'blood-bank: %s\n' "$*" >&2; exit 1; }
    aliases=
    for a in "$@"; do
        case $a in
            --aliases) aliases=1 ;;
            *) die "unknown option $a (the only one is --aliases)" ;;
        esac
    done

    case "$(uname -s) $(uname -m)" in
        "Linux x86_64")
            system=linux-x86_64
            grep -qw avx2 /proc/cpuinfo || die "this needs a processor with AVX2 (most since 2013)" ;;
        "Linux aarch64") system=linux-arm64 ;;
        *) die "there are no files for $(uname -s) $(uname -m) yet. You can build from source: https://github.com/arxhr007/blood-bank" ;;
    esac
    [ -n "${HOME-}" ] || die "HOME is not set"
    for c in awk curl tar gzip sha256sum; do
        command -v $c > /dev/null || die "$c is needed but not installed"
    done

    repo=https://github.com/arxhr007/blood-bank/releases
    if [ -n "${BLOOD_BANK_VERSION-}" ]; then from=$repo/download/$BLOOD_BANK_VERSION; else from=$repo/latest/download; fi
    from=${BLOOD_BANK_FROM:-$from}
    file=blood-bank-$system.tar.gz
    data=${XDG_DATA_HOME:-$HOME/.local/share}
    home=$data/blood-bank
    # These end up inside shell start-up files.
    case $home in *[\'\"\\\$\`]*) die "cannot install to $home: quotes, backslashes and \$ are not supported" ;; esac
    mkdir -p "$data"
    tmp=$(mktemp -d "$data/.blood-bank.XXXXXX")
    trap 'rm -rf "$tmp"' EXIT
    trap 'exit 130' INT
    trap 'exit 143' TERM HUP

    say "Downloading $file"
    curl -fsSL "$from/$file" -o "$tmp/$file" || die "could not download $from/$file"
    curl -fsSL "$from/SHA256SUMS.txt" -o "$tmp/sums" || die "could not download the checksums"
    want=$(awk -v f="$file" '$2 == f { print $1 }' "$tmp/sums")
    have=$(sha256sum "$tmp/$file" | cut -d ' ' -f 1)
    [ -n "$want" ] && [ "$want" = "$have" ] || die "the download is damaged: its checksum does not match. Nothing was changed."
    mkdir "$tmp/new"
    tar -xzf "$tmp/$file" -C "$tmp/new" --strip-components=1
    "$tmp/new/bin/bhead" --version > /dev/null 2>&1 || die "the tools do not start here. They need glibc 2.34 or newer (Ubuntu 22.04, Debian 12, Fedora 35). Nothing was changed."

    # Keep the chosen names over an update.
    [ ! -f "$home/aliases" ] || cp "$home/aliases" "$tmp/new/aliases"
    if [ -e "$home" ]; then
        [ -f "$home/VERSION" ] || die "$home exists but was not made by this installer"
        mv "$home" "$tmp/old"
    fi
    mv "$tmp/new" "$home" || { [ ! -d "$tmp/old" ] || mv "$tmp/old" "$home"; die "could not write to $home"; }

    cat > "$home/env" << END
# Read by your shell at start-up. Made by blood-bank.
case ":\$PATH:" in *":$home/bin:"*) ;; *) PATH="\$PATH:$home/bin"; export PATH ;; esac
[ ! -f "$home/aliases" ] || . "$home/aliases"
END
    line="[ ! -f \"$home/env\" ] || . \"$home/env\" # blood-bank"
    add() { # start-up file
        grep -q '# blood-bank$' "$1" 2> /dev/null && return
        # Start on a line of its own even if the file does not end with one.
        [ ! -s "$1" ] || [ -z "$(tail -c 1 "$1")" ] || echo >> "$1"
        printf '%s\n' "$line" >> "$1"
        say "Added a line to $1"
    }
    case ${SHELL-} in *zsh) zsh=1 ;; *) zsh= ;; esac
    [ -z "$zsh" ] && add "$HOME/.bashrc"
    zshrc=${ZDOTDIR:-$HOME}/.zshrc
    if [ -n "$zsh" ] || [ -f "$zshrc" ]; then add "$zshrc"; fi
    fish=${XDG_CONFIG_HOME:-$HOME/.config}/fish
    if [ -d "$fish" ]; then
        mkdir -p "$fish/conf.d"
        cat > "$fish/conf.d/blood-bank.fish" << END
# Made by blood-bank.
if test -d "$home/bin"
    contains -- "$home/bin" \$PATH; or set -gx PATH \$PATH "$home/bin"
    test -f "$home/aliases"; and status is-interactive; and source "$home/aliases"
end
END
    fi

    say "Installed $(cat "$home/VERSION") to $home"
    [ -z "$aliases" ] || "$home/bin/blood-bank" on
    say "Open a new terminal, then try: bls"
    [ -n "$aliases" ] || say "To use the old names, so that ls runs bls: blood-bank on"
}

main "$@"
