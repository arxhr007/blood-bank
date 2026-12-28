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

def main():
    for group in (compare, text, system, changes):
        with tempfile.TemporaryDirectory() as dir:
            try:
                group(dir)
            except Exception as e:
                check(f"{group.__name__} finished", False, repr(e))
    chance()
    print(f"{failed} failed")
    sys.exit(1 if failed else 0)

main()
