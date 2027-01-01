#!/usr/bin/env python3
"""The small text, data and system tools: each beside its original where the system has one, and
otherwise against the answer it should give. Everything runs in a temporary folder, and the only
process signalled is one started here. Usage: tests/more.py [BIN_DIR] [SEED]"""
import os, random, shutil, stat, subprocess, sys, tempfile, time

BIN = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "bin")
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 1
ENV = {**os.environ, "LC_ALL": "C", "TZ": "UTC0"}
failed = 0

def check(name, ok, detail=""):
    global failed
    failed += not ok
    print(f"{'ok  ' if ok else 'FAIL'} {name}" + ("" if ok else f"  {detail!r}"[:400]))

def run(cmd, stdin=b"", cwd=None, env=ENV):
    p = subprocess.run(cmd, input=stdin, cwd=cwd, env=env, capture_output=True, timeout=20)
    return p.returncode, p.stdout, p.stderr

def b(tool, *args, **kw):
    return run([f"{BIN}/{tool}", *args], **kw)

def like(tool, original, args=(), stdin=b"", cwd=None):
    """Same output and same success as the original, when the system has it."""
    if not shutil.which(original):
        print(f"skip {tool}: no {original}")
        return
    ours, theirs = b(tool, *args, stdin=stdin, cwd=cwd), run([original, *args], stdin=stdin, cwd=cwd)
    check(f"{tool} {' '.join(args)[:60]} like {original}", (ours[1], ours[0] == 0) == (theirs[1], theirs[0] == 0),
          (ours[0], ours[1][:150], theirs[0], theirs[1][:150]))

def says(tool, want, args=(), stdin=b"", code=0, cwd=None):
    got = b(tool, *args, stdin=stdin, cwd=cwd)
    check(f"{tool} {' '.join(args)[:60]}", got[:2] == (code, want), got)

def compare(dir):
    r = random.Random(SEED)
    blobs = [b"", b"a", b"abc", b"\x00" * 64, bytes(range(256))] + [r.randbytes(n) for n in (55, 56, 63, 64, 65, 1000, 70000)]
    for i, data in enumerate(blobs):
        with open(f"{dir}/f{i}", "wb") as f:
            f.write(data)
    names = [f"f{i}" for i in range(len(blobs))]
    like("bmd5sum", "md5sum", names, cwd=dir)
    like("bsha224sum", "sha224sum", names, cwd=dir)
    like("bcrc32", "crc32", names, cwd=dir)
    for data in blobs[:8]:
        for flag in ("--base16", "--base64", "--base64url"):
            like("bbasenc", "basenc", [flag], data)
    like("brot13", "rot13", stdin=b"Hello, World!\n")
    for u in ([], ["-n"], ["-s"], ["-r"], ["-m"], ["-o"], ["-a"]):
        if u != ["-a"]:
            like("buname", "uname", u)
    like("blogname", "logname")
    like("bhostid", "hostid")
    like("btrue", "true")
    like("bfalse", "false")
    for month, year in ((1, 1970), (2, 2000), (2, 2028), (2, 2100), (9, 1999), (12, 2026)):
        if shutil.which("cal"):
            like("bcal", "cal", [str(month), str(year)])
    for fmt in ("+%Y-%m-%d", "+%F", "+%a %b %e", "+%e|%%"):
        like("bdate", "date", ["-u", fmt])
    words = b"one two  three\nfour five six seven eight nine ten eleven\n\n  indented paragraph here\n"
    like("bfmt", "fmt", ["-w", "24"], b"short words that fit\n")
    like("benvsubst", "envsubst", stdin=b"$HOME and ${HOME}x $NOPE_ $1 $ ${ $\n" + words)
    for name in ("EPERM", "2", "EACCES", "ELOOP"):
        like("berrno", "errno", [name])
    os.mkdir(f"{dir}/sub")
    os.symlink("f2", f"{dir}/ln")
    for expr in (["-f", "f2"], ["-d", "sub"], ["-d", "f2"], ["-e", "none"], ["-s", "f0"], ["-s", "f2"], ["-L", "ln"],
                 ["-n", ""], ["-z", ""], ["a", "=", "a"], ["a", "!=", "a"], ["2", "-lt", "3"], ["-4", "-ge", "3"],
                 ["!", "-f", "f2"], ["word"], []):
        like("btest", "/usr/bin/test", expr, cwd=dir)
    like("bpwdx", "pwdx", [str(os.getpid())])
    like("bsysctl", "sysctl", ["kernel.ostype", "kernel.osrelease"])
    like("bsysctl", "sysctl", ["-n", "kernel.ostype"])
    like("bmountpoint", "mountpoint", ["/proc"])
    like("bmountpoint", "mountpoint", [dir])

