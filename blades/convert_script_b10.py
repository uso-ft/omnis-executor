#!/usr/bin/env python3
"""
convert_script_b10 -- a Studio 10 script (# comments) as a draft for Omnis BEFORE Studio 10 (; comments), bladed
under every profile before 10, with the lowest version it passes in, and the spots no blade can judge.

Usage:
  python3 convert_script_b10.py <script.txt> [--export <export root>/Executor] [--out <folder>]
  python3 convert_script_b10.py --selftest

What it converts (the same rules as the console's Tool.$convertToOldOmnis, cookbook INTERNALS D16):
  - every leading hash of a comment line -> ';'  (tabs and blanks in front stay)
  - the jump marker '## =====' -> ';; ====='
  - the first ' ## ' of a comment line (the title of a jump line) -> ' ;; '
  - the in-line ' ##' of a code line, outside literals ('...' and "...") -> ' ;;'
  - hash variables (#T, #D, #S1, #F ...), '#>' and literals stay
  - the GENERATOR name gets '_b10' (cookbook D4b), the STUDIO line names the lowest profile that passes,
    and a line '; CONVERTED by convert_script_b10.py from <file> on <date>' closes the comment block at the top.

What it does then: the draft is bladed (check_all.py --studio <v>) under every profile in profiles/ before 10,
lowest first. "lowest" is the first profile from which every higher one is CLEAN too. The draft is written to
--out (default: the current folder) as <name>_b10.txt; a script that already starts with ';' is only bladed.

A CLEAN draft is a FLOOR, not a verdict (WORKING_RULES gate 6). The blades do not see (lore 11.8, 12):
  - FileOps.$createdir(path,kTrue): before 10 $createdir takes ONE argument (helps 4.2, 5.1.1, 8.1.7). The
    second is dropped without an error (lore 4: more arguments than declared are dropped) - so only the LAST
    folder is made. Make the folders one by one, each without its trailing separator.
  - POSIX paths for the Finder or the shell ('POSIX file', 'quoted form of'): sys(9) is ':' in 4.2 and 5.1.1
    (HFS), '/' in 8.1.7 (helps). helpbundle_b10 shows both forms.
  - $methodtext.$assign(...) with literals: the method text the script WRITES is not converted; it needs ';'
    as well, by hand.
  - $readfile / $readcharacter into a character variable: in a Unicode Omnis (5 on) read text with
    $readcharacter (8.1.7 help; lore 11.8, Studio 8.1.7).
  - jump lines into the Executor's own methods ($modify(n)): the 4.2 build of the Executor has other line
    numbers (repl42); not checked.
  - a literal that starts with '#' (a comment searched for or written): literals are not converted.
  Extra arguments themselves are no error in Omnis (owner, 2026-11-29): $runapplescript with three arguments
  runs in 4.2, which knows two; the dropped argument simply stays empty.
"""
import argparse, datetime, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def split_code(line):
    """(code, comment): the first '##' outside a literal starts the comment; comment without the '##'."""
    quote = None
    i = 0
    while i < len(line):
        ch = line[i]
        if quote:
            if ch == quote:
                quote = None
        elif ch in ("'", '"'):
            quote = ch
        elif line.startswith('##', i):
            return line[:i], line[i + 2:]
        i += 1
    return line, None


def convert(text):
    """10 text -> before-10 text (list of lines)."""
    out = []
    text = text.replace('\u2014', '-').replace('\u2013', '-')    # dashes: 4.2 has no Unicode, the ; scripts write '-'
    for raw in text.replace('\r\n', '\n').replace('\r', '\n').split('\n'):
        body = raw.lstrip('\t ')
        ind = raw[:len(raw) - len(body)]
        if body.startswith('#') and not body.startswith('#>'):
            if body.startswith('## ====='):
                out.append(ind + ';;' + body[2:])
                continue
            b = body[1:]
            while b.startswith('#'):
                b = b[1:]
            out.append(ind + ';' + b.replace(' ## ', ' ;; ', 1))
            continue
        code, comment = split_code(body)
        if comment is None:
            out.append(raw)
        else:
            out.append(ind + code.rstrip() + ' ;;' + comment)
    return out


