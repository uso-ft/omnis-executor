#!/usr/bin/env python3
"""
Runner — runs EVERY blade over the given file(s).  One command, so that
forgetting a single blade is not possible.

Usage:  python3 check_all.py [--studio <v>] [--export <root>] <script.txt> [more.txt ...]
        python3 check_all.py --selftest [--studio <v>] [--export <Executor export>]

--export is the export of the library the script RUNS AGAINST -- the
Executor's only when the script works on the Executor itself. The Executor's
public methods (CONTRACT.md §1.2) are known without it (executor_api.txt).
--selftest needs no export: without --export it runs against the frozen
selftest_export/Executor beside the blades (build_selftest_export.py).

Studio version (BLADES_SETUP 5z6): a header line `# STUDIO: 8.1.7` (or
`; STUDIO: 8.1.7`) or --studio picks profiles/<v>/, the tables of that
version's help and its facts.json (build_profile.py). --studio wins over the
header. Neither: the files beside the blades, 10.22, and no facts are checked.
Under a profile two facts are rules: the comment sign (a `#` line is not a
comment before Studio 10, `;` is; the text is turned to `#` in a copy for the
other blades) and the method line limit (a longer script does not run).

Why this exists: the blades run on EVERY delivered line, a two-line probe
included. Friction is what makes a check get skipped, so there is exactly one
thing to run and no judgement call about whether a piece of text is big
enough to deserve it.

Before the first script: the data files must lie beside the blades (three
tables, notation_vocab.json, vars_executor_v12_types.txt, executor_api.txt). A missing one stops
the run -- a rule that did not run is never reported as passed. The first line
of the output names the help and the libraries the vocabulary was built from.

Blades run:
  check_notation.py    always
  check_commands.py    always
  check_constants.py   always
  check_variables.py   always -- every variable against the closed set of
                       vars_executor_v12_types.txt, with the type rules
  check_idempotent.py  always
  check_define.py      always
  check_reserved.py    always -- the names a script INVENTS for a method, a
                       variable definition or a column (a local called `flag`
                       is the keyword for #F).
  check_emitted_vars.py always -- the names that generated body uses, against
                       the variables the TARGET method actually has
  check_emitted.py     always -- the method BODY a script generates, which no
                       other blade reads. Pass --export, or every method of
                       the library reads as invented. A CLEAN script can
                       still generate a body Omnis refuses with no line named.
  check_stamp.py       always -- the header identity and the run stamp must be
                       the same name and the same version
  check_blocks.py      always -- balances If/While/For/Repeat/Switch and the
                       Begin...End blocks. Omnis takes method lines one at a
                       time, so a doubled `If` with one `End If` is not
                       refused at assign time.
  check_danger.py      always -- the danger scan of CONTRACT.md §2, the same
                       rules as ExecutorConsole.$dangerFindings. Reports what
                       the console will ask or note on the run path; a finding
                       is a NOTE and never fails a script.
  check_header.py      only when a header line is present -- a bare probe has
                       no header and must not be failed for lacking one; the
                       absence is reported as a NOTE instead, so a generator
                       that forgot its header still stands out.
  check_jumplinks.py   when the text contains jump links.  Pass --export <root>
                       to enable existence checking against an exported
                       library; without it the blade cannot verify that a
                       class/method/line actually exists and is skipped.

Coverage rule: a script whose header declares MODIFIES
with real content MUST carry a JUMP LINKS block, and every class named in
MODIFIES must appear in at least one jump line.  Touching something without
saying where is a delivery defect, not a matter of taste.

Result rule: a script carrying the self-jumping
prologue runs from the CODE CLASS, started by hand.  There is no vessel frame,
so nothing fills the console's Result field -- `Quit method result` goes into
the void.  Such a script must end with `Copy to clipboard result`, which is
how Executor.$codes.Executor.$execute has always ended.  The full ending is

    Set reference ref3 to $clib.$classes.ExecutorConsole.$insts().$first()
    Do ref3.$setExecutorValues()      ## re-derive title/target/source FIRST
    Do ref3.cResult.$assign(result)
    Do ref3.$saveToLog()
    Copy to clipboard result
    OK message Done {...}

and the long form must ALSO end with an `OK message`: the clipboard copy is
silent, and a hand-started method gives no other sign that it finished. The
short form, `Do ref3.$finishRun(result)`, does all of it, the report included.
"""
import sys, os, re, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))

