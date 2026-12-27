# blood-bank

Small command-line tools for Windows, written in [Blood](https://blood-lang.org). Each one is a
single `.exe` of about 1 MB with nothing to install alongside it.

| Tool | What it does | Similar to |
|---|---|---|
| [`bhex`](tools/bhex) | Shows a file as hex, or the bytes where two files differ | `xxd` |
| [`bdupes`](tools/bdupes) | Finds duplicate files and can move the extras aside, with undo | `fdupes` |
| [`bwatch`](tools/bwatch) | Runs a command again whenever files change | `watchexec`, `entr` |

## Examples

```powershell
bhex save.dat -l 64                      # first 64 bytes
bhex before.sav --diff after.sav         # only the rows that changed

bdupes D:\Photos                         # list duplicates, change nothing
bdupes D:\Photos --move-to D:\extras     # keep one of each, move the rest
bdupes --undo D:\extras                  # put them all back

bwatch "npm test"                        # one argument runs in the shell
bwatch -e rs,toml -- cargo test --all    # several run directly
```

Every tool has `--help`.

## Good to know

- `bdupes` never deletes. It compares the actual bytes before each move and writes a journal first,
  so an interrupted run can still be undone.
- `bdupes` includes hidden and git-ignored files, and skips `.git`. Hard links to one file are not
  counted as duplicates.
- `bwatch` stops the whole process tree of the previous run, not only the command itself. It ignores
  `.git`, `node_modules`, `target` and similar folders unless you pass `--no-default-ignore`. The
  command gets no keyboard input.
- Blood is early pre-alpha and its Windows support is experimental. Keep backups.

## Build

You need Blood 0.0.25, LLVM (Clang 16 or newer), and Visual Studio Build Tools with the C++ workload.

```powershell
.\build.ps1    # check, lint, test, then build into bin\
```

## Add a tool

Create `tools/<name>/` with a `package.blood`, a `main.blood` and a `*_tests.blood`. The workspace and
`build.ps1` pick it up by folder name.
