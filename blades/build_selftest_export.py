#!/usr/bin/env python3
"""
Selftest export builder -- cuts the frozen export the selftest runs against.

Usage:
  python3 build_selftest_export.py --export <Executor export> [--source <label>]

  --export   an unpacked export of the Executor (the folder holding
             library.json), e.g. from lbsexport
  --source   what to write as the origin into SOURCE.txt, e.g. the zip name
             `Executor_2026-11-10_11-03-50`; default: the build from the
             library's $userinfo

Writes  selftest_export/Executor/  and  selftest_export/SOURCE.txt  beside
this script, replacing what stands there.

Why: the probes in NEEDS_EXPORT (check_all.py; thirteen in 091, fourteen since 094) check jump lines,
generated bodies and calls of the Executor's own methods, so they need an
Executor export. They test the BLADES, not the library: a fresh export adds
nothing to them, and one that keeps moving makes their rows drift. So
`check_all.py --selftest` without --export runs against this frozen cut, in
every project, and a project that never touches the Executor needs no
Executor export at all.

How: run those probes against the full export and keep their finding lines
('->', '..', '>>>') as the reference. Then take parts away and keep each
removal only when every probe still prints exactly the same lines:
  1. each class folder, one at a time
  2. in each class kept: its objs/ and bobjs/ as a whole, then each object
  3. every method file (.omh) no probe names, in one step; then each .omh
     left, one at a time
Measured 2026-11-10 (thread 091) on `Executor_2026-11-10_11-03-50`: 772 files,
14 MB -> 16 files, 184 KB (classes ExecutorConsole, ExecutorMenu, Tool, no
objects, nine methods, library.json); under two minutes.

Run it again when a probe that needs the export is added or changed, or when
check_all.py --selftest --export <fresh export> stops agreeing with the
frozen one. A cut is only as good as the probes that defined it: a new probe
may need a part this cut left out, and then it fails against the frozen
export while it passes against a full one -- that is the signal.
"""
import os, re, sys, shutil, subprocess, datetime, json
import importlib.util
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_ROOT = os.path.join(HERE, 'selftest_export')
OUT = os.path.join(OUT_ROOT, 'Executor')

spec = importlib.util.spec_from_file_location('check_all', os.path.join(HERE, 'check_all.py'))
CA = importlib.util.module_from_spec(spec)
spec.loader.exec_module(CA)
PROBES = sorted(CA.NEEDS_EXPORT)


def take(args, opt):
    if opt in args:
        i = args.index(opt)
        val = args[i + 1] if i + 1 < len(args) else None
        return val, args[:i] + args[i + 2:]
    return None, args


def one(probe, export):
    r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'check_all.py'),
                        '--facts-off', '--export', export,
                        os.path.join(HERE, probe + '.txt')],
                       capture_output=True, text=True)
    txt = ((r.stdout or '') + (r.stderr or '')).replace(export, '<export>')
    return [l.strip() for l in txt.split('\n')
            if re.match(r'^\s+(->|\.\.) ', l) or l.startswith('>>>')]


def rows(export):
    with ThreadPoolExecutor(16) as ex:
        return dict(zip(PROBES, ex.map(lambda p: one(p, export), PROBES)))


class Cutter:
    def __init__(self, ref):
        self.ref = ref
        self.trash = OUT_ROOT + '.trash'
        if os.path.exists(self.trash):
            shutil.rmtree(self.trash)
        os.makedirs(self.trash)
        self.n = 0

    def without(self, rels):
        """move rels out; keep them out when every probe prints the same"""
        moved = []
        for rel in rels:
            self.n += 1
            dst = os.path.join(self.trash, str(self.n))
            shutil.move(os.path.join(OUT, rel), dst)
            moved.append((rel, dst))
        if rows(OUT) == self.ref:
            return True
        for rel, dst in moved:
            shutil.move(dst, os.path.join(OUT, rel))
        return False

    def done(self):
        shutil.rmtree(self.trash)


def main():
    args = sys.argv[1:]
    export, args = take(args, '--export')
    source, args = take(args, '--source')
    if not export or not os.path.isfile(os.path.join(export, 'library.json')):
        print(__doc__.split('Why:')[0].rstrip())
        print("\n--export must be an unpacked library export (the folder with library.json)")
        return 2
    export = os.path.abspath(export)
    if not source:
        try:
            ui = json.load(open(os.path.join(export, 'library.json'),
                                encoding='utf-8'))['properties']['userinfo']
            source = ui or os.path.basename(export)
        except (OSError, KeyError, ValueError):
            source = os.path.basename(export)

    ref = rows(export)
    bad = [p for p, r in ref.items() if not r]
    if bad:
        print("REFUSED -- no output from: " + ', '.join(bad))
        return 1
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT_ROOT, exist_ok=True)
    shutil.copytree(export, OUT)
    c = Cutter(ref)

    for cls in sorted(os.listdir(OUT)):
        if os.path.isdir(os.path.join(OUT, cls)):
            print(f"class {cls}: {'out' if c.without([cls]) else 'KEPT'}", flush=True)

    for cls in sorted(os.listdir(OUT)):
        for sub in ('objs', 'bobjs'):
            rel = os.path.join(cls, sub)
            if not os.path.isdir(os.path.join(OUT, rel)):
                continue
            if c.without([rel]):
                print(f"  {rel}: out", flush=True)
                continue
            for o in sorted(os.listdir(os.path.join(OUT, rel))):
                if c.without([os.path.join(rel, o)]):
                    pass
            print(f"  {rel}: {len(os.listdir(os.path.join(OUT, rel)))} object(s) KEPT", flush=True)

    named = ''.join(open(os.path.join(HERE, p + '.txt'), encoding='utf-8',
                         errors='replace').read() for p in PROBES).lower()

    def omh(pred):
        got = []
        for dp, _dn, fn in os.walk(OUT):
            for f in fn:
                if f.endswith('.omh') and pred(f[:-4].lower()):
                    got.append(os.path.relpath(os.path.join(dp, f), OUT))
        return sorted(got)

    quiet = omh(lambda m: m not in named)
    if quiet and not c.without(quiet):
        for rel in quiet:
            c.without([rel])
    for rel in omh(lambda m: True):
        c.without([rel])
    c.done()

    final = rows(OUT)
    files = sum(len(fn) for _dp, _dn, fn in os.walk(OUT))
    size = sum(os.path.getsize(os.path.join(dp, f))
               for dp, _dn, fn in os.walk(OUT) for f in fn)
    with open(os.path.join(OUT_ROOT, 'SOURCE.txt'), 'w', encoding='utf-8') as fh:
        fh.write(f"{source}, cut {datetime.date.today().isoformat()} by build_selftest_export.py\n")
        fh.write(f"{files} files, {size} bytes. What the {len(PROBES)} probes that need an "
                 f"export read, nothing else.\nProbes: {', '.join(PROBES)}\n")
        fh.write("Not a library to check scripts against: pass the export of the target "
                 "library for that (check_all.py --export).\n")
    same = final == ref
    print(f"\n{files} files, {size} bytes -> {OUT}")
    print(f">>> {'IDENTICAL' if same else 'DIFFERENT'}: the probes against the cut "
          f"{'print what they print against the full export' if same else 'do NOT match the full export -- do not use it'}")
    return 0 if same else 1


if __name__ == '__main__':
    sys.exit(main())
