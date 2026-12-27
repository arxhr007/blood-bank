#!/usr/bin/env python3
"""Runs each file tool beside the GNU one, each in its own copy of the same random folder, and
compares everything left behind, what was printed, and whether both succeeded.
Usage: tests/filetools.py [BIN_DIR] [SEED] [ROUNDS]"""
import os, random, shutil, stat, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

BIN = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "bin")
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 1
ROUNDS = int(sys.argv[3]) if len(sys.argv) > 3 else 1500
ENV = {**os.environ, "LC_ALL": "C.UTF-8"}
NAMES = ["a", "b", "c", "d", "sp ace", ".dot", "é"]
OLD = 1_600_000_000

def grow(r, d, depth=0):
    """Fills `d` with files, folders and links; times are set so that every copy is identical."""
    for name in r.sample(NAMES, r.randint(1, 5)):
        p = os.path.join(d, name)
        k = r.random()
        if k < 0.5:
            with open(p, "wb") as f:
                f.write(r.randbytes(r.choice([0, 1, 10, 5000])))
            os.chmod(p, r.choice([0o644, 0o600, 0o755, 0o444]))
        elif k < 0.8 and depth < 3:
            os.mkdir(p)
            grow(r, p, depth + 1)
            os.chmod(p, r.choice([0o755, 0o700, 0o750]))
        elif k < 0.95:
            os.symlink(r.choice(NAMES + ["../a", "missing", ".", "../b/c"]), p)
        else:
            os.mkfifo(p)

def settle(d, r):
    """Gives everything a fixed time, deepest first."""
    for root, dirs, files in sorted(os.walk(d, topdown=False)):
        for n in sorted(dirs + files) :
            t = OLD + r.randrange(10**8)
            os.utime(os.path.join(root, n), (t, t), follow_symlinks=False)
    os.utime(d, (OLD, OLD))

def snapshot(d, times):
    out = {}
    for root, dirs, files in os.walk(d):
        for n in dirs + files:
            p = os.path.join(root, n)
            s = os.lstat(p)
            what = os.readlink(p) if stat.S_ISLNK(s.st_mode) else open(p, "rb").read() if stat.S_ISREG(s.st_mode) else None
            # Anything the command itself stamped with the present is only "new".
            t = s.st_mtime_ns if s.st_mtime < OLD + 10**8 else "new"
            links = s.st_nlink if stat.S_ISREG(s.st_mode) else 0
            out[os.path.relpath(p, d)] = (oct(s.st_mode), what, t if times else None, links)
    return out

def path(r):
    p = "/".join(r.choice(NAMES) for _ in range(r.choice([1, 1, 1, 2, 2, 3])))
    return p + r.choice([""] * 12 + ["/", "/.", "/.."]) if r.random() < 0.9 else r.choice([".", "new", "new/x", "./a", "b/../a"])

def command(r):
    some = lambda *o: [x for x in o if r.random() < 0.25]
    n = r.choice([1, 1, 1, 2, 3])
    kind = r.choice(["cp"] * 4 + ["mv"] * 4 + ["rm"] * 2 + ["mkdir", "ln", "ln", "touch", "ls", "ls", "stat", "realpath", "realpath"])
    if kind == "cp":
        return ["cp"] + r.choice([[], ["-r"], ["-r"], ["-a"], ["-p"]]) + some("-n", "-f", "-u", "-T", "-v") + [path(r) for _ in range(n + 1)]
    if kind == "mv":
        return ["mv"] + some("-n", "-f", "-u", "-T", "-v") + [path(r) for _ in range(n + 1)]
    if kind == "rm":
        return ["rm"] + r.choice([[], ["-r"], ["-rf"], ["-f"], ["-d"], ["-v"]]) + [path(r) for _ in range(n)]
    if kind == "mkdir":
        return ["mkdir"] + some("-p", "-v") + r.choice([[], ["-m", "700"], ["-m", "777"]]) + [path(r) for _ in range(n)]
    if kind == "ln":
        return ["ln"] + some("-f", "-n", "-T", "-v") + r.choice([[], ["-s"], ["-s"], ["-sr"]]) + [path(r) for _ in range(n + 1)]
    if kind == "touch":
        return ["touch"] + some("-c", "-a", "-m") + r.choice([[], ["-d", "2020-02-29 12:34:56"], ["-d", "@1600000000.5"], ["-d", "2020-01-01T00:00:00Z"], ["-r", path(r)]]) + [path(r) for _ in range(n)]
    if kind == "ls":
        return ["ls"] + some("-a", "-A", "-l", "-h", "-1", "-d", "-F", "-R", "-r", "-S", "-t", "-X", "-p", "-n", "-g", "-o", "-G", "--group-directories-first") + [path(r) for _ in range(n - 1)]
    if kind == "stat":
        return ["stat"] + r.choice([[], ["-L"], ["-c", "%n|%s|%F|%a|%A|%f|%h|%b|%o|%Y|%U|%G|%-8s|%08s|%12a|%%"], ["--printf", "%s\\t%a\\n"]]) + [path(r) for _ in range(n)]
    return ["realpath"] + r.choice([[], ["-e"], ["-m"], ["--relative-to", "a"], ["-m", "--relative-to", "b/c"]]) + [path(r) for _ in range(n)]

