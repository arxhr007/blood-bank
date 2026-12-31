#!/usr/bin/env python3
"""Runs each tool beside the original it follows, on the same random input, and compares the bytes
printed and whether both succeeded. For bcmp, compare exact exit status and stream behavior too.
Usage: tests/compare.py [BIN_DIR] [SEED]"""
import os, random, subprocess, sys, tempfile, shlex
from concurrent.futures import ThreadPoolExecutor

BIN = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "bin")
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 1
C = {**os.environ, "LC_ALL": "C"}
UTF8 = {**os.environ, "LC_ALL": "C.UTF-8"}
r = random.Random(SEED)

def text(n, words=("a", "b", "aa", "B", "x y", "", " lead", "é", "日本", "tab\tbed", "a:b:c", ":", "::z")):
    body = "\n".join(r.choice(words) for _ in range(n))
    return (body + r.choice(["\n", ""])).encode()

def make(dir):
    data = {f"t{i}": text(n) for i, n in enumerate([1, 2, 9, 10, 11, 200, 3000])}
    data["empty"] = b""
    data["newline"] = b"\n"
    data["blanks"] = b"\n\n\nx\n\n"
    data["long"] = b"z" * 200000 + b"\nend\n" + b"q" * 70000
    data["raw"] = r.randbytes(150000)
    data["nul"] = b"one\0two\0two\0\0three"
    data["cmp-boundary"] = data["raw"][:65536] + bytes([data["raw"][65536] ^ 1]) + data["raw"][65537:]
    data["cmp-prefix"] = data["raw"][:65536]
    data["cmp-tiny"] = b"x\n"
    for k in ("s1", "s2"):
        data[k] = b"".join(sorted(f"{r.randrange(300)}\n".encode() for _ in range(400)))
    for name, d in data.items():
        with open(os.path.join(dir, name), "wb") as f:
            f.write(d)
    # Lists for `sha256sum -c`, among them names that have to be escaped.
    odd = ["back\\slash", "new\nline", "sp ace", "*star"]
    for name in odd:
        with open(os.path.join(dir, name), "wb") as f:
            f.write(name.encode())
    good = subprocess.run(["sha256sum", "t3", "t6", "empty"] + odd, cwd=dir, capture_output=True, check=True).stdout
    zero = b"0" * 64
    lists = {"sums": good, "sums-bad": good + zero + b"  t4\n", "sums-gone": zero + b"  missing\n",
             "sums-junk": b"not a checksum\n", "sums-mixed": b"# note\njunk\n" + good.upper().split(b"  ")[0] + b"  t3\n" + zero + b" *missing\n"}
    for name, d in lists.items():
        with open(os.path.join(dir, name), "wb") as f:
            f.write(d)
    for algo in ("md5sum", "sha1sum", "sha224sum", "sha512sum"):
        with open(os.path.join(dir, algo), "wb") as f:
            f.write(subprocess.run([algo, "t3", "t6", "empty"] + odd, cwd=dir, capture_output=True, check=True).stdout)
    os.mkdir(os.path.join(dir, "sub"))
    for name, target in ("ln", "t3"), ("ln-dir", "sub"), ("ln-gone", "nowhere"), ("ln-ln", "ln"):
        os.symlink(target, os.path.join(dir, name))
    with open(os.path.join(dir, "runme"), "w") as f:
        f.write("#!/bin/sh\n")
    os.chmod(os.path.join(dir, "runme"), 0o755)
    # Pairs without loops: the first item of each is the smaller number.
    for i in range(12):
        pairs = []
        for _ in range(r.choice((1, 3, 10, 200))):
            a, b = sorted((r.randrange(30), r.randrange(30)))
            pairs.append(f"{a:02} {b:02}")
        with open(os.path.join(dir, f"pairs{i}"), "w") as f:
            f.write(r.choice((" ", "\n", "\t")).join(pairs) + "\n")
    for name, d in ("odd", "a b c\n"), ("loop", "a b b a\n"):
        with open(os.path.join(dir, name), "w") as f:
            f.write(d)
    for name, d in (("b32", subprocess.run(["base32"], input=r.randbytes(300), capture_output=True, check=True).stdout), ("b32-bad", b"MZXW6===x\n"),
                    ("b32-junk", b"MZ XW\n6===\n"), ("ascii", b"abcdefg\n\nab\nhello world, this is long\nx"), ("sorted", b"B\na\nab\nabc\nb\nba\nbab\nzz\n"),
                    ("table", b"name  size   kind\n a 1\tfile\n\nlonger-name 200 folder extra\nz\n  \n"), ("csv", b"a:b:c\n::x\n1,2,,4\nlong:er\n:\n")):
        with open(os.path.join(dir, name), "wb") as f:
            f.write(d)
    return list(data)

