"""List ideology keys that loaded script references but the mod never defines. Read-only.

    python3 .claude/tools/check_ig_ideologies.py            # missing keys, grouped by definition
    python3 .claude/tools/check_ig_ideologies.py --all      # also list references inside dead or shadowed blocks
    python3 .claude/tools/check_ig_ideologies.py --vanilla <game dir>   # default: Steam path on Forge

`common/ideologies` is a replace_path, so a vanilla ideology the mod does not re-define does not
exist. Vanilla script outside the replace_paths still loads, and some of it adds, removes or tests such
ideologies. This tool works out which script loads and reports every reference to an undefined key.

What loads
  - every mod file under common/ and events/;
  - every vanilla file under common/ and events/ whose folder is not a replace_path (non-recursive, as
    metadata.json lists sub-folders one by one) and that has no mod file of the same relative path.
Which definition wins (per database folder, e.g. common/scripted_effects)
  - a `REPLACE:key` / `REPLACE_OR_CREATE:key` block anywhere in the folder shadows every plain `key`
    block of that folder (vanilla or mod); the last REPLACE read is taken as the winner;
  - events and on_actions have no keywords; every loaded block counts.
Reachability (heuristic, reported per reference)
  - DEAD-GUARD: the winning block's trigger / possible / is_shown / potential / visible holds a bare
    `always = no`;
  - for a scripted effect or trigger, CALLERS counts live winning blocks that call it (`name = yes`,
    `name = {`) anywhere in loaded script; 0 means unreachable unless the engine calls it by name.
A clean run says the loaded script names no undefined ideology; the game's error.log is the real test.
Exit code 1 when a reference in a live (not dead-guarded) winning block names an undefined key.
"""
import os
import re
import sys
from collections import defaultdict

MOD = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
VANILLA = os.path.expanduser('~/.steam/steam/steamapps/common/Victoria 3/game')
ROOTS = ('common', 'events')
KEYWORD = re.compile(r'^(INJECT|REPLACE|TRY_INJECT|TRY_REPLACE|INJECT_OR_CREATE|REPLACE_OR_CREATE):')
TOKEN = re.compile(r'#[^\n]*|"(?:[^"\\\n]|\\.)*"|[{}=]|[^\s{}"#=]+')
# every `ideology:ideology_x` scope lookup, plus the bare forms `add_ideology = ideology_x`,
# `remove_ideology = ideology_x`, `has_ideology = ideology_x`
REF = re.compile(r'(?:ideology:|\b(?:add|remove|has)_ideology\s*=\s*)(ideology_[A-Za-z0-9_]+)')
GUARD = re.compile(r'\b(trigger|possible|is_shown|potential|visible|is_valid)\s*=\s*\{\s*always\s*=\s*no\s*\}')
NO_KEYWORD_FOLDERS = ('events', 'common/on_actions', 'common/history')


def replace_paths():
    import json
    with open(os.path.join(MOD, '.metadata', 'metadata.json'), encoding='utf-8-sig') as f:
        return {p.strip('/') for p in json.load(f)['game_custom_data']['replace_paths']}


def files_under(base):
    out = {}
    for root in ROOTS:
        for dp, _, fns in os.walk(os.path.join(base, root)):
            for fn in fns:
                if fn.endswith('.txt'):
                    p = os.path.join(dp, fn)
                    out[os.path.relpath(p, base).replace('\\', '/')] = p
    return out


def read_text(path):
    with open(path, 'rb') as f:
        return f.read().decode('utf-8-sig', errors='replace')


def parse(path):
    """Top-level `key = { ... }` blocks: (key, start line, body tokens joined, comments dropped)."""
    text = read_text(path)
    out, depth, key, start, buf, prev = [], 0, None, 0, [], []
    for m in TOKEN.finditer(text):
        tok = m.group(0)
        if tok.startswith('#'):
            continue
        if depth == 0:
            if tok == '{':
                if len(prev) >= 2 and prev[-1] == '=':
                    key, start, buf = prev[-2], text.count('\n', 0, m.start()) + 1, ['{']
                depth = 1
            elif tok != '}':
                prev = (prev + [tok])[-2:]
        else:
            buf.append(tok)
            if tok == '{':
                depth += 1
            elif tok == '}':
                depth -= 1
                if depth == 0:
                    if key is not None:
                        out.append((key, start, ' '.join(buf)))
                    key, buf, prev = None, [], []
    return out


