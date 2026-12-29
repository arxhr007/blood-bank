"""Runs the small tools and compares what they print with what `tests/many.json` expects.

The expected output was made by a separate Python version of each tool."""
import json
import os
import subprocess
import sys

BIN = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "bin")
failed = []
cases = json.load(open(os.path.join(os.path.dirname(__file__), "many.json"), encoding="utf8"))
for c in cases:
    try:
        p = subprocess.run([f"{BIN}/{c['tool']}", *c["args"]], input=c["stdin"].encode(), capture_output=True, timeout=10,
                           env={**os.environ, "TZ": "UTC"})
        got = (p.returncode, p.stdout.decode(errors="replace"), p.stderr.decode(errors="replace"))
    except (subprocess.TimeoutExpired, OSError) as e:
        got = (None, "", str(e))
    if got[:2] != (c["code"], c["want"]):
        failed.append(c["tool"])
        print(f"FAIL {c['tool']} {c['args']}\n  got  {got[0]} {got[1][:300]!r} {got[2][:200]!r}\n  want {c['code']} {c['want'][:300]!r}")
print(f"{len(cases)} cases, {len({c['tool'] for c in cases})} tools, {len(failed)} failed")
sys.exit(1 if failed else 0)
