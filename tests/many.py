"""Runs the small tools and compares what they print with what `tests/many.json` expects.

The expected output was made by a separate Python version of each tool."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

BIN = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "bin")
failed = []
cases = json.load(open(os.path.join(os.path.dirname(__file__), "many.json"), encoding="utf8"))

def tree(root):
    """The folder the file tools are run in."""
    for path, data in (("a.txt", b"one\r\ntwo\r\n"), ("b.TXT", b"x" * 3000), ("sub/c.md", b"# hi\n"), ("sub/deep/d", b""),
                       ("with space.log", b"\x00\x01"), ("copy/a.txt", b"one\r\ntwo\r\n")):
        full = os.path.join(root, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "wb") as f:
            f.write(data)
        os.utime(full, (1_600_000_000 + len(path), 1_600_000_000 + len(path)))
    os.mkdir(os.path.join(root, "hollow"))
    os.chmod(os.path.join(root, "sub/c.md"), 0o755)
    os.chmod(os.path.join(root, "b.TXT"), 0o666)
    os.symlink("nowhere", os.path.join(root, "dangling"))


here = tempfile.mkdtemp()
tree(here)
for c in cases:
    try:
        p = subprocess.run([f"{BIN}/{c['tool']}", *c["args"]], input=c["stdin"].encode(), capture_output=True, timeout=10,
                           cwd=here, env={**os.environ, "TZ": "UTC"})
        got = (p.returncode, p.stdout.decode(errors="replace"), p.stderr.decode(errors="replace"))
    except (subprocess.TimeoutExpired, OSError) as e:
        got = (None, "", str(e))
    fits = re.fullmatch(c["match"], got[1]) if "match" in c else got[1] == c["want"]
    if got[0] != c["code"] or not fits:
        failed.append(c["tool"])
        print(f"FAIL {c['tool']} {c['args']}\n  got  {got[0]} {got[1][:300]!r} {got[2][:200]!r}\n  want {c['code']} {c.get('match', c.get('want'))[:300]!r}")
shutil.rmtree(here)
print(f"{len(cases)} cases, {len({c['tool'] for c in cases})} tools, {len(failed)} failed")
sys.exit(1 if failed else 0)