ALWAYS = ['check_notation.py', 'check_commands.py', 'check_constants.py',
          'check_variables.py', 'check_idempotent.py',
          'check_define.py', 'check_reserved.py', 'check_emitted.py',
          'check_emitted_vars.py', 'check_blocks.py', 'check_stamp.py',
          'check_danger.py']
HEADER_MARKS = ('# GENERATOR:', '# READER:', '# PROBE:', '# RUNS-IN:')


# What the blades read besides the script. Without one of them a blade would
# skip a rule, so the runner refuses to start rather than report CLEAN.
DATA_FILES = ['omnis_command_table.txt', 'omnis_constants_table.txt',
              'omnis_reserved_table.txt', 'notation_vocab.json',
              'vars_executor_v12_types.txt', 'executor_api.txt']

# The last two are the Executor's, not a Studio version's: never in a profile.
PROFILE_FILES = DATA_FILES[:-2] + ['function_arity.txt', 'facts.json']

# The frozen export the selftest runs against when no --export is given
# (build_selftest_export.py): the part of one Executor export the probes that
# need one (NEEDS_EXPORT) read, and nothing else. The probes test the BLADES,
# not the library, so they need no fresh export -- one that never changes
# keeps their rows stable while the Executor moves on.
SELFTEST_EXPORT = os.path.join(HERE, 'selftest_export', 'Executor')
RE_STUDIO = re.compile(r'^\s*[#;]\s*STUDIO:\s*(\S+)', re.M)


def default_version():
    try:
        import json
        return json.load(open(os.path.join(HERE, 'notation_vocab.json'),
                              encoding='utf-8'))['built_from']['help_version']
    except (ValueError, OSError, KeyError, TypeError):
        return None


def resolve_profile(studio):
    """-> (folder or None for the files beside the blades, error or None).
    Exact name first, then the one profile whose name starts with it
    ('8' -> '8.1.7'); the default version without a folder is the default."""
    if not studio:
        return None, None
    base = os.path.join(HERE, 'profiles')
    if os.path.isdir(os.path.join(base, studio)):
        return os.path.join(base, studio), None
    names = sorted(os.listdir(base)) if os.path.isdir(base) else []
    hit = [n for n in names if n.startswith(studio + '.')]
    if len(hit) == 1:
        return os.path.join(base, hit[0]), None
    dv = default_version()
    if dv and (dv == studio or dv.startswith(studio + '.')):
        return None, None
    if len(hit) > 1:
        return None, f"STUDIO {studio} names {len(hit)} profiles ({', '.join(hit)}) -- name one"
    return None, (f"no profile for STUDIO {studio} -- profiles: {', '.join(names) or 'none'}; "
                  f"build it: python3 build_profile.py --help-root <the {studio} help>")


def load_facts(profile):
    """-> {key: value or None}; None for unknown or no profile."""
    if not profile:
        return {}
    try:
        import json
        f = json.load(open(os.path.join(profile, 'facts.json'), encoding='utf-8'))['facts']
    except (ValueError, OSError, KeyError, TypeError):
        return {}
    return {k: (None if v.get('value') == 'unknown' else v.get('value')) for k, v in f.items()}


def literal_free(line):
    """the line with every quoted literal blanked out, same length"""
    out, q = [], ''
    for c in line:
        if q:
            out.append(' ')
            if c == q:
                q = ''
        elif c in "'\"":
            q = c
            out.append(' ')
        else:
            out.append(c)
    return ''.join(out)


def comment_findings(text, sign):
    """Under a `;` profile: a `#` comment does not exist. -> [finding]"""
    if sign != ';':
        return []
    probs = []
    for n, l in enumerate(text.split('\n'), 1):
        s = l.lstrip()
        if s.startswith('#'):
            probs.append(f"line {n}: '#' is no comment sign in this Studio, ';' is -- "
                         f"'{s[:40]}'")
        elif ' ##' in literal_free(l):
            probs.append(f"line {n}: in-line '##' -- this Studio writes ';;'")
    return probs


def to_hash_comments(text):
    """`;`/`;;` -> `#`/`##`, line for line, literals untouched: the other blades
    know `#` only (5z2). Line numbers stay."""
    out = []
    for l in text.split('\n'):
        s = l.lstrip()
        ind = l[:len(l) - len(s)]
        if s.startswith(';;'):
            l = ind + '##' + s[2:]
        elif s.startswith(';'):
            l = ind + '#' + s[1:]
        else:
            i = literal_free(l).find(' ;;')
            if i >= 0:
                l = l[:i] + ' ##' + l[i + 3:]
        out.append(l)
    return '\n'.join(out)


