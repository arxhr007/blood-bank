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
| `bbigfiles` | Lists the ten largest files under a folder |  |  |
| `bbinaryfiles` | Lists the files that are not text |  |  |
| `bbrokenlinks` | Lists links that lead nowhere |  |  |
| `bchgrp` | Changes the group of files | `chgrp` |  |
| `bchmod` | Changes who may read, write and run files | `chmod` |  |
| `bchown` | Changes the owner of files | `chown` |  |
| `bcp` | Copies files and folders | `cp` |  |
| `bcrlffiles` | Lists the files that have Windows line endings |  |  |
| `bcsplit` | Cuts a file at line numbers or at lines holding a text | `csplit` | yes |
| `bdeepest` | Prints the most deeply nested path |  |  |
| `bdirname` | Prints the folder part of a path | `dirname` |  |
| `bdu` * | Shows what uses disk space | `du` | yes |
| `bdupes` | Finds duplicate files and moves the extras aside, with undo | `fdupes` | yes |
| `bdupnames` | Lists file names that appear in more than one folder |  |  |
| `bemptydirs` | Lists the folders that hold nothing |  |  |
| `bemptyfiles` | Lists the files that hold nothing |  |  |
| `bexecutables` | Lists the files that may be run |  |  |
| `bextcount` | Counts the files of each extension |  |  |
| `bfd` * | Finds files by name | `fd`, `find` | yes |
| `bfilecount` | Counts files, folders and links under a folder |  |  |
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
| `bnewest` | Lists the ten files changed most recently |  |  |
| `boldest` | Lists the ten files changed longest ago |  |  |
| `bpathchk` | Checks that names are usable as file names | `pathchk` |  |
| `bpwd` | Prints the folder you are in | `pwd` |  |
| `breadlink` | Shows where a link points | `readlink` |  |
| `brealpath` | Prints full paths with links resolved | `realpath` |  |
| `brename` | Renames many files by replacing part of their names | `rename` |  |
| `brm` | Removes files and folders | `rm` |  |
| `brmdir` | Removes empty folders | `rmdir` |  |
| `bspacenames` | Lists names that hold a space |  |  |
| `bsplit` | Cuts a file into pieces, never writing over a file that exists | `split` | yes |
| `bsponge` | Reads all the input before writing it, so a file can feed itself | `sponge` |  |
| `bstat` | Shows everything recorded about a file | `stat` |  |
| `bsubdirs` | Lists every folder under a folder |  |  |
| `bsymlinks` | Lists the symbolic links under a folder |  |  |
| `btotalsize` | Adds up the sizes of the files under a folder |  |  |
| `btouch` | Makes empty files and sets times | `touch` |  |
| `btree` | Draws a folder as a tree | `tree` | yes |
| `btruncate` | Shrinks or grows a file to a size | `truncate` |  |
| `bunlink` | Removes one file or link | `unlink` |  |
| `bworldwritable` | Lists files that anyone may change |  |  |

**Text**

