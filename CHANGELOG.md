# Changelog

## Unreleased

- Ten new tools: `bgzcat`, `bb2sum`, `bpkill`, `bkillall`, `btput`, `bzipinfo`, `brenice`, `bprlimit`,
  `bgetconf` and `bfuser`.
- `btac` takes `-b` / `--before`, like `tac`. Thanks to @Velosand.

## 0.13.0

- `bmd5sum` and `bsha224sum` can check files with `-c`, like the other checksum tools. Thanks to @gavndev.
- `bprintf` prints decimal numbers with `%f`, `%e` and `%g`. Thanks to @gavndev.
- `bunexpand -t 2,4` leaves the rest of a line alone after the last tab stop. Thanks to @eddyflores100-lang.

## 0.12.1

- `bsnake`, `bkebab`, `bcamel` and the other naming tools now split `HTTPServer` into `HTTP` and `Server`.

## 0.12.0

340 more small tools written in Blood, which makes 545 with Anomaly's 19.

- Text: changing case and naming style, trimming, quoting, filtering and reordering lines, and finding tags,
  links and code in HTML and Markdown.
- Data: encoders and decoders, checksums and hashes, statistics, number theory, bases, unit and colour
  conversion, dates, IP addresses, versions and checks for card, book and bank numbers.
- System and files: what `/proc` knows about the machine and its processes, and searches over a folder.
- None of them takes over an old command name. They are compared with expected output in `tests/many.py`,
  and the system ones are only checked for running correctly.

## 0.11.1

Seventeen new tools, among them the nine that were asked for in the issues.

- `bfold`, `bexpand`, `bunexpand`, `bfactor` and `byes` follow their originals.
- `bshuf`, `bjoin`, `bsplit`, `bcsplit`, `bdf` and `btimeout` cover the common options, and take over an old name
  only when asked for by it. `bsplit` and `bcsplit` never write over a file that exists.
- Also `bprimes`, `btsv`, `bjsonstr`, `blorem`, `btemp` and `bnologin`.

## 0.10.0

Ninety-eight new tools. None of those that change or delete files takes over an old name unless you ask for it by name.

- Text: `brot13`, `bupper`, `blower`, `bcapitalize`, `btrim`, `bsqueeze`, `bslug`, `bwords`, `bindent`, `bdedent`,
  `bfmt`, `bcenter`, `bbox`, `bbetween`, `bcombine`, `bcol`, `bstripansi`, `bdos2unix`, `bunix2dos`, `blinks`,
  `bemails`, `bips`, `bnumbers`
- Data: `bmd5sum`, `bsha224sum`, `bcrc32`, `bbase58`, `bbasenc`, `burlencode`, `burldecode`, `bhtmlescape`,
  `bhtmlunescape`, `bmorse`, `bascii`, `bentropy`, `bfreq`, `bwordfreq`, `bhistogram`, `bstats`, `broman`, `bbits`,
  `bipcalc`, `bweekday`, `bdays`, `bduration`, `bepoch`, `bsize`, `bcolor`, `bpwgen`, `brandom`, `buuidgen`, `bmcookie`
- Files: `bmime`, `bisutf8`, `bnamei`, `bmountpoint`, `bmktemp`, `binstall`, `bchown`, `brename`, `bsponge`
- System: `btrue`, `bfalse`, `btest`, `buname`, `blogname`, `bhostid`, `buptime`, `bfree`, `bps`, `bpgrep`, `bpwdx`,
  `bpmap`, `bpidwait`, `bkill`, `bnice`, `bnohup`, `benv`, `btime`, `bflock`, `bchronic`, `bifne`, `bpee`, `bts`,
  `bsysctl`, `blsmod`, `blscpu`, `blslocks`, `bfindmnt`, `bipcs`, `bsync`, `bdate`, `bcal`, `bpath`, `bwhereis`,
  `berrno`, `benvsubst`, `bports`

## 0.9.0

New tool: `bcmp`, contributed by @troytsv. It does not stand in for `cmp`: run it as `bcmp`.

`bnumfmt` now does as coreutils 9.5 and later: `--to=si` writes the thousand as `k`, and `--from=iec-i` wants `Ki` rather than `K`.

## 0.8.0

Twenty new tools: `bbase32`, `bsha384sum`, `bcksum`, `bsum`, `bcolrm`, `bhd`, `bod`, `bgroups`, `blink`, `bmkfifo`,
`barch`, `blook`, `bpidof`, `bpathchk`, `bcolumn`, `bnumfmt`, `bchmod`, `bchgrp`, `bexpr` and `bprintf`.
`chmod`, `chgrp`, `colrm`, `column`, `expr` and `printf` are turned on only by name.

## 0.7.0

New tools: `bpwd`, `becho`, `bclear`, `btty`, `bwhoami`, `bid` and `bhostname`.

## 0.6.0

New tools: `bsha1sum`, `bsha512sum`, `breadlink`, `bwhich`, `btsort`, `btruncate` and `bunlink`.
`truncate` and `unlink` are turned on only by name.

## 0.5.0

New tools: `bbasename`, `bdirname`, `bprintenv`, `bsleep`, `brmdir`, `bnproc` and `bsha256sum`.
`blood-bank on rmdir` turns on `brmdir` for `rmdir`; the others are turned on by plain `blood-bank on`.

## 0.4.1

- `bls`: `-C`, `-p`, `-n`, `-g`, `-o`, `-G`, `-X`, `--sort`, `--group-directories-first`, and `--color` without a value.
  Ubuntu's own `l` alias (`ls -CF`) works with the old names on.
- `bless`: `-R`, `-X` and `-i`, so `less -FRX` works.
- `bxargs`: `-L`, and a clear message for options it does not know.
- `bcp -u` says so when both names are the same file.
- `blood-bank uninstall` finishes when a start-up file holds nothing else.

## 0.4.0

- One command installs everything, on Linux and on Windows.
- `blood-bank on` lets the tools stand in under the old names, so that `ls` runs `bls`. `blood-bank off` undoes it.
- `blood-bank update` and `blood-bank uninstall`.
- Files for Windows: 37 of the 48 tools.
- `./new.sh` starts a new tool, and every change is tested on Linux and Windows.
- MIT licence.

## 0.3.0

- `bls`, `bcp`, `bmv`, `brm`, `bmkdir`, `btouch`, `bln`, `bstat`, `brealpath` and `bless`.

## 0.2.0

- 19 text and data tools, and 19 by Anomaly included unchanged.
