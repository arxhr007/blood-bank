# How these tools differ from the originals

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
- `bls -C` separates columns with spaces, not tabs. `bls` has no `-c`, `-u`, `-v`, `-s`, `-w` or `--time-style` yet.
- `bln -sf` refuses to replace a file with a link that would point to itself. GNU `ln` does it, and the file is gone.
- `bmkdir -m` takes octal modes only, and `btouch -d` takes ISO dates or `@SECONDS`.

**Text and the rest**

- `bjoin` does not check that its files are sorted, and has no `-e` or `-i`. `bsplit` stops when two-letter endings
  run out, so give `-a` for more, and it keeps each piece in memory while writing it. `bcsplit` takes line numbers and
  plain `/text/`, not patterns. `btimeout` signals only the command itself, not programs it started. `bfactor` reads
  numbers up to 18446744073709551615. `bshuf` reads all its input first.

- The tools added after 0.9.0 cover the common use of their originals only.
  `btest` takes one condition, without `-a`, `-o` or brackets. `bpgrep` matches plain text, not patterns. `bkill`
  signals single processes, never groups. `bsysctl` only reads. `bdate` prints and cannot set the clock, and knows
  `%Y %m %d %e %H %M %S %F %T %a %b %s`. `bps` takes no options. `brename` never overwrites a file. `binstall` and
  `bchown` work on the names given, not whole trees. `bfmt` has only `-w`.

- `bcmp` accepts one or two inputs, with `-s`, `-l`, `-n` and `-i N[:M]`. It does not accept
  unequal skips when both operands are stdin or identify the same non-regular input (one stream
  cannot be independently positioned). Counts
  accept decimal, octal, hexadecimal and binary with optional size suffixes. Non-regular
  inputs read sequentially; ordinary named files use positional reads, and redirected regular stdin
  seeks when supported, advancing the inherited cursor without closing it.
  Diagnostics are English.
  Quiet comparisons read content rather than treating reported file size as proof of inequality,
  so they may consume more redirected input than GNU when file sizes differ.
- Text is compared and cut as bytes, like GNU tools under `LC_ALL=C`. `brev` keeps UTF-8 characters whole.
- `bxargs -P` keeps the output of each command together and in input order, so it appears in batches.
  Commands get no keyboard input.
- `bpwd` acts like the shell's own `pwd`, which keeps links in the path; `/usr/bin/pwd` resolves them.
- `bwhoami` and `bid` find names in `/etc/passwd` and `/etc/group` only, not in network directories. `bid` cannot ask about another user.
- `bhostname` only reads the name, with `-s` to shorten it.
- `bcolrm` refuses a last column before the first, and counts every character as one column wide.
- `bhd -s` past the end of the input prints the end of the input as the offset.
- `bcolumn` has only `-t`; `bexpr` has no `:` or `match` patterns. `bprintf` has no `%a` hex-float
  output, and its float conversions read binary64, so values outside its range and the last digits at high
  precision can differ from the original's `long double`.
- `bnumfmt` reads and writes whole numbers; `bod` takes one `-t` type at a time; `bchmod` has only `-R`.
- `btsort` stops with a message when the pairs go in a circle; GNU `tsort` also prints an order.
- `bsha1sum -c`, `bsha512sum -c` and `bsha256sum -c` read `CHECKSUM  NAME` lines, not the `SHA256 (NAME) = CHECKSUM` form.
- `bsleep` takes plain numbers with `s`, `m`, `h` or `d`, not exponents or hexadecimal.
- `bpkill` matches plain text, not patterns. `btput` knows the common names only and writes `xterm` sequences
  whatever `TERM` says. `bzipinfo` only lists names, and does not read Zip64 files. `brenice` takes process numbers,
  not groups or users. `bprlimit` only shows limits. `bgetconf` knows the names in its `--help`. `bfuser` compares
  resolved paths and has no options. `bgzcat` reads gzip only, and holds the whole file in memory.
- `btac`, `bpaste`, `bcomm`, `bbase64` and `bxargs` read their whole input into memory.
- `bless` searches for plain text, not patterns, and keeps what it has read in memory. It shows control
  characters instead of sending them to the terminal; only colours get through.
- `btail -f` checks for changes five times a second.
- `bdupes` never deletes. It compares the actual bytes before each move and writes a journal first, so
  an interrupted run can still be undone.
- `bwatch` stops the whole process group of the previous run. It ignores `.git`, `node_modules`, `target`
  and similar folders unless you pass `--no-default-ignore`.

**Old names**

- `bdiff` can pick other lines than `diff` when two files differ a lot. Both answers are correct.
- `bawk` is a POSIX awk. It has no `strftime`, `systime` or `gensub`, which some other versions add.
- `bgrep` works like `rg`, not `grep`: for example, `-E` sets the text encoding. So it stands in for `rg` only.
- `bdu` shows bars and totals of its own, so it does not stand in for `du`.
- `ls`, `cp`, `mv`, `rm`, `sort`, `tee` and `diff` are not offered on Windows, where PowerShell has its own.