def text(dir):
    says("brot13", b"Uryyb\n", stdin=b"Hello\n")
    says("bupper", b"AB-1\n", stdin=b"ab-1\n")
    says("blower", b"ab-1\n", stdin=b"AB-1\n")
    says("bcapitalize", b"A Bc\n", stdin=b"a bc\n")
    says("btrim", b"a\nb", stdin=b"  a  \n\tb ")
    says("bsqueeze", b"a\n\nb\n", stdin=b"a\n\n\n\nb\n")
    says("bslug", b"my-title\n", stdin=b"  My Title!\n")
    says("burlencode", b"a%20%2F\n", stdin=b"a /\n")
    says("burldecode", b"a /", stdin=b"a%20%2F")
    says("bhtmlescape", b"&lt;&amp;&gt;", stdin=b"<&>")
    says("bhtmlunescape", b"<&>", stdin=b"&lt;&amp;&gt;")
    says("bdos2unix", b"a\nb\n", stdin=b"a\r\nb\r\n")
    says("bunix2dos", b"a\r\n", stdin=b"a\n")
    says("bstripansi", b"x\n", stdin=b"\x1b[1;32mx\x1b[0m\n")
    says("bcol", b"bold\n", stdin=b"b\bbo\bol\bld\bd\n")
    says("bindent", b"  a\n\n  b\n", ["-n", "2"], b"a\n\nb\n")
    says("bdedent", b"a\n b\n", stdin=b"  a\n   b\n")
    says("bwords", b"a\nb\n", stdin=b" a  b \n")
    says("blinks", b"https://x.io/a\n", stdin=b"at https://x.io/a, now\n")
    says("bemails", b"a@b.co\n", stdin=b"mail a@b.co.\n")
    says("bips", b"127.0.0.1\n", stdin=b"on 127.0.0.1:80\n")
    says("bnumbers", b"12\n-3.5\n", stdin=b"a 12 b -3.5\n")
    says("bmorse", b"... --- ...\n", stdin=b"sos\n")
    says("bmorse", b"SOS\n", ["-d"], b"... --- ...\n")
    says("bbetween", b"in\n", ["BEGIN", "END"], b"a\nBEGIN\nin\nEND\nb\n")
    says("bfmt", b"a b c\n", stdin=b"a\nb\nc\n")
    says("bbox", b"+----+\n| ab |\n+----+\n", stdin=b"ab\n")
    says("bcenter", b"    ab\n", ["-w", "10"], b"ab\n")
    says("bfreq", b"      2 a\n      1 b\n", stdin=b"aab\n")
    says("bwordfreq", b"      2 the\n      1 cat\n", stdin=b"The cat, the\n")
    says("bhistogram", b"x      2 " + b"#" * 40 + b"\ny      1 " + b"#" * 20 + b"\n", stdin=b"x\ny\nx\n")
    says("bentropy", b"1.000  -\n", stdin=b"abab")
    says("bbase58", b"Cn8eVZg\n", stdin=b"hello")
    says("bbase58", b"hello", ["-d"], b"Cn8eVZg\n")
    says("bisutf8", b"", stdin=b"fine\n")
    says("bisutf8", b"-: line 2: not UTF-8\n", stdin=b"a\n\xff\n", code=1)
    says("bmime", b"-: image/png\n", ["-"], b"\x89PNG\r\n\x1a\n")
    for name, data in (("one", b"a\nb\n"), ("two", b"b\nc\n")):
        with open(f"{dir}/{name}", "wb") as f:
            f.write(data)
    says("bcombine", b"b\n", ["one", "and", "two"], cwd=dir)
    says("bcombine", b"a\n", ["one", "not", "two"], cwd=dir)
    says("bcombine", b"a\nc\n", ["one", "xor", "two"], cwd=dir)
    says("broman", b"XIV\n14\n", ["14", "XIV"])
    says("bbits", b"dec 5\nhex 0x5\noct 0o5\nbin 0b101\n", ["0x5"])
    says("bstats", b"count  4\nsum    10\nmin    1\nmax    4\nmean   2.5\nmedian 2.5\n", stdin=b"4 1\n3 2\n")
    says("bipcalc", b"network   10.1.0.0/16\nmask      255.255.0.0\nbroadcast 10.1.255.255\nhosts     10.1.0.1 - 10.1.255.254 (65534)\n", ["10.1.2.3/16"])
    says("bweekday", b"Monday\n", ["2026-12-28"])
    says("bdays", b"365\n", ["2026-01-01", "2027-01-01"])
    says("bduration", b"1h 1s\n", ["3601"])
    says("bsize", b"1.0 KiB\n", ["1024"])
    says("bcolor", b"#ff0080  rgb(255, 0, 128)\n", ["255,0,128"])
    says("bepoch", b"1970-01-02 00:00:00 UTC\n", ["86400"])
    says("bepoch", b"86400\n", ["1970-01-02"])
    got = b("bascii", "A")[1]
    check("bascii A", got == b" 65  41  A\n", got)

