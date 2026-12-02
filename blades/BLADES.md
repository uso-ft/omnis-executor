# BLADES — checks a script passes before it is run

The blades are small Python programs that read an Executor script as text and report what would go wrong in Omnis before anyone presses Execute: an unknown command, function, constant or notation token; a variable outside the closed set of `Executor.$execute`; a literal that never closes; an `If` without its `End If`; a header that does not match the run stamp; a jump line that points at nothing. Every script the Executor shipped with went through them.

They are a floor, not a verdict. A clean result says the text is well-formed against the Omnis help and the library. It does not say that the script does what it should — that is what reading it, the danger scan, the backup and the verdict of the run are for.

Python 3, no packages. Written by an AI, like the rest of the Executor.

---

## Run them

```
python3 check_all.py --export <export> <script.txt>
```

- `<export>` is the **JSON export of the library the script runs against**: the folder holding its class folders (or the folder above it). Without it the library's own methods read as invented and the jump lines are not checked.
- A script for your library needs **your** library's export, not the Executor's. The Executor's public method (`tools.$collectObjects`, CONTRACT §1.2) is known without any export: `executor_api.txt` beside the blades. A script that calls any other Executor method is written against the Executor's internals and passes only with the Executor's export.
- When a script builds on what an earlier script made, export again after that run. Example 2 of the Executor only passes against an export of `execScratch` taken after example 1.
- Run them on the file **as it will be delivered** — not on pieces of it.

Under the name of each file the output names what the vocabulary was built from:

```
vocabulary: Omnis help 10.22 (1904 pages), library exports: none
```

Then one block per blade, and the last line is the verdict: `CLEAN`, or `PROBLEMS FOUND -- do not deliver`.

| Prefix | Meaning |
|---|---|
| `->` | a failure: the script must be changed |
| `..` | a NOTE: read it, it does not fail the script |
| `NOTE` | something a blade did NOT check, and why |

Read the notes, not only the verdict.

---

## What is in the folder

| File | What it is |
|---|---|
| `check_all.py` | the runner: every blade on every file, one verdict |
| `check_*.py` | the fifteen blades, one rule family each; the docstring at the top of each says what it checks and what it cannot see |
| `check_signatures.py` | call sites against parameter counts, over a whole export: `python3 check_signatures.py <export> [script.txt]` (not part of `check_all`) |
| `probe_neg_*.txt` | the negative probes: each holds lines a blade MUST reject |
| `omnis_command_table.txt`, `omnis_constants_table.txt`, `omnis_reserved_table.txt`, `omnis_error_table.txt`, `functions.txt` | name lists from the Omnis help |
| `notation_vocab.json` | the notation tokens of the Omnis help, for `check_notation` |
| `vars_executor_v12_types.txt` | the variables of `Executor.$execute`, name TAB type — the closed set of `CONTRACT.md` §1.2. Do not edit |
| `function_arity.txt` | how many arguments the functions take, from the syntax lines of the help |
| `build_tables.py`, `build_notation_vocab.py` | build the name lists and the vocabulary from YOUR Omnis help |
| `build_profile.py` | builds a profile for another Omnis version: `profiles/<version>/` |
| `profiles/` | one folder per Omnis version: its name lists, its vocabulary, `facts.json`, `selftest.json` |
| `build_commands_functions.py` | lists the commands, functions and constants a library actually uses |
| `convert_script_b10.py` | turns a script written for Studio 10 into a draft for an Omnis before Studio 10 and blades it under every older profile (below) |

A missing data file stops `check_all` before the first blade: a rule that did not run is never reported as passed.

---

## Name lists and your Omnis version

The name lists and the vocabulary beside the blades were built from the help of **Omnis Studio 10.22**. They hold names only — no text of the help. For another version, build a **profile** from the help folder of that installation (where it is: `README.md`, "The Omnis help"):

```
python3 build_profile.py --help-root <help folder>
```

It writes `profiles/<version>/`, named as the help names itself (`8.1.7`), and leaves the 10.22 files alone. A script picks its profile with a header line, or the run does with `--studio`:

```
# STUDIO: 8.1.7
python3 check_all.py --studio 8.1.7 --export <export> <script.txt>
```

`8` finds `8.1.7` when it is the only profile starting so. Before Studio 10 the comment sign is `;`, so the line reads `; STUDIO: 8.1.7` there. No STUDIO line and no `--studio`: 10.22. Since 1.1 the console reads the line too, as the lowest Omnis the script runs in, and asks before it runs in a lower one (`CONTRACT.md` §1.5).

A profile also checks two things the help does not say, from `facts.json`: the **comment sign** (before Studio 10 a `#` line is no comment, `;` is) and the **number of lines** a method takes (Studio 4.2: 240; 4.3 and 5: 1024; from 6 on: 32767 — a longer script does not run). Where neither is known for a version, the run says so and does not check it.

Profiles that come with the blades: `4.2`, `4.3.2`, `5.1.1`, `6.1.2`, `8.1.7`, `11.0`.

### A Studio 10 script for an older Omnis

```
python3 convert_script_b10.py <script.txt> [--export <export>] [--out <folder>]
```

It converts the comments the way the console does when it offers "Script for Studio 10": a leading `#` becomes `;`, the jump marker and the title of a jump line `;;`, an in-line `##` `;;`. Hash variables, `#>` and literals stay. The GENERATOR name gets `_b10`, and a line `; CONVERTED by convert_script_b10.py …` closes the comment block. Then it blades the draft under every profile before Studio 10, lowest first, and writes the lowest version from which every higher one passes into the `; STUDIO:` line. The draft is written as `<name>_b10.txt`; a script that already starts with `;` is only bladed.

A clean draft is a floor, not a verdict. Its own header names what no blade can see before Studio 10: `FileOps.$createdir` takes one argument there; `sys(9)` is `:` (HFS) in 4.2 and 5.1.1, so POSIX paths for the Finder or the shell need a conversion; method text the script writes with `$methodtext.$assign` keeps its `#`; a Unicode Omnis reads text with `$readcharacter`; jump lines into the Executor's own methods point at other line numbers in the 4.2 build.

To rebuild the 10.22 files themselves from your own help, the two builders write beside themselves:

```
python3 build_tables.py         --help-root <help folder>
python3 build_notation_vocab.py --help-root <help folder> [--export <library export> ...]
```

`--export` teaches the vocabulary the methods your own libraries define and call. Without it, a script that calls a method of a library you did not pass fails with `exists in NO source ... or a method of another library`. Pass the libraries your scripts call into; a token known only from library code is then reported as a NOTE, not a failure.

---

## Test the blades themselves

```
python3 check_all.py --selftest [--studio <version>] [--export <an Executor export>]
```

Runs every probe and compares what each blade found with what it must find, blade by blade. A probe that hits less means a rule was lost; one that hits more means a rule changed. Then it runs `check_danger.py --selftest`. Ends in `PASSED` or `n FAILED`.

Run it after changing a blade, and after building a profile — a version may name things differently. In a profile a probe may rightly find more (a constant that version does not have); once read, such a row is written into `profiles/<version>/selftest.json` with its reason, and the selftest prints the reason beside it. Fourteen probes check against the Executor's own methods and need an export of it. It ships with the blades: `selftest_export/Executor/`, the part of one export those probes read and nothing else (`selftest_export/SOURCE.txt` names it). Without `--export` the selftest runs against it, so testing the blades needs no export of your own. `build_selftest_export.py --export <Executor export>` cuts it again; that is only needed when a probe that uses it changes.

---

## For an AI writing scripts

- **With code execution:** unpack the blades, run `check_all.py` on the delivered file against the export the user gave you, and deliver only on `CLEAN`. Say which notes you saw and why they are harmless. A script that fails a blade is changed, not explained.
- **Without code execution:** you cannot run them. Say so in the delivery, so the user runs them before Execute.
- What the blades cannot judge: whether a property belongs on that object, whether the arguments are right, whether the logic holds. That needs reading.

---

Copyright (c) 2026 Udo Sonnabend (USO-FT). This text: CC BY 4.0. The blades and builders: MIT License. Source: https://github.com/uso-ft/omnis-executor
