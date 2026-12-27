# Contributing

New tools, missing options, bug reports and better docs are all welcome. You do not need to know Blood
already: most tools here are short, and `tools/btac/main.blood` is a complete one in about 40 lines.

## Set up

You need Linux, or Windows with [WSL](https://learn.microsoft.com/windows/wsl/install). Git Bash on Windows
also works for every tool that does not need Linux.

```sh
sudo apt install clang lld python3     # Clang 16 or newer
curl -fsSLO https://github.com/anomalyco/blood/raw/HEAD/tools/install/install.sh
sh install.sh --version 0.0.25
git clone https://github.com/YOU/blood-bank && cd blood-bank      # your fork
./build.sh btac && printf 'a\nb\n' | bin/btac
```

## Add a tool

1. Pick one from the [new tool issues](https://github.com/arxhr007/blood-bank/labels/new%20tool), or open
   one, and comment that you are on it.
2. Run `./new.sh NAME "What it does"`. Names are the usual name with a `b` in front.
3. Fill in `tools/NAME/tool.json`:

   | Key | Meaning |
   |---|---|
   | `about` | What it does, in one short phrase |
   | `group` | `files`, `text`, `data` or `system` |
   | `like` | The commands it is like |
   | `alias` | The old name it takes over with `blood-bank on`. Only for tools whose tests show that they act like the original |
   | `ask_first` | The same, but only when someone asks for it by name. For tools that change files or have not been compared |
   | `systems` | `["linux", "windows"]`, or `["linux"]` |

4. Write the tool in `main.blood`. `blood guide` explains the language, and `kit/` has what most tools need:
   reading files or standard input, reporting problems, exit codes.
5. Add tests. If the original exists, add lines to `cases()` in `tests/compare.py`: that is the best test there is.
   Put unit tests in a file ending in `_tests.blood`.
6. Run the checks below and open a pull request.

You do not have to cover every option of the original. Cover the ones people use, and refuse the others
with an error rather than ignoring them.

## Check your work

```sh
./build.sh NAME              # check, lint, unit tests, then build NAME
python3 tests/compare.py     # needs all tools: run ./build.sh and ./official.sh once first
scripts/test-all.sh          # everything, as GitHub runs it
```

`tests/danger.py` tries things such as `brm -rf /`. It does so in a sandbox and refuses to start without one.
Never try such commands on your own files.

## What a good change looks like

- It does one thing, and the pull request says what and why.
- The output is the same as the original's, or `docs/differences.md` says where it is not.
- Errors go to standard error, name the file, and end in a non-zero exit code. The rest of the files still get done.
- A tool that can delete or overwrite something refuses when in doubt, and has a test that proves it.
- A bug fix comes with a test that failed before.

Coding agents are fine. You are the author, though: read the change, run the tests, and be ready to answer
questions about it.

Anomaly's tools are included as they are. Please send changes to those to
[anomalyco/blood](https://github.com/anomalyco/blood).

By contributing you agree that your work is under the [MIT licence](LICENSE).

## For maintainers: releasing

1. Set `VERSION`, and add a section with the same number to `CHANGELOG.md`.
2. Merge, then push a tag: `git tag v0.5.0 && git push origin v0.5.0`.

GitHub builds, tests and publishes the files. The website picks them up within a day.