def chance():
    pw = b("bpwgen", "-n", "3", "32")[1].split()
    check("bpwgen lengths and difference", len(pw) == 3 and len(set(pw)) == 3 and all(len(p) == 32 for p in pw), pw)
    check("bpwgen -p is plain", b("bpwgen", "-p", "200")[1].strip().isalnum())
    nums = [int(x) for x in b("brandom", "-n", "200", "5", "8")[1].split()]
    check("brandom stays in range", len(nums) == 200 and set(nums) == {5, 6, 7, 8}, set(nums))
    ids = b("buuidgen", "-n", "2")[1].split()
    check("buuidgen", len(set(ids)) == 2 and all(len(u) == 36 and u[14:15] == b"4" and u[19:20] in b"89ab" for u in ids), ids)
    cookie = b("bmcookie")[1]
    check("bmcookie", len(cookie) == 33 and int(cookie, 16) >= 0, cookie)

def system(dir):
    me = os.getpid()
    for tool, args, part in (("bps", [], b"COMMAND"), ("bfree", [], b"Mem:"), ("bfree", ["-h"], b"Gi"), ("buptime", [], b"load average"),
                             ("blscpu", [], b"Architecture:"), ("blsmod", [], b"Module"), ("blslocks", [], b"PID"),
                             ("bfindmnt", [], b"\n/proc "), ("bipcs", [], b"Shared memory"), ("bports", [], b"PROTO"),
                             ("bpmap", [str(me)], b"total"), ("bpath", [], b"/bin"), ("bwhereis", ["sh"], b"/bin/sh"),
                             ("bnamei", ["/proc/self"], b" d proc"), ("bts", [], b"")):
        got = b(tool, *args)
        check(f"{tool} runs", got[0] == 0 and part in got[1], got)
    got = b("bts", "-u", stdin=b"a\nb")[1]
    check("bts stamps each line", got.count(b"-") >= 2 and got.endswith(b"b") and b" a\n" in got, got)

    sleeper = subprocess.Popen(["sleep", "30"])
    try:
        time.sleep(0.2)
        check("bpgrep finds it", str(sleeper.pid).encode() in b("bpgrep", "-x", "sleep")[1].split())
        check("bpgrep -f finds it", str(sleeper.pid).encode() in b("bpgrep", "-f", "sleep 30")[1].split())
        for bad in (["0"], ["-9", "0"], ["-9", "-1"], ["-KILL", "abc"], ["-1"], []):
            got = b("bkill", *bad)
            check(f"bkill refuses {bad}", got[0] != 0 and sleeper.poll() is None, got)
        got = b("bkill", "-s", "0", str(sleeper.pid))
        check("bkill -s 0 only asks", got[0] == 0 and sleeper.poll() is None, got)
        got = b("bkill", "-TERM", str(sleeper.pid))
        check("bkill -TERM", got[0] == 0 and sleeper.wait(5) == -15, got)
    finally:
        if sleeper.poll() is None:
            sleeper.kill()
            sleeper.wait()
    says("bpidwait", b"", [str(sleeper.pid)])

    says("bnice", b"hi\n", ["-n", "5", "echo", "hi"])
    base = int(run(["nice"])[1])
    says("bnice", f"{min(base + 5, 19)}\n".encode(), ["-n", "5", "nice"])
    says("bnohup", b"x\n", ["cat"], b"x\n")
    says("bnohup", b"", ["sh", "-c", "kill -HUP $$; exit 0"])
    says("benv", b"1 2\n", ["A=1", "B=2", "sh", "-c", 'echo "$A $B"'])
    says("benv", b"A=1=2\n", ["-i", "A=1=2"])
    says("benv", b"gone\n", ["-u", "HOME", "sh", "-c", 'echo "${HOME-gone}"'])
    says("benv", b"", ["sh", "-c", "exit 3"], code=3)
    got = b("btime", "sh", "-c", "exit 4")
    check("btime keeps the status", got[0] == 4 and got[2].startswith(b"real "), got)
    says("bchronic", b"", ["sh", "-c", "echo quiet"])
    says("bchronic", b"loud\n", ["sh", "-c", "echo loud; exit 2"], code=2)
    says("bifne", b"", ["echo", "ran"])
    says("bifne", b"ran\n", ["sh", "-c", "cat >/dev/null; echo ran"], b"x")
    says("bpee", b"abc\n4\n", ["cat", "wc -c | tr -d ' '"], b"abc\n")
    says("bflock", b"held\n", ["lock", "echo", "held"], cwd=dir)
    says("bflock", b"", ["-n", "lock", "sh", "-c", f"'{BIN}/bflock' -n lock echo twice 2>/dev/null; exit 0"], cwd=dir)

