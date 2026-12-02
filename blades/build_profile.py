#!/usr/bin/env python3
"""
Profile builder -- the blades for ANOTHER Omnis Studio version, built from the
help of that version.

Usage:
  python3 build_profile.py --help-root <help folder> [--name <version>]
                           [--export <library export> ...]

  --help-root   the unpacked help of the version: the folder holding
                `commands`, `functions` and `notation` (or the one above it).
  --name        the profile name; default: the version the help's index page
                names ('Omnis Studio 8.1.7' -> 8.1.7).
  --export      as for build_notation_vocab.py: libraries whose own methods
                the vocabulary should know.

Writes  profiles/<name>/  beside this script:

  omnis_command_table.txt, omnis_constants_table.txt, omnis_error_table.txt,
  omnis_reserved_table.txt, functions.txt, function_arity.txt
                    build_tables.py, from that help
  notation_vocab.json
                    build_notation_vocab.py, from that help
  facts.json        what the help does NOT say and a blade needs: the comment
                    signs and the method line limit of the version, each with
                    its source (FACTS below). A fact nobody measured or was
                    told reads "unknown"; check_all reports it.

Use the profile:
  # STUDIO: 8.1.7          in the script header (or `; STUDIO: 8.1.7`), or
  python3 check_all.py --studio 8.1.7 [--export <root>] <script.txt>

No STUDIO line and no --studio: the files beside the blades, Studio 10.22.

Then run the selftest in the profile:
  python3 check_all.py --selftest --studio <name> [--export <Executor export>]
The probes are written for 10.22. A probe that finds something else under the
new tables is a FAIL until someone has looked at it; what was looked at and
accepted goes into profiles/<name>/selftest.json, a row and a reason per probe
(BLADES_SETUP 5z6).
"""
import argparse, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))

# What the help does not say. Matched by the LONGEST version prefix: '4.2'
# serves 4.2 and 4.2.1, '6' serves 6.1.2. Every value carries its source;
# 'author' means told by the author of the Executor, not measured here.
# Lore: OMNIS_LORE.md 6.3 (method lines), 11.8 (comment signs).
FACTS = {
    '4.2':   {'comment': (';', 'measured, 4.2 (lore 11.8)'),
              'method_lines': (240, 'measured, 4.2 (lore 6.3)')},
    '4.3':   {'comment': (';', 'author: # since Studio 10 (lore 11.8)'),
              'method_lines': (1024, 'measured, 4.3.2.1 Windows (lore 6.3)')},
    '5':     {'comment': (';', 'author: # since Studio 10 (lore 11.8)'),
              'method_lines': (1024, 'measured, 5.1.1.3 Windows (lore 6.3)')},
    '6':     {'comment': (';', 'author: # since Studio 10 (lore 11.8)'),
              'method_lines': (32767, 'measured, 6.1 Windows (lore 6.3)')},
    '8':     {'comment': (';', 'author: # since Studio 10 (lore 11.8)'),
              'method_lines': (32767, 'measured, 8.1 Windows (lore 6.3)')},
    '10.22': {'comment': ('#', 'measured, 10.22 (lore 11.8)'),
              'method_lines': (32767, 'measured, 10.22 (lore 6.3)')},
    '11':    {'comment': ('#', 'author: # since Studio 10 (lore 11.8)'),
              'method_lines': (32767, 'measured, 11.0 macOS (lore 6.3)')},
}
FACT_KEYS = ('comment', 'method_lines')


def facts_for(version):
    """-> {key: {'value': v, 'source': s}}; the longest matching prefix wins."""
    best = ''
    for k in FACTS:
        if (version == k or version.startswith(k + '.')) and len(k) > len(best):
            best = k
    out = {}
    for key in FACT_KEYS:
        if best and key in FACTS[best]:
            v, src = FACTS[best][key]
            out[key] = {'value': v, 'source': src, 'from': best}
        else:
            out[key] = {'value': 'unknown', 'source': 'nobody measured or told it'}
    return out


def help_root(path):
    if os.path.isdir(os.path.join(path, 'commands')):
        return path
    sub = os.path.join(path, 'omnis')
    return sub if os.path.isdir(os.path.join(sub, 'commands')) else None


def help_version(root):
    p = os.path.join(root, 'index.htm')
    t = open(p, encoding='utf-8', errors='replace').read() if os.path.isfile(p) else ''
    m = re.search(r'Omnis Studio (\d+(?:\.\d+)+)', t)
    return m.group(1) if m else None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[1])
    ap.add_argument('--help-root', required=True)
    ap.add_argument('--name')
    ap.add_argument('--export', action='append', default=[])
    a = ap.parse_args()

    root = help_root(a.help_root)
    if not root:
        print(f'NOT A HELP FOLDER: {a.help_root} holds no `commands` folder')
        return 2
    version = help_version(root)
    name = a.name or version
    if not name:
        print('the help does not name its version -- give --name <version>')
        return 2
    if not re.fullmatch(r'\d+(\.\d+)*', name):
        print(f'profile name {name!r}: digits and points only (8.1.7)')
        return 2
    out = os.path.join(HERE, 'profiles', name)
    os.makedirs(out, exist_ok=True)
    print(f'profile {name}: help {version or "?"} at {root}\n')

    r = subprocess.run([sys.executable, os.path.join(HERE, 'build_tables.py'),
                        '--help-root', root, '--out', out])
    if r.returncode:
        return r.returncode
    cmd = [sys.executable, os.path.join(HERE, 'build_notation_vocab.py'),
           '--help-root', root, '--out', os.path.join(out, 'notation_vocab.json')]
    for e in a.export:
        cmd += ['--export', e]
    print()
    r = subprocess.run(cmd)
    if r.returncode:
        return r.returncode

    facts = facts_for(name)
    doc = {'studio': name, 'help_version': version, 'facts': facts}
    with open(os.path.join(out, 'facts.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(doc, fh, indent=1, sort_keys=True)
        fh.write('\n')
    print('\nfacts.json')
    for k, v in facts.items():
        print(f'  {k:14} {v["value"]!s:8} {v["source"]}')
    if any(v['value'] == 'unknown' for v in facts.values()):
        print('  an unknown fact is NOT checked; check_all says so on every run')
    print(f'\nnext: python3 check_all.py --selftest --studio {name} [--export <Executor export>]')
    return 0


if __name__ == '__main__':
    sys.exit(main())
