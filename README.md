# Executor for Omnis Studio

**Let an AI write Omnis code that runs INSIDE your live Omnis — from Studio 4.2 to 10.22. With a human in between.**

- **Change, start and measure in one small run:** no export, no import, no restart of the project.
- **Scripts see what only a running Omnis knows:** open instances, values at run time. They can change an open window without touching its class.
- **Scripts can drive an open window** — yours or the Executor's: set its variables, select in its lists, call its methods, and check the result. A test without clicks and without screenshots.
- **Scripts can reach the operating system:** AppleScript and the shell on macOS, programs on Windows.
- **Every run is backed up, measured and logged:** what the script declared, what really changed, and whether the two agree.
- **AI support down to Studio 4.2:** a build of the same Executor for Studio 4.2 to 8, for the libraries nobody else helps with.
- **Your own workbench:** the Snippets menu holds your scripts and tools, sorted into submenus.
- **An open library, MIT licence:** a one-person project — adapt it to your needs, also later.

The Executor is an interface between an AI (or another developer) and your Omnis libraries. It fixes one method signature and a closed set of variables. A script written against that surface is plain text: it carries no library, no classes and no version assumptions. You paste it into the console, drop its file onto it, or load it from the Snippets menu; read it, and run it. The Executor backs up what the script declares it will change, runs it, measures what really changed, and writes one log row that says whether the two agree.

Unlike an import of files, a script runs inside Omnis: it looks at what is there, builds on it, starts it, and every run is measured.

Version `1.1.0` · 2026-12-02 · MIT License (code) · CC BY 4.0 (texts) · Donate-ware

**▶ Demo video (10 minutes, English voice-over): https://odysee.com/@uso-ft:8/omnis-executor:d**