def changes(dir):
    with open(f"{dir}/s", "wb") as f:
        f.write(b"b\na\n")
    run(["sh", "-c", f"sort s | '{BIN}/bsponge' s"], cwd=dir)
    check("bsponge onto its own source", open(f"{dir}/s", "rb").read() == b"a\nb\n")
    b("bsponge", "-a", "s", stdin=b"c\n", cwd=dir)
    check("bsponge -a", open(f"{dir}/s", "rb").read() == b"a\nb\nc\n")

    paths = [b("bmktemp", env={**ENV, "TMPDIR": dir})[1].strip().decode() for _ in range(2)]
    check("bmktemp makes private files", len(set(paths)) == 2 and all(stat.S_IMODE(os.stat(p).st_mode) == 0o600 and p.startswith(dir) for p in paths), paths)
    folder = b("bmktemp", "-d", f"{dir}/d.XXXXXX")[1].strip().decode()
    check("bmktemp -d", os.path.isdir(folder) and stat.S_IMODE(os.stat(folder).st_mode) == 0o700, folder)
    check("bmktemp wants XXX", b("bmktemp", f"{dir}/plain")[0] != 0 and not os.path.exists(f"{dir}/plain"))

    with open(f"{dir}/prog", "wb") as f:
        f.write(b"#!/bin/sh\n")
    os.mkdir(f"{dir}/into")
    got = b("binstall", "prog", "into", cwd=dir)
    check("binstall into a folder", got[0] == 0 and stat.S_IMODE(os.stat(f"{dir}/into/prog").st_mode) == 0o755, got)
    for target in ("prog", "./prog"):
        got = b("binstall", "prog", target, cwd=dir)
        check(f"binstall keeps a file installed onto itself ({target})", got[0] != 0 and open(f"{dir}/prog", "rb").read() == b"#!/bin/sh\n", got)
    with open(f"{dir}/kept", "wb") as f:
        f.write(b"keep")
    os.symlink("kept", f"{dir}/to-kept")
    got = b("binstall", "-m", "600", "prog", "to-kept", cwd=dir)
    check("binstall replaces a link, not what it points to", got[0] == 0 and open(f"{dir}/kept", "rb").read() == b"keep" and not os.path.islink(f"{dir}/to-kept"), got)

    for name in ("a.txt", "b.txt", "b.md"):
        with open(f"{dir}/{name}", "w") as f:
            f.write(name)
    b("brename", "-n", ".txt", ".md", "a.txt", cwd=dir)
    check("brename -n changes nothing", os.path.exists(f"{dir}/a.txt"))
    got = b("brename", ".txt", ".md", "a.txt", "b.txt", cwd=dir)
    check("brename renames", got[0] != 0 and open(f"{dir}/a.md").read() == "a.txt", got)
    check("brename never overwrites", open(f"{dir}/b.md").read() == "b.md" and os.path.exists(f"{dir}/b.txt"))

    uid, gid = os.getuid(), os.getgid()
    got = b("bchown", f"{uid}:{gid}", "kept", cwd=dir)
    check("bchown to myself", got[0] == 0, got)
    got = b("bchown", "no-such-user-here", "kept", cwd=dir)
    check("bchown unknown user", got[0] != 0, got)

