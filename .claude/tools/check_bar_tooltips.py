#!/usr/bin/env python3
"""A choice that moves a journal entry's bar must say so, with the number. Read-only; exits 1 on a finding.

    python3 .claude/tools/check_bar_tooltips.py          # the whole mod, a few seconds
    python3 .claude/tools/check_bar_tooltips.py --all    # also list the choices that pass, with their text

Reads every event option, scripted button, decision and diplomatic action, follows the scripted effects it calls, and
looks for
  NOW      a one-time change: add_progress, set_bar_progress
  MONTHLY  a variable or modifier it sets that a progress condition of a bar tests
Each needs a visible custom_tooltip in the choice, or in an effect it calls, that names the bar ($the_bar$ or its
English name, or the GetCustom label of its text) and holds a digit; a MONTHLY one also says per week or month. The engine prints nothing of its own for a bar.

It cannot see: a change made in a follow-up event (hidden or not), a change that depends on the size of a variable, the end
of a monthly term (a variable or modifier removed), or whether the number and its sign are right. .claude/tools/bar_tooltips_allow.txt lists reviewed exceptions: "choice bar  # reason"; a * stands for every choice.
Only this mod's own bars (cwp_) are checked, not those left over from vanilla.
"""
import os
import re
import sys

import check_loc as cl

ALLOW = os.path.join(cl.HERE, 'bar_tooltips_allow.txt')
TIPS = {'custom_tooltip', 'custom_tooltip_no_bullet'}
CHOICES = (('common/scripted_buttons', {'effect'}), ('common/decisions', {'when_taken', 'effect'}),
           ('common/diplomatic_actions', {'accept_effect', 'effect'}), ('events', {'option'}))
PARAM = re.compile(r'\$(\w+)\$')


def defs(folder):
    out = {}
    for p in cl.files(cl.MOD, folder, '.txt'):
        for k, v, _ in cl.parse(cl.read(p)):
            if k and isinstance(v, list):
                out[cl.KEYWORD.sub('', k)] = v
    return out


def field(body, name):
    return next((v for k, v, _ in body if k == name), None)


def fill(body, args):
    """a scripted effect's body with $PARAM$ filled in from the call"""
    sub = lambda t: PARAM.sub(lambda m: str(args.get(m[1], m[0])), t) if isinstance(t, str) else t
    return [(sub(k), fill(v, args) if isinstance(v, list) else sub(v), ln) for k, v, ln in body]


def tested(body, triggers, depth=0):
    """names of the variables and modifiers a condition requires (not the ones it forbids)"""
    out = set()
    for k, v, _ in body:
        if k in ('NOT', 'NOR', 'NAND'):
            continue
        if k in ('has_variable', 'has_global_variable', 'has_modifier') and isinstance(v, str):
            out.add(v)
        elif isinstance(v, list):
            out |= tested(v, triggers, depth)
        elif k in triggers and v == 'yes' and depth < 3:
            out |= tested(triggers[k], triggers, depth + 1)
    return out


def factors(bars, triggers):
    """variable or modifier -> the bars it moves each week or month"""
    out = {}
    for bar, body in bars.items():
        for k, v, _ in body:
            if k and k.endswith('_progress') and isinstance(v, list):
                for name in conditions(v, triggers):
                    out.setdefault(name, set()).add(bar)
    return out


def conditions(body, triggers):
    out = set()
    for k, v, _ in body:
        if isinstance(v, list):
            out |= tested(v, triggers) if k == 'limit' else conditions(v, triggers)
    return out


class Walk:
    def __init__(self, effects, moves):
        self.effects, self.moves = effects, moves

    def run(self, body, depth=0, hidden=False):
        """(bars moved now, bars moved monthly, tooltip keys)"""
        now, monthly, tips = set(), set(), set()
        for k, v, _ in body:
            if k in ('ai_chance', 'trigger', 'limit'):
                continue
            if k in TIPS and not hidden:
                t = field(v, 'text') if isinstance(v, list) else v
                if isinstance(t, str):
                    tips.add(t)
            name = field(v, 'name') if isinstance(v, list) else v
            if k in ('add_progress', 'set_bar_progress'):
                now.add(name)
            elif k in ('set_variable', 'set_global_variable', 'add_modifier') and isinstance(name, str):
                monthly |= self.moves.get(name, set())
            sub = None
            if k in self.effects and depth < 6:
                args = {a: b for a, b, _ in v} if isinstance(v, list) else {}
                sub = fill(self.effects[k], args)
            elif isinstance(v, list):
                sub = v
            if sub is not None:
                a, b, c = self.run(sub, depth + (k in self.effects), hidden or k == 'hidden_effect')
                now |= a
                monthly |= b
                tips |= c
        return now, monthly, tips


def expand(key, loc, depth=0):
    text = loc[key][0] if key in loc else ''
    return text if depth > 3 else cl.LOC_REF.sub(lambda m: f'{m[0]} {expand(m[1], loc, depth + 1)}', text)


def says(bar, tips, loc, monthly):
    title = loc[bar][0].lower() if bar in loc else bar
    # a bar whose label depends on the situation: its text and the tooltip call the same custom localization
    labels = re.findall(r"GetCustom\('\w+'\)", loc[bar + '_desc'][0]) if bar + '_desc' in loc else []
    for t in tips:
        text = expand(t, loc)
        if monthly and not re.search(r'month|week|a year', text):
            continue
        if (f'${bar}$' in text or title in text.lower() or any(l in text for l in labels)) and re.search(r'\d', re.sub(r'\$[^$]*\$|\[[^\]]*\]', '', text)):
            return True
    return False


def choices():
    for folder, blocks in CHOICES:
        for p in cl.files(cl.MOD, folder, '.txt'):
            for key, body, _ in cl.parse(cl.read(p)):
                if not key or not isinstance(body, list) or field(body, 'orphan') == 'yes' or field(body, 'hidden') == 'yes':
                    continue
                for k, v, ln in body:
                    if k in blocks and isinstance(v, list):
                        name = field(v, 'name') if k == 'option' else None
                        yield name or cl.KEYWORD.sub('', key), v, os.path.relpath(p, cl.MOD), ln


def main():
    loc = cl.load_loc(cl.MOD)
    bars = defs('common/scripted_progress_bars')
    walk = Walk(defs('common/scripted_effects'), factors(bars, defs('common/scripted_triggers')))
    allow = set()
    if os.path.exists(ALLOW):
        for line in cl.read(ALLOW).splitlines():
            words = line.split('#')[0].split()
            if len(words) == 2:
                allow.add(tuple(words))
    found, used, count = [], set(), 0
    for name, body, path, ln in choices():
        now, monthly, tips = walk.run(body)
        moved = [(b, 'NOW') for b in now] + [(b, 'MONTHLY') for b in monthly]
        for bar, kind in sorted(m for m in moved if m[0] in bars and m[0].startswith('cwp_')):
            count += 1
            if says(bar, tips, loc, kind == 'MONTHLY'):
                if '--all' in sys.argv:
                    print(f'ok      {kind:8}{name} {bar}')
            elif (name, bar) in allow or ('*', bar) in allow:
                used.add((name, bar) if (name, bar) in allow else ('*', bar))
            else:
                found.append(f'{kind:8}{path}:{ln} {name} moves {bar} and no tooltip says by how much')
    found += [f'STALE   bar_tooltips_allow.txt: {a} {b} is no longer needed' for a, b in sorted(allow - used)]
    print('\n'.join(found))
    print(f'check_bar_tooltips: {count} choices move a bar, {len(found)} finding(s)')
    return 1 if found else 0


if __name__ == '__main__':
    sys.exit(main())
