"""List ideology keys that loaded script references but the mod never defines. Read-only.

    python3 .claude/tools/check_ig_ideologies.py            # references in reachable definitions
    python3 .claude/tools/check_ig_ideologies.py --all      # also unreachable, dead-guarded and shadowed ones
    python3 .claude/tools/check_ig_ideologies.py --vanilla <game dir>   # default: the Steam path on Forge

`common/ideologies` is a replace_path, so a vanilla ideology the mod does not re-define does not
exist. Vanilla script outside the replace_paths still loads, and some of it adds, removes or tests such
ideologies. This tool works out which script loads and reports every reference to an undefined key.

What counts as a reference
  - any `ideology:ideology_x` scope lookup;
  - any `ideology_x` on the right of `=` (add_/remove_/has_/set_core_ideology, `ideology = ` in
    create_character and templates, add_/remove_character_ideology, scripted-effect parameters such
    as `FROM = ideology_x`);
  - every member of an `ideologies = { }` or `character_ideologies = { }` list.
  Localization keys (`text = ideology_x_tt`, desc, custom_tooltip, ...) and values that are not ideologies (`ideology_x_valid_trigger`, ...) are skipped when the key is a
  scripted trigger, effect or script value name.
What loads
  - every mod .txt file under common/, events/ and gfx/portraits/, and every mod .gui file;
  - the same vanilla files when their folder is not a replace_path (non-recursive, as metadata.json
    lists sub-folders one by one) and no mod file has the same relative path.
Which definition wins (per folder, e.g. common/scripted_effects)
  - a `REPLACE:key` / `TRY_REPLACE:key` / `REPLACE_OR_CREATE:key` block shadows every plain `key`
    block of that folder (vanilla or mod); the last one in load order wins;
  - events, on_actions, history and gui have no keywords; every loaded block counts.
Reachability (heuristic)
  - DEAD-GUARD: the block's own top-level trigger / possible / is_shown / potential / visible /
    is_valid is `{ always = no }`;
  - a scripted effect or trigger is REACHABLE when a reachable block calls it (`name = yes|no|{`),
    followed transitively from every other live block; otherwise UNREACHABLE (the engine may still
    call it by name: check before relying on that).
The engine logs nothing at load for an undefined `ideology:` key, so error.log does not catch these.
Exit code 1 when a reachable block names an undefined key.
"""
import json
import os
import re
import sys
from collections import defaultdict

MOD = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
VANILLA = os.path.expanduser('~/.steam/steam/steamapps/common/Victoria 3/game')
ROOTS = ('common', 'events', 'gfx/portraits', 'gui')
KEYWORD = re.compile(r'^(INJECT|REPLACE|TRY_INJECT|TRY_REPLACE|INJECT_OR_CREATE|REPLACE_OR_CREATE):')
REPLACING = ('REPLACE', 'TRY_REPLACE', 'REPLACE_OR_CREATE')
TOKEN = re.compile(r'#[^\n]*|"(?:[^"\\\n]|\\.)*"|[{}=]|[^\s{}"#=]+')
REF = re.compile(r'ideology:(ideology_\w+)|([\w.]+)\s*=\s*(ideology_\w+)')
# left-hand keys whose value is a localization key, not an ideology
LOC_KEYS = {'text', 'desc', 'custom_tooltip', 'tooltip', 'title', 'name', 'label', 'raw_text'}
LIST = re.compile(r'\b(?:character_)?ideologies\s*=\s*\{([^{}]*)\}')
GUARD_KEYS = ('trigger', 'possible', 'is_shown', 'potential', 'visible', 'is_valid')
CALL = re.compile(r'(?<![\w:.])([A-Za-z_]\w*) = (?:yes|no|\{)')
NO_KEYWORD_FOLDERS = ('events', 'common/on_actions', 'common/history', 'gui')
CALLABLE = ('common/scripted_effects', 'common/scripted_triggers')
NAMED = CALLABLE + ('common/script_values',)


def replace_paths():
    with open(os.path.join(MOD, '.metadata', 'metadata.json'), encoding='utf-8-sig') as f:
        return {p.strip('/') for p in json.load(f)['game_custom_data']['replace_paths']}


def files_under(base):
    out = {}
    for root in ROOTS:
        for dp, _, fns in os.walk(os.path.join(base, root)):
            for fn in fns:
                if fn.endswith('.gui' if root == 'gui' else '.txt'):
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
                else:
                    key, start, buf = '<anonymous>', text.count('\n', 0, m.start()) + 1, ['{']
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
                    out.append((key, start, ' '.join(buf)))
                    key, buf, prev = None, [], []
    return out


