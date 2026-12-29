[![BloodPkg](https://bloodpkg.org/badge/arxhr007/blood-bank.svg)](https://bloodpkg.org/pkg/arxhr007/blood-bank/)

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
| `bchown` | Changes the owner of files | `chown` |  |
| `bcp` | Copies files and folders | `cp` |  |
| `bcsplit` | Cuts a file at line numbers or at lines holding a text | `csplit` | yes |
| `bdirname` | Prints the folder part of a path | `dirname` |  |
| `bdu` * | Shows what uses disk space | `du` | yes |
| `bdupes` | Finds duplicate files and moves the extras aside, with undo | `fdupes` | yes |
| `bfd` * | Finds files by name | `fd`, `find` | yes |
| `bhash` * | Makes and checks BLAKE3 or SHA-256 sums | `sha256sum` | yes |
| `binstall` | Copies programs into place and sets their permissions | `install` |  |
| `bisutf8` | Checks that files are valid UTF-8 | `isutf8` | yes |
| `blink` | Makes a second name for a file | `link` |  |
| `bln` | Makes links | `ln` |  |
| `bls` | Lists folders | `ls` |  |
| `bmime` | Tells what kind of file this is from its first bytes |  | yes |
| `bmkdir` | Makes folders | `mkdir` |  |
| `bmkfifo` | Makes named pipes | `mkfifo` |  |
| `bmktemp` | Makes a new file or folder with a name nobody else has | `mktemp` |  |
| `bmountpoint` | Says whether a folder is where something is mounted | `mountpoint` |  |
| `bmv` | Moves and renames | `mv` |  |
| `bnamei` | Follows a path one part at a time and shows what each is | `namei` |  |
| `bpathchk` | Checks that names are usable as file names | `pathchk` |  |
| `bpwd` | Prints the folder you are in | `pwd` |  |
| `breadlink` | Shows where a link points | `readlink` |  |
| `brealpath` | Prints full paths with links resolved | `realpath` |  |
| `brename` | Renames many files by replacing part of their names | `rename` |  |
| `brm` | Removes files and folders | `rm` |  |
| `brmdir` | Removes empty folders | `rmdir` |  |
| `bsplit` | Cuts a file into pieces, never writing over a file that exists | `split` | yes |
| `bsponge` | Reads all the input before writing it, so a file can feed itself | `sponge` |  |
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
| `bbetween` | Prints the lines between a start line and an end line |  | yes |
| `bbox` | Draws a box around text |  | yes |
| `bcapitalize` | Gives every word a capital letter |  | yes |
| `bcenter` | Centres each line in a given width |  | yes |
| `bcol` | Carries out backspaces, so manual pages read cleanly | `col` | yes |
| `bcolrm` | Removes columns of characters from lines | `colrm` |  |
| `bcolumn` | Lines up fields into a table | `column` | yes |
| `bcombine` | Combines the lines of two files with and, or, not or xor | `combine` | yes |
| `bcomm` | Compares two sorted files | `comm` | yes |
| `bcut` | Selected bytes or fields of each line | `cut` | yes |
| `bdedent` | Removes the indent that all lines share |  | yes |
| `bdiff` * | Compares files and folders | `diff` | yes |
| `bdos2unix` | Turns Windows line endings into Linux ones |  | yes |
| `becho` | Prints its arguments | `echo` |  |
| `bemails` | Lists the e-mail addresses in text |  | yes |
| `bexpand` | Turns tabs into spaces | `expand` | yes |
| `bfmt` | Refills paragraphs to an even width | `fmt` | yes |
| `bfold` | Wraps long lines to a width | `fold` | yes |
| `bfzf` * | Filters lines by fuzzy match (not interactive) | `fzf` | yes |
| `bgrep` * | Searches files recursively | `rg`, `grep` | yes |
| `bhead` | First lines or bytes of a file | `head` | yes |
| `bindent` | Puts spaces in front of every line |  | yes |
| `bips` | Lists the IPv4 addresses in text |  | yes |
| `bless` | Reads text a screen at a time | `less` |  |
| `blinks` | Lists the web addresses in text |  | yes |
| `blood-sd` * | Finds and replaces text | `sd` | yes |
| `blook` | Shows the lines that start with a word | `look` | yes |
| `blorem` | Prints placeholder text |  | yes |
| `blower` | Writes text in small letters |  | yes |
| `bmd` * | Shows Markdown in the terminal |  | yes |
| `bnl` | Numbers lines | `nl` | yes |
| `bnumbers` | Lists the numbers in text |  | yes |
| `bpaste` | Joins files side by side | `paste` | yes |
| `bprintf` | Prints arguments laid out by a format | `printf` |  |
| `brev` | Reverses each line | `rev` | yes |
| `brot13` | Turns letters thirteen places round the alphabet | `rot13` | yes |
| `bsed` * | Edits text with sed scripts | `sed` | yes |
| `bseq` | Prints number sequences, with exact decimals | `seq` | yes |
| `bshuf` | Puts lines in random order | `shuf` |  |
| `bslug` | Makes each line safe to use in a web address |  | yes |
| `bsort` * | Sorts lines | `sort` | yes |
| `bsqueeze` | Turns runs of blank lines into one |  | yes |
| `bstripansi` | Removes terminal colours and cursor codes |  | yes |
| `btac` | Prints lines last to first | `tac` | yes |
| `btail` | Last lines or bytes, and what is added later | `tail` | yes |
| `btee` | Copies input to files and to the screen | `tee` | yes |
| `btr` | Translates, squeezes or deletes bytes | `tr` | yes |
| `btrim` | Removes spaces at both ends of each line |  | yes |
| `btsort` | Orders items so that each comes before what needs it | `tsort` | yes |
| `bunexpand` | Turns runs of spaces into tabs | `unexpand` | yes |
| `buniq` | Drops or counts repeated neighbouring lines | `uniq` | yes |
| `bunix2dos` | Turns Linux line endings into Windows ones |  | yes |
| `bupper` | Writes text in capital letters |  | yes |
| `bwc` * | Counts lines, words and bytes | `wc` | yes |
| `bwords` | Writes every word on a line of its own |  | yes |

**Data**

| Tool | What it does | Like | Windows |
|---|---|---|---|
| `bascii` | Shows the ASCII table, or the codes of the text given |  | yes |
| `bbase32` | Encodes or decodes base32 | `base32` | yes |
| `bbase58` | Encodes or decodes base58, without look-alike characters |  | yes |
| `bbase64` | Encodes and decodes base64 | `base64` | yes |
| `bbasenc` | Encodes or decodes base16, base32 or base64 | `basenc` | yes |
| `bbits` | Shows a number in decimal, hex, octal and binary |  | yes |
| `bcksum` | Prints the CRC and size of files | `cksum` | yes |
| `bcmp` | Finds the first byte where two files differ | `cmp` | yes |
| `bcolor` | Turns a colour between #rrggbb and rgb, and shows it |  | yes |
| `bcrc32` | Prints the CRC-32 checksum used by zip and gzip | `crc32` | yes |
| `bcsv` * | Counts, selects and filters CSV |  | yes |
| `bdays` | Counts the days from one date to another |  | yes |
| `bduration` | Writes a number of seconds as days, hours and minutes |  | yes |
| `bentropy` | Measures how random bytes are, from 0 to 8 bits each |  | yes |
| `bepoch` | Turns Unix time into a date, and a date into Unix time |  | yes |
| `bexpr` | Works out an expression | `expr` | yes |
| `bfactor` | Prints the prime factors of numbers | `factor` | yes |
| `bfreq` | Counts how often each character appears |  | yes |
| `bhd` | Shows bytes in hex and as text | `hd` | yes |
| `bhex` | Shows a file as hex, or where two files differ | `xxd` | yes |
| `bhistogram` | Draws a bar for how often each line appears |  | yes |
| `bhtmlescape` | Escapes text so it can be put in HTML |  | yes |
| `bhtmlunescape` | Turns HTML escapes back into characters |  | yes |
| `bipcalc` | Shows the network, mask and host range of an IPv4 block |  | yes |
| `bjoin` | Joins two sorted files on a field they share | `join` | yes |
| `bjq` * | Queries JSON | `jq` | yes |
| `bjsonstr` | Writes text as a JSON string |  | yes |
| `bmcookie` | Prints 32 random hex digits, for a cookie or a key | `mcookie` |  |
| `bmd5sum` | Prints MD5 checksums, to spot damage and not to prove who made a file | `md5sum` | yes |
| `bmorse` | Writes text in Morse code, or reads it with -d |  | yes |
| `bnumfmt` | Writes numbers with K, M and G, and reads them back | `numfmt` | yes |
| `bod` | Dumps files in octal, hex or as characters | `od` | yes |
| `bprimes` | Lists the prime numbers in a range | `primes` | yes |
| `bpwgen` | Makes random passwords | `pwgen` |  |
| `brandom` | Prints random whole numbers in a range |  |  |
| `broman` | Writes numbers as Roman numerals, and reads them back |  | yes |
| `bsha1sum` | Prints and checks SHA-1 checksums | `sha1sum` | yes |
| `bsha224sum` | Prints SHA-224 checksums | `sha224sum` | yes |
| `bsha256sum` | Prints and checks SHA-256 checksums | `sha256sum` | yes |
| `bsha384sum` | Prints and checks SHA-384 checksums | `sha384sum` | yes |
| `bsha512sum` | Prints and checks SHA-512 checksums | `sha512sum` | yes |
| `bsize` | Writes byte counts in KiB, MiB and GiB |  | yes |
| `bstats` | Counts, adds up and averages the numbers in a list |  | yes |
| `bstrings` | Finds readable text in binary files | `strings` | yes |
| `bsum` | Prints a small checksum and block count | `sum` | yes |
| `btemp` | Converts temperatures between Celsius and Fahrenheit |  | yes |
| `btoml` * | Queries and edits TOML |  | yes |
| `btsv` | Turns CSV into tab-separated text, and back with -r |  | yes |
| `burldecode` | Decodes text taken from a web address |  | yes |
| `burlencode` | Encodes text for use in a web address |  | yes |
| `buuidgen` | Makes random UUIDs | `uuidgen` |  |
| `bweekday` | Says which day of the week a date falls on |  | yes |
| `bwordfreq` | Counts how often each word appears |  | yes |

**System and programming**

| Tool | What it does | Like | Windows |
|---|---|---|---|
| `barch` | Prints the kind of processor | `arch` |  |
| `bbench` * | Times commands |  | yes |
| `bcal` | Prints the calendar of a month | `cal` | yes |
| `bchronic` | Runs a program and shows its output only if it fails | `chronic` |  |
| `bclear` | Clears the screen | `clear` |  |
| `bdate` | Prints the date and time | `date` | yes |
| `bdf` | Shows how full each disk is | `df` |  |
| `benv` | Runs a program with changed environment variables, or lists them | `env` |  |
| `benvsubst` | Fills in environment variables in text | `envsubst` | yes |
| `berrno` | Looks up a system error by number or name | `errno` |  |
| `bfalse` | Does nothing, unsuccessfully | `false` |  |
| `bfindmnt` | Lists what is mounted where | `findmnt` |  |
| `bflock` | Runs a program while holding a lock on a file, so two never run at once | `flock` |  |
| `bfree` | Shows how much memory is free | `free` |  |
| `bgroups` | Prints the groups you are in | `groups` |  |
| `bhostid` | Prints the number that identifies this host | `hostid` |  |
| `bhostname` | Prints the name of this computer | `hostname` |  |
| `bid` | Prints your user and group numbers | `id` |  |
| `bifne` | Runs a program only if there is something on standard input | `ifne` |  |
| `bipcs` | Lists shared memory, message queues and semaphores | `ipcs` |  |
| `bkill` | Sends a signal to processes |  |  |
| `blogname` | Prints the name you logged in with | `logname` |  |
| `blood-loc` * | Counts lines of code |  | yes |
| `blscpu` | Describes the processor | `lscpu` |  |
| `blslocks` | Lists the file locks that are held | `lslocks` |  |
| `blsmod` | Lists the loaded kernel modules | `lsmod` |  |
| `bnice` | Runs a program at a lower priority | `nice` |  |
| `bnohup` | Runs a program that goes on after you log out | `nohup` |  |
| `bnologin` | Politely refuses a login | `nologin` |  |
| `bnproc` | Counts the processors you can use | `nproc` |  |
| `bpath` | Lists the folders in PATH and marks the ones that are missing |  |  |
| `bpee` | Gives the same input to several commands | `pee` |  |
| `bpgrep` | Finds processes by name | `pgrep` |  |
| `bpidof` | Prints the process numbers of a program | `pidof` |  |
| `bpidwait` | Waits until processes have ended |  |  |
| `bpm` * | Shows running processes | `ps`, `top` |  |
| `bpmap` | Shows the memory a process has mapped | `pmap` |  |
| `bports` | Lists the network ports that are being listened on |  |  |
| `bprintenv` | Prints environment variables | `printenv` | yes |
| `bps` | Lists the running processes |  |  |
| `bpwdx` | Shows the folder each process is working in | `pwdx` |  |
| `bsleep` | Waits for a length of time | `sleep` | yes |
| `bsync` | Writes what is waiting in memory to the disks | `sync` |  |
| `bsysctl` | Reads kernel settings; it never changes them | `sysctl` |  |
| `btest` | Checks files and compares values, for use in scripts |  |  |
| `btime` | Runs a program and says how long it took |  |  |
| `btimeout` | Stops a command after a time limit | `timeout` |  |
| `btrue` | Does nothing, successfully | `true` |  |
| `bts` | Puts the time in front of every line | `ts` |  |
| `btty` | Prints the name of your terminal | `tty` |  |
| `buname` | Prints the name and version of the system | `uname` |  |
| `buptime` | Shows how long the system has been running | `uptime` |  |
| `bwatch` | Runs a command again when files change | `watchexec`, `entr` | yes |
| `bwhereis` | Finds the program and manual page of a command | `whereis` |  |
| `bwhich` | Finds where a command lives | `which` |  |
| `bwhoami` | Prints your user name | `whoami` |  |
| `bxargs` | Runs commands built from input, several at once | `xargs` | yes |
| `byes` | Prints the same line until stopped | `yes` | yes |

205 tools: 186 written here, and 19 marked * made by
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
./new.sh bvowels "Counts the vowels in text"
```

That makes a tool that already builds. [CONTRIBUTING.md](CONTRIBUTING.md) takes you from there to a pull request,
An issue is the place to propose a tool, or to report where one differs from its original.
New tools appear on the website with the next release. If you work with a coding agent, it will find what it needs in
[AGENTS.md](AGENTS.md).

## Licences

What is written here is under the [MIT licence](LICENSE). So are Anomaly's tools: their licence and
third-party notices are in `licenses/blood/` in each archive. This project is not affiliated with Anomaly.
