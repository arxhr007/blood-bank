#!/usr/bin/env python3
"""Tries to make the file tools lose data. Everything happens in temporary folders; the tests that
name the root folder run inside a user namespace with a throwaway root.
Usage: tests/danger.py [BIN_DIR]"""
import re, os, shutil, socket, stat, subprocess, sys, tempfile

BIN = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "bin")
failed = 0

def check(name, ok, detail=""):
    global failed
    failed += not ok
    print(f"{'ok  ' if ok else 'FAIL'} {name}" + ("" if ok else f"  {detail!r}"[:500]))

def b(tool, *args, cwd=None, stdin=b""):
    p = subprocess.run([f"{BIN}/{tool}", *args], cwd=cwd, input=stdin, capture_output=True, timeout=20)
    return p.returncode, p.stdout, p.stderr

def put(path, data=b"data"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)

def tree(d):
    out = {}
    for root, dirs, files in os.walk(os.fsencode(d)):
        for n in dirs + files:
            p = os.path.join(root, n); s = os.lstat(p)
            what = os.readlink(p) if stat.S_ISLNK(s.st_mode) else open(p, "rb").read() if stat.S_ISREG(s.st_mode) and os.access(p, os.R_OK) else None
            out[os.path.relpath(p, os.fsencode(d))] = (s.st_mode, s.st_mtime_ns, what)
    return out

def remove(d):
    put(f"{d}/out/keep"); put(f"{d}/t/a/x"); os.symlink("../../out", f"{d}/t/a/link"); os.symlink("out", f"{d}/l")
    code, _, err = b("brm", "-rf", "l/", cwd=d)
    check("rm refuses link/", code == 1 and os.path.islink(f"{d}/l") and os.path.exists(f"{d}/out/keep"), err)
    b("brm", "-r", "l", cwd=d)
    check("rm -r on a link removes the link only", not os.path.lexists(f"{d}/l") and os.path.exists(f"{d}/out/keep"))
    put(f"{d}/same")
    for tool in "bcp", "bmv":
        code, _, err = b(tool, "-u", "same", "same", cwd=d)
        check(f"{tool} -u onto itself says so", code == 1 and b"same file" in err and os.path.exists(f"{d}/same"), err)
    for p in ".", "..", "x/..", "./", "../", "x/.", "x/../":
        os.makedirs(f"{d}/t/a/x2/x", exist_ok=True)
        code, _, err = b("brm", "-rf", p, cwd=f"{d}/t/a/x2")
        check(f"rm refuses {p}", code == 1 and os.path.isdir(f"{d}/t/a/x2/x"), (code, err))
    code, _, _ = b("brm", "t", cwd=d)
    check("rm without -r keeps a folder", code == 1 and os.path.exists(f"{d}/t/a/x"))
    os.mkdir(f"{d}/empty")
    check("rm without -r keeps an empty folder", b("brm", "empty", cwd=d)[0] == 1 and os.path.isdir(f"{d}/empty"))
    b("brm", "-i", "t/a/x", "out/keep", cwd=d, stdin=b"n\ny\n")
    check("rm -i heeds each answer", os.path.exists(f"{d}/t/a/x") and not os.path.exists(f"{d}/out/keep"))
    put(f"{d}/out/keep"); b("brm", "-i", "out/keep", cwd=d)
    check("rm -i with no answer keeps", os.path.exists(f"{d}/out/keep"))
    put(os.path.join(f"{d}/t/a", os.fsdecode(b"bad\xff"))); os.mkfifo(f"{d}/t/pipe")
    code, _, err = b("brm", "-r", "t", cwd=d)
    check("rm -r follows no link inside", code == 0 and not os.path.exists(f"{d}/t") and os.path.exists(f"{d}/out/keep"), err)
    code, _, _ = b("brm", "", "-f", cwd=d)
    check("rm of an empty name harms nothing", os.path.exists(f"{d}/out/keep"))

