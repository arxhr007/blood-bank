# blood-bank

Everyday Linux command-line tools written in [Blood](https://blood-lang.org). Each one is a single
binary. Names start with `b`, so nothing hides the tools your system already has.

Some come from [Anomaly](https://github.com/anomalyco/blood), the authors of Blood, and are included
unchanged. The rest were written here to fill the gaps.

## Install

Download the archive from the latest release, then:

```sh
sha256sum -c SHA256SUMS.txt
tar -xzf blood-bank-*-linux-x86_64.tar.gz
install -m 0755 blood-bank-*/bin/* ~/.local/bin/
```

The binaries need an x86-64 CPU with AVX2 (most since 2013) and glibc 2.34 or newer (Ubuntu 22.04,
Debian 12, Fedora 35).

## Written here

Files and folders:

| Tool | What it does | Follows |
|---|---|---|
| `bls` | Lists folders | `ls` |
| `bcp` | Copies files and folders | `cp` |
| `bmv` | Moves and renames | `mv` |
| `brm` | Removes files and folders | `rm` |
| `bmkdir` | Makes folders | `mkdir` |
| `btouch` | Makes empty files and sets times | `touch` |
| `bln` | Makes links | `ln` |
| `bstat` | Shows everything recorded about a file | `stat` |
| `brealpath` | Prints full paths with links resolved | `realpath` |
| `btree` | Draws a folder as a tree | `tree` |
| `bdupes` | Finds duplicate files and moves the extras aside, with undo | `fdupes` |

Text and data:

| Tool | What it does | Follows |
|---|---|---|
| `bless` | Reads text a screen at a time | `less` |
| `bhead` | First lines or bytes of a file | `head` |
| `btail` | Last lines or bytes, and what is added later (`-f`) | `tail` |
| `bcut` | Selected bytes or fields of each line | `cut` |
| `buniq` | Drops or counts repeated neighbouring lines | `uniq` |
| `btr` | Translates, squeezes or deletes bytes | `tr` |
| `btee` | Copies input to files and to the screen | `tee` |
| `bnl` | Numbers lines | `nl` |
| `bseq` | Prints number sequences, with exact decimals | `seq` |
| `btac` | Prints lines last to first | `tac` |
| `brev` | Reverses each line | `rev` |
| `bpaste` | Joins files side by side | `paste` |
| `bcomm` | Compares two sorted files | `comm` |
| `bstrings` | Finds readable text in binary files | `strings` |
| `bbase64` | Encodes and decodes base64 | `base64` |
| `bxargs` | Runs commands built from input, `-P` at once | `xargs` |
| `bhex` | Shows a file as hex, or where two files differ | `xxd` |
| `bwatch` | Runs a command again when files change | `watchexec`, `entr` |

## Made by Anomaly

| Tool | What it does | Similar to |
|---|---|---|
| `bgrep` | Searches files recursively | `rg`, `grep` |
| `bfd` | Finds files by name | `fd`, `find` |
| `bdu` | Shows what uses disk space | `du` |
| `bsort` | Sorts lines | `sort` |
| `bawk` | Runs awk programs | `awk` |
| `bsed` | Edits text with sed scripts | `sed` |
| `bdiff` | Compares files and folders | `diff` |
| `bjq` | Queries JSON | `jq` |
| `btoml` | Queries and edits TOML | |
| `bcsv` | Counts, selects and filters CSV | |
| `bpm` | Shows running processes | `ps`, `top` |
| `bbat` | Prints files with syntax colours | `bat`, `cat` |
| `bwc` | Counts lines, words and bytes | `wc` |
| `bhash` | Makes and checks BLAKE3 or SHA-256 sums | `sha256sum` |
| `bmd` | Shows Markdown in the terminal | |
| `bfzf` | Filters lines by fuzzy match (not interactive) | `fzf` |
| `bbench` | Times commands | |
| `blood-loc` | Counts lines of code | |
| `blood-sd` | Finds and replaces text | `sd` |

## Examples

```sh
bfd -e log | bxargs -P 4 -n 1 bhash --sha256
btail -n 0 -f app.log | bgrep error
bcut -d : -f 1,7 /etc/passwd | bsort | bhead -n 5
bhex old.bin --diff new.bin
bdupes ~/Photos --move-to ~/extras      # keep one of each, move the rest
bdupes --undo ~/extras                  # put them all back
bwatch -e c,h -- make test
```

Every tool has `--help`.

## How the tools here differ from the originals

They cover the common options, not all of them.

**Files and folders**

- `brm` refuses `.`, `..`, the root folder under any name, and `link/`. There is no switch to override
  this. `-i` and `-v` work on each name you give, not on everything inside a folder.
- `bmv` between file systems copies everything under a temporary name first. If any part fails, the
  source stays as it was and the partial copy is removed. It never merges into a folder that has
  something in it.
- `bcp` and `bmv` refuse to put a folder into itself, or a link over the file it points to.
- `bcp -a`, and `bmv` between file systems, do not keep hard links, ACLs or extended attributes.
- `bcp -r` and `bmv` between file systems cannot copy names that are not valid UTF-8, devices or
  sockets. They say so and exit with 1. `bls` counts such names but does not list them.
- `bmkdir -m` takes octal modes only, and `btouch -d` takes ISO dates or `@SECONDS`.

**Text and the rest**

- Text is compared and cut as bytes, like GNU tools under `LC_ALL=C`. `brev` keeps UTF-8 characters whole.
- `bxargs -P` keeps the output of each command together and in input order, so it appears in batches.
  Commands get no keyboard input.
- `btac`, `bpaste`, `bcomm`, `bbase64` and `bxargs` read their whole input into memory.
- `bless` searches for plain text, not patterns, and keeps what it has read in memory. It shows control
  characters instead of sending them to the terminal; only colours get through.
- `btail -f` checks for changes five times a second.
- `bdupes` never deletes. It compares the actual bytes before each move and writes a journal first, so
  an interrupted run can still be undone.
- `bwatch` stops the whole process group of the previous run. It ignores `.git`, `node_modules`, `target`
  and similar folders unless you pass `--no-default-ignore`.

Blood is early pre-alpha. Keep backups, and do not swap these in for system tools.

## Build

You need Blood 0.0.25, Clang 16 or newer, and `ld.lld`.

```sh
./build.sh                 # check, lint, test and build the tools written here
./official.sh              # fetch or build Anomaly's tools, checked against pinned SHA-256 sums
python3 tests/compare.py   # run each tool beside the GNU one on random input
python3 tests/filetools.py # the same for file tools, comparing the folders they leave behind
python3 tests/danger.py    # try to make the file tools lose data, in a sandbox
python3 tests/pager.py     # drive bless through a pretend terminal
python3 tests/behave.py    # check the tools that keep running or run commands
./package.sh 0.3.0         # pack everything into dist/
```

The tools written here also build on Windows with `build.ps1`, except `bless` and those that
share `files/`, which need Linux.

To add a tool, create `tools/<name>/` with a `package.blood` and a `main.blood`. The scripts pick it up
by folder name. Shared code for reading input is in `kit/`, and for
managing files in `files/`.

## Licences

Anomaly's tools are under the MIT licence. Their licence and third-party notices are in
`licenses/blood/` inside each release archive.
