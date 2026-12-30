#!/usr/bin/env python3
"""The game's own check for variables and flags, without the game: "is set but is never used", "is used but is never set".

    python3 .claude/tools/check_variables.py          what the game would report, and what the register is missing
    python3 .claude/tools/check_variables.py --fix    write the register again (common/scripted_effects/cwp_variable_register_effects.txt)

The game does not look into windows and texts, and it counts what a shared effect stores for every caller. So it reports names
that are in order. The register is an effect that never runs and names them on the missing side. Into it go
  - by itself: a variable that a window or a text reads;
  - from .claude/tools/variables_kept.tsv, with a reason: everything else that is meant to be so.
A name that is in neither is a fault or a leftover: something should read it and does not, or it can be deleted.
It also finds what the game never says: a window or a text that reads a cwp_ variable which no script sets, and so shows nothing.

How the game counts (checked against the 470 lines of the error log of e7a6b0dcc, all of them found and no other cwp_ name):
an effect with parameters counts only as it is called, with the values of the call; an effect without parameters counts even if
nothing calls it; a trigger counts only if something calls it. Changing, clearing and removing a variable count as reading it.
Conditions do not matter: a block behind "always = no" counts. Names of vanilla content that vanilla itself leaves open are not
looked at.
"""
import collections
import fnmatch
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
REGISTER = 'common/scripted_effects/cwp_variable_register_effects.txt'
KEPT = '.claude/tools/variables_kept.tsv'
BRACE = re.compile(r'[{}]')
CALL = re.compile(r'(?<![\w:.$|])([\w$]+)\s*\??=\s*(yes|no|\{)')
ARGUMENT = re.compile(r'(\w+)\s*=\s*("[^"]*"|[^\s{}]+)')
OBJECT = re.compile(r'([\w:.\-]+)\s*=\s*\{')
IN = r'\s*=\s*\{[^{}]*?\bname\s*=\s*([\w$]+)'
# what -> pattern with two groups: the store (_global, _local or nothing) and the name
SETS = {
    'variable': [re.compile(r'\bset(_global|_local)?_variable' + IN), re.compile(r'\bset(_global|_local)?_variable\s*=\s*([\w$]+)')],
    'list': [re.compile(r'\badd_to(_global|_local)?_variable_list' + IN)],
}
READS = {
    'variable': [re.compile(r'\bhas(_global|_local)?_variable\s*=\s*([\w$]+)'),
                 re.compile(r'\b(global_|local_)?var:([\w$]+)'),
                 re.compile(r'\bremove(_global|_local)?_variable\s*=\s*([\w$]+)'),
                 re.compile(r'\b(?:change|clamp|round)(_global|_local)?_variable' + IN)],
    'list': [re.compile(r'\bhas(_global|_local)?_variable_list\s*=\s*([\w$]+)'),
             re.compile(r'\bclear(_global|_local)?_variable_list\s*=\s*([\w$]+)'),
             re.compile(r'\bremove_list(_global|_local)?_variable' + IN),
             re.compile(r'\b(?:is_target_in|has|any_in)(_global|_local)?_variable_list(?:_size)?' + IN),
             re.compile(r'\b(global_|local_)?variable_list_size' + IN),
             re.compile(r'()\bvariable\s*=\s*([\w$]+)')],
}
FLAG_SET = re.compile(r'\bvalue\s*=\s*flag:([\w$]+)')
FLAG = re.compile(r'\bflag:([\w$]+)')
HOLDER = re.compile(r'\bname\s*=\s*([\w$]+)\s+value\s*=\s*flag:([\w$]+)')
QUOTED = re.compile(r"'(\w+)'")
ASKED = re.compile(r"(?:\bVar|\bGetList|\bGetGlobalVariable|\bGetGlobalList)\(\s*'(cwp_\w+)'")


def read(path):
    with open(path, encoding='utf-8-sig', errors='replace') as f:
        text = f.read()
    return re.sub(r'"[^"\n]*"|#[^\n]*', lambda m: m.group() if m.group()[0] == '"' else '', text) if '#' in text else text


def close(text, i):
    depth = 0
    for m in BRACE.finditer(text, i):
        depth += 1 if m.group() == '{' else -1
        if not depth:
            return m.start()
    return len(text)