def root(d):
    """`brm -rf /` and friends against a throwaway root."""
    put(f"{d}/r/dir/file")
    # The libraries brm needs, wherever this system keeps them.
    needs = subprocess.run(["ldd", f"{BIN}/brm"], capture_output=True, text=True, check=True).stdout
    for lib in re.findall(r"(/\S+) \(0x", needs):
        os.makedirs(os.path.dirname(f"{d}/r{lib}"), exist_ok=True); shutil.copy(lib, f"{d}/r{lib}")
    shutil.copy(f"{BIN}/brm", f"{d}/r/brm")
    os.symlink("/", f"{d}/r/dir/top")
    before = tree(f"{d}/r")
    for p in "/", "//", "/.", "/dir/..", "/dir/../", "/dir/top/", "/..":
        r = subprocess.run(["unshare", "-r", "chroot", f"{d}/r", "/brm", "-rf", p], capture_output=True, timeout=20)
        # The refusal must be brm's own, not a sandbox that failed to start.
        check(f"rm refuses {p}", r.returncode == 1 and r.stderr.startswith(b"brm:") and tree(f"{d}/r") == before, r.stderr)

def across(d, far):
    put(f"{d}/t/a", b"A" * 300000); put(f"{d}/t/s/b"); os.symlink("a", f"{d}/t/l"); os.symlink("gone", f"{d}/t/dead"); os.mkdir(f"{d}/t/ro"); os.mkfifo(f"{d}/t/pipe", 0o640)
    put(f"{d}/t/ro/f"); os.chmod(f"{d}/t/ro/f", 0o400); os.utime(f"{d}/t/a", (1.5e9, 1.5e9)); os.utime(f"{d}/t/s", (1.4e9, 1.4e9)); os.chmod(f"{d}/t/s", 0o750)
    before = tree(f"{d}/t")
    code, _, err = b("bmv", "t", f"{far}/t", cwd=d)
    check("mv between file systems keeps everything", code == 0 and tree(f"{far}/t") == before and not os.path.exists(f"{d}/t"), err)
    code, _, err = b("bmv", f"{far}/t", ".", cwd=d)
    check("mv back again", code == 0 and tree(f"{d}/t") == before and os.listdir(far) == [], err)
    put(f"{far}/old", b"old"); put(f"{d}/new", b"new")
    code, _, err = b("bmv", "new", f"{far}/old", cwd=d)
    check("mv between file systems replaces a file", code == 0 and open(f"{far}/old", "rb").read() == b"new" and not os.path.exists(f"{d}/new"), err)
    os.remove(f"{far}/old")
    for what in "unreadable", "bad name", "socket":
        bad = os.path.join(f"{d}/t/s", {"unreadable": "secret", "socket": "sock"}.get(what, os.fsdecode(b"bad\xff")))
        socket.socket(socket.AF_UNIX).bind(bad) if what == "socket" else put(bad)
        if what == "unreadable":
            os.chmod(bad, 0)
        b4 = tree(f"{d}/t")
        code, _, err = b("bmv", "t", f"{far}/t", cwd=d)
        check(f"mv gives up whole on {what}", code == 1 and tree(f"{d}/t") == b4 and os.listdir(far) == [], (code, err, os.listdir(far)))
        os.remove(bad)
    put(f"{far}/t/mine")
    before = tree(f"{d}/t")
    code, _, err = b("bmv", "-T", "t", f"{far}/t", cwd=d)
    check("mv never merges into a full folder", code == 1 and tree(f"{d}/t") == before and os.listdir(far) == ["t"] and os.listdir(f"{far}/t") == ["mine"], err)

def full(d):
    """A 1 MB disk that runs out of room."""
    put(f"{d}/big/one", os.urandom(700000)); put(f"{d}/big/two", os.urandom(700000)); os.mkdir(f"{d}/m")
    before = tree(f"{d}/big")
    script = f"mount -t tmpfs -o size=1m none {d}/m && {BIN}/bmv {d}/big {d}/m/big; echo code $?; ls -A {d}/m; {BIN}/bcp {d}/big/one {d}/m/one && {BIN}/bcp {d}/big/two {d}/m/two; echo code $?; ls -A {d}/m"
    p = subprocess.run(["unshare", "-rm", "sh", "-c", script], capture_output=True, timeout=20)
    check("mv onto a full disk leaves the source and no rubbish", p.stdout == b"code 1\ncode 1\none\n" and tree(f"{d}/big") == before, (p.stdout, p.stderr))