def cases(files):
    texts = [f for f in files if f not in ("s1", "s2", "cmp-boundary", "cmp-prefix", "cmp-tiny")]
    def each(tool, gnu, options, names=texts, env=C, stdin=True):
        for o in options:
            for f in names:
                yield tool, gnu, o + [f], None, env
                if stdin:
                    yield tool, gnu, o, f, env
    counts = ["0", "1", "3", "10", "5000", "70000", "1K"]
    head = [[]] + [[k, s + n] for k in ("-n", "-c") for s in ("", "-") for n in counts] + [["-5"], ["-z", "-n", "2"]]
    tail = [[]] + [[k, s + n] for k in ("-n", "-c") for s in ("", "+", "-") for n in counts] + [["-5"], ["-z", "-n", "2"]]
    yield from each("bhead", "head", head)
    yield from each("btail", "tail", tail)
    for t, g in (("bhead", "head"), ("btail", "tail")):
        for o in ([], ["-q"], ["-v"]):
            yield t, g, o + ["-n", "2", "t3", "missing", "t4"], None, C
    lists = ["1", "2-3", "-2", "3-", "1,3,5-7", "2-4,3-9", "5,1"]
    cut = [[k, l] for k in ("-b", "-c", "-f") for l in lists]
    cut += [["-d", ":", "-f", l] + x for l in lists for x in ([], ["-s"], ["--complement"], ["--output-delimiter", "--"])]
    cut += [["-b", l, "--complement"] for l in lists] + [["-b", "1,3-4", "--output-delimiter", "|"], ["-z", "-b", "1-2"]]
    yield from each("bcut", "cut", cut)
    yield from each("buniq", "uniq", [[], ["-c"], ["-d"], ["-u"], ["-i"], ["-c", "-i"], ["-z"], ["-d", "-u"]])
    sets = [["a-z", "A-Z"], ["[:lower:]", "[:upper:]"], ["-d", "a"], ["-d", "[:space:]"], ["-s", "a"], ["-s", "\\n"],
            ["-cd", "[:alnum:]\\n"], ["-c", "a-z", "_"], ["-s", "a-z", "xy"], ["-ds", "a", "\\n"], ["abc", "x"],
            ["-t", "abc", "x"], ["\\n", "\\0"], ["\\141", "Z"], ["-cs", "[:alnum:]", "\\n"], ["-d", "[:punct:][:cntrl:]"], ["a-", "xy"]]
    for s in sets:
        for f in texts:
            yield "btr", "tr", s, f, C
    nl = [[], ["-b", "a"], ["-b", "n"], ["-n", "ln"], ["-n", "rz", "-w", "3"], ["-s", ": "], ["-v", "98", "-i", "7", "-b", "a"], ["-w", "1"]]
    yield from each("bnl", "nl", nl, env=C)
    for a in (["5"], ["2", "6"], ["1", "3", "11"], ["10", "-3", "1"], ["-5", "5"], ["-w", "8", "12"], ["-w", "-3", "10"], ["0", "0.1", "1"],
              ["1.5", "4"], ["-s", ",", "4"], ["5", "1"], ["-w", "1", "0.25", "3"], ["1", "0.5", "2.25"], ["-w", "1", "3", "101"], ["100000"],
              ["-1.5", "0.5", "1"], ["0"], ["-0.2", "0.1", "0.2"]):
        yield "bseq", "seq", a, None, C
    paths = ["", ".", "..", "/", "//", "///", "a", "a/", "a//b", "a/b/", "/usr", "/usr/", "/usr/lib", "//a", "a.txt", ".txt", "x y/z w", "日本/é", "a/.", "a/..", "./a", "dir//"]
    for p in paths:
        yield "bbasename", "basename", ["--", p], None, C
        yield "bbasename", "basename", ["--", p, ".txt"], None, C
    for a in (["-a"] + paths, ["-s", ".txt", "a.txt", "b/c.txt"], ["-z", "-a", "a/b", "c"], ["a", "b", "c"], [], ["a/b", "b"]):
        yield "bbasename", "basename", a, None, C
    for a in (paths, ["-z", "a/b", "c"], [], ["a/b"]):
        yield "bdirname", "dirname", a, None, C
    env = dict(C, A="1", EMPTY="", LINES_2="x\ny")
    for a in ([], ["A"], ["EMPTY"], ["A", "missing", "LINES_2"], ["missing"], ["-0"], ["-0", "A", "LINES_2"]):
        yield "bprintenv", "printenv", a, None, env
    for extra in ({}, {"OMP_NUM_THREADS": "3"}, {"OMP_NUM_THREADS": "3,2"}, {"OMP_NUM_THREADS": "0"}, {"OMP_NUM_THREADS": "junk"},
                  {"OMP_THREAD_LIMIT": "1"}, {"OMP_NUM_THREADS": "9", "OMP_THREAD_LIMIT": "2"}):
        for a in ([], ["--all"], ["--ignore=1"], ["--ignore=10000"]):
            yield "bnproc", "nproc", a, None, dict(C, **extra)
    for o in ([], ["-b"]):
        for f in texts:
            yield "bsha256sum", "sha256sum", o + [f], None, C
            yield "bsha256sum", "sha256sum", o, f, C
    yield "bsha256sum", "sha256sum", ["t3", "missing", "t4"], None, C
    for lst in ("sums", "sums-bad", "sums-gone", "sums-junk", "sums-mixed"):
        for o in (["-c"], ["-c", "--quiet"], ["-c", "--status"], ["-c", "--ignore-missing"]):
            yield "bsha256sum", "sha256sum", o + [lst], None, C
    for tool, gnu in (("bmd5sum", "md5sum"), ("bsha1sum", "sha1sum"), ("bsha224sum", "sha224sum"), ("bsha512sum", "sha512sum")):
        for o in ([], ["-b"]):
            for f in texts:
                yield tool, gnu, o + [f], None, C
                yield tool, gnu, o, f, C
        for o in (["-c"], ["-c", "--quiet"], ["-c", "--status"], ["-c", "--ignore-missing"]):
            for lst in (gnu, "sums-gone", "sums-junk"):
                yield tool, gnu, o + [lst], None, C
    links = ["ln", "ln-dir", "ln-gone", "ln-ln", "t3", "sub", "missing", "no/way", "ln-dir/x", "sub/../ln", ""]
    for o in ([], ["-f"], ["-e"], ["-m"], ["-n"], ["-z"]):
        for p in links:
            yield "breadlink", "readlink", o + [p], None, C
    yield "breadlink", "readlink", ["-n", "ln", "ln-dir"], None, C
    for a in (["sh"], ["ls", "cat"], ["-a", "sh"], ["no-such-command"], ["sh", "no-such-command"], ["/bin/sh"], ["./t3"], ["./runme"], ["sub"], ["runme"], []):
        yield "bwhich", "which", a, None, dict(C, PATH="/usr/local/bin:/usr/bin:/bin:sub:")
    for f in [f"pairs{i}" for i in range(12)] + ["odd", "empty", "newline", "loop"]:
        yield "btsort", "tsort", [f], None, C
    # `echo` and `pwd` are compared with the ones built into bash, which is what people type.
    for a in ([], ["a"], ["a", "b c", ""], ["-n", "a"], ["-e", "a\\tb\\n"], ["-e", "x\\cy", "z"], ["-ne", "\\x41\\0101\\q\\\\"], ["-E", "a\\n"],
              ["-en", "\\a\\b\\e\\f\\r\\v"], ["--help"], ["--", "a"], ["-x"], ["-"], ["-n"], ["-e", "\\x"], ["-e", "\\"], ["-e", "-n", "a"], ["a", "-n"], ["日本 é"]):
        yield "becho", "bash -c 'echo \"$@\"' x", a, None, C
    for a in ([], ["-L"], ["-P"]):
        yield "bpwd", "bash -c 'pwd \"$@\"' x", a, None, C
    for a in ([], ["-x"]):
        yield "bclear", "clear", a, None, dict(C, TERM="xterm-256color")
    for a in ([], ["-s"]):
        yield "btty", "tty", a, None, C
        yield "bhostname", "hostname", a, None, C
    yield "bwhoami", "whoami", [], None, C
    for a in ([], ["-u"], ["-g"], ["-G"], ["-un"], ["-gn"], ["-Gn"], ["-ur"], ["-gr"], ["-n"], ["-ug"]):
        yield "bid", "id", a, None, C
    for tool, gnu, opts in (("bbase32", "base32", [[], ["-w", "0"], ["-w", "5"]]), ("bcksum", "cksum", [[]]), ("bsum", "sum", [[], ["-r"], ["-s"]]),
                            ("bsha384sum", "sha384sum", [[], ["-b"]]), ("bhd", "hd", [[], ["-v"], ["-n", "40"]]),
                            ("bod", "od", [[], ["-c"], ["-b"], ["-x"], ["-d"], ["-t", "x1"], ["-t", "x4"], ["-t", "o4"], ["-t", "u1"], ["-t", "d1"], ["-t", "d2"], ["-t", "d4"], ["-t", "u4"],
                                           ["-A", "x", "-t", "x1"], ["-A", "d"], ["-A", "n", "-t", "x1"], ["-v"], ["-N", "33"], ["-j", "7", "-N", "20", "-c"]])):
        yield from each(tool, gnu, opts)
    for f in ("t6", "long", "raw"):
        for o in (["-s", "5"], ["-s", "3", "-n", "20"]):
            yield "bhd", "hd", o + [f], None, C
    for f in ("b32", "b32-bad", "b32-junk"):
        for o in (["-d"], ["-d", "-i"]):
            yield "bbase32", "base32", o + [f], None, C
    yield "bcksum", "cksum", ["t3", "missing", "t4"], None, C
    yield "bsum", "sum", ["t3", "missing", "t4"], None, C
    for o in ([], ["3"], ["1"], ["2", "4"], ["100"]):
        yield "bcolrm", "colrm", o, "ascii", C
    for word in ("a", "b", "ba", "zz", "", "B"):
        yield "blook", "look", [word, "sorted"], None, C
    for a in (["755"], ["a", "a/b", "a-b_c.d"], ["x" * 256], ["x" * 255], ["-p", "a b"], ["-p", "x" * 15], ["-P", "-x"], ["-P", ""], [""], ["-p", "ok/fine.txt"]):
        yield "bpathchk", "pathchk", a, None, C
    for o in (["-t"], ["-t", "-s", ":"], ["-t", "-s", ",", "-o", " | "], ["-t", "-o", ""]):
        for f in ("table", "csv", "empty", "newline"):
            yield "bcolumn", "column", o + [f], None, C
    numbers = ["0", "1", "999", "1000", "1001", "1023", "1024", "1025", "1536", "9999", "10000", "10001", "99999", "999999", "1000000", "1048575", "1048576",
               "123456789", "1000000000", "1099511627776", "-1500", "-1"]
    for unit in ("si", "iec", "iec-i"):
        for n in numbers:
            yield "bnumfmt", "numfmt", ["--to=" + unit, "--", n], None, C
    for unit, words in ("si", ["1K", "1.5M", "2G", "7"]), ("iec", ["1K", "1.5M", "2G"]), ("iec-i", ["1Ki", "3Mi", "1K", "5i"]):
        for n in words:
            yield "bnumfmt", "numfmt", ["--from=" + unit, n], None, C
    for e in (["1", "+", "2"], ["7", "-", "9"], ["6", "*", "7"], ["7", "/", "2"], ["-7", "/", "2"], ["-7", "%", "2"], ["1", "+", "2", "*", "3"],
              ["(", "1", "+", "2", ")", "*", "3"], ["2", "<", "10"], ["b", "<", "a"], ["a", "=", "a"], ["10", ">=", "9"], ["1", "!=", "1"],
              ["0", "|", "x"], ["", "|", "0"], ["5", "&", "0"], ["5", "&", "3"], ["0"], [""], ["abc"], ["length", "hello"], ["substr", "hello", "2", "3"],
              ["substr", "hello", "9", "1"], ["index", "hello", "l"], ["index", "hello", "z"], ["1", "/", "0"], ["a", "+", "1"], ["1", "+"], ["1", "2"], ["(", "1"], []):
        yield "bexpr", "expr", e, None, C
    for f in (["hello\\n"], ["%s\\n", "a", "b c"], ["%s-%s\\n", "a", "b", "c"], ["%5s|%-5s|\\n", "a", "b"], ["%.2s\\n", "hello"], ["%d\\n", "42", "-7", "+3"],
              ["%05d\\n", "42"], ["%+d %+d\\n", "5", "-5"], ["% d\\n", "5"], ["%x %X %o\\n", "255", "255", "8"], ["%#x %#o %#X\\n", "31", "8", "255"],
              ["%d\\n", "0x1f", "010", "'A"], ["%d\\n", "abc"], ["%d\\n"], ["%s\\n"], ["%c%c\\n", "xy", "z"], ["%b\\n", "a\\tb"], ["%b|", "x\\cy", "z"],
              ["%%\\n"], ["a\\tb\\\\c\\101\\x42\\q\\n"], ["%5.3d|\\n", "7"], ["%-6d|\\n", "12"], ["%u\\n", "5"], ["%x\\n", "-1"], ["no format\\n", "extra"], ["%10.4s|\\n", "abcdefg"],
              ["%f|%f|%f|%f|%f|%f\\n", "1.5", "-2.25", "0", "-0", "inf", "nan"], ["%F|%E|%G\\n", "1.5", "1.5", "1.5"],
              ["%.2f|%.0f|%.0f|%.0f\\n", "1.5", "2.5", "3.5", "-2.5"], ["%.1f|%.2f|%.3f\\n", "1.25", "1.005", "2.675"],
              ["%e|%e|%E|%e\\n", "1.5", "0", "0.00123", "-12345.678"], ["%.0e|%.2e|%.2E\\n", "9.999", "9.999", "9.999"],
              ["%g|%g|%g|%g|%g|%g|%g\\n", "100000", "1000000", "0.0001", "0.00001", "1e-4", "1e-5", "0"],
              ["%g|%g|%g|%g\\n", "9.99", "0.0000999", "999999", "999999.9"], ["%.0g|%#.0g|%.1g|%.2g\\n", "123.4", "123.4", "0.0", "0.00999"],
              ["%#.0f|%#.0e|%#g|%#g|%#g\\n", "1", "1", "1.5", "100000", "0"],
              ["%+f|% f|%+F|% F|%+f|%+F\\n", "1.5", "1.5", "1.5", "1.5", "inf", "nan"],
              ["%08.2f|%-8.2f|%8.2f|%+08.2f|%08f\\n", "1.5", "1.5", "1.5", "-1.5", "inf"],
              ["%f|%e|%g\\n", "1e20", "1e100", "1e-7"], ["%f\\n", " 1.5"], ["%g|%g\\n", "0x1p2", "0x1.8p1"],
              ["%f\\n", "abc"], ["%f\\n", "1.5x"], ["%f\\n", "1.5 "], ["%f\\n"], ["%.15g\\n", "0.1"], ["%f|%.1e|%g\\n", "'A", "\"B", "'0"]):
        yield "bprintf", "bash -c 'printf \"$@\"' x", f, None, C
    for a in ([], ["-s"], ["x"]):
        yield "barch", "arch", a, None, C
    yield "bgroups", "groups", [], None, C
    yield from each("btac", "tac", [[], ["-b"], ["--before"]])
    yield from each("brev", "rev", [[]], [f for f in texts if f not in ("raw", "nul")], UTF8)
    for o in ([], ["-s"], ["-d", ","], ["-d", ",;"], ["-d", "\\n"], ["-d", "\\0"], ["-s", "-d", "ab"]):
        for fs in (["t1", "t3"], ["t5", "empty", "t2"], ["long"], ["-", "t2", "-"], ["-", "-", "-"], ["blanks", "newline"]):
            yield "bpaste", "paste", o + fs, "t4", C
    for o in ([], ["-1"], ["-2"], ["-3"], ["-12"], ["-13"], ["-23"], ["-123"]):
        for fs in (["s1", "s2"], ["s2", "s1"], ["s1", "s1"], ["s1", "empty"], ["-", "s2"]):
            yield "bcomm", "comm", o + fs, "s1", C
    # `strings` skips bytes that are not a plain file's; -a makes it read everything, as bstrings does.
    for o in ([], ["-n", "2"], ["-n", "8"], ["-t", "x"], ["-t", "d"], ["-t", "o"], ["-f"]):
        for f in texts:
            yield "bstrings", "strings -a", o + [f], None, C
    yield from each("bbase64", "base64", [[], ["-w", "0"], ["-w", "5"]])
    yield from each("bhex", "xxd", [[], ["-c", "7"], ["-p"], ["-l", "40"]])
    for o in ([], ["-s"], ["-l"], ["-n", "0"], ["-n", "65536"], ["-i", "1"], ["-i", "1:2"], ["-i", "65536"]):
        for a, b in (("raw", "raw"), ("raw", "cmp-boundary"), ("raw", "cmp-prefix"),
                     ("empty", "nul"), ("t4", "t5"), ("t5", "missing"), ("sub", "t4"), ("ln", "raw")):
            yield "bcmp", "cmp", o + [a, b], None, C
        yield "bcmp", "cmp", o + ["-", "cmp-boundary"], "raw", C
        yield "bcmp", "cmp", o + ["nul"], "nul", C
        yield "bcmp", "cmp", o + ["-", "raw"], "cmp-tiny", C
    for o in (["-n", "0x10"], ["-n", "010"], ["-n", "0b10"], ["-n", "08"],
              ["-n", "0Y"], ["-n", "-0"], ["-n", "K"], ["-n", "+K"],
              ["-n", "3", "-n", "1"],
              ["-i", "2:3", "-i", "1:4"], ["-i", "0x1:0b10"],
              ["-i", "200000"], ["--silent"], ["-s", "--silent"]):
        yield "bcmp", "cmp", o + ["raw", "cmp-boundary"], None, C
        yield "bcmp", "cmp", o + ["raw", "cmp-tiny"], None, C
    for args in (["raw", "cmp-boundary", "1"], ["raw", "cmp-boundary", "1", "2"],
                 ["-i", "3:4", "raw", "cmp-boundary", "5", "1"]):
        yield "bcmp", "cmp", args, None, C
    for o in (["-s", "-l"], ["-i", "3:4:5"], ["-n", "bad"], ["--not-an-option"], ["-n", "9223372036854775808"], ["-i", "18446744073709551616"]):
        yield "bcmp", "cmp", o + ["t4", "t5"], None, C