def line_count(text):
    lines = text.split('\n')
    while lines and lines[-1] == '':
        lines.pop()
    return len(lines)


def limit_findings(text, limit):
    if not limit:
        return []
    n = line_count(text)
    if n > limit:
        return [f"{n} lines -- a method takes {limit} in this Studio, the script "
                f"does not run (lore 6.3); split it and call on"]
    return []


def vocab_line(profile=None):
    """Which help and which libraries the vocabulary was built from."""
    try:
        import json
        b = json.load(open(os.path.join(profile, 'notation_vocab.json') if profile
                           else blade_path('notation_vocab.json'),
                           encoding='utf-8')).get('built_from', {})
    except (ValueError, OSError, TypeError):
        return "vocabulary: unreadable"
    ex = ', '.join(b.get('exports') or []) or 'none'
    return (f"vocabulary: Omnis help {b.get('help_version', '?')} "
            f"({b.get('help_files', '?')} pages), library exports: {ex}")


def blade_path(name):
    for cand in (os.path.join(HERE, name), name):
        if os.path.isfile(cand):
            return cand
    return None


PROFILE_ENV = dict(os.environ)


def run(blade, path, *extra):
    p = blade_path(blade)
    if p is None:
        print(f"--- {blade}: NOT FOUND (skipped)")
        return 0
    print(f"--- {blade}")
    cmd = [sys.executable, p, path] + [e for e in extra if e]
    r = subprocess.run(cmd, capture_output=True, text=True, env=PROFILE_ENV)
    out = (r.stdout or '') + (r.stderr or '')
    print('\n'.join('    ' + l for l in out.rstrip('\n').split('\n')))
    return r.returncode


def modifies_targets(text):
    """Classes named on the MODIFIES line, empty when it says nothing."""
    for l in text.split('\n'):
        if 'MODIFIES' not in l:
            continue
        body = l.split(':', 1)[-1].strip()
        if not body or body.lower().startswith(('nothing', 'runtime', 'targetref')):
            return set()
        named = set(re.findall(r'\b(?:Executor|ZIDETOOLS)\.([A-Za-z_]\w*)', body))
        named |= set(re.findall(r'\b([A-Z]\w*)\.\$', body))
        if not named:
            named = {w for w in re.findall(r'[A-Za-z_]\w*', body)
                     if w not in ('Executor', 'ZIDETOOLS')}
        return named
    return set()


def check_result_delivery(text):
    """A hand-started code-class script must hand its protocol back."""
    if '$methods.//$execute//.$modify(' not in text:
        return []          # runs through the vessel, the frame handles it
    probs = []
    # THE ENDING COMES IN TWO FORMS. $finishRun is one method in the console
    # that writes the log row, stores the result, persists, redraws, copies
    # and reports -- the same ending the vessel road takes. A script that
    # calls it needs nothing else.
    # Only a REAL call counts: a generator that WRITES $finishRun into
    # another method carries the name inside string literals, and a comment
    # naming it is not a call either. Comments out first, then literals.
    bare = '\n'.join(l for l in text.split('\n') if not l.lstrip().startswith('#'))
    bare = re.sub(r"'[^']*'|\"[^\"]*\"", "''", bare)
    if re.search(r'\$finishRun\s*\(', bare):
        if not re.search(r'\$finishRun\s*\(\s*result', bare):
            probs.append("calls $finishRun but not with 'result' -- the "
                         "protocol this script built would not be the one "
                         "recorded")
        return probs

    # The longer ending. $setExecutorValues must run BEFORE the log call: it
    # re-derives title, target and source from the text. Without it the log
    # records the state from the PREVIOUS script.
    m = re.search(r'\$saveToLog', text)
    if m:
        a = text.find('$setExecutorValues')
        b = m.start()
        if a < 0:
            probs.append("calls $saveToLog without $setExecutorValues -- "
                         "the log would record title/target from the previous "
                         "script, not this one")
        elif a > b:
            probs.append("$setExecutorValues comes AFTER $saveToLog -- "
                         "it must run first, it is what derives the title")
    else:
        probs.append("script carries the self-jump prologue but calls neither "
                     "$finishRun nor $saveToLog -- the run leaves no trace "
                     "in the log")
    if re.search(r'\bcResultDisplay\b', text) and not re.search(
            r'#.*cResultDisplay', text):
        probs.append("assigns cResultDisplay -- that variable does not exist; "
                     "the Result field binds on cResult")
    if not re.search(r'\bcResult\.\$assign\(', text):
        probs.append("no 'cResult.$assign(...)' -- the result would not appear "
                     "in the console's Result field")
    if not re.search(r'Copy to clipboard\s+result\b', text):
        probs.append("script carries the self-jump prologue (runs from the CODE "
                     "CLASS, started by hand) but never does 'Copy to clipboard "
                     "result' -- there is no Result field to catch it, the "
                     "protocol is lost")
    if not re.search(r'^\s*OK message\b', text, re.M):
        probs.append("script carries the self-jump prologue but ends without an "
                     "'OK message' -- the clipboard copy is silent, so nothing "
                     "tells the user the method is through")
    return probs