def later(dir):
    r = random.Random(SEED)
    pool = [b"a", b"bb", b" ", b" ", b"\t", b"\n", b"\n", b"ccccccccccc", b"-", b"  ", b"        "]
    texts = [b"".join(r.choice(pool) for _ in range(n)) for n in (0, 1, 7, 40, 400, 3000)]
    texts += [b"abcdefg h\n", b"abcdefg  h\n", b"       x\n", b"a\bb\tc\rd\n", b"x" * 200]
    for data in texts:
        for args in ([], ["-w", "7"], ["-w", "7", "-s"], ["-w", "1"], ["-w", "9", "-b"]):
            like("bfold", "fold", args, data)
        for args in ([], ["-t", "4"], ["-t", "3,9,12"], ["-i"]):
            like("bexpand", "expand", args, data)
        for args in ([], ["-a"], ["-t", "4"], ["-t", "3,9,12"]):
            like("bunexpand", "unexpand", args, data)
    for data in (b"\t\t\tX\t\n", b"1   \t  \tX\n", b"123456789\tA\n  X\n", b"abcd\b\b  X\n"):
        like("bunexpand", "unexpand", ["-t", "2,4"], data)
    numbers = ["0", "1", "2", "97", "360", "65536", "1000000007", "4294967291", "600851475143",
               "999999999999999989", "18446744073709551615", "3825123056546413051"]
    numbers += [str(r.randrange(10**15)) for _ in range(20)]
    like("bfactor", "factor", numbers)
    like("bfactor", "factor", stdin=b"12 15\n+7\n")
    like("bfactor", "factor", ["abc", "6"])
    like("bnologin", "nologin")

    for name, keys in (("j1", "aabcdeg"), ("j2", "abbdfg")):
        with open(f"{dir}/{name}", "w") as f:
            f.writelines(f"{k} {name}{i}  x{i}\n" for i, k in enumerate(keys))
    for args in ([], ["-a", "1"], ["-a", "2"], ["-a", "1", "-a", "2"], ["-v", "1"], ["-v", "2"],
                 ["-o", "0,1.2,2.2"], ["-a", "1", "-o", "0,2.3"], ["-1", "1", "-2", "1"], ["-j", "1"]):
        like("bjoin", "join", args + ["j1", "j2"], cwd=dir)
    for name, data in (("c1", "a:1:x\nb:2:y\n"), ("c2", "1:one\n2:two\n")):
        with open(f"{dir}/{name}", "w") as f:
            f.write(data)
    like("bjoin", "join", ["-t", ":", "-1", "2", "-2", "1", "c1", "c2"], cwd=dir)

    data = bytes(r.choice(b"ab\n") for _ in range(5000))
    with open(f"{dir}/big", "wb") as f:
        f.write(data)
    for args in (["-l", "100"], [], ["-b", "700"], ["-b", "1K"], ["-n", "7"], ["-n", "3", "-d"], ["-l", "50", "-a", "3"]):
        sides = []
        for tool in (f"{BIN}/bsplit", "split"):
            with tempfile.TemporaryDirectory() as out:
                code = run([tool, *args, f"{dir}/big"], cwd=out)[0]
                sides.append((code == 0, {n: open(f"{out}/{n}", "rb").read() for n in sorted(os.listdir(out))}))
        check(f"bsplit {' '.join(args)} like split", sides[0] == sides[1],
              [(c, [(n, len(v)) for n, v in files.items()][:5]) for c, files in sides])
    with open(f"{dir}/xab", "wb") as f:
        f.write(b"mine")
    got = b("bsplit", "-b", "1000", "big", cwd=dir)
    check("bsplit never writes over a file", got[0] != 0 and open(f"{dir}/xab", "rb").read() == b"mine", got)

    with open(f"{dir}/doc", "w") as f:
        f.write("one\ntwo\n== part\nthree\n")
    says("bcsplit", b"4\n4\n14\n", ["doc", "2", "/== /"], cwd=dir)
    check("bcsplit pieces", [open(f"{dir}/xx0{i}").read() for i in range(3)] == ["one\n", "two\n", "== part\nthree\n"])
    check("bcsplit never writes over a file", b("bcsplit", "doc", "2", cwd=dir)[0] != 0)

    head = run(["sh", "-c", f"timeout 5 '{BIN}/byes' | head -3; timeout 5 '{BIN}/byes' a b | head -2"])
    check("byes stops with its reader", head[:2] == (0, b"y\ny\ny\na b\na b\n") and not head[2], head)

    lines = b"".join(b"%d\n" % i for i in range(50))
    got = b("bshuf", stdin=lines)[1]
    check("bshuf keeps every line once", sorted(got.split()) == sorted(lines.split()) and got != lines, got[:60])
    got = b("bshuf", "-i", "3-9", "-n", "4")[1].split()
    check("bshuf -i -n", len(set(got)) == 4 and all(3 <= int(x) <= 9 for x in got), got)
    got = b("bshuf", "-e", "-r", "-n", "30", "a", "b")[1].split()
    check("bshuf -e -r", len(got) == 30 and set(got) == {b"a", b"b"}, got)

    got = b("bdf")
    check("bdf lists disks", got[0] == 0 and got[1].startswith(b"Filesystem") and b" /\n" in got[1], got)
    if shutil.which("df"):
        # Sizes of a disk do not change while the two are read; what is used on it may.
        ours, theirs = b("bdf", "/")[1].split(b"\n")[1].split(), run(["df", "/"])[1].split(b"\n")[1].split()
        check("bdf / like df", [ours[0], ours[1], ours[-1]] == [theirs[0], theirs[1], theirs[-1]], (ours, theirs))
        ours, theirs = b("bdf", "-h", "/")[1].split(b"\n")[1].split(), run(["df", "-h", "/"])[1].split(b"\n")[1].split()
        check("bdf -h size like df", ours[1] == theirs[1], (ours, theirs))

    for args in (["5", "true"], ["5", "sh", "-c", "exit 7"], ["0.2", "sleep", "5"], ["--preserve-status", "0.2", "sleep", "5"],
                 ["-s", "KILL", "0.2", "sleep", "5"], ["-k", "0.2", "0.2", "sh", "-c", "trap '' TERM; exec sleep 5"],
                 ["0", "true"], ["5", "no-such-program-here"]):
        like("btimeout", "timeout", args)

    says("btsv", b"a\tb,c\td\"e\n", stdin=b'a,"b,c","d""e"\n')
    says("btsv", b'a,"b,c","d""e"\n', ["-r"], b'a\tb,c\td"e\n')
    says("bjsonstr", b'"a\\"b\\n\\u0001"\n', stdin=b'a"b\n\x01')
    says("bprimes", b"2\n3\n5\n7\n", ["1", "10"])
    says("btemp", b"212.0F\n-40.0C\n", ["100C", "-40F"])
    got = b("blorem", "-n", "5")[1]
    check("blorem counts words", len(got.split()) == 5, got)

