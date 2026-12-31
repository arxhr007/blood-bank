#!/usr/bin/env python3
"""Checks what tests/compare.py cannot: tools that write files, run commands or keep running.
Usage: tests/behave.py [BIN_DIR]"""
import os, subprocess, sys, tempfile, time

BIN = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "bin")
failed = 0

def check(name, ok, detail=""):
    global failed
    failed += not ok
    print(f"{'ok  ' if ok else 'FAIL'} {name}" + ("" if ok else f"  {detail!r}"[:400]))

def sh(cmd, stdin=b"", **kw):
    p = subprocess.run(cmd, input=stdin, capture_output=True, timeout=20, **kw)
    return p.stdout, p.returncode, p.stderr

def b(tool, *args, stdin=b""):
    return sh([f"{BIN}/{tool}", *args], stdin)

def until(f, seconds=5):
    end = time.time() + seconds
    while time.time() < end:
        if f():
            return True
        time.sleep(0.02)
    return False

def read(p):
    return open(p, "rb").read() if os.path.exists(p) else b""

def xargs():
    words = b"a b  'c d' \"e  f\" g\\ h\n\n i\nj''k '' z\n"
    many = b"\n".join(b"item%d" % i for i in range(40000))
    for args, stdin in ([], words), (["-n", "2"], words), (["-n", "2", "printf", "[%s]"], words), (["-I", "{}", "echo", "<{}>", "{}{}"], b"one\n  two x\n\nthree\n"), \
            (["-0"], b"a b\0c\nd\0\0e"), (["-d", ",", "-n", "1"], b"x,y z,,w"), (["-r", "echo", "hi"], b""), (["echo", "hi"], b""), \
            (["sh", "-c", "exit 3"], b"a"), (["-n1", "sh", "-c", "exit 255"], b"a b"), (["-n1", "false"], b"a b"), (["no-such-command"], b"a"), \
            (["sh", "-c", "echo $#"], many), ([], b"it's"), (["-n1", "sh", "-c", "kill -9 $$"], b"a"), \
            (["-L1"], b"a b\n\n c d\ne \nf\ng"), (["-L", "2", "echo", "x"], b"a\n\nb c\n  \nd"), (["-L1"], b""), (["-0", "-L", "2"], b"a\0b\0c"), (["-r", "-L1"], b"\n\n"):
        ours, theirs = b("bxargs", *args, stdin=stdin), sh(["xargs", *args], stdin)
        # An unmatched quote is a usage error here (2); GNU prints what came before it and exits 1.
        same = ours[:2] == theirs[:2] or (stdin == b"it's" and ours[1] != 0 and theirs[1] != 0)
        check(f"xargs {args[:3]}", same, (ours, theirs))
    t = time.time()
    out, code, _ = b("bxargs", "-P", "8", "-I", "{}", "sh", "-c", "sleep 0.$((9-{})); echo {}", stdin=b"\n".join(b"%d" % i for i in range(1, 9)))
    check("xargs -P keeps input order", out == b"".join(b"%d\n" % i for i in range(1, 9)) and code == 0, out)
    check("xargs -P runs at once", time.time() - t < 2, time.time() - t)