def check_jump_coverage(text):
    """Report missing jump links for everything the header says it changes."""
    probs = []
    targets = modifies_targets(text)
    if not targets:
        return probs
    if 'JUMP LINKS' not in text.upper():
        probs.append("header declares MODIFIES but the script carries NO "
                     "JUMP LINKS block -- every touched place needs a jump line")
        return probs
    block = text.upper().split('JUMP LINKS', 1)[1]
    for cls in sorted(targets):
        if cls.upper() not in block:
            probs.append(f"MODIFIES names '{cls}' but no jump line points at it")
    return probs


# --selftest: what each negative probe MUST produce, blade by blade, as
# hard/soft finding counts ('->' lines / '..' lines). A probe is the blades'
# own test bench: one that hits LESS than this means a rule was lost, one that
# hits MORE means a rule changed -- both are reported. Measured against an
# export of Executor 1.0.0; the probes that check jump lines and generated
# bodies need that export. Since thread 091 they run against the frozen
# selftest_export/Executor when no --export is given (cut from
# Executor_2026-11-10_11-03-50; with that full export the rows are the same).
# Changing a blade on purpose means changing its row here in the same delivery.
# Thread 102: check_header 2b (no STUDIO line, a NOTE) - eight rows got one header NOTE more.
# Thread 109: probe_neg_emittedb10 - a generated body before Studio 10 is read with ';' (check_emitted, _vars).
SELFTEST = {
    'probe_neg_arity': 'notation=2/0',
    'probe_neg_assignargs': 'notation=2/0 emitted_vars=0/1',
    'probe_neg_blockbalance': 'variables=5/0 blocks=1/0',
    'probe_neg_braces': 'commands=1/0',
    'probe_neg_cmdform': 'commands=6/0 variables=4/0 blocks=2/0',
    'probe_neg_colsubtype': 'define=2/0 reserved=1/0',
    'probe_neg_constfamily': 'constants=2/0',
    'probe_neg_createdclass': 'notation=1/0 header=0/2 jumplinks=1/0',
    'probe_neg_cresult': 'notation=1/0 stamp=0/1 header=1/2 delivery=3/0',
    'probe_neg_dqcomment': 'notation=1/0 stamp=0/1 header=0/2',
    'probe_neg_emitted': 'emitted=3/0 emitted_vars=0/1',
    'probe_neg_emittedblock': 'emitted=4/0 emitted_vars=1/1',
    'probe_neg_emittedlines': 'emitted=3/0 emitted_vars=1/1',
    'probe_neg_emittedb10': 'emitted=1/0',
    'probe_neg_emptyassign': 'idempotent=1/0',
    'probe_neg_funcs': 'notation=1/0 blocks=1/0',
    'probe_neg_infoline': 'jumplinks=3/0',
    'probe_neg_jumpform': 'jumplinks=5/0',
    'probe_neg_lineassign': 'emitted_vars=2/2 header=0/3',
    'probe_neg_lvardefs': 'jumplinks=5/0',
    'probe_neg_methname': 'notation=1/0',
    'probe_neg_nameparens': 'notation=1/0',
    'probe_neg_notation': 'notation=4/1 stamp=0/1 header=0/2',
    'probe_neg_padding': 'notation=1/0',
    'probe_neg_payloadsigns': 'jumplinks=3/0',
    'probe_neg_quotes': 'variables=1/0',
    'probe_neg_refcol': 'notation=1/0 define=1/0',
    'probe_neg_reserved': 'reserved=6/0',
    'probe_neg_runsin': 'header=1/1',
    'probe_neg_stamp': 'stamp=1/0 header=0/2',
    'probe_neg_types': 'variables=4/0',
    'probe_neg_unterminated': 'notation=1/0',
    'probe_neg_versionletter': 'header=1/1',
    'probe_neg_vardef': 'notation=0/1',
}
# Generic notes that say what a blade did NOT look at; they are not findings.
SELFTEST_IGNORE = ('no header identity', 'no emission chain', 'no emitted body')


