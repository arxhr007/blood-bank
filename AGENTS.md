# Notes for coding agents

This is a Blood workspace: `workspace.blood` lists the packages. Read `CONTRIBUTING.md` for the steps to add
a tool. This file holds what is not obvious from the code.

## Commands

```sh
./new.sh NAME "What it does"     # start a tool; never copy a folder by hand
./build.sh NAME                  # check, lint, unit tests, build into bin/NAME
python3 scripts/catalog.py       # after editing any tool.json: checks it and rewrites the table in README.md
python3 tests/compare.py         # beside the originals; SEED as second argument
scripts/test-all.sh              # everything; needs ./build.sh and ./official.sh first
blood guide                      # syntax; `blood guide std` for the library, `blood guide list` for topics
```

## Layout

- `tools/NAME/`: one tool. `main.blood`, `package.blood`, `tool.json`, and `*_tests.blood` for unit tests.
- `kit/`: input, error reports, exit codes, counts. `files/`: Linux file metadata and the copy engine.
- `official.txt`, `official.json`: Anomaly's own tools. They are included unchanged, so do not rewrite them.
- `scripts/share/`: the `blood-bank` command, once for sh and once for PowerShell. Change both.

## Rules

- **Never run a destructive test outside `tests/danger.py`.** No `brm -rf /`, no `bmv` or `bcp` on real folders.
  Use a folder from `mktemp -d`.
- Do not write in the README that something matches the original unless a test compares it.
- Do not add `alias` to a `tool.json` unless tests show that the tool acts like the original. Tools that
  delete or overwrite files use `ask_first`.
- Refuse an option that is not supported. Do not accept and ignore it.
- Do not edit the table between the `tools` markers in `README.md` by hand.
- Say in the pull request which tests you ran. Leave out any that you did not.

## Blood 0.0.25, learned the hard way

- `blood build` refuses to run twice at once in one workspace. Build tools one after another.
- Every service used must be in `needs {}` all the way up to `main`, and its capability in `caps` in
  `package.blood`. The error message names the missing one. `std.sys.Signals` counts as `.Process`.
- `copy` and `clone` are reserved as method names.
- A struct with `priv` fields needs a constructor to be made in another package.
- `Char` is a `u32`, and `str` is always valid UTF-8. Read file content as bytes.
- `panic` is not available in tests: use `assert`.
- `std.os.Libc` needs `ffi: Ffi {}` in `package.blood`.
- Calls through a C service cost several system calls each. For whole folders use `files.meta_in`.
- Return problems with single files through `kit.report` and carry on with the next one. A closed output
  pipe (`tool | head`) is not an error: `kit.exit` handles it.