def header_fix(lines, src_name, studio):
    """GENERATOR name + '_b10', STUDIO line set or added, CONVERTED line at the end of the comment block."""
    out = []
    has_studio = False
    old = new = None
    for l in lines:
        m = re.match(r'^;\s*GENERATOR:\s*(\S+)(\s+v\d+)', l)
        if m and not m.group(1).endswith('_b10'):
            old, new = m.group(1) + m.group(2), m.group(1) + '_b10' + m.group(2)
            l = l.replace(old, new, 1)
        elif old and "'run '" in l and old in l:
            l = l.replace(old, new, 1)    # the run stamp names the script as the header does (check_stamp)
        if re.match(r'^;\s*STUDIO:', l):
            l = '; STUDIO:   ' + studio
            has_studio = True
        out.append(l)
    if not has_studio:
        for i, l in enumerate(out):
            if re.match(r'^;\s*RUNS-IN:', l):
                out.insert(i + 1, '; STUDIO:   ' + studio)
                break
    stamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
    note = '; CONVERTED by convert_script_b10.py from ' + src_name + ' on ' + stamp + ': comments # to ; and ;; - read the WARN lines of its report'
    k = 0
    while k < len(out) and out[k].lstrip().startswith(';'):
        k += 1
    out.insert(k, note)
    return out


def profiles_before10():
    root = os.path.join(HERE, 'profiles')
    vs = []
    for v in os.listdir(root) if os.path.isdir(root) else []:
        try:
            key = tuple(int(x) for x in v.split('.'))
        except ValueError:
            continue
        if key[0] < 10 and os.path.isfile(os.path.join(root, v, 'facts.json')):
            vs.append((key, v))
    return [v for _, v in sorted(vs)]


def blade(path, studio, export):
    cmd = [sys.executable, '-I', os.path.join(HERE, 'check_all.py'), '--studio', studio]
    if export:
        cmd += ['--export', export]
    cmd.append(path)
    r = subprocess.run(cmd, cwd=HERE, capture_output=True, text=True)
    text = r.stdout + r.stderr
    clean = bool(re.search(r'>>> .*: CLEAN', text))
    reasons = []
    for l in text.split('\n'):
        s = l.strip()
        if s.startswith('-> '):
            reasons.append(s[3:])
    return clean, reasons


def createdir_two(code):
    """True when a $createdir( call on the line has a second top-level argument."""
    for m in re.finditer(r'\$createdir\(', code):
        depth, quote, commas = 1, None, 0
        for ch in code[m.end():]:
            if quote:
                if ch == quote:
                    quote = None
            elif ch in ("'", '"'):
                quote = ch
            elif ch == '(':
                depth += 1
            elif ch == ')':
                depth -= 1
                if depth == 0:
                    break
            elif ch == ',' and depth == 1:
                commas += 1
        if commas:
            return True
    return False


WARN = [
    (createdir_two, 'FileOps.$createdir with a second argument: before 10 one argument, only the LAST folder is made - make them one by one'),
    (r'POSIX file|quoted form of', 'a POSIX path for the Finder or the shell: HFS (sys(9) ":") in 4.2 and 5.1.1'),
    (r'\$methodtext\.\$assign\(', 'emitted method text: the text the script writes is NOT converted'),
    (r'\$readfile\(', '$readfile: into a character variable it reads rubbish from Studio 5 on - $readcharacter'),
    (r'\$modify\(\d+\)', 'a jump to a line number: in the 4.2 build of the Executor the line numbers differ'),
    (r"['\"]\s*#", 'a literal that starts with #: where it stands for a comment sign it is ; before 10 (not converted)'),
]


def warnings(lines):
    found = []
    for n, l in enumerate(lines, 1):
        code = l if not l.lstrip().startswith(';') else ''
        if not code and re.search(r'\$modify\(\d+\)', l):
            code = l
        for rx, why in WARN:
            if code and (rx(code) if callable(rx) else re.search(rx, code)):
                found.append((n, why))
    return found