def signature(output):
    """check_all output -> 'blade=hard/soft ...' in the order the blades ran."""
    cur, hits = None, {}
    for l in output.split('\n'):
        m = re.match(r'^--- (\S+)', l)
        if m:
            cur = m.group(1)
            continue
        if cur is None:
            continue
        if re.match(r'^\s+-> ', l):
            hits.setdefault(cur, [0, 0])[0] += 1
        elif re.match(r'^\s+\.\. ', l) and not any(x in l for x in SELFTEST_IGNORE):
            hits.setdefault(cur, [0, 0])[1] += 1
    return ' '.join(f"{b.replace('check_', '').replace('.py', '')}={h}/{s}"
                    for b, (h, s) in hits.items())


# Probes whose expected row can only be met with the Executor export: they
# check jump lines, generated bodies or calls of the library's own methods.
# Without --export they are skipped and the selftest says so (thread 088).
# Measured 088: run without --export, these thirteen and no other differ;
# probe_neg_emittedlines (094) is the fourteenth, probe_neg_emittedb10 (109) the fifteenth.
NEEDS_EXPORT = {'probe_neg_assignargs', 'probe_neg_createdclass', 'probe_neg_cresult',
                'probe_neg_emitted', 'probe_neg_emittedblock', 'probe_neg_emittedlines',
                'probe_neg_emittedb10',
                'probe_neg_infoline',
                'probe_neg_jumpform', 'probe_neg_lineassign', 'probe_neg_lvardefs',
                'probe_neg_methname', 'probe_neg_notation', 'probe_neg_payloadsigns',
                'probe_neg_types'}


def facts_controls(facts):
    """The two fact rules against texts made here, like check_danger's
    controls: each must fire on its case and stay quiet on its control."""
    bad, out = 0, []
    sign, limit = facts.get('comment'), facts.get('method_lines')
    if sign == ';':
        cases = [(comment_findings('# a comment', ';'), 1, "'#' line"),
                 (comment_findings("Calculate x as 1 ## note", ';'), 1, "in-line '##'"),
                 (comment_findings("; a comment\nCalculate x as '## not one' ;; note", ';'), 0,
                  "';' line, '##' in a literal, ';;'"),
                 (to_hash_comments("; c\nCalculate x as ';;' ;; n").split('\n'), 2, 'turned')]
        for got, want, what in cases:
            if what == 'turned':
                ok = got == ['# c', "Calculate x as ';;' ## n"]
            else:
                ok = len(got) == want
            out.append(f"{'ok  ' if ok else 'FAIL'} comment sign: {what}")
            bad += not ok
    elif sign:
        out.append(f"ok   comment sign {sign!r}: no rule (the default form)")
    else:
        out.append("NOTE comment sign unknown in this profile: NOT checked")
    if limit:
        a = limit_findings('x\n' * limit, limit)
        b = limit_findings('x\n' * (limit + 1), limit)
        ok = not a and len(b) == 1
        out.append(f"{'ok  ' if ok else 'FAIL'} method lines: {limit} pass, {limit + 1} fail")
        bad += not ok
    else:
        out.append("NOTE method line limit unknown in this profile: NOT checked")
    return bad, out


def frozen_source():
    """What the frozen export was cut from -- its SOURCE.txt, first line."""
    p = os.path.join(os.path.dirname(SELFTEST_EXPORT), 'SOURCE.txt')
    try:
        return open(p, encoding='utf-8').readline().strip() or 'source unknown'
    except OSError:
        return 'no SOURCE.txt'