def dead_guarded(body):
    """True when a top-level guard of the block is `{ always = no }` (body starts with its own '{')."""
    toks = body.split(' ')
    depth = 0
    for i, t in enumerate(toks):
        if t == '{':
            depth += 1
        elif t == '}':
            depth -= 1
        elif depth == 1 and t in GUARD_KEYS and toks[i + 1:i + 7] == ['=', '{', 'always', '=', 'no', '}']:
            return True
    return False


def folder_of(rel):
    parts = rel.split('/')
    if parts[0] in ('events', 'gui'):
        return parts[0]
    return '/'.join(parts[:2])


def main():
    args = sys.argv[1:]
    show_all = '--all' in args
    vanilla = VANILLA
    if '--vanilla' in args:
        i = args.index('--vanilla')
        if i + 1 >= len(args):
            sys.exit('--vanilla needs the game folder')
        vanilla = args[i + 1]
    if not os.path.isdir(os.path.join(vanilla, 'common')):
        sys.exit(f'vanilla game folder not found: {vanilla}/common (pass --vanilla <game dir>)')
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

    # load order inside a folder: file name, mod after vanilla on a tie
    allb = []  # (folder, bare key, keyword, origin, rel, line, body)
    for origin, r, p in sorted(loaded, key=lambda x: (folder_of(x[1]), x[1].split('/')[-1], x[0] == 'mod')):
        folder = folder_of(r)
        for key, line, body in parse(p):
            kw = KEYWORD.match(key)
            allb.append((folder, KEYWORD.sub('', key), kw.group(1) if kw else '', origin, r, line, body))
    winner = {}
    for b in allb:
        if b[2] in REPLACING and not b[0].startswith(NO_KEYWORD_FOLDERS):
            winner[(b[0], b[1])] = b
    live = [b for b in allb if winner.get((b[0], b[1]), b) is b]
    shadowed = [b for b in allb if winner.get((b[0], b[1]), b) is not b]

    named = {b[1] for b in live if b[0] in NAMED}

    def refs(body):
        keys = set()
        for a, lhs, v in REF.findall(body):
            if a:
                keys.add(a)
            elif lhs not in LOC_KEYS:
                keys.add(v)
        for inner in LIST.findall(body):
            keys.update(t for t in inner.split() if t.startswith('ideology_'))
        return sorted(k for k in keys if k not in defined and k not in named)

    # transitive reachability of scripted effects and triggers
    callable_blocks = defaultdict(list)
    for b in live:
        if b[0] in CALLABLE:
            callable_blocks[b[1]].append(b)
    reached = set()
    todo = [b for b in live if b[0] not in CALLABLE and not dead_guarded(b[6])]
    seen = set(id(b) for b in todo)
    while todo:
        b = todo.pop()
        for name in set(CALL.findall(b[6])):
            if name in callable_blocks and name not in reached:
                reached.add(name)
                for cb in callable_blocks[name]:
                    if id(cb) not in seen:
                        seen.add(id(cb))
                        todo.append(cb)

    bad, rows = 0, []
    for b in live + shadowed:
        keys = refs(b[6])
        if not keys:
            continue
        if b in shadowed:
            state = 'SHADOWED'
        elif dead_guarded(b[6]):
            state = 'DEAD-GUARD'
        elif b[0] in CALLABLE and b[1] not in reached:
            state = 'UNREACHABLE'
        else:
            state = 'LIVE'
            bad += 1
        if state == 'LIVE' or show_all:
            kw = f'{b[2]}:' if b[2] else ''
            rows.append((state, f'{state:11} {b[3]:7} {b[4]}:{b[5]} {kw}{b[1]}\n            -> {", ".join(keys)}'))
    print(f'{len(defined)} ideologies defined in mod common/ideologies; {len(loaded)} files load '
          f'({sum(1 for x in loaded if x[0] == "vanilla")} vanilla).')
    order = ['LIVE', 'UNREACHABLE', 'DEAD-GUARD', 'SHADOWED']
    for _, row in sorted(rows, key=lambda r: order.index(r[0])):
        print(row)
    counts = defaultdict(int)
    for s, _ in rows:
        counts[s] += 1
    if show_all:
        print('blocks naming an undefined ideology: ' + ', '.join(f'{s} {counts[s]}' for s in order))
    print(f'{bad} reachable block(s) name an undefined ideology.')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