def tee(d):
    f, g = f"{d}/f", f"{d}/g"
    out, code, _ = b("btee", f, g, stdin=b"hello\0\n")
    check("tee copies", out == read(f) == read(g) == b"hello\0\n" and code == 0)
    b("btee", "-a", f, stdin=b"more")
    check("tee -a adds", read(f) == b"hello\0\nmore")
    out, code, _ = b("btee", f"{d}/no/x", g, stdin=b"new")
    check("tee goes on past a bad file", out == read(g) == b"new" and code == 1)
    p = subprocess.Popen([f"{BIN}/btee"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    p.stdin.write(b"now\n"); p.stdin.flush()
    os.set_blocking(p.stdout.fileno(), False)
    check("tee does not hold input back", until(lambda: p.stdout.read() == b"now\n"))
    p.kill()

def columns(d):
    """`ls -C` pads with tabs and `bls` with spaces, so both go through expand."""
    c = f"{d}/c"; os.mkdir(c)
    for i in range(37):
        name = f"{c}/{'n' * (i * 7 % 23)}{i}"
        os.mkdir(name) if i % 5 == 0 else open(name, "w").close()
    for o in "-C", "-CF", "-Cp", "-Ca", "-CFr", "-C --group-directories-first":
        ours, theirs = b("bls", *o.split(), c)[0], sh(["expand"], sh(["ls", *o.split(), c])[0])[0]
        check(f"ls {o}", ours == theirs, (ours, theirs))
    check("ls --color", b"\x1b[" in b("bls", "--color", c)[0])
    check("ls --sort", b("bls", "--sort=size", c)[0] == b("bls", "-S", c)[0] and b("bls", "--sort=nonsense", c)[1] == 2)
    check("xargs names an unknown option", b"unknown option -z" in b("bxargs", "-z", "echo")[2])

def tree(d):
    os.makedirs(f"{d}/t/sub/deep"); os.makedirs(f"{d}/t/.hid")
    open(f"{d}/t/a", "w").write("12345"); open(f"{d}/t/sub/deep/z", "w").close()
    os.symlink("..", f"{d}/t/loop")
    out = b("btree", f"{d}/t")[0].decode()
    check("tree draws", out == f"{d}/t\n├── a\n├── loop -> ..\n└── sub\n    └── deep\n        └── z\n\n2 directories, 3 files\n", out)
    out = b("btree", "-a", "-d", "-L", "1", f"{d}/t")[0].decode()
    check("tree -a -d -L", out == f"{d}/t\n├── .hid\n└── sub\n\n2 directories\n", out)
    check("tree reports a missing folder", b("btree", f"{d}/none")[1] == 1)

def follow(d):
    f, o = f"{d}/log", f"{d}/out"
    open(f, "w").write("1\n2\n3\n")
    p = subprocess.Popen([f"{BIN}/btail", "-n", "1", "-f", f], stdout=open(o, "wb"), stderr=subprocess.DEVNULL)
    check("tail -f starts", until(lambda: read(o) == b"3\n"), read(o))
    open(f, "a").write("4\n")
    check("tail -f follows", until(lambda: read(o) == b"3\n4\n"), read(o))
    open(f, "w").write("n\n")
    check("tail -f notices truncation", until(lambda: read(o) == b"3\n4\nn\n"), read(o))
    p.kill()

def dupes(d):
    r = f"{d}/dup"
    os.makedirs(f"{r}/s")
    for n, c in ("a", "twin"), ("s/b", "twin"), ("c", "TWIN"), ("bad\nname", "twin"):
        open(f"{r}/{n}", "w").write(c)
    os.link(f"{r}/a", f"{r}/hard")
    before = {n: read(f"{r}/{n}") for n in ("a", "s/b", "c", "hard", "bad\nname")}
    out, code, err = b("bdupes", r, "--move-to", f"{d}/aside")
    check("dupes moves the extras", code == 0 and b"2 files moved" in out and read(f"{r}/c") == b"TWIN", (out, err))
    out, code, err = b("bdupes", "--undo", f"{d}/aside")
    check("dupes undo restores all", code == 0 and all(read(f"{r}/{n}") == c for n, c in before.items()), (out, err))

def watch(d):
    w, log = f"{d}/w", f"{d}/runs"
    os.makedirs(f"{w}/node_modules")
    p = subprocess.Popen([f"{BIN}/bwatch", "-q", "-w", w, f"echo run >> {log}; (for i in $(seq 400); do date +%N >> {d}/beat; sleep 0.05; done) & wait"])
    runs = lambda: read(log).count(b"run")
    check("watch runs at the start", until(lambda: runs() == 1))
    time.sleep(0.3)
    open(f"{w}/node_modules/x", "w").close(); time.sleep(0.5)
    check("watch ignores node_modules", runs() == 1)
    open(f"{w}/x", "w").close()
    check("watch runs again", until(lambda: runs() == 2))
    time.sleep(0.5)
    n = len(read(f"{d}/beat").split()); time.sleep(1)
    rate = len(read(f"{d}/beat").split()) - n
    check("watch stops the old process tree", 5 < rate < 25, rate)
    p.terminate()
    check("watch exits 143 on SIGTERM", p.wait(5) == 143, p.returncode); time.sleep(0.3)
    n = len(read(f"{d}/beat")); time.sleep(0.4)
    check("watch leaves nothing behind when stopped", len(read(f"{d}/beat")) == n)

def rmdir(d):
    def fresh(root):
        os.makedirs(f"{root}/a/b/c"); os.makedirs(f"{root}/full/in"); os.makedirs(f"{root}/empty")
        open(f"{root}/file", "w").close(); open(f"{root}/a/keep", "w").close()
        os.symlink("empty", f"{root}/link")
    def state(root):
        return sorted(os.path.relpath(os.path.join(p, n), root) for p, ds, fs in os.walk(root) for n in ds + fs)
    cases = (["empty"], ["file"], ["full"], ["link"], ["link/"], ["missing"], ["."], ["a/b/c"], ["-p", "a/b/c"], ["-p", "full/in/"],
             ["--ignore-fail-on-non-empty", "full"], ["--ignore-fail-on-non-empty", "-p", "a/b/c"], ["file", "empty"], ["-v", "empty"], [""], [])
    for i, args in enumerate(cases):
        roots = [f"{d}/{i}-ours", f"{d}/{i}-theirs"]
        got = []
        for root, cmd in zip(roots, ([f"{BIN}/brmdir"], ["rmdir"])):
            os.mkdir(root); fresh(root)
            out, code, _ = sh(cmd + args, cwd=root)
            got.append((code == 0, state(root), out.replace(b"brmdir:", b"rmdir:")))
        check(f"rmdir {args}", got[0] == got[1], got)

def sleep():
    for args in ["0"], ["0.2"], ["0.1", "0.1s"], ["0.001m"]:
        t = time.time(); ours = b("bsleep", *args)[1]; a = time.time() - t
        t = time.time(); theirs = sh(["sleep", *args])[1]; z = time.time() - t
        check(f"sleep {args}", ours == theirs == 0 and abs(a - z) < 0.3, (a, z, ours))
    for args in [], ["x"], ["-1"], ["1x"], [""]:
        check(f"sleep refuses {args}", b("bsleep", *args)[1] != 0 and sh(["sleep", *args])[1] != 0)

def resize(d):
    def fresh(root):
        with open(f"{root}/f", "wb") as f:
            f.write(b"0123456789")
        os.mkdir(f"{root}/dir"); os.symlink("f", f"{root}/link")
    def state(root):
        return sorted((n, os.path.islink(f"{root}/{n}"), read(f"{root}/{n}") if os.path.isfile(f"{root}/{n}") else None) for n in os.listdir(root))
    cases = [("truncate", a) for a in (["-s", "0", "f"], ["-s", "4", "f"], ["-s", "20", "f"], ["-s", "+3", "f"], ["-s", "-3", "f"], ["-s", "-30", "f"],
             ["-s", "1K", "new"], ["-c", "-s", "5", "new"], ["-s", "3", "link"], ["-s", "3", "dir"], ["-s", "x", "f"], ["f"], ["-s", "1"])]
    cases += [("unlink", a) for a in (["f"], ["link"], ["dir"], ["missing"], ["f", "link"], [])]
    for i, (tool, args) in enumerate(cases):
        got = []
        for who, cmd in ("ours", [f"{BIN}/b{tool}"]), ("theirs", [tool]):
            root = f"{d}/{i}-{who}"
            os.mkdir(root); fresh(root)
            code = sh(cmd + args, cwd=root)[1]
            got.append((code == 0, state(root)))
        check(f"{tool} {args}", got[0] == got[1], got)

def names(d):
    """chmod, chgrp, link and mkfifo, each beside the original on the same folder."""
    def fresh(root):
        open(f"{root}/f", "w").close(); os.chmod(f"{root}/f", 0o644)
        open(f"{root}/x", "w").close(); os.chmod(f"{root}/x", 0o755)
        os.makedirs(f"{root}/d/in"); open(f"{root}/d/in/g", "w").close(); os.chmod(f"{root}/d/in/g", 0o600)
        os.chmod(f"{root}/d", 0o2775); os.symlink("f", f"{root}/l"); os.symlink("../f", f"{root}/d/out")
    def state(root):
        out = []
        for p, ds, fs in os.walk(root):
            for n in ds + fs:
                name = os.path.relpath(os.path.join(p, n), root)
                try:
                    s = os.lstat(os.path.join(p, n))
                    out.append((name, oct(s.st_mode), s.st_gid, s.st_nlink if n in fs else 0))
                except PermissionError:  # a mode under test shut the folder
                    out.append((name, "shut", 0, 0))
        return sorted(out)
    modes = ["755", "600", "0", "4755", "00755", "u+x", "-x", "+x", "-r", "=r", "go-rwx", "a=rw", "u+s,g+s", "+t", "g=u", "o=g", "u=rwx,g=rx,o=", "a+X", "ug+w,o-r", "-w", "9", "u+q"]
    cases = [("chmod", [m, t]) for m in modes for t in ("f", "x", "d")]
    cases += [("chmod", a) for a in (["-R", "go-rwx", "d"], ["-R", "a+X", "d"], ["700", "l"], ["600", "missing", "f"], ["644"], [])]
    other = [g for g in os.getgroups() if g != os.getgid()][:1] or [os.getgid()]
    g = str(other[0])
    cases += [("chgrp", a) for a in ([g, "f"], [g, "l"], ["-h", g, "l"], ["-R", g, "d"], [g, "missing", "x"], ["no-such-group", "f"], [g])]
    cases += [("link", a) for a in (["f", "new"], ["f", "x"], ["missing", "new"], ["d", "new"], ["f"], ["f", "a", "b"])]
    cases += [("mkfifo", a) for a in (["p"], ["p", "q"], ["f"], ["-m", "600", "p"], ["-m", "666", "p"], ["no/p"], [])]
    wrong = {}
    for i, (tool, args) in enumerate(cases):
        got = []
        for who, cmd in ("ours", [f"{BIN}/b{tool}"]), ("theirs", [tool]):
            root = f"{d}/{i}-{who}"
            os.mkdir(root); fresh(root)
            code = sh(cmd + args, cwd=root)[1]
            got.append((code == 0, state(root)))
            subprocess.run(["chmod", "-R", "u+rwX", root])
        wrong.setdefault(tool, [])
        if got[0] != got[1]:
            wrong[tool].append((args, got))
    for tool, bad in wrong.items():
        check(f"{tool} like the original", not bad, [(a, sorted(set(g[0][1]) ^ set(g[1][1]))[:4], g[0][0], g[1][0]) for a, g in bad[:3]])

def pidof():
    p = subprocess.Popen(["sleep", "5"])
    try:
        time.sleep(0.1)
        # Other tests start and stop `sleep` while this runs, so ask again when the two lists differ.
        for _ in range(20):
            ours, theirs = b("bpidof", "sleep"), sh(["pidof", "sleep"])
            if ours[0] == theirs[0]:
                break
            time.sleep(0.1)
        check("pidof finds a program", ours[1] == 0 and str(p.pid).encode() in ours[0].split() and ours[0] == theirs[0], (ours, theirs))
        check("pidof finds nothing", b("bpidof", "no-such-program")[1] == 1)
    finally:
        p.kill()

for t in xargs, sleep, names, pidof, rmdir, resize, columns, tee, tree, follow, dupes, watch:
    if t in (xargs, sleep, pidof):
        t()
    else:
        with tempfile.TemporaryDirectory() as d:
            t(d)
p = subprocess.run(["bash", "-c", f"set -o pipefail; yes | '{BIN}/bnl' | head -n 1"], capture_output=True, timeout=10)
check("a closed pipe ends quietly", p.stdout == b"     1\ty\n" and p.stderr == b"", (p.stdout, p.stderr))
sys.exit(1 if failed else 0)