The video hands the AI three files; it was made before the blades shipped. What an AI should get in full is listed in step 1 of [How you work with it](#how-you-work-with-it).

---

## Caution — read this first

- The Executor **changes classes** of the libraries it is pointed at: methods, variables, objects and properties. **Read every script before you run it.**
- A script can also reach the operating system — files, programs, AppleScript. **No vault backs that up.**
- Before a run, the classes a script declares are copied into a vault. Restore from there.
- Point it at copies of your libraries, or keep them under version control (for example a JSON export in Git): a vault holds one backup per class, the state before the last run that changed it — not a history. No warranty: see `LICENSE`.
- **Do not kill the stack while stepping through a run** (option Step): end it with Continue. A killed run never reaches its commit: no manifest, no verdict, and the class it may already have changed is not saved. Its vault backup stays on hold until the next run, which finishes it the safe way by bringing back the older copy — so the vault then does not hold the state from just before the killed run.
- The Executor adds a line `EXEC-BUILD=…` to `$userinfo` of every library a run changes. Other content of `$userinfo` is kept.
- **`execRuns/` and the execution log hold your own code:** every script and its protocol. A protocol you attach to a bug report or paste into a conversation shares that code.
- Some functions call IDE libraries (marked `@IDE` in the code) or Omnis core tool methods via `$dotoolmethod` (marked `@CORE`); some add methods to instances at runtime (`@SELF`). Future Omnis versions may change their behaviour.

---

## Donate-ware

The Executor is free. The licenses grant every right, with or without a donation. If it saves you time or work, please consider supporting its development:

**https://donate.stripe.com/28EaEXg2E8SN1RR2RfeUU00**

Contact: uso-ft@sonnabend.ch · Project page: https://github.com/uso-ft/omnis-executor

---

## Requirements

- Omnis Studio 10.22 (tested: Build 31896 on macOS, Build 32066 on Windows, 64 bit).
- macOS (tested: 10.14.6 Mojave) or Windows (tested: Windows 10 Enterprise). Other platforms are untested.

**Before Studio 10** (*since 1.1*): the 4.2 build, a second download `Executor-<version>+studio42.zip`. It is the same Executor, built in Omnis Studio 4.2 (the non-Unicode version) and carrying the version with `+studio42`. Omnis is upward compatible: opened in a later Omnis, the library is converted. Tested on macOS in 4.2, and converted in 4.3.2 (non-Unicode and Unicode), 5.1.1 and 8.1.7.2; Windows is not tested. What is different before Studio 10 is in `MANUAL.md`, section 14, and in `readme42.txt` in the zip, which is also the first row of its log.

## Installation

1. Unpack `Executor-<version>.zip` into a folder of its own. It holds `Executor.lbs` and the folder `execSnippets/` with the run tour, the examples and the tools (below), directly, without a folder around them. **Keep the file name** `Executor.lbs`: scripts address the library as `Executor.`
2. Open it in Omnis. It stops at once with a message and a Breakpoint: this is the **start guard**. Open `Startup_Task.$construct`, read the CAUTION block, and comment out the four guard lines at the top.
3. Close and open the library again. On this first start the console shows itself, with factory settings, in the Script view, with the **run tour** in the editor. Later it stays in the background until you open it: menu **Executor → Console**.

Beside the library, the Executor and its scripts create:

| Item | Made by | Holds |
|---|---|---|
| `execScratch.lbs` | the console, whenever it opens | a scratch library for trying things out |
| `execSnippets/` | the console | the scripts you keep and run again (snippets) |
| `execInput/<script>/` | the script that reads it, on its first run | what that script reads: you lay the files in, the script never changes them |
| `execExports/` | scripts that write files (example 1, `lbsexport`, `runzip`, `jsonfix`) | what scripts write |
| `execRuns/` | every run | the archive: one folder per run with `script.txt` and `protocol.txt` (never cleaned) |
| `execBackups/` | the backup before a run | the vaults, one library per source library: `execBackup_<Library>.lbs` |
| `execRelease/` | `release_template` (a tool) | the release output |

Two tools write beside the original library they work on, not beside the Executor: `lbsconvexport` into `upgraded/`, `slice` into `slices/`.

## How you work with it

The Executor is one half of a round trip. The AI writes, you read and decide, the Executor runs and reports, and the report goes back to the AI. It never runs anything by itself: a human decides at every step, not an agent acting on its own.

1. **Give the AI what it needs.** `CONTRACT.md` at the start of every conversation; `OMNIS_LORE.md` and `OMNIS_IDIOMS.md` when its scripts write Omnis notation (the lore holds measured Omnis behaviour the help does not warn about); the **Omnis help** of YOUR version (see below); a **JSON export** of the library it is to work on, so it knows the real class and method names and the line numbers; and, if it can run code, the folder `blades/` as a zip. The tool `lbsexport` makes the export from the console and zips it (from 8.1.7 to 10: `lbsexport_b10`). A library of an Omnis before 8.1.7, which has no JSON export: `lbsconvexport` in Studio 10.22, or `lbsconvexport_b10` in 8.1.7, copies the library file, opens the COPY converted and exports it; the library itself is not touched. Compare a tree only with a tree from the same Omnis: 8.1.7 and 10.22 write the same library differently.
2. **Say what you want.** The AI writes a script: a header that declares what it will change, the code, its own read-back checks, and jump links to the places it touches.
3. **Read it, then run it.** Paste it into the console, set the target if the script is generic, press **Execute**. The danger scan warns before the first line runs; the backup is taken before it, too.
4. **Hand the result back.** With **Copy Result to Clipboard** on (the factory setting), the result is already on the clipboard when the run ends: paste it into the conversation. The AI reads its own checks and the verdict, and writes the next step or the fix.
5. **Export again after a larger change**, and give the AI the new export, so that names and line numbers still fit. `runzip` zips the folder of the last run, for a run the AI should see in full.

**The Omnis help** is the AI's best source for commands, functions and notation. Give the AI the help of your installation as `omnis_help_<version>.zip`, the version as the title of its `index.htm` names it (`Omnis Studio 10.22 Documentation` -> `omnis_help_10.22.zip`). The tool `helpbundle` makes that zip in the Omnis whose help is wanted (before Studio 10: `helpbundle_b10`, macOS). By hand, zip the folder `omnis`: on macOS `Omnis Studio <version>.app/Contents/MacOS/idehelp/omnis`, on Windows `C:\Program Files\Omnis Software\OS <version>\idehelp\omnis` (for Omnis 10.22: `OS 10.22 31896`); in Studio 4.2 on macOS it is `Contents/MacOS/help/omnis`, in 4.3.2 `Contents/MacOS/idehelp/omnis` again. (The folder `jsidehelp` beside it is the subset for code that runs in the JavaScript client.) Every user zips his own licensed copy. No text of the Omnis help is shipped with the Executor; the blades (below) carry lists of names built from the help of Omnis 10.22, and build them anew from yours.

**The blades — checks before step 3.** In development every script went through a set of checks before it was run, and they ship with 1.0 in the folder `blades/`: Python programs (Python 3, no packages) that read a script as text and test it against the Omnis help and the JSON export — commands, functions, constants and notation known, variables in the closed set, literals closed, blocks balanced, header, run stamp and jump links well-formed. An AI that can run code runs them before it delivers; otherwise you run them: `python3 check_all.py --export <export> <script.txt>`. They come with name lists from the help of Omnis 10.22 and rebuild them from the help of your own version; with `--studio <version>` they check a script against an older Omnis (profiles for 4.2, 4.3.2, 5.1.1, 6.1.2, 8.1.7 and 11.0 in `blades/profiles/`). `convert_script_b10.py` turns a script written for Studio 10 into one for before Studio 10 and checks it under every older profile. How to run and read them: `blades/BLADES.md`. A clean result is a floor, not a verdict: the danger scan, the backup, the verdict and your own reading still decide.

**The Executor was built this way itself.** Apart from the layout of the console and the object class `Tool`, its code came from scripts written by an AI: each one read by the developer before it ran, then run in the Executor, backed up and measured. The developer decided, tested and corrected.

## The run tour, the examples and the tools

A new installation explains itself. Its log holds five rows, none of them run yet:

- **The run tour**, in English and in German; the English one stands in the editor when the console first opens. It changes nothing. Switch to the **Jump** view and double-click the stations 01 to 34, one after the other: each opens the method editor at the line it is about, and its note stands in the Jump view. Press **Execute** on the tour, and it runs the very road it describes.
- **Three examples** (English), meant to be run in order, all on one window in the scratch library. Example 1 builds a real tool: a window that lists the Omnis libraries of a folder and makes their JSON export — the very material an AI works from. Example 2 changes the open window, and only the window, not its class: something to play with, and a look at itself. A button makes the changes permanent — outside a run, so without backup and verdict. Example 3 removes the class, and measures first: it counts what the Permanent button wrote into the class outside any run, closes every open window of the class and removes it. The backup of this run keeps the class as it was, Permanent included — the Vaults window brings it back.

The log of the 4.2 build holds three rows: its read me, and the run tour in English and in German, with stations that point at the lines of that build.

The same scripts, and the tools, lie in `execSnippets/` and are loaded from the menu **Snippets**: submenus **Tour**, **Examples** and **Tools** (the folders `10 +Tour`, `20 +Examples`, `30 +Tools`; the zip of the 4.2 build carries the scripts for before Studio 10 in the same three folders). In the repository they lie in `scripts/`:

| Folder | Holds |
|---|---|
| `scripts/tour/` | the run tour, English and German |
| `scripts/examples/` | the three examples |
| `scripts/tools/` | scripts for your own libraries |
| `scripts/before10/tour/`, `examples/`, `tools/` | the same for an Omnis before Studio 10, with `;` comments and the suffix `_b10` |

Each script says in its own comment block what it does. Its header line `STUDIO` names the lowest Omnis it runs in; without that line it is 10.22. The console asks before it runs a script in a lower Omnis.

### The tools

- **`lbsexport`** — the JSON export of an open library, the material an AI works from, zipped with one folder at the top and shown in the Finder or Explorer. Writes to `execExports/lbsexport/`.
- **`lbsconvexport`** — the JSON export of a library from an Omnis before 8.1.7, which has no JSON export: it copies the library file, opens the COPY converted and exports it. The library itself is not touched. Writes into `upgraded/` beside the original library.
- **`runzip`** — zips the folder of the last run (script, protocol, run files), for a run the AI should see in full.
- **`helpbundle`** — zips the help of the Omnis it runs in as `omnis_help_<version>.zip`: the AI's source for commands, functions and notation.
- **`slice`** — a new library with chosen classes or folders of an open one, for a very large library: a part small enough to hand to the AI or to test on. Writes into `slices/` beside the library.
- **`scratchclear`** — empties `execScratch`, the playground of the examples and of probes: every class but the system classes and folders. It asks first; the vault is left alone.
- **`jsonfix`** — finds the method lines that no longer compile and so fail the JSON export, and names where they are; on request it comments them out, in a copy.
- **`release_template`**, **`release_templatetest_setup`** — shows how the whole release handling could be done with an AI and one script: a release copy of your own library, built by a script the way the Executor's own release is built, and a demo library to try it on. Adapt it for your own use.

Each has a twin with the suffix `_b10` for an Omnis before Studio 10, where the table below has one.

### Where they run

| Script | Lowest Omnis | Tested in | Known gaps |
|---|---|---|---|
| `run_tour_en`, `run_tour_de` | 10.22 | 10.22 macOS | |
| `run_tour_en_b10`, `run_tour_de_b10` | 4.2 | 4.2, 5.1.1, 8.1.7 macOS (4.2 build) | its stations point at the 4.2 build |
| `example1_en` … `example3_en` | 10.22 | 10.22 macOS | |
| `example1_en_b10` … `example3_en_b10` | 8.1.7 | 8.1.7 macOS (4.2 build) | |
| `lbsexport` | 10.22 | 10.22 macOS and Windows | one error row 25216 when the library's startup task is not running; the export is whole |
| `lbsexport_b10` | 8.1.7 | 8.1.7 macOS | Windows not tested |
| `lbsconvexport` | 10.22 | 10.22 macOS and Windows | |
| `lbsconvexport_b10` | 8.1.7 | 8.1.7 macOS | Windows not tested |
| `runzip` | 10.22 | 10.22 macOS and Windows | |
| `runzip_b10` | 4.2 | 4.2, 4.3.2, 5.1.1, 8.1.7 macOS | macOS only |
| `helpbundle` | 10.22 | 10.22 macOS and Windows | |
| `helpbundle_b10` | 4.2 | 4.2, 4.3.2, 5.1.1, 8.1.7 macOS | macOS only |
| `slice` | 10.22 | 10.22 macOS and Windows | a system class named: not tested |
| `slice_b10` | 4.2 | 4.2 macOS | a superclass set in 4.2: not tested |
| `scratchclear` | 10.22 | not yet run | the verdict reads `conflict` (the removed classes cannot be named in the header), and no backup is made of them |
| `scratchclear_b10` | 4.2 | 4.3.2 macOS | as `scratchclear`; the manifest may name the whole scratch library as gone |
| `jsonfix` | 10.22 | 10.22 macOS | copying the file of an open library: tested on macOS only |
| `release_template`, `release_templatetest_setup` | 10.22 | 10.22 macOS | as `jsonfix` |

## A first run

1. Menu **Executor → Console**.
2. Paste a script into the editor. Set the target (a library, class or object) if the script is generic; a specific script names its own target.
3. Read it. Then **Execute**.
4. Read the result and the new log row: verdict, errors, backups.

A script needs nothing but Omnis code: no header, no declaration, no setup. Paste a method body, press Execute, and it runs through without a question — the only dialog is the danger warning, and only when **Warn on danger** is on. At the end, one message shows the result. We still recommend the header: the backup takes the classes it names even where the code does not name them, and the verdict compares it with what really changed. An AI that has `CONTRACT.md` writes it anyway.

## What happens in a run

The script is written into the method `Executor.$execute` **line by line**, so a line Omnis refuses is reported by number instead of silently missing. A **danger scan** reads it: stage A finds a class chosen at runtime that is removed or overwritten, stage B a named class that is removed, or a class chosen at runtime that is changed otherwise. With **Warn on danger** on (the factory setting), stage A opens a dialog that can cancel the run, and stage B does too when **Backup before run** is off — a seatbelt against accidents, not a lock against intent. Open design editors of the classes involved are closed, and with **Backup before run** on (the factory setting), every class the script names, every class its header declares and the target class are **backed up** into the vault.

The script then runs in a **fresh instance** of an empty object class. Afterwards the changed classes are saved, and a snapshot of every class of every open library is compared with the one taken before: the **manifest** of what really changed. The header is compared with the manifest, and the run gets its **verdict**:

| Verdict | Meaning |
|---|---|
| `ok` | everything declared was seen, nothing else changed |
| `unproven` | nothing else changed, but a declared change was not seen |
| `extra` | a change the header did not declare |
| `conflict` | a change, although the header said `nothing` |
| `open` | the script has no header, so there is nothing to judge |

Last, the build number of each changed library is raised by one and kept as `EXEC-BUILD=` in its `$userinfo`, the backups are committed against the manifest (a class that did not change keeps its previous backup), `script.txt` and `protocol.txt` are written into the run folder, and a log row is sealed. The details are in `CONTRACT.md`; the run tour shows each step in the code.

## What a script can reach

Omnis writes Omnis. Omnis can look at itself and change itself while it runs. Through the notation, a script reads and writes the classes of any open library — the Executor's own included — the way the Omnis IDE does: it adds, renames and deletes classes, writes methods and their text, declares variables, adds objects and sets their properties. It reaches running instances as well: which windows are open, where the user has moved them, what their fields hold — and it can set those values too: assign instance and class variables, select lines in a window's lists, call its methods and redraw it, so that a script drives an open window the way a user would and checks the result. So a script can look at the current state first and build on what it finds, rather than on what it assumes. In most mainstream languages a code generator works on source files and does not see the running program; Omnis, like Smalltalk or Lisp, keeps classes and their instances in one tree a script can walk.

Beyond Omnis, a script reaches the operating system with the full power Omnis has there: files and folders, AppleScript and the shell on macOS, programs on Windows — it can zip, copy, delete, start programs and read what they return. No vault backs any of that up; the danger scan does not look at it. Read such lines with the same care as a shell script.

Where it stops: properties Omnis only lets you read, things the notation does not expose, and method text that does not compile (the Executor reports such a line by number). Some roads exist only through IDE libraries or `$dotoolmethod`; the Executor marks the places where it takes them. `OMNIS_LORE.md` records what was measured, including the surprises.

## Writing scripts

The rules are in **`CONTRACT.md`**. In short:

- A script uses **only** the fixed variable set of `Executor.$execute` (two parameters, `targetRef` and `sourceRef`, and 45 locals). More names go into the row `vars`.
- A script is either **specific** (it sets its own target in its first lines) or **generic** (it works on whatever the target field names).
- A script opens with a **header** that declares what it creates, modifies and removes, as `Lib.Class`. The verdict is measured against it. Its line `# RUNS-IN: EXECUTOR 1.0` names the Executor version the script was written for; the console checks it softly (`MANUAL.md`, section 6). An optional line `# STUDIO: <version>` names the lowest Omnis it runs in (*since 1.1*). Before Studio 10 a comment starts with `;`: `; STUDIO: 4.2`.
- A script writes its protocol, including its own read-back checks, into `result` and ends with `Quit method result`.
- A script reads its input files from `execInput/<script>/` beside the library and never changes them. Of the Executor's tool methods it uses only the public one, `tools.$collectObjects`.
- A script may lay its own files into its run folder, beside `script.txt` and `protocol.txt`, through the object `env`; it names each file in its result.
- A script may end with a block of **jump links** (`## ===== JUMP LINKS 1.0 =====`, the version after the fixed start of the marker). A double-click in the Jump view opens the method at the line, the variable or the object named there. A jump line can also carry a small text payload after `#>`, which is copied to the clipboard on the double-click: this is how line-level changes are delivered for pasting by hand. A line `# Copy ## label #> text` carries a payload and no target: the double-click copies the text and jumps nowhere. Since 1.1 a text after `#?` only explains: it is shown and never copied, and a line `# Info ## label #? text` carries such a text and no target. Shift-double-click on a jump line selects that line in the script.

## Restoring

Window **Vaults** (menu Executor) lists the backups and restores a class from them. A vault holds one backup per class: the state before the last run that changed it.

## The console

What each part does, button by button, is in **`MANUAL.md`**.

- Three views: **Script**, **Split**, **Jump**.
- Result, trace and error log; the log keeps every run, and a row shows its own values.
- Snippets, find, markers.
- Buttons **Custom 1** and **Custom 2**: empty, for your own code.
- Settings: menu Executor → Settings.

## Known issues

- Tested on macOS 10.14.6 with Omnis Studio 10.22 Build 31896, and on Windows 10 Enterprise with Build 32066. The Executor was built on macOS. The 4.2 build: tested on macOS only (4.2, 4.3.2 non-Unicode and Unicode, 5.1.1, 8.1.7.2).
- The execution log is kept inside the library (class `ExecutorStore`) and grows; every backup of that class copies it.
- The run folders in `execRuns/` are never cleaned.
- **JSON export with the console open:** the console writes each script into `Executor.$execute` and sets that method back to one neutral line when it opens and when it closes. A script line naming a library that has been closed since cannot be assigned again: the JSON export reports it and leaves the class `Executor` out. Close the console before a JSON export from the Studio Browser. `lbsexport` runs in the console and is not affected: the method then holds `lbsexport` itself.
- **The 4.2 build in a Unicode Omnis (4.3 Unicode, 5 to 8):** a file it writes may start with three bytes more (presumably a UTF-8 byte order mark); the Executor of both builds reads such a file right.
- **The first run after Omnis starts can read `conflict`:** when the run itself opens `execScratch` (or another library), the manifest names the whole library as new to the run, and that line is not in the header. The classes the script declared are still reported one by one. From the next run on the library is open, and the verdict reads as usual.
- **Studio 4.3 warns when a method passes 240 lines:** running a script longer than that in the 4.2 build shows a dialog of Omnis (Studio 4.3 raised the limit to 1024; a library with such a method should not go back to 4.2). Click OK and the run goes on; its check box switches the warning off.
- **Omnis Studio 11** reopens at start the libraries that were open at shutdown. If that reopens a copy of the Executor whose start guard is still armed, set `openStartupTaskWhenRestoringOpenLibrary` (or `restoreOpenLibsAtStartup`) to false in the `ide` section of `config.json`.

## Changing the Executor itself

The Executor can change classes that are running while it runs. To change the Executor itself, work on a **copy** of the library under another name.

## Removing the Executor

There is no remove script. Close the console and the library `Executor`, then delete by hand what lies beside it:

- `Executor.lbs`
- `execScratch.lbs`, `execSnippets/`, `execInput/`, `execExports/`, `execRuns/`, `execBackups/`, `execRelease/` — those that exist.
- `upgraded/` and `slices/` beside your own libraries, if you ran `lbsconvexport` or `slice`.

`execBackups/` holds the vaults, the only backups of the runs: keep it as long as you may want to restore a class. The lines `EXEC-BUILD=…` stay in `$userinfo` of the libraries a run changed.

## Ideas, not promises

The Executor could run further on its own: scripts handed over through a folder instead of the clipboard, read-only scripts run without a click, tests of the windows run by script. Nothing of it is planned for a date.

## Feedback

Criticism, suggestions and bug reports are welcome: by mail to uso-ft@sonnabend.ch, or as an issue on the project page. A bug report helps most with:

- the protocol of the run (it is on the clipboard after the run) and the script;
- your Omnis Studio version, with its build;
- your platform: operating system and its version.

The protocol holds your code (see Caution).

## License

Copyright (c) 2026 Udo Sonnabend (USO-FT).

- **Code** — `Executor.lbs` and its 4.2 build, its JSON export, the scripts in `scripts/` and `execSnippets/` (run tour, examples, tools, and those for before Studio 10), and the blades, builders and `convert_script_b10.py` in `blades/`: MIT License. See `LICENSE` (the same text as `Startup_Task._License`).
- **Texts** — this README, `MANUAL.md`, `CONTRACT.md`, `OMNIS_LORE.md`, `OMNIS_IDIOMS.md` and `blades/BLADES.md`: CC BY 4.0. See `LICENSE-docs`. You may share and adapt them, also commercially, if you name the author, link the source and the license, and say what you changed.
- **Code examples in the texts** may also be used under the MIT License, so you can copy them into your methods without an attribution in your code.

The changelog is in `CHANGELOG.md` (the same text as `Startup_Task._Changelog`).
