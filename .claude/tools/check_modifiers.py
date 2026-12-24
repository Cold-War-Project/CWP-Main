#!/usr/bin/env python3
"""One act, one modifier: finds effects that add two or more modifiers to the same object for the same time.

    python3 .claude/tools/check_modifiers.py             # findings only; always exits 0 (a guideline)
    python3 .claude/tools/check_modifiers.py --money     # also list the pairs left alone because one is scaled

Jack, 2026-12-23: modifiers applied together with the same timeline should be one modifier, so in general no event
option, button or effect gives the same country two of them (docs/agents/je-design-patterns.md, "One modifier").
check_mod.py runs this as a warning when its targets include events or script that adds modifiers.

A finding is two add_modifier in one block tree (scripted effects are followed) with the same scope, the same
duration and is_decaying, where whenever the second runs the first runs too (same branch, or one inside a deeper
if of the other). Not reported:
  - different multipliers: `multiplier` scales every line of a modifier, so a money cost sized to the country
    (country_expenses_add = 1 with cwp_cost_s|m|l) or a value driven by a variable cannot share one with fixed numbers
  - vanilla modifiers only (neither is defined in the mod's common/static_modifiers)
  - an add_modifier with '# cwp-mods-ok: <reason>' on the line above it, on its first line, or on its name line
It does not compare an event's immediate with its options, nor two sibling ifs that might both be true.
"""
import glob
import os
import re
import sys
from collections import defaultdict

MOD = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
TOKEN = re.compile(r'#[^\n]*|"[^"\n]*"|[{}]|[<>!?]?=|[<>]|[^\s{}=<>!?#"]+|[!?]')
EFFECTS = {'immediate', 'option', 'after', 'effect', 'hidden_effect', 'accept_effect', 'decline_effect',
           'on_complete', 'on_fail', 'on_timeout', 'on_invalid', 'on_weekly_pulse', 'on_monthly_pulse',
           'on_yearly_pulse', 'on_enact', 'on_activate', 'on_deactivate', 'immediate_all_involved',
           'effect_all_involved', 'complete_effect'}
SAME_SCOPE = {'hidden_effect', 'custom_tooltip', 'custom_description', 'custom_label'}
BRANCH = {'if', 'else_if', 'else', 'switch', 'random', 'random_list', 'while'}
SKIP = {'limit', 'trigger', 'possible', 'visible', 'ai_chance', 'show_as_tooltip', 'modifier', 'desc'}
DURATION = ('days', 'weeks', 'months', 'years')


def parse(text):
    """[(key, value, line)]; value is a list for a block. Keys of bare blocks are None."""
    root = []
    stack = [root]
    toks, line, pos = [], 1, 0
    for m in TOKEN.finditer(text):
        line += text.count('\n', pos, m.start())
        pos = m.start()
        if m.group()[0] != '#':
            toks.append((m.group(), line))
    i = 0
    while i < len(toks):
        t, ln = toks[i]
        if t == '}':
            if len(stack) > 1:
                stack.pop()
            i += 1
        elif t == '{':
            block = []
            stack[-1].append((None, block, ln))
            stack.append(block)
            i += 1
        elif i + 2 < len(toks) and re.fullmatch(r'[<>!?]?=|[<>]', toks[i + 1][0]):
            if toks[i + 2][0] == '{':
                block = []
                stack[-1].append((t, block, ln))
                stack.append(block)
            else:
                stack[-1].append((t, toks[i + 2][0], ln))
            i += 3
        else:
            stack[-1].append((t, None, ln))
            i += 1
    return root


def flat(v):
    return v if not isinstance(v, list) else repr([(k, flat(x)) for k, x, _ in v])


def fill(value, args):
    if isinstance(value, str) and '$' in value:
        return re.sub(r'\$(\w+)\$', lambda m: args.get(m.group(1), m.group(0)), value)
    return value