def objects(text):
    i = 0
    while True:
        m = OBJECT.search(text, i)
        if not m:
            return
        end = close(text, m.end() - 1)
        yield m.group(1).split(':')[-1], text[m.end():end]
        i = end + 1


class Script:
    """Everything the game counts: name -> set of (source, store, variable or list)."""

    def __init__(self, root=ROOT):
        self.root = root
        self.sets, self.reads = collections.defaultdict(set), collections.defaultdict(set)
        self.flag_sets, self.flag_reads = collections.defaultdict(set), collections.defaultdict(set)
        self.holders = collections.defaultdict(set)
        self.defs, self.seen, self.todo = {}, set(), []
        shared = ('common/scripted_effects/', 'common/scripted_triggers/')
        others = []
        for d in ('common', 'events'):
            for p in sorted(glob.glob(os.path.join(root, d, '**', '*.txt'), recursive=True)):
                rel = os.path.relpath(p, root).replace(os.sep, '/')
                if rel == REGISTER:
                    continue
                if not rel.startswith(shared):
                    others.append((rel, p))
                    continue
                for name, body in objects(read(p)):
                    self.defs[name] = (body, rel)
        for rel, p in others:
            self.scan(read(p), rel)
        for name, (body, rel) in self.defs.items():
            if '$' not in body and rel.startswith(shared[0]):
                self.call(name, ())
        self.follow()

    def follow(self):
        while self.todo:
            name, args = self.todo.pop()
            body, rel = self.defs[name]
            for k, v in args:
                body = body.replace('$' + k + '$', v.strip('"'))
            self.scan(body, rel)

    def add_effects(self, text, rel):
        for name, body in objects(text):
            self.defs[name] = (body, rel)
            self.call(name, ())
        self.follow()

    def call(self, name, args):
        if (name, args) not in self.seen:
            self.seen.add((name, args))
            self.todo.append((name, args))

    def scan(self, text, src):
        for table, out in ((SETS, self.sets), (READS, self.reads)):
            for what, patterns in table.items():
                for pattern in patterns:
                    for m in pattern.finditer(text):
                        if '$' not in m[2]:
                            out[m[2]].add((src, (m[1] or '').strip('_'), what))
        for m in HOLDER.finditer(text):
            if '$' not in m[2]:
                self.holders[m[2]].add(m[1])
        given = collections.Counter(m[1] for m in FLAG_SET.finditer(text))
        for name, n in collections.Counter(m[1] for m in FLAG.finditer(text)).items():
            if '$' in name:
                continue
            if given[name]:
                self.flag_sets[name].add(src)
            if n > given[name]:
                self.flag_reads[name].add(src)
        for m in CALL.finditer(text):
            if m[1] in self.defs:
                args = ()
                if m[2] == '{':
                    args = tuple(sorted(ARGUMENT.findall(text[m.end():close(text, m.end() - 1)])))
                self.call(m[1], args)

    def open_names(self):
        """kind -> {name: a (source, store, what) of the side that is there}"""
        def ours(name, where):
            return name.startswith('cwp_') or any('cwp_' in s[0] for s in where)
        return {
            'unread': {n: min(w) for n, w in self.sets.items() if n not in self.reads and ours(n, w)},
            'unset': {n: min(w) for n, w in self.reads.items() if n not in self.sets},
            'flag': {n: (min(w), '', 'flag') for n, w in self.flag_sets.items() if n not in self.flag_reads},
        }


def shown(root=ROOT):
    """(names between quotation marks in windows and texts, {variable that one of them asks for: file})"""
    names, asked = set(), {}
    for pattern in ('gui/**/*.gui', 'localization/english/**/*.yml'):
        for p in sorted(glob.glob(os.path.join(root, pattern), recursive=True)):
            text = read(p) if p.endswith('.gui') else open(p, encoding='utf-8-sig', errors='replace').read()
            names.update(QUOTED.findall(text))
            for name in ASKED.findall(text):
                asked.setdefault(name, os.path.relpath(p, root).replace(os.sep, '/'))
    return names, asked


def kept(path):
    rows = []
    with open(path, encoding='utf-8') as f:
        for line in f:
            if line.strip() and line[0] != '#':
                kind, name, reason = line.rstrip('\n').split('\t')
                rows.append((kind, name, reason))
    return rows