| Tool | What it does | Like | Windows |
|---|---|---|---|
| `bacronym` | Makes an acronym from the words of each line |  | yes |
| `balnum` | Keeps only letters and digits |  | yes |
| `baltcase` | Alternates small and capital letters |  | yes |
| `basciionly` | Removes everything outside ASCII |  | yes |
| `batbash` | Swaps A with Z, B with Y and so on |  | yes |
| `bawk` * | Runs awk programs | `awk` | yes |
| `bbackticked` | Lists the text inside backticks |  | yes |
| `bbat` * | Prints files with syntax colours | `bat`, `cat` | yes |
| `bbetween` | Prints the lines between a start line and an end line |  | yes |
| `bblanklines` | Prints the blank lines |  | yes |
| `bbox` | Draws a box around text |  | yes |
| `bbraced` | Lists the text inside curly brackets |  | yes |
| `bbracketed` | Lists the text inside square brackets |  | yes |
| `bbylength` | Sorts lines by their length |  | yes |
| `bcamel` | Writes words as camelCase |  | yes |
| `bcapitalize` | Gives every word a capital letter |  | yes |
| `bcenter` | Centres each line in a given width |  | yes |
| `bcodeblocks` | Prints the code blocks of a Markdown file |  | yes |
| `bcol` | Carries out backspaces, so manual pages read cleanly | `col` | yes |
| `bcollapse` | Turns runs of blanks into one space |  | yes |
| `bcolrm` | Removes columns of characters from lines | `colrm` |  |
| `bcolumn` | Lines up fields into a table | `column` | yes |
| `bcombine` | Combines the lines of two files with and, or, not or xor | `combine` | yes |
| `bcomm` | Compares two sorted files | `comm` | yes |
| `bcomments` | Prints the lines that start with # |  | yes |
| `bconstcase` | Writes words as CONSTANT_CASE |  | yes |
| `bcquote` | Writes each line with C escapes |  | yes |
| `bcsvquote` | Quotes each line as one CSV cell |  | yes |
| `bcut` | Selected bytes or fields of each line | `cut` | yes |
| `bdedent` | Removes the indent that all lines share |  | yes |
| `bdiff` * | Compares files and folders | `diff` | yes |
| `bdigits` | Keeps only the digits |  | yes |
| `bdos2unix` | Turns Windows line endings into Linux ones |  | yes |
| `bdotcase` | Writes words as dot.case |  | yes |
| `bdropfirst` | Drops the first line, such as a heading |  | yes |
| `bdroplast` | Drops the last line |  | yes |
| `becho` | Prints its arguments | `echo` |  |
| `bemails` | Lists the e-mail addresses in text |  | yes |
| `bevenlines` | Prints the 2nd, 4th, 6th line and so on |  | yes |
| `bexpand` | Turns tabs into spaces | `expand` | yes |
| `bfirstline` | Prints the first line |  | yes |
| `bfirstword` | Prints the first word of each line |  | yes |
| `bfmt` | Refills paragraphs to an even width | `fmt` | yes |
| `bfold` | Wraps long lines to a width | `fold` | yes |
| `bfzf` * | Filters lines by fuzzy match (not interactive) | `fzf` | yes |
| `bgrep` * | Searches files recursively | `rg`, `grep` | yes |
| `bhashtags` | Lists the #tags in text |  | yes |
| `bhead` | First lines or bytes of a file | `head` | yes |
| `bhrefs` | Lists the link targets in HTML |  | yes |
| `bindent` | Puts spaces in front of every line |  | yes |
| `bindented` | Prints lines that start with a blank |  | yes |
| `bips` | Lists the IPv4 addresses in text |  | yes |
| `bjoinlines` | Joins all lines with commas |  | yes |
| `bkebab` | Writes words as kebab-case |  | yes |
| `blastline` | Prints the last line |  | yes |
| `blastword` | Prints the last word of each line |  | yes |
| `bleet` | Writes letters as look-alike digits |  | yes |
| `bless` | Reads text a screen at a time | `less` |  |
| `bletters` | Keeps only the letters A to Z |  | yes |
| `blinks` | Lists the web addresses in text |  | yes |
| `blongest` | Prints the longest line |  | yes |
| `blonglines` | Prints lines longer than 80 bytes |  | yes |
| `blood-sd` * | Finds and replaces text | `sd` | yes |
| `blook` | Shows the lines that start with a word | `look` | yes |
| `blorem` | Prints placeholder text |  | yes |
| `blower` | Writes text in small letters |  | yes |
| `bltrim` | Removes blanks at the start of each line |  | yes |
| `bmd` * | Shows Markdown in the terminal |  | yes |
| `bmdheadings` | Lists the headings of a Markdown file |  | yes |
| `bmdlinks` | Lists the link targets in a Markdown file |  | yes |
| `bmdtoc` | Writes a table of contents for a Markdown file |  | yes |
| `bmentions` | Lists the @names in text |  | yes |
| `bmidline` | Prints the middle line |  | yes |
| `bnato` | Spells each line with the radio alphabet |  | yes |
| `bnl` | Numbers lines | `nl` | yes |
| `bnocomments` | Drops lines that start with # |  | yes |
| `bnodigits` | Removes the digits |  | yes |
| `bnonascii` | Prints lines with characters outside ASCII |  | yes |
| `bnonblank` | Prints the lines that are not blank |  | yes |
| `bnopunct` | Removes punctuation |  | yes |
| `bnospace` | Removes all spaces and tabs |  | yes |
| `bnovowels` | Removes the vowels |  | yes |
| `bnumberlines` | Prints lines that are a number |  | yes |
| `bnumbers` | Lists the numbers in text |  | yes |
| `boddlines` | Prints the 1st, 3rd, 5th line and so on |  | yes |
| `bonce` | Prints the lines that come only once |  | yes |
| `bpairlines` | Joins every two lines with a tab |  | yes |
| `bpalindromes` | Prints the lines that read the same backwards |  | yes |
| `bparagraphs` | Joins each paragraph into one line |  | yes |
| `bparens` | Lists the text inside round brackets |  | yes |
| `bpascal` | Writes words as PascalCase |  | yes |
| `bpaste` | Joins files side by side | `paste` | yes |
| `bpathcase` | Writes words as path/case |  | yes |
| `bpiglatin` | Turns words into pig latin |  | yes |
| `bprintf` | Prints arguments laid out by a format | `printf` |  |
| `bprose` | Prints a Markdown file without its code blocks |  | yes |
| `bquote` | Puts each line in double quotes |  | yes |
| `bquoted` | Lists the text inside double quotes |  | yes |
| `bregexquote` | Escapes what a regular expression would read as special |  | yes |
| `brepeated` | Prints the lines that come more than once |  | yes |
| `brev` | Reverses each line | `rev` | yes |
| `brevwords` | Puts the words of each line in reverse order |  | yes |
| `brot13` | Turns letters thirteen places round the alphabet | `rot13` | yes |
| `brot47` | Shifts printable characters by 47 |  | yes |
| `brtrim` | Removes blanks at the end of each line |  | yes |
| `bsed` * | Edits text with sed scripts | `sed` | yes |
| `bseq` | Prints number sequences, with exact decimals | `seq` | yes |
| `bshellquote` | Quotes each line for the shell |  | yes |
| `bshortest` | Prints the shortest line |  | yes |
| `bshortlines` | Prints lines of 80 bytes or fewer |  | yes |
| `bshout` | Makes every letter capital |  | yes |
| `bshuf` | Puts lines in random order | `shuf` |  |
| `bslug` | Makes each line safe to use in a web address |  | yes |
| `bsnake` | Writes words as snake_case |  | yes |
| `bsort` * | Sorts lines | `sort` | yes |
| `bsortchars` | Sorts the characters of each line |  | yes |
| `bsortwords` | Sorts the words of each line |  | yes |
| `bspacecase` | Splits a name into small words |  | yes |
| `bsplitcommas` | Puts each comma-separated part on its own line |  | yes |
| `bspread` | Puts a space between the characters |  | yes |
| `bsqlquote` | Quotes each line as an SQL string |  | yes |
| `bsqueeze` | Turns runs of blank lines into one |  | yes |
| `bsrcs` | Lists the src addresses in HTML |  | yes |
| `bstripansi` | Removes terminal colours and cursor codes |  | yes |
| `bstriptags` | Removes HTML tags from text |  | yes |
| `bswapcase` | Swaps capital and small letters |  | yes |
| `btablines` | Prints lines that hold a tab |  | yes |
| `btac` | Prints lines last to first | `tac` | yes |
| `btail` | Last lines or bytes, and what is added later | `tail` | yes |
| `btee` | Copies input to files and to the screen | `tee` | yes |
| `btitle` | Gives every word a capital |  | yes |
| `btr` | Translates, squeezes or deletes bytes | `tr` | yes |
| `btrailing` | Prints lines that end in blanks |  | yes |
| `btraincase` | Writes words as Train-Case |  | yes |
| `btrim` | Removes spaces at both ends of each line |  | yes |
| `btrimblank` | Removes blank lines at the start and the end |  | yes |
| `btsort` | Orders items so that each comes before what needs it | `tsort` | yes |
| `bunexpand` | Turns runs of spaces into tabs | `unexpand` | yes |
| `buniq` | Drops or counts repeated neighbouring lines | `uniq` | yes |
| `buniqchars` | Keeps the first of each character in a line |  | yes |
| `bunique` | Keeps the first of each line, in order |  | yes |
| `buniqwords` | Keeps the first of each word in a line |  | yes |
| `bunix2dos` | Turns Linux line endings into Windows ones |  | yes |
| `bunquote` | Removes the quotes around each line |  | yes |
| `bupper` | Writes text in capital letters |  | yes |
| `bvowels` | Keeps only the vowels |  | yes |
| `bwc` * | Counts lines, words and bytes | `wc` | yes |
| `bwhisper` | Makes every letter small |  | yes |
| `bwordcount` | Counts the words of each line |  | yes |
| `bwords` | Writes every word on a line of its own |  | yes |