def selftest(export, studio=None):
    """Run every probe beside the blades and compare with SELFTEST, or with
    the rows a profile's selftest.json accepted."""
    profile, err = resolve_profile(studio)
    if err:
        print(err)
        return 2
    if export and not os.path.isdir(export):
        print(f"--export {export}: not a folder")
        return 2
    frozen = False
    if not export and os.path.isdir(SELFTEST_EXPORT):
        export, frozen = SELFTEST_EXPORT, True
    rows, why = dict(SELFTEST), {}
    if profile:
        missing = [f for f in PROFILE_FILES if not os.path.isfile(os.path.join(profile, f))]
        if missing:
            print(f"PROFILE {os.path.basename(profile)} INCOMPLETE -- missing: {', '.join(missing)}")
            return 2
        sp = os.path.join(profile, 'selftest.json')
        if os.path.isfile(sp):
            import json
            acc = json.load(open(sp, encoding='utf-8'))
            for k, v in acc.get('rows', {}).items():
                rows[k] = v
            why = acc.get('why', {})
    print(vocab_line(profile))
    if frozen:
        print(f"export: the frozen selftest export ({frozen_source()})")
    elif export:
        print(f"export: {export}")
    else:
        print(f"NOTE no --export and no {os.path.relpath(SELFTEST_EXPORT, HERE)}: "
              f"{len(NEEDS_EXPORT)} probe(s) that check against the "
              f"Executor's own methods are SKIPPED")
    import glob
    found = {os.path.splitext(os.path.basename(f))[0]: f
             for f in glob.glob(os.path.join(HERE, 'probe_neg_*.txt'))}
    bad = 0
    for name in sorted(set(found) | set(rows)):
        if name not in found:
            print(f"FAIL {name}: in the table, but the file is missing")
            bad += 1
            continue
        if name not in rows:
            print(f"FAIL {name}: probe file without an expected row in SELFTEST")
            bad += 1
            continue
        if not export and name in NEEDS_EXPORT:
            print(f"skip {name}: needs --export")
            continue
        cmd = [sys.executable, os.path.abspath(__file__), '--facts-off']
        if studio:
            cmd += ['--studio', studio]
        if open(found[name], encoding='utf-8').read().startswith(';'):
            # a probe in the form before 10 names its own STUDIO and needs its facts (109)
            cmd = [sys.executable, os.path.abspath(__file__)]
        if export:
            cmd += ['--export', export]
        r = subprocess.run(cmd + [found[name]], capture_output=True, text=True)
        got = signature((r.stdout or '') + (r.stderr or ''))
        tag = ' (profile)' if rows[name] != SELFTEST.get(name) else ''
        if got == rows[name]:
            print(f"ok   {name}: {got}{tag}" + (f" -- {why[name]}" if name in why else ''))
        else:
            bad += 1
            print(f"FAIL {name}\n     expected {rows[name]}{tag}\n     got      {got}")
    if profile:
        print('--- facts.json')
        fb, lines = facts_controls(load_facts(profile))
        print('\n'.join('    ' + l for l in lines))
        bad += fb
    d = blade_path('check_danger.py')
    r = subprocess.run([sys.executable, d, '--selftest'], capture_output=True, text=True)
    print('--- check_danger.py --selftest')
    print('\n'.join('    ' + l for l in (r.stdout or '').rstrip('\n').split('\n')))
    if r.returncode != 0:
        bad += 1
    print(f"\n>>> selftest: {'PASSED' if bad == 0 else f'{bad} FAILED -- a blade rule was lost or changed'}")
    return 0 if bad == 0 else 1


def take(args, opt):
    if opt in args:
        i = args.index(opt)
        val = args[i + 1] if i + 1 < len(args) else None
        return val, args[:i] + args[i + 2:]
    return None, args