def skip(cmd):
    """Places where the tools here differ on purpose; the README lists them."""
    paths = [a for a in cmd[1:] if not a.startswith("-")]
    if cmd[0] == "ls" and ({"-a", "-A"} <= set(cmd) or len({"-S", "-t", "-X"} & set(cmd)) > 1 or {"-F", "-p"} <= set(cmd)) or {"-n", "-f"} <= set(cmd):
        return True
    return cmd[0] in ("mv", "rm") and any(p.endswith("/") for p in paths)

def one(i):
    r = random.Random(SEED * 1_000_003 + i)
    cmd = command(r)
    results = []
    with tempfile.TemporaryDirectory(dir="/dev/shm") as base:
        # Both run under the same path, one after the other, so printed paths match.
        # Links may point one level up, so that level is fresh for each run too.
        first, top, work = f"{base}/first", f"{base}/w", f"{base}/w/in"
        os.makedirs(first)
        grow(r, first)
        settle(first, r)
        for who in ("gnu", "ours"):
            os.mkdir(top)
            subprocess.run(["cp", "-a", first, work], check=True)
            args = cmd if who == "gnu" else [f"{BIN}/b{cmd[0]}"] + cmd[1:]
            try:
                p = subprocess.run(args, cwd=work, stdin=subprocess.DEVNULL, capture_output=True, env=ENV, timeout=1.5)
                out = p.stdout.replace(b"bmkdir:", b"mkdir:")
                if cmd[0] == "stat" and "-c" not in cmd and "--printf" not in cmd:
                    # Inodes and change times differ between the two copies.
                    out = b"\n".join(l for l in out.split(b"\n") if not l.startswith((b"Device", b"Change", b" Birth", b"Access: 2")))
                if cmd[0] == "cp" and p.returncode:
                    out = b""  # GNU names a copy before trying it, these tools after it worked.
                results.append((p.returncode == 0, out, snapshot(top, cmd[0] != "ls"), p.stderr))
            except subprocess.TimeoutExpired:
                results.append(("timeout", b"", {}, b""))
            subprocess.run(["chmod", "-R", "u+rwx", top], stderr=subprocess.DEVNULL)
            shutil.rmtree(top, ignore_errors=True)
    return cmd, results

def main():
    total, bad = {}, {}
    with ThreadPoolExecutor(8) as pool:
        for cmd, (gnu, ours) in pool.map(one, range(ROUNDS)):
            if skip(cmd):
                continue
            total[cmd[0]] = total.get(cmd[0], 0) + 1
            if cmd[0] == "ln" and b"File exists" in ours[3] and gnu[0] is True and any(v[1] == n.rsplit("/", 1)[-1] for n, v in gnu[2].items() if v[0].startswith("0o12")):
                continue  # GNU puts a link to itself where the file was, and the file is gone.
            if b"into itself" in ours[3] and gnu[0] is False:
                continue  # GNU copies part of it before failing; these tools refuse first.
            if gnu[:3] != ours[:3]:
                bad.setdefault(cmd[0], []).append((cmd, gnu, ours))
    for tool in sorted(total):
        wrong = bad.get(tool, [])
        print(f"b{tool:9} {total[tool] - len(wrong)}/{total[tool]}")
        for cmd, gnu, ours in wrong[:int(os.environ.get("SHOW", 4))]:
            print("  ", cmd)
            for label, g, o in ("ok", gnu[0], ours[0]), ("printed", gnu[1], ours[1]):
                if g != o:
                    print(f"      {label}: gnu {g!r:.300}\n      {' ' * len(label)}  our {o!r:.300}")
            keys = [k for k in sorted(set(gnu[2]) | set(ours[2])) if gnu[2].get(k) != ours[2].get(k)]
            for k in keys[:3]:
                print(f"      {k}: gnu {gnu[2].get(k)!r:.110}\n      {' ' * len(k)}  our {ours[2].get(k)!r:.110}")
            print(f"      messages: gnu {gnu[3]!r:.160}\n                our {ours[3]!r:.160}")
    sys.exit(1 if bad else 0)

main()
