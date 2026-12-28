<p align="center"><img src="docs/banner.png" alt="blood-bank: everyday commands, written in Blood" width="820"></p>

<p align="center">
  <a href="https://arxhr007.github.io/blood-bank/">Website</a> |
  <a href="#install">Install</a> |
  <a href="#tools">Tools</a> |
  <a href="CONTRIBUTING.md">Add a tool</a>
</p>

Everyday command-line tools, rewritten in [Blood](https://blood-lang.org). `ls` is `bls`, `cat f | head` is
`cat f | bhead`, and so on. Each tool is one binary. They run on Linux, and most run on Windows too.

> [!WARNING]
> Blood is early pre-alpha, and so are these. They are tested against the originals, but keep backups, and
> do not replace the programs your system itself uses.

## Install

**Linux** (x86-64 with AVX2, glibc 2.34 or newer):

```sh
curl -fsSL https://arxhr007.github.io/blood-bank/install.sh | sh
```

**Windows** (64-bit, in PowerShell):

```powershell
irm https://arxhr007.github.io/blood-bank/install.ps1 | iex
```

Both install for your user only and need no administrator rights. The scripts are
[install.sh](install.sh) and [install.ps1](install.ps1), if you want to read them first. You can also take the
archive from the [latest release](https://github.com/arxhr007/blood-bank/releases/latest) and copy what you
want out of `bin/`.

### Use them under the old names

```sh
blood-bank on             # ls runs bls, head runs bhead, awk runs bawk...
blood-bank on cp mv rm    # these change files, so they wait to be named
blood-bank off            # back to the originals
```

This affects only what you type. Scripts and `sudo` keep using the originals, and `\ls` runs the original once.
On Windows it adds Linux names that Windows lacks, such as `head`, `awk` and `sed`.

`blood-bank update` installs the latest release and `blood-bank uninstall` removes everything.

## Tools

<!-- tools -->
**Files and folders**

| Tool | What it does | Like | Windows |
|---|---|---|---|
| `bbasename` | Strips folders, and a suffix, from a path | `basename` |  |
| `bchgrp` | Changes the group of files | `chgrp` |  |
| `bchmod` | Changes who may read, write and run files | `chmod` |  |
| `bcp` | Copies files and folders | `cp` |  |
| `bdirname` | Prints the folder part of a path | `dirname` |  |
| `bdu` * | Shows what uses disk space | `du` | yes |
| `bdupes` | Finds duplicate files and moves the extras aside, with undo | `fdupes` | yes |
| `bfd` * | Finds files by name | `fd`, `find` | yes |
| `bhash` * | Makes and checks BLAKE3 or SHA-256 sums | `sha256sum` | yes |
| `blink` | Makes a second name for a file | `link` |  |
| `bln` | Makes links | `ln` |  |
| `bls` | Lists folders | `ls` |  |
| `bmkdir` | Makes folders | `mkdir` |  |
| `bmkfifo` | Makes named pipes | `mkfifo` |  |
| `bmv` | Moves and renames | `mv` |  |
| `bpathchk` | Checks that names are usable as file names | `pathchk` |  |
| `bpwd` | Prints the folder you are in | `pwd` |  |
| `breadlink` | Shows where a link points | `readlink` |  |
| `brealpath` | Prints full paths with links resolved | `realpath` |  |
| `brm` | Removes files and folders | `rm` |  |
| `brmdir` | Removes empty folders | `rmdir` |  |
| `bstat` | Shows everything recorded about a file | `stat` |  |
| `btouch` | Makes empty files and sets times | `touch` |  |
| `btree` | Draws a folder as a tree | `tree` | yes |
| `btruncate` | Shrinks or grows a file to a size | `truncate` |  |
| `bunlink` | Removes one file or link | `unlink` |  |

**Text**

| Tool | What it does | Like | Windows |
|---|---|---|---|
| `bawk` * | Runs awk programs | `awk` | yes |
| `bbat` * | Prints files with syntax colours | `bat`, `cat` | yes |
| `bcolrm` | Removes columns of characters from lines | `colrm` |  |
| `bcolumn` | Lines up fields into a table | `column` | yes |
| `bcomm` | Compares two sorted files | `comm` | yes |
| `bcut` | Selected bytes or fields of each line | `cut` | yes |
| `bdiff` * | Compares files and folders | `diff` | yes |
| `becho` | Prints its arguments | `echo` |  |
| `bfzf` * | Filters lines by fuzzy match (not interactive) | `fzf` | yes |
| `bgrep` * | Searches files recursively | `rg`, `grep` | yes |
| `bhead` | First lines or bytes of a file | `head` | yes |
| `bless` | Reads text a screen at a time | `less` |  |
| `blood-sd` * | Finds and replaces text | `sd` | yes |
| `blook` | Shows the lines that start with a word | `look` | yes |
| `bmd` * | Shows Markdown in the terminal |  | yes |
| `bnl` | Numbers lines | `nl` | yes |
| `bpaste` | Joins files side by side | `paste` | yes |
| `bprintf` | Prints arguments laid out by a format | `printf` |  |
| `brev` | Reverses each line | `rev` | yes |
| `bsed` * | Edits text with sed scripts | `sed` | yes |
| `bseq` | Prints number sequences, with exact decimals | `seq` | yes |
| `bsort` * | Sorts lines | `sort` | yes |
| `btac` | Prints lines last to first | `tac` | yes |
| `btail` | Last lines or bytes, and what is added later | `tail` | yes |
| `btee` | Copies input to files and to the screen | `tee` | yes |
| `btr` | Translates, squeezes or deletes bytes | `tr` | yes |
| `btsort` | Orders items so that each comes before what needs it | `tsort` | yes |
| `buniq` | Drops or counts repeated neighbouring lines | `uniq` | yes |
| `bwc` * | Counts lines, words and bytes | `wc` | yes |

**Data**

| Tool | What it does | Like | Windows |
|---|---|---|---|
| `bbase32` | Encodes or decodes base32 | `base32` | yes |
| `bbase64` | Encodes and decodes base64 | `base64` | yes |
| `bcksum` | Prints the CRC and size of files | `cksum` | yes |
| `bcmp` | Finds the first byte where two files differ | `cmp` | yes |
| `bcsv` * | Counts, selects and filters CSV |  | yes |
| `bexpr` | Works out an expression | `expr` | yes |
| `bhd` | Shows bytes in hex and as text | `hd` | yes |
| `bhex` | Shows a file as hex, or where two files differ | `xxd` | yes |
| `bjq` * | Queries JSON | `jq` | yes |
| `bnumfmt` | Writes numbers with K, M and G, and reads them back | `numfmt` | yes |
| `bod` | Dumps files in octal, hex or as characters | `od` | yes |
| `bsha1sum` | Prints and checks SHA-1 checksums | `sha1sum` | yes |
| `bsha256sum` | Prints and checks SHA-256 checksums | `sha256sum` | yes |
| `bsha384sum` | Prints and checks SHA-384 checksums | `sha384sum` | yes |
| `bsha512sum` | Prints and checks SHA-512 checksums | `sha512sum` | yes |
| `bstrings` | Finds readable text in binary files | `strings` | yes |
| `bsum` | Prints a small checksum and block count | `sum` | yes |
| `btoml` * | Queries and edits TOML |  | yes |

**System and programming**

| Tool | What it does | Like | Windows |
|---|---|---|---|
| `barch` | Prints the kind of processor | `arch` |  |
| `bbench` * | Times commands |  | yes |
| `bclear` | Clears the screen | `clear` |  |
| `bgroups` | Prints the groups you are in | `groups` |  |
| `bhostname` | Prints the name of this computer | `hostname` |  |
| `bid` | Prints your user and group numbers | `id` |  |
| `blood-loc` * | Counts lines of code |  | yes |
| `bnproc` | Counts the processors you can use | `nproc` |  |
| `bpidof` | Prints the process numbers of a program | `pidof` |  |
| `bpm` * | Shows running processes | `ps`, `top` |  |
| `bprintenv` | Prints environment variables | `printenv` | yes |
| `bsleep` | Waits for a length of time | `sleep` | yes |
| `btty` | Prints the name of your terminal | `tty` |  |
| `bwatch` | Runs a command again when files change | `watchexec`, `entr` | yes |
| `bwhich` | Finds where a command lives | `which` |  |
| `bwhoami` | Prints your user name | `whoami` |  |
| `bxargs` | Runs commands built from input, several at once | `xargs` | yes |

90 tools: 71 written here, and 19 marked * made by
[Anomaly](https://github.com/anomalyco/blood), the authors of Blood, and included unchanged.
<!-- /tools -->

Every tool has `--help`. They cover the common options, not all of them: see
[how they differ from the originals](docs/differences.md).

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

## How they are tested

Every change runs these on GitHub:

- Text tools run beside the originals on thousands of generated inputs, and the output must be the same.
- File tools run beside `cp`, `mv`, `rm` and others on random folders, and what is left on disk must be the same.
- Another set tries to make the file tools lose data: full disks, unreadable files, links in circles, `brm -rf /`.
- `bless` is driven through a pretend terminal.

## Add a tool

```sh
./new.sh brot13 "Shifts letters by thirteen places"
```

That makes a tool that already builds. [CONTRIBUTING.md](CONTRIBUTING.md) takes you from there to a pull request,
and [open issues](https://github.com/arxhr007/blood-bank/labels/new%20tool) list tools nobody has written yet.
New tools appear on the website with the next release. If you work with a coding agent, it will find what it needs in
[AGENTS.md](AGENTS.md).

## Licences

What is written here is under the [MIT licence](LICENSE). So are Anomaly's tools: their licence and
third-party notices are in `licenses/blood/` in each archive. This project is not affiliated with Anomaly.
