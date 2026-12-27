#!/usr/bin/env python3
"""Reads the description of every tool (tools/*/tool.json and official.json).

  scripts/catalog.py            check them and write the tables in README.md
  scripts/catalog.py --check    the same, but fail if README.md is out of date
  scripts/catalog.py --json     print everything as one JSON list, for the website
  scripts/catalog.py --aliases SYSTEM   print "tool old-name on|ask" for the installers
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GROUPS = {"files": "Files and folders", "text": "Text", "data": "Data", "system": "System and programming"}
KEYS = {"about", "group", "like", "alias", "ask_first", "systems"}
# PowerShell has its own commands under these names, and its pipelines rely on them.
POWERSHELL = {"cat", "cp", "diff", "ls", "mv", "ps", "rm", "sleep", "sort", "tee"}

def load(path):
    with open(os.path.join(ROOT, path), encoding="utf8") as f:
        return json.load(f)

def problems(name, t):
    if not re.fullmatch(r"b[a-z0-9-]+", name): yield "names start with b and use small letters, digits and hyphens"
    if set(t) - KEYS: yield f"unknown keys: {', '.join(sorted(set(t) - KEYS))}"
    about = t.get("about")
    if not isinstance(about, str) or not 5 <= len(about) <= 90 or about.endswith("."): yield "about: one phrase of up to 90 characters, without a full stop"
    if re.search(r"[<>|`\n]", str(about)): yield "about: plain text only"
    if t.get("group") not in GROUPS: yield f"group: one of {', '.join(GROUPS)}"
    names = t.get("like"), [t[k] for k in ("alias", "ask_first") if k in t]
    if not all(isinstance(l, list) and all(isinstance(n, str) and re.fullmatch(r"[a-z0-9][a-z0-9-]*", n) for n in l) for l in names):
        yield "like, alias and ask_first: names of commands"
    if "alias" in t and "ask_first" in t: yield "use alias or ask_first, not both"
    if not t.get("systems") or set(t["systems"]) - {"linux", "windows"}: yield 'systems: ["linux"] or ["linux", "windows"]'

def catalog():
    tools, bad, old = [], [], {}
    entries = [(n, "blood-bank") for n in sorted(os.listdir(os.path.join(ROOT, "tools")))]
    official = load("official.json")
    entries += [(n, "anomaly") for n in official]
    for name, maker in entries:
        path = f"tools/{name}/tool.json" if maker == "blood-bank" else "official.json"
        try:
            t = load(path) if maker == "blood-bank" else official[name]
        except (OSError, ValueError) as e:
            bad.append(f"{path}: {e}")
            continue
        bad += [f"{path}: {p}" for p in problems(name, t)]
        name_taken = t.get("alias") or t.get("ask_first")
        if name_taken and old.setdefault(name_taken, name) != name:
            bad.append(f"{path}: {old[name_taken]} already stands in for {name_taken}")
        tools.append({"name": name, "maker": maker, **t})
    if bad:
        sys.exit("\n".join(bad))
    return tools

def table(tools):
    out = []
    for group, title in GROUPS.items():
        out += [f"**{title}**", "", "| Tool | What it does | Like | Windows |", "|---|---|---|---|"]
        for t in sorted((t for t in tools if t["group"] == group), key=lambda t: t["name"]):
            mark = "" if t["maker"] == "blood-bank" else " *"
            like = ", ".join(f"`{n}`" for n in t["like"])
            out.append(f"| `{t['name']}`{mark} | {t['about']} | {like} | {'yes' if 'windows' in t['systems'] else ''} |")
        out.append("")
    ours = sum(t["maker"] == "blood-bank" for t in tools)
    out += [f"{len(tools)} tools: {ours} written here, and {len(tools) - ours} marked * made by",
            "[Anomaly](https://github.com/anomalyco/blood), the authors of Blood, and included unchanged."]
    return "\n".join(out)

def main():
    args = sys.argv[1:]
    tools = catalog()
    if args == ["--json"]:
        json.dump(tools, sys.stdout, indent=1)
        print()
    elif len(args) == 2 and args[0] == "--aliases":
        for t in tools:
            name = t.get("alias") or t.get("ask_first")
            if name and args[1] in t["systems"] and not (args[1] == "windows" and name in POWERSHELL):
                print(t["name"], name, "on" if "alias" in t else "ask")
    elif args in ([], ["--check"]):
        path = os.path.join(ROOT, "README.md")
        with open(path, encoding="utf8") as f:
            text = f.read()
        new = re.sub(r"(<!-- tools -->\n).*?(\n<!-- /tools -->)", lambda m: m[1] + table(tools) + m[2], text, flags=re.S)
        if new != text and args:
            sys.exit("README.md is out of date: run python3 scripts/catalog.py")
        if new != text:
            with open(path, "w", encoding="utf8", newline="\n") as f:
                f.write(new)
        print(f"{len(tools)} tools, all described")
    else:
        sys.exit(__doc__)

main()