def copy(d):
    put(f"{d}/a", b"precious"); os.link(f"{d}/a", f"{d}/hard"); os.symlink("a", f"{d}/soft")
    for to in "a", "./a", "hard", "soft":
        for tool, args in ("bcp", []), ("bcp", ["-f"]), ("bmv", []), ("bln", ["-f"]), ("bln", ["-sf"]):
            if (tool == "bln" and to == "hard") or (tool in ("bln", "bmv") and to == "soft"):
                continue  # These rightly replace the other name.
            code, _, err = b(tool, *args, "a", to, cwd=d)
            check(f"{tool} {' '.join(args)} a {to} keeps the data", open(f"{d}/a", "rb").read() == b"precious" and not os.path.islink(f"{d}/a"), err)
    b("bmv", "a", "soft", cwd=d)
    check("mv over a link to itself keeps the data", open(f"{d}/soft", "rb").read() == b"precious" and not os.path.islink(f"{d}/soft"))
    b("bmv", "soft", "a", cwd=d)
    for cmd in ["bcp", "-a"], ["bcp", "-r", "-f"], ["bmv"], ["bmv", "-f"]:
        if not os.path.lexists(f"{d}/ptr"):
            os.symlink("a", f"{d}/ptr")
        code, _, _ = b(*cmd, "ptr", "a", cwd=d)
        check(f"{' '.join(cmd)} of a link over its own file keeps the data", code == 1 and open(f"{d}/a", "rb").read() == b"precious")
    put(f"{d}/x/f", b"1"); put(f"{d}/y/f", b"2"); os.mkdir(f"{d}/z")
    code, _, _ = b("bcp", "x/f", "y/f", "z", cwd=d)
    check("cp does not overwrite its own work", code == 1 and open(f"{d}/z/f", "rb").read() == b"1")
    code, _, _ = b("bmv", "x/f", "y/f", "z", cwd=d)
    check("mv does not overwrite its own work", code == 1 and os.path.exists(f"{d}/y/f"))
    put(f"{d}/z/self"); code, _, _ = b("bln", "-sf", "self", "z", cwd=d)
    check("ln -sf never links a file to itself", open(f"{d}/z/self", "rb").read() == b"data" and code == 1)
    put(f"{d}/locked"); os.chmod(f"{d}/locked", 0); put(f"{d}/goal", b"goal")
    code, _, _ = b("bcp", "locked", "goal", cwd=d)
    check("cp of an unreadable file leaves the target", code == 1 and open(f"{d}/goal", "rb").read() == b"goal")
    put(os.path.join(f"{d}/odd", os.fsdecode(b"bad\xff"))); put(f"{d}/odd/good")
    code, _, err = b("bcp", "-r", "odd", "odd2", cwd=d)
    check("cp reports names it cannot copy", code == 1 and b"not valid UTF-8" in err and os.listdir(f"{d}/odd2") == ["good"], err)
    code, _, _ = b("bcp", "-r", "z", "z/in/side", cwd=d)
    check("cp refuses a folder into itself", code == 1 and not os.path.exists(f"{d}/z/in"))
    with open(f"{d}/holes", "wb") as f:
        f.write(b"start"); f.seek(200_000_000); f.write(b"end"); f.truncate(300_000_000)
    code, _, err = b("bcp", "holes", "holes2", cwd=d)
    same = subprocess.run(["cmp", f"{d}/holes", f"{d}/holes2"]).returncode == 0
    check("cp keeps holes as holes", same and os.stat(f"{d}/holes2").st_blocks < 1000, (err, os.stat(f"{d}/holes2").st_blocks))
    b("bcp", "/proc/self/status", "status", cwd=d)
    check("cp reads files that claim no size", os.path.getsize(f"{d}/status") > 100)
    put(f"{d}/ask", b"old"); b("bcp", "-i", "a", "ask", cwd=d, stdin=b"n\n")
    check("cp -i heeds no", open(f"{d}/ask", "rb").read() == b"old")

def listing(d):
    put(f"{d}/\x1b[31mred"); put(f"{d}/plain")
    p = subprocess.run(["script", "-qec", f"stty cols 60; '{BIN}/bls' '{d}'", "/dev/null"], capture_output=True, stdin=subprocess.DEVNULL, timeout=10)
    check("ls sends no commands to the terminal", b"?[31mred" in p.stdout and b"\x1b[31m" not in p.stdout, p.stdout)
    p = subprocess.run(f"'{BIN}/bls' -R / 2>/dev/null | head -n 1", shell=True, capture_output=True, timeout=10)
    check("ls stops when its reader does", p.stdout == b"/:\n" and p.returncode == 0, p.stdout)

for t in remove, root, across, full, copy, listing:
    with tempfile.TemporaryDirectory() as d:
        if t is across:
            with tempfile.TemporaryDirectory(dir="/dev/shm") as far:
                t(d, far)
        else:
            t(d)
sys.exit(1 if failed else 0)