def collect(block, scope, branch, args, src, effects, okay, out, depth=0):
    for key, value, line in block:
        key = fill(key, args)
        if key == 'add_modifier':
            fields = {k: flat(v) for k, v, _ in value} if isinstance(value, list) else {'name': value}
            name = fill(fields.get('name'), args)
            time = tuple((d, fill(fields[d], args)) for d in DURATION if d in fields) + (fields.get('is_decaying'),)
            if name and not ({line - 1, line, line + 1} & okay.get(src, set())):
                out.append((scope, time, branch, name, fill(fields.get('multiplier'), args), src, line))
        elif key in effects and depth < 8:
            sub, sub_src = effects[key]
            call = {k: fill(v, args) for k, v, _ in value if isinstance(v, str)} if isinstance(value, list) else {}
            collect(sub, scope, branch, call, sub_src, effects, okay, out, depth + 1)
        elif key in SKIP or not isinstance(value, list):
            continue
        elif key is None or key in SAME_SCOPE:
            collect(value, scope, branch, args, src, effects, okay, out, depth)
        elif key in BRANCH or key.isdigit():
            collect(value, scope, branch + (id(value),), args, src, effects, okay, out, depth)
        elif key in ('root', 'ROOT') and not scope:
            collect(value, scope, branch, args, src, effects, okay, out, depth)
        else:
            # an iterator or random scope is a new object each time it is written; a link is the same object
            step = f'{key}@{src}:{line}' if key.startswith(('every_', 'random_', 'ordered_')) else key
            collect(value, scope + (step,), branch, args, src, effects, okay, out, depth)


def effect_blocks(block):
    for key, value, line in block:
        if isinstance(value, list):
            if key in EFFECTS:
                yield value, line
            elif key not in SKIP:
                yield from effect_blocks(value)


def together(a, b):
    """The branch of one contains the other's, so whenever the deeper one runs the other runs too."""
    n = min(len(a), len(b))
    return a[:n] == b[:n]


def run(root=MOD):
    """(findings, scaled pairs): lists of (path, line, message)."""
    trees, okay, own, effects = {}, {}, set(), {}
    for folder in ('common', 'events'):
        for path in sorted(glob.glob(os.path.join(root, folder, '**', '*.txt'), recursive=True)):
            with open(path, encoding='utf-8-sig', errors='replace') as f:
                text = f.read()
            r = os.path.relpath(path, root).replace('\\', '/')
            if r.startswith('common/static_modifiers/'):
                own.update(re.findall(r'^(?:\w+:)?(\w+)\s*=\s*\{', text, re.M))
            elif 'add_modifier' in text or r.startswith('common/scripted_effects/') or r.startswith(
                    ('events/', 'common/scripted_buttons/', 'common/journal_entries/', 'common/on_actions/')):
                trees[r] = parse(text)
                okay[r] = {i for i, l in enumerate(text.split('\n'), 1) if '# cwp-mods-ok:' in l}
    for r, tree in trees.items():
        if r.startswith('common/scripted_effects/'):
            for key, value, _ in tree:
                if key and isinstance(value, list):
                    effects[re.sub(r'^\w+:', '', key)] = (value, r)
    found, scaled = {}, {}
    for r, tree in trees.items():
        if r.startswith('common/scripted_effects/'):
            blocks = [(v, l) for _, v, l in tree if isinstance(v, list)]
        else:
            blocks = effect_blocks(tree)
        for block, _ in blocks:
            out = []
            collect(block, (), (), {}, r, effects, okay, out)
            groups = defaultdict(list)
            for item in out:
                groups[item[0], item[1]].append(item)
            for items in groups.values():
                for i, a in enumerate(items):
                    for b in items[i + 1:]:
                        if a[3] == b[3] or not together(a[2], b[2]) or not ({a[3], b[3]} & own):
                            continue
                        if '$' in a[3] + b[3]:
                            continue    # reported at the call, where the names are known
                        key = tuple(sorted((x[5], x[6], x[3]) for x in (a, b)))
                        where = b[5] + ':' + str(b[6]) if b[5] != a[5] else 'line ' + str(b[6])
                        msg = f'{a[3]} and {b[3]} ({where}) go to the same object for the same time: make them one modifier'
                        (found if a[4] == b[4] else scaled).setdefault(key, (a[5], a[6], msg))
    return sorted(found.values()), sorted(scaled.values())


def main():
    found, scaled = run()
    for path, line, msg in found:
        print(f'{path}:{line}: warning: {msg}')
    if '--money' in sys.argv[1:]:
        for path, line, msg in scaled:
            print(f'{path}:{line}: scaled differently: {msg.split(" go to")[0]}')
    print(f'one modifier per act: {len(found)} warning(s), {len(scaled)} pair(s) scaled differently and left alone')


if __name__ == '__main__':
    main()