def run(cmd, dir, stdin, env, exact_status=False):
    with open(os.path.join(dir, stdin) if stdin else os.devnull, "rb") as f:
        p = subprocess.run(cmd, cwd=dir, stdin=f, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=env, timeout=20)
    return p.stdout, p.returncode if exact_status else p.returncode == 0

def official():
    """Anomaly's tools that stand in for the originals under their old names (alias in official.json)."""
    plain = ["t2", "t4", "t5", "empty", "blanks", "s1"]
    def each(tool, gnu, options, names=plain, env=C):
        for o in options:
            for f in names:
                yield tool, gnu, o + [f], None, env
                yield tool, gnu, o, f, env
    yield from each("bawk", "awk", [[p] for p in (
        "{print $1}", "{print NR, NF, $0}", "NR==2", "/a/", "!/a/ {n++} END {print n+0}", "{s+=$1} END {printf \"%d %.2f\\n\", s, s/3}",
        "{print toupper($0), length($0)}", "{gsub(/a/, \"<&>\"); print}", "{c[$1]++} END {print length(c)}", "{print substr($0, 2, 3)}",
        "{n=split($0, p, \":\"); print n, p[1]}", "NR%2 {print; next} {print \"-\"}")] + [["-F:", "{print $2}"], ["-v", "x=7", "{print x, $1}"]])
    yield from each("bsed", "sed", [["s/a/X/"], ["s/a/X/g"], ["-n", "2p"], ["-n", "$p"], ["2,4d"], ["/a/d"], ["/a/!d"], ["-E", "s/(a+)(b?)/[\\2\\1]/"],
        ["-e", "1d", "-e", "s/b/c/"], ["y/ab/xy/"], ["3q"], ["s/^/> /"], ["s/ *$//"], ["-n", "/a/="], ["1i top"], ["$a end"], ["-s", "s/B/&&/2"]])
    yield from each("bsort", "sort", [[], ["-r"], ["-u"], ["-n"], ["-rn"], ["-f"], ["-k2"], ["-k", "2,2n"], ["-t:", "-k2"], ["-V"], ["-b"], ["-s", "-k1,1"], ["-nu"], ["-h"]])
    yield from each("bwc", "wc", [[], ["-l"], ["-w"], ["-c"], ["-m"], ["-L"], ["-lc"]], plain + ["long"], UTF8)
    # Not s1 against s2: files that differ a lot can be described in several correct ways.
    for o in ([], ["-q"], ["-i"], ["-w"], ["-b"], ["-B"], ["-s"], ["-y"], ["-n"], ["-e"]):
        for a, b in (("t4", "t5"), ("t2", "t4"), ("t4", "t4"), ("empty", "t2"), ("blanks", "newline"), ("t5", "missing")):
            yield "bdiff", "diff", o + [a, b], None, C