def check_file(path, export, studio_opt, facts_on):
    """-> rc for one file"""
    text = open(path, encoding='utf-8', errors='replace').read()
    print(f"\n=== {os.path.basename(path)} " + "=" * max(4, 56 - len(os.path.basename(path))))

    m = RE_STUDIO.search(text)
    studio = studio_opt or (m.group(1) if m else None)
    profile, err = resolve_profile(studio)
    if err:
        print(f"--- studio\n    -> {err}")
        print(f"\n>>> {os.path.basename(path)}: PROBLEMS FOUND -- do not deliver")
        return 1
    if profile:
        missing = [f for f in PROFILE_FILES if not os.path.isfile(os.path.join(profile, f))]
        if missing:
            print(f"--- studio\n    -> profile {os.path.basename(profile)} incomplete, "
                  f"missing: {', '.join(missing)} -- build_profile.py")
            print(f"\n>>> {os.path.basename(path)}: PROBLEMS FOUND -- do not deliver")
            return 1
        PROFILE_ENV['OMNIS_BLADES_PROFILE'] = profile
    else:
        PROFILE_ENV.pop('OMNIS_BLADES_PROFILE', None)
    print(vocab_line(profile) + (f"  [STUDIO {studio}]" if studio else ''))
    if not studio and re.search(r'^\s*;\s*(GENERATOR|READER|PROBE):', text, re.M):
        print("--- studio\n    NOTE the header is in the ';' form of a Studio before 10, "
              "but no STUDIO line names it -- checked as 10.22 (`; STUDIO: 4.2`)")

    rc = 0
    facts = load_facts(profile) if facts_on else {}
    sign = facts.get('comment')
    if profile and facts_on:
        found = comment_findings(text, sign) + limit_findings(text, facts.get('method_lines'))
        unknown = [k for k in ('comment', 'method_lines') if facts.get(k) is None]
        if found or unknown:
            print("--- studio facts")
            for f in found:
                print(f"    -> {f}")
            for k in unknown:
                print(f"    NOTE {k} unknown for this Studio -- NOT checked")
        if found:
            rc = 1
    # the other blades know `#` only: they read a copy turned to `#`
    work = path
    if sign == ';':
        PROFILE_ENV['OMNIS_BLADES_COMMENT'] = ';'   # check_emitted(_vars) read the generated body with ';' (109)
    else:
        PROFILE_ENV.pop('OMNIS_BLADES_COMMENT', None)
    if sign == ';':
        import tempfile
        tmp = tempfile.mkdtemp(prefix='blades_')
        work = os.path.join(tmp, os.path.basename(path))
        open(work, 'w', encoding='utf-8').write(to_hash_comments(text))
        text = to_hash_comments(text)

    blades = list(ALWAYS)
    has_header = any(mk in text for mk in HEADER_MARKS)
    has_ops = any(l.strip() and not l.strip().startswith('#')
                  for l in text.split('\n'))
    if has_header:
        blades.append('check_header.py')
    has_jumps = 'JUMP LINKS' in text.upper()

    for b in blades:
        # check_notation.py needs the export too: without it the library's
        # OWN methods are unknown to rule 4 and get reported as invented.
        # check_emitted.py hands the export straight on to check_notation
        # for the same reason -- a generated body calls the library's own
        # methods more often than a script does.
        if b in ('check_notation.py', 'check_emitted.py',
                 'check_emitted_vars.py') and export:
            rc = max(rc, run(b, work, '--export', export))
        else:
            rc = max(rc, run(b, work))

    if has_jumps:
        if export:
            rc = max(rc, run('check_jumplinks.py', work, export))
        else:
            print("--- check_jumplinks.py")
            print("    NOTE no --export <root> given -- jump lines were NOT "
                  "verified against a library. Syntax and existence unchecked.")

    cov = check_jump_coverage(text) + check_result_delivery(text)
    if cov:
        print("--- delivery coverage")
        for c in cov:
            print(f"    -> {c}")
        rc = max(rc, 1)

    if not has_header and has_ops:
        print("--- check_header.py")
        print("    NOTE no header line found -- header blade skipped. "
              "Fine for a probe; NOT fine for a generator.")

    print(f"\n>>> {os.path.basename(path)}: "
          f"{'CLEAN' if rc == 0 else 'PROBLEMS FOUND -- do not deliver'}")
    return rc


def main():
    args = sys.argv[1:]
    export, args = take(args, '--export')
    studio, args = take(args, '--studio')
    facts_on = '--facts-off' not in args
    args = [a for a in args if a != '--facts-off']
    if '--selftest' in args:
        return selftest(export, studio)
    args = [a for a in args if os.path.isfile(a)]
    if not args:
        print("usage: python3 check_all.py [--studio <v>] [--export <root>] <script.txt> ...")
        return 2

    missing = [f for f in DATA_FILES if blade_path(f) is None]
    if missing:
        print("BLADES UNUSABLE -- data file(s) missing beside the blades: "
              + ', '.join(missing))
        print("  the four tables: python3 build_tables.py --help-root <help folder>")
        print("  the vocabulary:  python3 build_notation_vocab.py --help-root "
              "<help folder> [--export <library export> ...]")
        return 2

    worst = 0
    for path in args:
        worst = max(worst, check_file(path, export, studio, facts_on))
    return 0 if worst == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
