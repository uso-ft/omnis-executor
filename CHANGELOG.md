# _Changelog - version history of Executor.lbs

Format: keepachangelog.com. Versions: semver.org (MAJOR.MINOR.PATCH, pre-release suffix in beta).
Newest first. Collect every change under Unreleased; on a release rename that heading to
the version and the date, raise Startup_Task.$version() and start a new Unreleased.
Sections per version: Added, Changed, Fixed, Removed, Known issues.
The build number is separate and automatic: library $userinfo, EXEC-BUILD=.


## Unreleased


## 1.1.0 - 2026-12-02


### Added

- A jump line can explain without touching the clipboard: a text after #? is shown in the Jump view and never copied (a payload still copies). A line starting '# Info' with a heading and a text after #? has no target, shows Info and does nothing on a double-click.
- Classes made at run time go directly into a class folder DynamicObjects: the verdict does not judge them, the protocol names them as [dynamic ].
- A menu Snippets shows the folder execSnippets: one line per script loads it into the console; a folder with + in front is a submenu, with ! its scripts are loaded and run, a number in front sets the order and is not shown, a folder starting with _ is ignored. Refresh rebuilds the menu, and so does Save to Snippets. Open Snippets Folder opens the folder in the Finder or the Explorer.
- A donation notice: every 1000th run through the vessel shows a short note and then opens the donation page. About shows the number of runs.
- In the Snippets menu, Cmnd or Opt (macOS) or Ctrl (Windows) held while choosing a line of a ! folder loads its script without running it; the result says so. On Windows Alt closes the menu.
- Windows: Alt+X opens the console, as Cmnd+Opt+X does on macOS.
- In Studio 10 or later a script whose header has the form before Studio 10 (; GENERATOR:) asks before it runs (Script for Studio before 10), the counterpart of the offer to convert a Studio 10 script in an older Omnis; its title, backups and version are read from that header.
- A menu Executor > Folders opens each folder beside the Executor in the Finder or the Explorer - a folder that does not exist yet is offered for creation first - and Last Run shows the newest run folder selected.
- One Executor folder per Omnis session: before a run, an execScratch or a vault opened from another Executor folder is asked about - Yes closes it and the one beside this Executor is used, No stops the run; the paths are in the Trace Log. $resetScratch refuses while one is open.
- A script can state the lowest Omnis it runs in, with a header line STUDIO (# STUDIO: 8.1.7, before Studio 10 ; STUDIO: 8.1.7): in a lower Omnis the console asks before the first line is assigned, on Execute and on Assign, No as default; a STUDIO that is no version gives one line in the Trace Log.
- The release carries a second download, Executor-1.1.0+studio42.zip: the same Executor, built in Omnis Studio 4.2, for Omnis 4.2 to 8.
- execSnippets comes filled: a Read me, and the submenus Tour, Examples and Tools. The tools: lbsexport, lbsconvexport, runzip, helpbundle, slice, scratchclear, jsonfix, release_template, each with a twin _b10 for before Studio 10 where one exists.
- The blades check a script against an older Omnis (profiles 4.2 to 11.0, chosen by the STUDIO line), and convert_script_b10.py turns a script written for Studio 10 into one for before Studio 10.

### Changed

- Loading a snippet clears the result of the run before: a loaded script has no result yet.
- About is a window instead of a message: version, build and runs, the licence, and three links that open the donation page, the project page and a new mail.
- The jump list of a newly loaded script starts with its first row selected; switching views or editing keeps the row.
- The console is more compact: Keep in Log and Clear, Save and Load (Snippets), Show and Assign side by side, Execute lower. The editor keeps exactly the room its two groups of buttons need, and the backup, error and trace logs open from a lower height: more fits on a small screen.
- The Date column of the execution log reads 2026-11-21 16:50 on every system, instead of the date format of the system.

### Fixed

- Switching to Script selected the whole script; switching between Script, Split and Jump now keeps the selection, and Script and Split put the cursor into the script.
- With a log opened large and little room left for the script, the buttons Assign to Executor and Load Snippet ran over each other.
- The method line limit follows the running Omnis as measured: Studio 4.2 240 lines, 4.3 and 5: 1024, from 6 on 32767. Omnis 6 to 9 were taken for Studio 10 or later, so a script with # comments was run there without the offer to convert it.
- A renamed Executor.lbs reaches its own startup task: backup, hold, commit, build, restore and the vault index no longer look for a task called Executor, and beside a second library called Executor no longer reach that one.
- The target shown under each jump line follows the text size and the field style; it was drawn in one fixed size.
- About showed the project link cut to http (a message shows 255 characters); its text is shorter and fits.
- A find field with the focus covered the left edge of its clear button; the six find fields are narrower.
- Leaving a find field searched without a sound, and a find text that was not found held the cursor in the field: Tab never left it. Now a changed find text that is not found rings and keeps the cursor once; Tab without a change goes on.
- Tab and Shift+Tab in the console never went where they were meant to (the key was tested against the wrong code): Tab from a find field now goes to where the search looks - the script, the result, the list of the log - and the script, the title and the two path fields follow their order.
- Going from Script to Jump and back lost the selection and the scroll position of the script; they are kept now, as between Script and Split.
- The console could be made smaller than its open logs leave room for, and the buttons of the right column ran over each other; the window now keeps the height they need.
- A script that exported this library (lbsexport) counted the class Executor as changed: undeclared, verdict conflict, and one build number more with every export. The class Executor, into which the console writes every script, is no longer judged by the manifest.
- A script loaded from a file (Load Snippet, the menu Snippets, a dropped file) got the title of the script before in its log row; the row now carries the title of the loaded script.
- The filter of the Vaults window selected nothing (an equality on a class name in $search); it compares the names now, hides System Classes by name and keeps a backed-up folder, and after filtering nothing stays selected - before, Restore Selection could restore every row the filter had searched.
- 4.2 build in a Unicode Omnis (4.3 Unicode, 5 to 8): files were written with four bytes per character, and loading them gave !BAD; they are written and read as UTF-8.
- 4.2 build: the result of a run can be selected and copied.

## 1.1.0-beta.1 - 2026-11-04


### Added

- Can drag text files to console, drag shows window border
- A script longer than one method of the running Omnis takes (Studio 4.2: 240 lines, 10.22: 32767) is refused before it is assigned, with a message, instead of a line refused in the middle (Tool.$maxMethodLines).
- Before Studio 10 the console offers a script written for Studio 10 or later converted: its comments to semicolons, and every line naming something the older Omnis does not have marked CHECK STUDIO 10 (Tool.$convertToOldOmnis).

### Changed

- Overwrite Target/Source/Title automatically is on in the factory settings: title and run folder follow the header of the script.

### Fixed

- A pasted script set a new title only when the selection covered more than 90 % of the old text; the title now follows whenever nothing of the old text survives the paste.
- A script without header that names $cinst... (or another $c item bound to the running method) got the title _____255_Tool; such a path no longer resolves, the title comes from the first code line.
- The manifest line of a run read 'Classe(s) changed'; it reads 'Class(es) changed'.

## 1.0.0 - 2026-10-18


### Added

- The donation link (Stripe), shown in About and returned by Startup_Task.$donateLink().
- Version check: a script names the Executor version it was written for, in its header (RUNS-IN: EXECUTOR 1.0) and after the start of its jump block marker. A newer major version asks before a run and is reported once on a jump; a newer minor version, or one that cannot be read, writes a trace line. A script without a version runs as before.

### Changed

- Break if error is off in the factory settings.
- The execution log shows the verdict of each run in a column of its own, and scrolls sideways.
- Example 1 opens the method editor on each method while it builds: its lines are seen arriving.

### Fixed

- A row loaded from the log kept the selection and scroll position of the script before; it now opens at the top, cursor at the start.
- Clear emptied the last row of the log, even a row that had run; it now clears only an open draft row.
- After a jump, a click on a view radio could switch the radio but not the view; each radio now sets its view itself.

## 1.0.0-beta.2 - 2026-10-05


### Added

- Copy lines in the jump block: a line '# Copy' with a label and a payload copies the payload on a double-click and jumps nowhere.
- Shift-double-click on a jump line, or the button Show of the jump view, selects its line in the script.
- Jump links reach every class type, objects without a name by their ident ($objs.1017), and attributes: an attribute opens the Property Manager of its item.
- Break text on the console (Break if error): with a text, a run breaks only on an error whose code, text, line or location contains it.
- Donate-ware notice: Startup_Task._Donate, $donateLink() and $projectLink(), a SUPPORT block in $construct; About shows the donation link first.
- The run tour, in English and German: two rows in the log of a new installation, the English one in the editor on the first open. Execute on it changes nothing and says how to take the tour.

### Changed

- The vault a run opened for its backups is closed again at the end of the run. A vault opened by hand before the run stays open.
- A jump to a class or to its $methods opens its first method; toolbars, remote forms and remote menus opened their design before.
- A jump link that cannot open says why in the trace log, then rings the bell.
- Error handler: ignore list with code@text conditions (25216 is ignored only on lines that write method text). Ignored errors appear in the error log as rows 'ignored' and are not counted.
- The trace log carries the location of an error.
- Script parsing: the target analysis no longer resolves every token against every class of every open library (29 s -> 0.6 s).
- Snippets are kept in the folder execSnippets beside the library (was Executor_Settings/CodeSnippets).
- Target and source fields, the log and the title show a path short: Lib.Class, then the rest as given. The long forms are still read.
- Factory settings: the Script view, no automatic switch to the Jump view, every pane folded.
- The console opens with the cursor at the start of the script; the script is no longer selected.
- On the first start of a fresh copy (no settings stored yet) the console shows itself, with the run tour in the editor. Later it opens from the menu only.

### Fixed

- A jump to an object that is not there reports it instead of opening the first object of the class.
- A class name in another case (Lib.$classes.startup_task) is found.
- Target analysis: a library-first path ending in a call or a property (Lib.$classes.X.$userinfo.$assign(...)) gave the library as target.
- The notation browser opens at the current target or source when the field holds Lib.Class.
- A source picked in the notation browser is resolved quietly, like the target.
- The scratch library execScratch is opened, or created, when the console opens; nothing called it before, so a new installation had none.
- Executor.$execute is set to one neutral comment line when the console opens and when it closes: a script line naming a library that is no longer open broke the JSON export of Executor.
- A log stored without settings is loaded (a release copy ships the run tour that way).
- The execution log drew a row empty when its script was very long (about 40 000 characters); the Code column now shows the start of the script only.

### Removed

- The startup opener for Executor_Backups.lbs, a vault name no longer in use.


## 1.0.0-beta.1 - 2026-09-26


### Added

- Console with script editor, three views (Script, Split, Jump), result, trace and snippets.
- Contract for scripts: fixed signature and closed variable set v1.3 (Executor.$execute).
- Before a run: danger scan, target analysis, editors of the target classes closed.
- Backup of the target classes into the vaults execBackups/execBackup_<Library>.lbs, restore, structural seal.
- Execution log with header declaration, verdict, build number, manifest and run folder.
- Jump links with clipboard payload for line-level changes.
- Buttons Custom 1 and Custom 2 for your own code.
- Start guard, _Changelog and _License (MIT).

### Known issues

- ExecutorStore grows with the log, and every backup copies it.
- The run folders in execRuns are never cleaned.