def bcmp_stream_checks(dir):
    # A count limit must not consume the bytes a later process reads from the same pipe.
    def pipe_result(cmd, args, data):
        read, write = os.pipe()
        try:
            os.write(write, data)
        finally:
            os.close(write)
        try:
            p = subprocess.run([cmd] + args, cwd=dir, stdin=read, capture_output=True, env=C, timeout=20)
            return p.returncode, p.stdout, p.stderr.replace(b"bcmp:", b"cmp:", 1), os.read(read, len(data))
        finally:
            os.close(read)
    inputs = [("-n", "1"), ("-i", "1", "-n", "1"), ("-n", "0"), ("-i", "1", "-n", "0")]
    for o in inputs:
        for files in (["-", "cmp-tiny"], ["cmp-tiny", "-"]):
            args = list(o) + files
            if pipe_result(f"{BIN}/bcmp", args, b"x\nrest") != pipe_result("cmp", args, b"x\nrest"):
                print(f"bcmp: pipe consumption differs for {args}")
                return False
    # Redirected regular stdin retains its caller's cursor, and its actual remaining
    # length determines verbose padding. Aligned positions in one file need no reads.
    def file_result(cmd, args, position):
        with open(os.path.join(dir, "raw"), "rb") as f:
            f.seek(position)
            p = subprocess.run([cmd] + args, cwd=dir, stdin=f, capture_output=True, env=C, timeout=20)
            return p.returncode, p.stdout, p.stderr.replace(b"bcmp:", b"cmp:", 1), f.tell()
    for args, position in ((["-i", "1:2", "-", "raw"], 1),
                           (["-l", "-", "raw"], 149994),
                           (["-i", "65536", "-n", "1", "-", "cmp-boundary"], 0),
                           (["-i", "5", "-n", "0", "raw", "-"], 17)):
        if file_result(f"{BIN}/bcmp", args, position) != file_result("cmp", args, position):
            print(f"bcmp: redirected stdin differs for {args} at {position}")
            return False
    # The opened-file identity shortcut must not consume two reads from one FIFO.
    if hasattr(os, "mkfifo"):
        fifo = os.path.join(dir, "cmp-fifo")
        os.mkfifo(fifo)
        guard = os.open(fifo, os.O_RDWR | os.O_NONBLOCK)
        try:
            p = subprocess.run([f"{BIN}/bcmp", "-i", "1", fifo, fifo], capture_output=True, env=C, timeout=3)
            if (p.returncode, p.stdout, p.stderr) != (0, b"", b""):
                print("bcmp: comparing the same FIFO did not report equality")
                return False
            p = subprocess.run([f"{BIN}/bcmp", "-i", "1", "-", fifo], stdin=guard, capture_output=True, env=C, timeout=3)
            if (p.returncode, p.stdout, p.stderr) != (0, b"", b""):
                print("bcmp: comparing stdin with its own FIFO did not report equality")
                return False
            p = subprocess.run([f"{BIN}/bcmp", "-i", "1:2", fifo, fifo], capture_output=True, env=C, timeout=3)
            if p.returncode != 2 or not p.stderr:
                print("bcmp: unequal skips on one FIFO must be rejected")
                return False
        finally:
            os.close(guard)
            os.unlink(fifo)
    # Quiet mode suppresses ordinary open failures, not an error while reading an opened file.
    if sys.platform.startswith("linux") and os.path.exists("/proc/self/mem"):
        args = ["-s", "-n", "1", "/dev/zero", "/proc/self/mem"]
        def result(cmd):
            p = subprocess.run([cmd] + args, capture_output=True, env=C, timeout=3)
            return p.returncode, p.stdout, p.stderr.replace(b"bcmp:", b"cmp:", 1)
        reference = result("cmp")
        if reference[0] == 2 and reference[2] and result(f"{BIN}/bcmp") != reference:
            print("bcmp: quiet read error differs from GNU")
            return False
    for args in (["cmp-prefix", "raw"], ["cmp-tiny", "raw"], ["raw", "cmp-boundary"], ["-l", "cmp-tiny", "raw"]):
        def result(cmd):
            p = subprocess.run([cmd] + args, cwd=dir, capture_output=True, env=C, timeout=20)
            return p.returncode, p.stdout, p.stderr.replace(b"bcmp:", b"cmp:", 1)
        if result(f"{BIN}/bcmp") != result("cmp"):
            print(f"bcmp: diagnostics differ for {args}")
            return False
    return True