def folder_of(rel):
    parts = rel.split('/')
    if parts[0] == 'events':
        return 'events'
    return '/'.join(parts[:2])


def main():
    args = sys.argv[1:]
    show_all = '--all' in args
    vanilla = VANILLA
    if '--vanilla' in args:
        vanilla = args[args.index('--vanilla') + 1]
    rp = replace_paths()
    mod_files = files_under(MOD)
    van_files = files_under(vanilla)
    loaded = [('mod', r, p) for r, p in mod_files.items()]
    for r, p in van_files.items():
        if r in mod_files or os.path.dirname(r) in rp:
            continue
        loaded.append(('vanilla', r, p))

    defined = set()
    for r, p in mod_files.items():
        if r.startswith('common/ideologies/'):
            for key, _, _ in parse(p):
                defined.add(KEYWORD.sub('', key))

    # collect blocks; resolve REPLACE shadowing per folder
    allb = []  # (folder, bare key, keyword?, origin, rel, line, text)
    for origin, r, p in sorted(loaded, key=lambda x: (x[1].split('/')[-1], x[0] == 'mod')):
        folder = folder_of(r)
        for key, line, body in parse(p):
            kw = KEYWORD.match(key)
            allb.append((folder, KEYWORD.sub('', key), kw.group(1) if kw else '', origin, r, line, body))
    replaced = {}
    for b in allb:
        if b[2] in ('REPLACE', 'REPLACE_OR_CREATE', 'TRY_REPLACE') and not b[0].startswith(NO_KEYWORD_FOLDERS):
            replaced[(b[0], b[1])] = b
    live, shadowed = [], []
    for b in allb:
        if (b[0], b[1]) in replaced and replaced[(b[0], b[1])] is not b:
            shadowed.append(b)
        else:
            live.append(b)

    # callers of scripted effects / triggers among live blocks
    callable_names = {b[1] for b in live if b[0] in ('common/scripted_effects', 'common/scripted_triggers')}
    callers = defaultdict(int)
    call_re = re.compile(r'(?<![A-Za-z0-9_:.])([A-Za-z_][A-Za-z0-9_]*) = (?:yes|\{)')
    for b in live:
        if GUARD.search(b[6]):
            continue
        for name in set(call_re.findall(b[6])):
            if name in callable_names and name != b[1]:
                callers[name] += 1

    bad = 0
    rows = []
    for b in live + (shadowed if show_all else []):
        refs = sorted({k for k in REF.findall(b[6]) if k not in defined})
        if not refs:
            continue
        state = 'SHADOWED' if b in shadowed else ('DEAD-GUARD' if GUARD.search(b[6]) else 'LIVE')
        extra = ''
        if b[0] in ('common/scripted_effects', 'common/scripted_triggers') and state != 'SHADOWED':
            extra = f' callers={callers.get(b[1], 0)}'
            if callers.get(b[1], 0) == 0 and state == 'LIVE':
                state = 'NO-CALLER'
        if state == 'LIVE':
            bad += 1
        if state in ('LIVE', 'NO-CALLER') or show_all:
            kw = f'{b[2]}:' if b[2] else ''
            rows.append(f'{state:10} {b[3]:7} {b[4]}:{b[5]} {kw}{b[1]}{extra}\n           -> {", ".join(refs)}')
    print(f'{len(defined)} ideologies defined in mod common/ideologies; {len(loaded)} script files load '
          f'({sum(1 for x in loaded if x[0] == "vanilla")} vanilla).')
    for row in rows:
        print(row)
    missing = sorted({k for b in live for k in REF.findall(b[6]) if k not in defined})
    print(f'{bad} live block(s) name an undefined ideology; undefined keys in loaded winning blocks: '
          f'{len(missing)}' + (f' ({", ".join(missing)})' if missing else ''))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
