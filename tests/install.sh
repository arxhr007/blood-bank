#!/bin/sh
# Installs dist/ into a throwaway home folder and checks every step. Run package.sh first.
# shellcheck disable=SC2034 # b is used inside the quoted checks
set -u
cd "$(dirname "$0")/.." || exit
BLOOD_BANK_FROM="file://$PWD/dist"; export BLOOD_BANK_FROM
root=$PWD
HOME=$(mktemp -d); export HOME
trap 'rm -rf "$HOME"' EXIT
unset XDG_DATA_HOME XDG_CONFIG_HOME ZDOTDIR
SHELL=/bin/bash; export SHELL
b="$HOME/.local/share/blood-bank"
failed=0
check() { # name, command
    if eval "$2" > "$HOME/log" 2>&1; then echo "ok   $1"; else echo "FAIL $1"; cat "$HOME/log"; failed=1; fi
}
# A new terminal: an interactive shell that reads only this home folder.
new() { env -i HOME="$HOME" PATH=/usr/bin:/bin TERM=dumb bash -ic "$1" 2> /dev/null; }

touch "$HOME/.hushlogin" # keeps Ubuntu's greeting out of the output
printf 'export MINE=1' > "$HOME/.bashrc"
cp "$HOME/.bashrc" "$HOME/before"
mkdir -p "$HOME/.config/fish"
check "installs" 'sh install.sh'
check "starts in a new terminal" '[ "$(new "bhead --version")" = "$("$b/bin/bhead" --version)" ]'
check "keeps the user's settings" '[ "$(new "echo \$MINE")" = 1 ]'
check "old names are off at first" '! new "alias ls" | grep -q bls'
check "on" '"$b/bin/blood-bank" on'
check "ls runs bls" 'new "alias ls" | grep -q "bls"'
check "rm is left alone" '! new "alias rm" | grep -q brm'
check "scripts keep the original" '[ "$(new "sh -c \"command -v ls\"")" = /usr/bin/ls ]'
check "rm by name" '"$b/bin/blood-bank" on rm && new "alias rm" | grep -q brm'
check "off for one" '"$b/bin/blood-bank" off bls && ! new "alias ls" | grep -q bls && new "alias head" | grep -q bhead'
check "unknown names are refused" '! "$b/bin/blood-bank" on nonsense'
check "list" '"$b/bin/blood-bank" list | grep -q "brm  *rm runs this"'
check "update keeps the names" '"$b/bin/blood-bank" update && new "alias head" | grep -q bhead'
check "one line however often it runs" '[ "$(grep -c blood-bank "$HOME/.bashrc")" = 1 ]'
if command -v fish > /dev/null; then check "fish" 'fish -ic "functions head" | grep -q bhead'; fi
if command -v zsh > /dev/null; then
    check "zsh" 'SHELL=/bin/zsh sh install.sh && env -i HOME="$HOME" PATH=/usr/bin:/bin TERM=dumb zsh -ic "alias head" | grep -q bhead'
fi
check "zsh with nothing else set up" 'touch "$HOME/.zshrc" && sh install.sh && grep -q blood-bank "$HOME/.zshrc"'
mkdir "$HOME/bad" && cp dist/* "$HOME/bad/" 2> /dev/null
for f in "$HOME"/bad/*.tar.gz; do printf x >> "$f"; done
check "a damaged download is refused" '! BLOOD_BANK_FROM="file://$HOME/bad" sh install.sh && "$b/bin/bhead" --version'
check "nothing is left behind" '[ -z "$(ls -A "$HOME/.local/share" | grep blood-bank | grep -v "^blood-bank$")" ]'
check "uninstall" '"$b/bin/blood-bank" uninstall && [ ! -e "$b" ] && [ ! -e "$HOME/.config/fish/conf.d/blood-bank.fish" ] && ! grep -q blood-bank "$HOME/.zshrc"'
check "the start-up file is as before" '[ "$(cat "$HOME/.bashrc")" = "$(cat "$HOME/before")" ]'
check "a folder it did not make is refused" 'mkdir "$b" && echo mine > "$b/x" && ! sh install.sh && [ "$(cat "$b/x")" = mine ]'
exit $failed