def sort_out(script, on_screen, asked, rows):
    """(register lines by kind, faults, kept rows that match nothing)"""
    register, faults, used = collections.defaultdict(list), [], set()

    def allowed(kind, name):
        row = next((r for r in rows if r[0] == kind and fnmatch.fnmatchcase(name, r[1])), None)
        used.add(row)
        return row

    for kind, names in script.open_names().items():
        for name in sorted(names):
            src, store, what = names[name]
            if kind == 'flag':      # every variable that holds it needs a row: "other" may be fine in one and a fault in the next
                full = [f'{holder}:{name}' for holder in sorted(script.holders[name]) or ['?']]
                bad = [f for f in full if not allowed(kind, f)]
                faults += [(kind, f, src) for f in bad]
                if not bad:
                    register[kind].append((name, store, what))
            elif (kind == 'unread' and name in on_screen) or allowed(kind, name):
                register[kind].append((name, store, what))
            elif kind != 'unset' or name.startswith('cwp_'):
                faults.append((kind, name, src))
    faults += [('blank', n, asked[n]) for n in sorted(asked) if n not in script.sets and not allowed('blank', n)]
    return register, faults, [r for r in rows if r not in used]


def text_of(register):
    out = ['# Cold War Project: written by .claude/tools/check_variables.py --fix. Do not edit.',
           '# Never runs: nothing calls it, and its limits are always = no. The game reports a variable that script sets and no script',
           '# reads, but it does not look into windows and texts. This names those, and the few others that are meant to be so, with',
           '# the reason for each in .claude/tools/variables_kept.tsv.',
           'cwp_variable_register = {', '\tif = {', '\t\tlimit = {', '\t\t\talways = no', '\t\t\tOR = {']
    for name, store, what in register['unread']:
        s = store + '_' if store else ''
        out.append(f'\t\t\t\tis_target_in_{s}variable_list = {{ name = {name} target = root }}' if what == 'list'
                   else f'\t\t\t\thas_{s}variable = {name}')
    out += [f'\t\t\t\tglobal_var:cwp_variable_register_flag ?= flag:{name}' for name, _, _ in register['flag']]
    out += ['\t\t\t}', '\t\t}', '\t\tset_global_variable = cwp_variable_register_flag']
    for name, store, what in register['unset']:
        s = store + '_' if store else ''
        out.append(f'\t\tadd_to_{s}variable_list = {{ name = {name} target = root }}' if what == 'list' else f'\t\tset_{s}variable = {name}')
    return '\ufeff' + '\n'.join(out + ['\t}', '}']) + '\n'


SAYS = {'unread': 'variable is set and nothing reads it', 'unset': 'variable is read or removed and nothing sets it',
        'flag': 'flag is set and nothing compares with it',
        'blank': 'a window or a text reads it and nothing sets it, so it shows nothing'}


def main():
    script = Script()
    register, faults, idle = sort_out(script, *shown(), kept(os.path.join(ROOT, KEPT)))
    for kind, name, src in faults:
        print(f'{name}: {SAYS[kind]} ({src})')
    for kind, name, _ in idle:
        print(f'{KEPT}: "{kind} {name}" matches nothing any more')
    want, path = text_of(register), os.path.join(ROOT, REGISTER)
    have = open(path, encoding='utf-8', newline='').read() if os.path.exists(path) else ''
    stale = want != have
    if stale and '--fix' in sys.argv:
        with open(path, 'w', encoding='utf-8', newline='') as f:
            f.write(want)
        print('wrote ' + REGISTER)
        stale = False
    elif stale:
        print(REGISTER + ' is out of date: run with --fix')
    if faults:
        print('Give each a reader or a source, delete it, or add it to ' + KEPT + ' with the reason.')
    print(f'{sum(map(len, register.values()))} names in the register, {len(faults)} open')
    if faults or idle or stale:
        sys.exit(1)
    # The register itself must close every line: count once more with it.
    script.add_effects(want, REGISTER)
    left = [n for kind, names in script.open_names().items() for n in names if kind != 'unset' or n.startswith('cwp_')]
    if left:
        print('the game would still report: ' + ' '.join(sorted(left)))
        sys.exit(1)


if __name__ == '__main__':
    main()