def run(src, export, outdir):
    text = open(src, encoding='utf-8').read()
    name = os.path.basename(src)
    already = text.lstrip().startswith(';')
    lines = text.replace('\r\n', '\n').replace('\r', '\n').split('\n') if already else convert(text)
    plain = [l for l in lines if not re.match(r'^;\s*STUDIO:', l)]
    tmpdir = tempfile.mkdtemp(prefix='convert_script_b10_')
    tmp = os.path.join(tmpdir, name)
    open(tmp, 'w', encoding='utf-8').write('\n'.join(plain))
    vs = profiles_before10()
    res = {v: blade(tmp, v, export) for v in vs}
    lowest = None
    for i, v in enumerate(vs):
        if all(res[w][0] for w in vs[i:]):
            lowest = v
            break
    print('convert_script_b10: ' + name + (' (already ; - only bladed)' if already else ''))
    for v in vs:
        clean, reasons = res[v]
        print('  %-7s %s' % (v, 'CLEAN' if clean else 'FAIL'))
        if not clean:
            seen = []
            for r in reasons:
                if r not in seen:
                    seen.append(r)
            for r in seen[:6]:
                print('            ' + r[:160])
            if len(seen) > 6:
                print('            ... %d more' % (len(seen) - 6))
    print('  lowest: ' + (lowest or 'none - no profile before 10 passes'))
    grouped = {}
    for n, why in warnings(plain):
        grouped.setdefault(why, []).append(n)
    for why, ns in grouped.items():
        shown = ', '.join(str(n) for n in ns[:8]) + (' ... (%d)' % len(ns) if len(ns) > 8 else '')
        print('  WARN line%s %s: %s' % ('s' if len(ns) > 1 else '', shown, why))
    if already:
        return lowest
    final = header_fix(plain, name, lowest or '?')
    base = name[:-4] if name.endswith('.txt') else name
    m = re.match(r'^(.*?)(_v\d+)$', base)
    out_name = (m.group(1) + '_b10' + m.group(2) if m else base + '_b10') + '.txt'
    os.makedirs(outdir, exist_ok=True)
    out = os.path.join(outdir, out_name)
    open(out, 'w', encoding='utf-8').write('\n'.join(final))
    print('  written: ' + out + ' (%d lines)' % len(final))
    if lowest:
        clean, reasons = blade(out, lowest, export)
        print('  the draft itself, with its STUDIO line: ' + ('CLEAN' if clean else 'FAIL - ' + '; '.join(reasons[:3])))
    return lowest


def selftest():
    src = ['# GENERATOR: demo v2 - a demo', '# CREATES:  nothing', '# RUNS-IN:  EXECUTOR 1.0', '# STUDIO:   10.22', '#',
           "Calculate text as 'a ## b' ## the literal stays", 'Calculate #S1 as #T', '\t# indented comment',
           'Quit method result', '## ===== JUMP LINKS 1.0 =====', '# Do Lib.$classes.C ## 01 the class']
    want = ['; GENERATOR: demo v2 - a demo', '; CREATES:  nothing', '; RUNS-IN:  EXECUTOR 1.0', '; STUDIO:   10.22', ';',
            "Calculate text as 'a ## b' ;; the literal stays", 'Calculate #S1 as #T', '\t; indented comment',
            'Quit method result', ';; ===== JUMP LINKS 1.0 =====', '; Do Lib.$classes.C ;; 01 the class']
    got = convert('\n'.join(src))
    ok = got == want
    for a, b in zip(want, got):
        if a != b:
            print('  want ' + a + '\n  got  ' + b)
    h = header_fix([l for l in got if not l.startswith('; STUDIO')], 'demo_v2.txt', '5.1.1')
    h2 = header_fix(convert("# GENERATOR: demo v2 \u2014 x\nCalculate result as con('run ',#T,' \u2014 demo v2',kCr)"), 'demo_v2.txt', '4.2')
    ok2 = h2[-1] == "Calculate result as con('run ',#T,' - demo_b10 v2',kCr)" and h[0].startswith('; GENERATOR: demo_b10 v2') and h[3] == '; STUDIO:   5.1.1' and h[5].startswith('; CONVERTED')
    w = warnings(['Do FileOps.$createdir(con(a,sys(9)),kTrue)', '; FileOps.$createdir(x,kTrue) in a comment', 'Do FileOps.$createdir(con(a,sys(9)))',
                  "Calculate n as $root.$runapplescript(con('reveal POSIX file \"',p,'\"'),a)"])
    ok3 = [n for n, _ in w] == [1, 4]
    print('convert_script_b10 selftest: convert %s, header %s, warnings %s' % ('ok' if ok else 'FAIL', 'ok' if ok2 else 'FAIL', 'ok' if ok3 else 'FAIL'))
    return ok and ok2 and ok3


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('script', nargs='?')
    ap.add_argument('--export')
    ap.add_argument('--out', default='.')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if not a.script:
        ap.error('a script, or --selftest')
    run(a.script, a.export, a.out)