**Data**

| Tool | What it does | Like | Windows |
|---|---|---|---|
| `babs` | Removes the sign of each number |  | yes |
| `baddbom` | Puts a byte-order mark before the text |  | yes |
| `badddays` | Prints the date some days after another |  | yes |
| `badler32` | Prints the Adler-32 of the input |  | yes |
| `bangle` | Converts angles: deg rad grad turn |  | yes |
| `barea` | Converts areas: cm2 m2 km2 in2 ft2 ac ha mi2 |  | yes |
| `bascii` | Shows the ASCII table, or the codes of the text given |  | yes |
| `bascii85` | Encodes as Ascii85 |  | yes |
| `bb2sum` | Prints and checks BLAKE2b checksums | `b2sum` | yes |
| `bb36dec` | Reads base 36 numbers |  | yes |
| `bbase32` | Encodes or decodes base32 | `base32` | yes |
| `bbase45` | Encodes as base45, the form used in QR codes |  | yes |
| `bbase58` | Encodes or decodes base58, without look-alike characters |  | yes |
| `bbase64` | Encodes and decodes base64 | `base64` | yes |
| `bbase64url` | Encodes as base64 that is safe in a web address |  | yes |
| `bbase85` | Encodes as the base85 that git uses |  | yes |
| `bbasenc` | Encodes or decodes base16, base32 or base64 | `basenc` | yes |
| `bbin2dec` | Reads binary numbers |  | yes |
| `bbin2hex` | Writes binary numbers in hex |  | yes |
| `bbindecode` | Reads bytes written as eight binary digits |  | yes |
| `bbinencode` | Writes each byte as eight binary digits |  | yes |
| `bbits` | Shows a number in decimal, hex, octal and binary |  | yes |
| `bbumpmajor` | Raises the major number of a version |  | yes |
| `bbumpminor` | Raises the minor number of a version |  | yes |
| `bbumppatch` | Raises the patch number of a version |  | yes |
| `bbytes` | Writes each byte as a decimal number |  | yes |
| `bceil` | Rounds each number up |  | yes |
| `bchoose` | Counts the ways to choose K of N |  | yes |
| `bcksum` | Prints the CRC and size of files | `cksum` | yes |
| `bcmp` | Finds the first byte where two files differ | `cmp` | yes |
| `bcoin` | Tosses a coin |  |  |
| `bcollatz` | Counts the Collatz steps from N down to 1 |  | yes |
| `bcolor` | Turns a colour between #rrggbb and rgb, and shows it |  | yes |
| `bcommas` | Puts commas in long numbers |  | yes |
| `bcountvowels` | Counts the vowels in each line |  | yes |
| `bcrc16` | Prints the CRC-16 (ARC) of the input |  | yes |
| `bcrc16ccitt` | Prints the CRC-16 (CCITT) of the input |  | yes |
| `bcrc32` | Prints the CRC-32 checksum used by zip and gzip | `crc32` | yes |
| `bcrc32c` | Prints the CRC-32C of the input |  | yes |
| `bcrc64` | Prints the CRC-64 (XZ) of the input |  | yes |
| `bcrc8` | Prints the CRC-8 of the input |  | yes |
| `bcsv` * | Counts, selects and filters CSV |  | yes |
| `bcumsum` | Prints a running total |  | yes |
| `bdatasize` | Converts sizes: bit B kB MB GB TB KiB MiB GiB TiB |  | yes |
| `bdayname` | Prints the weekday name of a date |  | yes |
| `bdays` | Counts the days from one date to another |  | yes |
| `bdec2b36` | Writes decimal numbers in base 36 |  | yes |
| `bdec2bin` | Writes decimal numbers in binary |  | yes |
| `bdec2hex` | Writes decimal numbers in hex |  | yes |
| `bdec2oct` | Writes decimal numbers in octal |  | yes |
| `bdelta` | Prints the difference of each number from the one before |  | yes |
| `bdice` | Rolls dice such as 2d6 |  |  |
| `bdigitroot` | Adds the digits of N until one is left |  | yes |
| `bdigitsum` | Adds up the digits of N |  | yes |
| `bdivcount` | Counts the divisors of N |  | yes |
| `bdivisors` | Lists the divisors of N |  | yes |
| `bdjb2` | Prints the djb2 hash of the input |  | yes |
| `bduration` | Writes a number of seconds as days, hours and minutes |  | yes |
| `bean` | Checks EAN and UPC barcode numbers |  | yes |
| `beaster` | Prints the date of Easter Sunday in a year |  | yes |
| `belfhash` | Prints the ELF hash of the input |  | yes |
| `benergy` | Converts energy: J kJ cal kcal Wh kWh BTU |  | yes |
| `bentropy` | Measures how random bytes are, from 0 to 8 bits each |  | yes |
| `bepoch` | Turns Unix time into a date, and a date into Unix time |  | yes |
| `bexpr` | Works out an expression | `expr` | yes |
| `bextname` | Prints the extension of a file name |  | yes |
| `bfactor` | Prints the prime factors of numbers | `factor` | yes |
| `bfactorial` | Prints N factorial |  | yes |
| `bfib` | Prints the Nth Fibonacci number |  | yes |
| `bfletcher16` | Prints the Fletcher-16 sum of the input |  | yes |
| `bfletcher32` | Prints the Fletcher-32 sum of the input |  | yes |
| `bfloor` | Rounds each number down |  | yes |
| `bfnv32` | Prints the 32-bit FNV-1 hash of the input |  | yes |
| `bfnv32a` | Prints the 32-bit FNV-1a hash of the input |  | yes |
| `bfnv64` | Prints the 64-bit FNV-1 hash of the input |  | yes |
| `bfnv64a` | Prints the 64-bit FNV-1a hash of the input |  | yes |
| `bfreq` | Counts how often each character appears |  | yes |
| `bgcd` | Prints the greatest common divisor |  | yes |
| `bgray` | Prints the Gray code of N |  | yes |
| `bgrayscale` | Prints the grey with the same brightness |  | yes |
| `bgzcat` | Prints the content of gzip files | `zcat` | yes |
| `bhd` | Shows bytes in hex and as text | `hd` | yes |
| `bhex` | Shows a file as hex, or where two files differ | `xxd` | yes |
| `bhex2bin` | Writes hex numbers in binary |  | yes |
| `bhex2dec` | Reads hex numbers |  | yes |
| `bhex2rgb` | Writes a #rrggbb colour as three numbers |  | yes |
| `bhexdecode` | Reads bytes written as two hex digits |  | yes |
| `bhexencode` | Writes each byte as two hex digits |  | yes |
| `bhistogram` | Draws a bar for how often each line appears |  | yes |
| `bhmean` | Prints the harmonic mean |  | yes |
| `bhtmlescape` | Escapes text so it can be put in HTML |  | yes |
| `bhtmlunescape` | Turns HTML escapes back into characters |  | yes |
| `biban` | Checks IBAN bank account numbers |  | yes |
| `binsubnet` | Says whether an address is inside a network |  | yes |
| `bint2ip` | Writes a number as an IPv4 address |  | yes |
| `binvertcolor` | Prints the opposite of a colour |  | yes |
| `bip2int` | Writes an IPv4 address as one number |  | yes |
| `bipcalc` | Shows the network, mask and host range of an IPv4 block |  | yes |
| `bipkind` | Says what kind of IPv4 address this is |  | yes |
| `bisbn` | Checks ISBN-10 and ISBN-13 book numbers |  | yes |
| `bisdate` | Says whether values are real dates such as 2024-02-29 |  | yes |
| `bisemail` | Says whether values look like e-mail addresses |  | yes |
| `bishexnum` | Says whether values are hex numbers |  | yes |
| `bisint` | Says whether values are whole numbers |  | yes |
| `bisipv4` | Says whether values are IPv4 addresses |  | yes |
| `bisipv6` | Says whether values are IPv6 addresses |  | yes |
| `bisleap` | Says whether a year is a leap year |  | yes |
| `bismac` | Says whether values are MAC addresses |  | yes |
| `bisnumber` | Says whether values are decimal numbers |  | yes |
| `bisprime` | Says whether N is a prime number |  | yes |
| `bisqrt` | Prints the whole square root of N |  | yes |
| `bissemver` | Says whether values are semantic versions |  | yes |
| `bisurl` | Says whether values are web addresses |  | yes |
| `bisuuid` | Says whether values are UUIDs |  | yes |
| `bjenkins` | Prints the Jenkins one-at-a-time hash of the input |  | yes |
| `bjoin` | Joins two sorted files on a field they share | `join` | yes |
| `bjq` * | Queries JSON | `jq` | yes |
| `bjsonstr` | Writes text as a JSON string |  | yes |
| `blatin1toutf8` | Converts Latin-1 text to UTF-8 |  | yes |
| `blcm` | Prints the least common multiple |  | yes |
| `blength` | Converts lengths: mm cm m km in ft yd mi nmi |  | yes |
| `blinelen` | Prints the length in bytes of each line |  | yes |
| `bluhn` | Checks a number such as a card number by the Luhn rule |  | yes |
| `bmass` | Converts weights: mg g kg t oz lb st |  | yes |
| `bmax` | Prints the largest number |  | yes |
| `bmcookie` | Prints 32 random hex digits, for a cookie or a key | `mcookie` |  |
| `bmd5sum` | Prints MD5 checksums, to spot damage and not to prove who made a file | `md5sum` | yes |
| `bmean` | Prints the average of the numbers |  | yes |
| `bmedian` | Prints the middle number |  | yes |
| `bmin` | Prints the smallest number |  | yes |
| `bmixcolor` | Mixes two colours half and half |  | yes |
| `bmode` | Prints the most frequent numbers |  | yes |
| `bmonthdays` | Prints how many days a month has |  | yes |
| `bmorse` | Writes text in Morse code, or reads it with -d |  | yes |
| `bmostcommon` | Counts equal lines, the most frequent first |  | yes |
| `bmurmur3` | Prints the 32-bit MurmurHash3 of the input |  | yes |
| `bnanoid` | Makes a short random identifier |  |  |
| `bnegate` | Changes the sign of each number |  | yes |
| `bnetmask` | Prints the netmask for a prefix length |  | yes |
| `bnetstring` | Wraps the input as a netstring |  | yes |
| `bnextprime` | Prints the first prime above N |  | yes |
| `bnormalize` | Scales the numbers to lie between 0 and 1 |  | yes |
| `bnormpath` | Tidies a path without looking at the disk |  | yes |
| `bnumfmt` | Writes numbers with K, M and G, and reads them back | `numfmt` | yes |
| `boct2dec` | Reads octal numbers |  | yes |
| `boctdecode` | Reads bytes written as three octal digits |  | yes |
| `boctencode` | Writes each byte as three octal digits |  | yes |
| `bod` | Dumps files in octal, hex or as characters | `od` | yes |
| `bordinals` | Writes whole numbers as 1st, 2nd, 3rd |  | yes |
| `bpercentall` | Writes every byte as %XX |  | yes |
| `bpercentshare` | Prints each number as a percentage of the total |  | yes |
| `bperfect` | Says if N is deficient, perfect or abundant |  | yes |
| `bperm` | Counts the ordered ways to pick K of N |  | yes |
| `bpick` | Picks one of the arguments, or one line of standard input |  |  |
| `bpin` | Makes a random six-digit code |  |  |
| `bpopcount` | Counts the 1 bits of N |  | yes |
| `bpower` | Converts power: W kW MW hp PS |  | yes |
| `bpowmod` | Prints BASE to the EXP, modulo MOD |  | yes |
| `bprefixlen` | Prints the prefix length of a netmask |  | yes |
| `bpressure` | Converts pressures: Pa kPa bar psi atm mmHg |  | yes |
| `bprevprime` | Prints the last prime below N |  | yes |
| `bprimes` | Lists the prime numbers in a range | `primes` | yes |
| `bproduct` | Multiplies the numbers |  | yes |
| `bpwgen` | Makes random passwords | `pwgen` |  |
| `bqpdecode` | Decodes quoted-printable |  | yes |
| `bqpencode` | Encodes as quoted-printable, as used in mail |  | yes |
| `bquarter` | Prints the quarter of the year of a date |  | yes |
| `bqueryparams` | Lists the parameters of a web address |  | yes |
| `brandcolor` | Picks a random colour |  |  |
| `brandhex` | Prints random hex digits |  |  |
| `brandip` | Makes up an IPv4 address in the 10.x.x.x range |  |  |
| `brandmac` | Makes up a private MAC address |  |  |
| `brandom` | Prints random whole numbers in a range |  |  |
| `brandstring` | Prints random letters and digits |  |  |
| `brandword` | Makes up a pronounceable word |  |  |
| `brange` | Prints the largest number less the smallest |  | yes |
| `bratio` | Reduces a ratio to lowest terms |  | yes |
| `brgb2hex` | Writes three numbers as a #rrggbb colour |  | yes |
| `brle` | Lists runs of equal bytes as count and value |  | yes |
| `brms` | Prints the root mean square |  | yes |
| `broman` | Writes numbers as Roman numerals, and reads them back |  | yes |
| `bround` | Rounds each number to the nearest whole number |  | yes |
| `broutes` | Lists the IPv4 routes |  |  |
| `bsdbm` | Prints the sdbm hash of the input |  | yes |
| `bsemvercmp` | Compares two versions: -1, 0 or 1 |  | yes |
| `bsha1sum` | Prints and checks SHA-1 checksums | `sha1sum` | yes |
| `bsha224sum` | Prints and checks SHA-224 checksums | `sha224sum` | yes |
| `bsha256sum` | Prints and checks SHA-256 checksums | `sha256sum` | yes |
| `bsha384sum` | Prints and checks SHA-384 checksums | `sha384sum` | yes |
| `bsha512sum` | Prints and checks SHA-512 checksums | `sha512sum` | yes |
| `bsize` | Writes byte counts in KiB, MiB and GiB |  | yes |
| `bsortnum` | Sorts numbers of any spacing |  | yes |
| `bspeed` | Converts speeds: mps kmh mph kn fps |  | yes |
| `bspellnum` | Writes a number in English words |  | yes |
| `bsqrtof` | Prints the square root of each number |  | yes |
| `bsquare` | Squares each number |  | yes |
| `bstats` | Counts, adds up and averages the numbers in a list |  | yes |
| `bstddev` | Prints the standard deviation of the numbers |  | yes |
| `bstem` | Prints a file name without folder or extension |  | yes |
| `bstrings` | Finds readable text in binary files | `strings` | yes |
| `bstripbom` | Removes a byte-order mark |  | yes |
| `bsum` | Prints a small checksum and block count | `sum` | yes |
| `bsum8` | Prints the sum of the bytes, modulo 256 |  | yes |
| `bsumof` | Adds up the numbers |  | yes |
| `bswatch` | Shows a colour as a block in the terminal |  | yes |
| `btcpconns` | Lists the open TCP connections |  |  |
| `btemp` | Converts temperatures between Celsius and Fahrenheit |  | yes |
| `btimeunit` | Converts times: ms s min h d week |  | yes |
| `btoml` * | Queries and edits TOML |  | yes |
| `btomorrow` | Prints the day after a date |  | yes |
| `btotient` | Prints Euler's totient of N |  | yes |
| `btranspose` | Swaps rows and columns of words |  | yes |
| `btriangle` | Prints the Nth triangular number |  | yes |
| `btsv` | Turns CSV into tab-separated text, and back with -r |  | yes |
| `budpsocks` | Lists the UDP sockets |  |  |
| `bunascii85` | Decodes Ascii85 |  | yes |
| `bunbase45` | Decodes base45 |  | yes |
| `bunbase64url` | Decodes web-safe base64 |  | yes |
| `bunbase85` | Decodes git's base85 |  | yes |
| `bunbytes` | Reads bytes written as a decimal number |  | yes |
| `buncommas` | Removes the commas inside numbers |  | yes |
| `bunnetstring` | Reads netstrings and prints what they hold |  | yes |
| `bunrle` | Turns a list of runs back into bytes |  | yes |
| `bunroman` | Turns Roman numerals into numbers |  | yes |
| `burldecode` | Decodes text taken from a web address |  | yes |
| `burlencode` | Encodes text for use in a web address |  | yes |
| `burlfragment` | Prints the part after # of a web address |  | yes |
| `burlhost` | Prints the host of a web address |  | yes |
| `burlpath` | Prints the path of a web address |  | yes |
| `burlport` | Prints the port of a web address |  | yes |
| `burlquery` | Prints the query of a web address |  | yes |
| `burlscheme` | Prints the scheme of a web address |  | yes |
| `butf16` | Converts UTF-8 to UTF-16, little end first |  | yes |
| `butf8tolatin1` | Converts UTF-8 text to Latin-1 |  | yes |
| `buudecode` | Decodes uuencoded text to standard output |  | yes |
| `buuencode` | Encodes a file the old uuencode way |  | yes |
| `buuidgen` | Makes random UUIDs | `uuidgen` |  |
| `bvariance` | Prints the variance of the numbers |  | yes |
| `bvolume` | Converts volumes: ml l m3 tsp tbsp cup pt qt gal (US) |  | yes |
| `bweekday` | Says which day of the week a date falls on |  | yes |
| `bweeknum` | Prints the ISO week of a date |  | yes |
| `bwordfreq` | Counts how often each word appears |  | yes |
| `bworkdays` | Counts Monday to Friday from one date up to another |  | yes |
| `bxorsum` | Prints all bytes of the input combined by XOR |  | yes |
| `byearday` | Prints the day of the year of a date |  | yes |
| `byesterday` | Prints the day before a date |  | yes |
| `bzipinfo` | Lists the names in a zip file | `zipinfo` | yes |
| `bzodiac` | Prints the zodiac sign of a date |  | yes |
| `bzscore` | Prints how many standard deviations each number is from the mean |  | yes |