def main():
    with tempfile.TemporaryDirectory() as dir:
        todo = list(cases(make(dir)))
        if os.path.exists(f"{BIN}/bawk"):
            todo += official()
        def one(c):
            tool, gnu, args, stdin, env = c
            ours = run([f"{BIN}/{tool}"] + args, dir, stdin, env, tool == "bcmp")
            theirs = run(shlex.split(gnu) + args, dir, stdin, env, tool == "bcmp")
            if tool == "bnumfmt" and "--to=si" in args:  # coreutils before 9.5 writes the thousand as K
                theirs = theirs[0].replace(b"K", b"k"), theirs[1]
            return ours, theirs
        total, bad = {}, {}
        with ThreadPoolExecutor(8) as pool:
            for c, (ours, theirs) in zip(todo, pool.map(one, todo)):
                total[c[0]] = total.get(c[0], 0) + 1
                if ours != theirs and not (c[0] == "btsort" and c[2] == ["loop"] and not ours[1] and not theirs[1]):
                    bad.setdefault(c[0], []).append((c, ours, theirs))
        for tool, n in total.items():
            wrong = bad.get(tool, [])
            print(f"{tool:9} {n - len(wrong)}/{n}")
            for (_, gnu, args, stdin, _), ours, theirs in wrong[:3]:
                print(f"   {gnu} {args} < {stdin}\n     ours   {ours[0][:90]!r} ok={ours[1]}\n     theirs {theirs[0][:90]!r} ok={theirs[1]}")
        streams_ok = bcmp_stream_checks(dir)
        print(f"bcmp streams and diagnostics: {'passed' if streams_ok else 'failed'}")
        sys.exit(1 if bad or not streams_ok else 0)

main()