def originals(dir):
    """Tools compared with an original. Only processes started here are signalled or changed."""
    import gzip, io, zipfile
    r = random.Random(SEED)
    blobs = [b"", b"a", b"abc\n" * 5000, bytes(range(256)) * 300, r.randbytes(70000)]
    blobs += [r.randbytes(n) for n in (127, 128, 129, 256, 257)]
    for i, data in enumerate(blobs):
        with open(f"{dir}/d{i}", "wb") as f:
            f.write(data)
        like("bb2sum", "b2sum", [f"d{i}"], cwd=dir)
        for level in (0, 1, 9):
            like("bgzcat", "zcat", stdin=gzip.compress(data, level), cwd=dir)
    like("bgzcat", "zcat", stdin=gzip.compress(b"one\n") + gzip.compress(b"two\n") + b"\0" * 20)
    with gzip.GzipFile(f"{dir}/named.gz", "wb") as f:
        f.write(b"a name in the header\n" * 100)
    like("bgzcat", "zcat", ["named.gz"], cwd=dir)
    whole = gzip.compress(b"hello hello hello\n")
    for bad in (b"not gzip at all, but long enough to be one", whole[:-3], whole[:-8] + b"\0" * 8):
        got = b("bgzcat", stdin=bad)
        check("bgzcat refuses damage", got[0] == 1, got)
    with open(f"{dir}/list", "wb") as f:
        f.write(run(["b2sum", "d0", "d2", "d4"], cwd=dir)[1])
    like("bb2sum", "b2sum", ["-c", "list"], cwd=dir)

    with zipfile.ZipFile(f"{dir}/a.zip", "w") as z:
        for name in ("one.txt", "folder/", "folder/two", "with space", "x" * 200):
            z.writestr(name, "text " * 20)
        z.comment = b"a comment"
    with zipfile.ZipFile(f"{dir}/none.zip", "w"):
        pass
    like("bzipinfo", "zipinfo", ["a.zip"], cwd=dir) if not shutil.which("zipinfo") else check(
        "bzipinfo like zipinfo -1", b("bzipinfo", "a.zip", cwd=dir)[1] == run(["zipinfo", "-1", "a.zip"], cwd=dir)[1])
    check("bzipinfo empty zip", b("bzipinfo", "none.zip", cwd=dir)[:2] == (0, b""))
    check("bzipinfo refuses other files", b("bzipinfo", "d4", cwd=dir)[0] == 1)

    term = {**ENV, "TERM": "xterm-256color", "COLUMNS": "91", "LINES": "17"}
    asks = [[n] for n in "cols lines clear home el ed sc rc civis cnorm bold dim rev smul rmul smso rmso sgr0".split()]
    asks += [[n, str(c)] for n in ("setaf", "setab") for c in (0, 1, 7, 8, 15, 16, 200, 255)] + [["cup", "0", "0"], ["cup", "4", "11"]]
    if shutil.which("tput"):
        wrong = [(a, o, t) for a in asks for o, t in [(b("btput", *a, env=term)[1], run(["tput", *a], env=term)[1])] if o != t]
        check("btput like tput on xterm", not wrong, wrong[:3])
    check("btput refuses other names", b("btput", "nonsense", env=term)[0] == 2)

    for name in "ARG_MAX CHILD_MAX CLK_TCK NGROUPS_MAX OPEN_MAX PAGESIZE PAGE_SIZE LINE_MAX LOGIN_NAME_MAX TTY_NAME_MAX _NPROCESSORS_CONF _NPROCESSORS_ONLN SYMLOOP_MAX HOST_NAME_MAX LONG_BIT".split():
        like("bgetconf", "getconf", [name])
    check("bgetconf pages", int(b("bgetconf", "_PHYS_PAGES")[1]) > 0)

    # A copy of `sleep` under a name nothing else has.
    mine = f"bbz{os.getpid()}"
    shutil.copy(shutil.which("sleep"), f"{dir}/{mine}")
    started = []
    def start():
        p = subprocess.Popen([f"{dir}/{mine}", "60"])
        started.append(p)
        time.sleep(0.2)
        return p
    try:
        one, two = start(), start()
        if shutil.which("prlimit"):
            ours = b("bprlimit", "-p", str(one.pid))[1].split(b"\n")
            theirs = run(["prlimit", f"--pid={one.pid}", "--raw", "--noheadings", "-o", "RESOURCE,SOFT,HARD"])[1].split(b"\n")
            check("bprlimit like prlimit", [x.split() for x in ours] == [x.split() for x in theirs], (ours[:4], theirs[:4]))
        if shutil.which("renice"):
            for args in (["5"], ["-n", "7"], ["25"]):
                ours = b("brenice", *args, str(one.pid))
                theirs = run(["renice", *args, "-p", str(two.pid)])
                check(f"brenice {args} like renice", (ours[0], ours[1].replace(str(one.pid).encode(), b"N")) ==
                      (theirs[0], theirs[1].replace(str(two.pid).encode(), b"N")), (ours, theirs))
        with open(f"{dir}/d2", "rb"):
            ours = b("bfuser", "d2", cwd=dir)
            check("bfuser finds the holder", ours[0] == 0 and str(os.getpid()).encode() in ours[1].split(), ours)
            if shutil.which("fuser"):
                theirs = run(["fuser", "d2"], cwd=dir)
                check("bfuser like fuser", sorted(ours[1].split()) == sorted(theirs[1].split()), (ours, theirs))
        check("bfuser finds nothing", b("bfuser", "d4", cwd=dir)[:2] == (1, b""))
        got = b("bpkill", "-x", mine)
        check("bpkill ends both", got[0] == 0 and one.wait(5) == -15 and two.wait(5) == -15, got)
        three = start()
        got = b("bkillall", "-KILL", mine)
        check("bkillall -KILL", got[0] == 0 and three.wait(5) == -9, got)
        for tool, original in (("bpkill", "pkill"), ("bkillall", "killall")):
            if shutil.which(original):
                like(tool, original, [mine])
        four = start()
        got = b("bpkill", "-f", f"{mine} 60")
        check("bpkill -f", got[0] == 0 and four.wait(5) == -15, got)
        check("bpkill refuses nothing", b("bpkill", "")[0] == 2 and b("bkillall")[0] == 2)
    finally:
        for p in started:
            if p.poll() is None:
                p.kill()

def starts():
    """The Windows installer test runs every tool with --help, so each must answer and stop."""
    bad = []
    for name in sorted(os.listdir(BIN)):
        try:
            # Output is thrown away: a tool that repeats it for ever must not fill memory.
            code = subprocess.run([f"{BIN}/{name}", "--help"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                  stderr=subprocess.DEVNULL, timeout=5).returncode
        except subprocess.TimeoutExpired:
            code = "no end"
        if code != 0:
            bad.append((name, code))
    check("every tool answers --help", not bad, bad)

def main():
    for group in (compare, text, system, changes, later, originals):
        with tempfile.TemporaryDirectory() as dir:
            try:
                group(dir)
            except Exception as e:
                check(f"{group.__name__} finished", False, repr(e))
    chance()
    starts()
    print(f"{failed} failed")
    sys.exit(1 if failed else 0)

main()