**System and programming**

| Tool | What it does | Like | Windows |
|---|---|---|---|
| `barch` | Prints the kind of processor | `arch` |  |
| `barptable` | Lists the neighbours on the local network |  |  |
| `bbattery` | Shows the charge of the battery |  |  |
| `bbench` * | Times commands |  | yes |
| `bbootargs` | Prints what the kernel was started with |  |  |
| `bbootid` | Prints the identifier of this boot |  |  |
| `bcal` | Prints the calendar of a month | `cal` | yes |
| `bcgroup` | Shows the control group of a process |  |  |
| `bchronic` | Runs a program and shows its output only if it fails | `chronic` |  |
| `bclear` | Clears the screen | `clear` |  |
| `bcmdline` | Prints the arguments a process was started with |  |  |
| `bcpuflags` | Lists the features of the processor |  |  |
| `bcpufreq` | Shows the speed of each processor |  |  |
| `bcpumodel` | Prints the model of the processor |  |  |
| `bdate` | Prints the date and time | `date` | yes |
| `bdf` | Shows how full each disk is | `df` |  |
| `bdiskstats` | Shows how much each disk has read and written |  |  |
| `bdistro` | Prints the name of the Linux distribution |  |  |
| `bdnsservers` | Lists the name servers in use |  |  |
| `benv` | Runs a program with changed environment variables, or lists them | `env` |  |
| `benvsubst` | Fills in environment variables in text | `envsubst` | yes |
| `berrno` | Looks up a system error by number or name | `errno` |  |
| `bfalse` | Does nothing, unsuccessfully | `false` |  |
| `bfds` | Lists what a process has open |  |  |
| `bfindmnt` | Lists what is mounted where | `findmnt` |  |
| `bflock` | Runs a program while holding a lock on a file, so two never run at once | `flock` |  |
| `bfree` | Shows how much memory is free | `free` |  |
| `bfstypes` | Lists the file systems the kernel can read |  |  |
| `bfuser` | Shows which processes have a file open | `fuser` |  |
| `bgetconf` | Prints system configuration values | `getconf` |  |
| `bgroupnames` | Lists the names of all groups |  |  |
| `bgroups` | Prints the groups you are in | `groups` |  |
| `bhostid` | Prints the number that identifies this host | `hostid` |  |
| `bhostname` | Prints the name of this computer | `hostname` |  |
| `bhostsfile` | Lists the entries of the hosts file |  |  |
| `bid` | Prints your user and group numbers | `id` |  |
| `bifaces` | Lists the network interfaces |  |  |
| `bifne` | Runs a program only if there is something on standard input | `ifne` |  |
| `binterrupts` | Counts the interrupts by line |  |  |
| `bipcs` | Lists shared memory, message queues and semaphores | `ipcs` |  |
| `bkernel` | Prints the version of the kernel |  |  |
| `bkill` | Sends a signal to processes |  |  |
| `bkillall` | Sends a signal to every process with a name | `killall` |  |
| `blimits` | Shows the limits of a process |  |  |
| `bload` | Prints the load over 1, 5 and 15 minutes |  |  |
| `blogname` | Prints the name you logged in with | `logname` |  |
| `blood-loc` * | Counts lines of code |  | yes |
| `blscpu` | Describes the processor | `lscpu` |  |
| `blslocks` | Lists the file locks that are held | `lslocks` |  |
| `blsmod` | Lists the loaded kernel modules | `lsmod` |  |
| `bmeminfo` | Shows how the memory is used, in MiB |  |  |
| `bnettraffic` | Shows bytes received and sent by each interface |  |  |
| `bnice` | Runs a program at a lower priority | `nice` |  |
| `bnohup` | Runs a program that goes on after you log out | `nohup` |  |
| `bnologin` | Politely refuses a login | `nologin` |  |
| `bnproc` | Counts the processors you can use | `nproc` |  |
| `bparent` | Prints the number of a process's parent |  |  |
| `bpartitions` | Lists disks and partitions with their sizes |  |  |
| `bpath` | Lists the folders in PATH and marks the ones that are missing |  |  |
| `bpee` | Gives the same input to several commands | `pee` |  |
| `bpgrep` | Finds processes by name | `pgrep` |  |
| `bpidof` | Prints the process numbers of a program | `pidof` |  |
| `bpidwait` | Waits until processes have ended |  |  |
| `bpkill` | Sends a signal to processes found by name | `pkill` |  |
| `bpm` * | Shows running processes | `ps`, `top` |  |
| `bpmap` | Shows the memory a process has mapped | `pmap` |  |
| `bports` | Lists the network ports that are being listened on |  |  |
| `bprintenv` | Prints environment variables | `printenv` | yes |
| `bprlimit` | Shows the resource limits of a process | `prlimit` |  |
| `bproccount` | Counts the running processes |  |  |
| `bprocenv` | Lists the environment of a process |  |  |
| `bprocname` | Prints the name of a process |  |  |
| `bprocstate` | Prints the state of a process |  |  |
| `bps` | Lists the running processes |  |  |
| `bpwdx` | Shows the folder each process is working in | `pwdx` |  |
| `brenice` | Changes the priority of running processes | `renice` |  |
| `bshells` | Lists the shells that may be used to log in |  |  |
| `bsleep` | Waits for a length of time | `sleep` | yes |
| `bswaps` | Lists the swap areas |  |  |
| `bsync` | Writes what is waiting in memory to the disks | `sync` |  |
| `bsysctl` | Reads kernel settings; it never changes them | `sysctl` |  |
| `btemps` | Shows the temperature sensors |  |  |
| `btest` | Checks files and compares values, for use in scripts |  |  |
| `bthreads` | Counts the threads of a process |  |  |
| `btime` | Runs a program and says how long it took |  |  |
| `btimeout` | Stops a command after a time limit | `timeout` |  |
| `btopmem` | Lists the ten processes using the most memory |  |  |
| `btput` | Prints terminal control sequences | `tput` |  |
| `btrue` | Does nothing, successfully | `true` |  |
| `bts` | Puts the time in front of every line | `ts` |  |
| `btty` | Prints the name of your terminal | `tty` |  |
| `bumask` | Prints the permissions new files are denied |  |  |
| `buname` | Prints the name and version of the system | `uname` |  |
| `buptime` | Shows how long the system has been running | `uptime` |  |
| `busers` | Lists root and the accounts of people |  |  |
| `bwatch` | Runs a command again when files change | `watchexec`, `entr` | yes |
| `bwhereis` | Finds the program and manual page of a command | `whereis` |  |
| `bwhich` | Finds where a command lives | `which` |  |
| `bwhoami` | Prints your user name | `whoami` |  |
| `bxargs` | Runs commands built from input, several at once | `xargs` | yes |
| `byes` | Prints the same line until stopped | `yes` | yes |

555 tools: 536 written here, and 19 marked * made by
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
