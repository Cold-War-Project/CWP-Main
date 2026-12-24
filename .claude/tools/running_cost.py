#!/usr/bin/env python3
"""Rank what the mod's script does all the time: weekly, monthly, half-yearly and yearly on_actions, and the conditions of journal
entries that every country keeps checking.

    python3 .claude/tools/running_cost.py            the 40 heaviest pulses, then the heaviest journal entries
    python3 .claude/tools/running_cost.py --top 100
    python3 .claude/tools/running_cost.py cwp_air    only lines whose name or file contains "cwp_air"

The unit is one statement read by the game, for a world of 180 countries and 90,000 pops. It is an ESTIMATE from the text: an
iterator multiplies by a typical count (WORLD), conditions stop at the first that fails (later lines count for less), and a
block behind a condition counts for a fifth. Use it to compare features and to find mistakes such as a loop over all pops
every month. It is not a time. Only a timed run in the game says what a feature costs.
Known limits: loops inside events, buttons, windows and the engine's own work (pops, markets, AI) are not in it.
"""
import glob
import os
import re
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_mod  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
COUNTRIES = 180
GATED = 0.2      # share of the time that a block behind a condition runs
# How many things an iterator visits from its usual scope.
WORLD = [(r'(?:every|any|random|ordered)_country', 180), (r'\w+_state_region', 600),
         (r'(?:every|any|random|ordered)_state', 800), (r'(?:every|any|random|ordered)_pop', 90000),
         (r'\w+_scope_pop', 110), (r'\w+_scope_state', 5), (r'\w+_state', 5), (r'\w+_building', 15),
         (r'\w+_interest_group', 9), (r'\w+_character', 20), (r'\w+_political_movement', 7), (r'\w+_culture', 4),
         (r'\w+_scope_war|\w+_war', 2), (r'\w+_company', 4), (r'\w+_treaty', 8)]
ITERATOR = re.compile(r'(?:every|any|random|ordered)_\w+$')
STATEMENT = re.compile(r'([\w:.$|-]+|"[^"\n]*")\s*(?:\?=|[<>]=?|!=|=)\s*(\{|[^\s{}]+)')
PULSE = [('weekly', 52), ('monthly', 12), ('half_yearly', 2), ('yearly', 1)]


def match(s, i):
    depth = 0
    for m in re.compile(r'[{}]').finditer(s, i):
        depth += 1 if m.group() == '{' else -1
        if not depth:
            return m.start()
    return len(s)


def items(body):
    i = 0
    while True:
        m = STATEMENT.search(body, i)
        if not m:
            return
        if m.group(2) == '{':
            end = match(body, m.end() - 1)
            yield m.group(1), body[m.end():end], True
            i = end + 1
        else:
            yield m.group(1), m.group(2), False
            i = m.end()


def load(pattern):
    """name -> [(body, file)] for every object of a folder (on_actions may be defined many times)."""
    out = defaultdict(list)
    for p in sorted(glob.glob(os.path.join(ROOT, pattern), recursive=True)):
        c = re.sub(r'("[^"\n]*")|#[^\n]*', lambda m: m.group(1) or '', check_mod.read(p)[1])
        for name, a, b in check_mod._top_blocks(c):
            if '{' in c[a:b]:
                out[re.sub(r'^[A-Z_]+:', '', name)].append((c[c.index('{', a) + 1:b - 1], os.path.basename(p)))
    return out


class Cost:
    def __init__(self):
        self.triggers = load('common/scripted_triggers/**/*.txt')
        self.defs = {**load('common/script_values/**/*.txt'), **load('common/scripted_effects/**/*.txt'), **self.triggers}
        self.memo = {}

    def named(self, name, stack):
        if name not in self.memo:
            if name in stack or len(stack) > 40:
                return 1
            f = self.trigger if name in self.triggers else self.effect
            self.memo[name] = f(self.defs[name][0][0], stack + (name,))
        return self.memo[name]

    def trigger(self, body, stack=()):
        total, reach = 0, 1.0
        for item in items(body):
            total += reach * self.one(item, stack, True)
            reach = max(0.1, reach * 0.7)
        return total

    def effect(self, body, stack=()):
        return sum(self.one(x, stack, False) for x in items(body))

    def split(self, body, stack):
        limit = rest = 0
        parts = list(items(body))
        limits = [x for x in parts if x[0] == 'limit']
        return (self.trigger(limits[0][1], stack) if limits else limit), bool(limits), \
            sum((self.one(x, stack, False) for x in parts if x[0] != 'limit'), rest)

    def one(self, item, stack, asking):
        name, value, block = item
        if name in self.defs:
            return 1 + self.named(name, stack)
        if not block:
            return 1 + (self.named(value, stack) if value in self.defs else 0)
        if ITERATOR.match(name) and name != 'random_list':
            n = next((v for rx, v in WORLD if re.fullmatch(rx, name)), 5)
            if name.startswith('any'):
                return 0.6 * n * (1 + self.trigger(value, stack))
            limit, has, rest = self.split(value, stack)
            return n * (1 + limit) + (GATED if has else 1) * (n if name.startswith('every') else 1) * rest
        if name in ('if', 'else_if', 'trigger_if', 'trigger_else_if'):
            limit, has, rest = self.split(value, stack)
            return limit + (GATED if has else 1) * rest
        if name == 'random':
            return GATED * self.effect(value, stack)
        if name in ('AND', 'OR', 'NOT', 'NOR', 'NAND', 'limit') or asking:
            return self.trigger(value, stack)
        return 1 + self.effect(value, stack)


def pulses(cost):
    """[(yearly cost, cost of one run, period, on_action, file, statement)]"""
    acts, rows = load('common/on_actions/**/*.txt'), []

    def walk(name, period, times, seen):
        for body, f in acts.get(name, ()):
            gate, hard = 0, 1
            for key, value, block in items(body):
                if key == 'trigger' and block:
                    gate = cost.trigger(value)
                    one_country = re.search(r'is_ai = no|is_player = yes', value)
                    hard = 0.02 if one_country else GATED if re.search(r'has_variable|has_law|country_rank|_is_|has_modifier', value) else 1
                    rows.append((gate * times, gate, period, name, f, '(its trigger)'))
            for key, value, block in items(body):
                if key == 'effect' and block:
                    for x in items(value):
                        one = hard * cost.one(x, (), False)
                        inner = [w for w in re.findall(r'\w+', x[1]) if w in cost.defs] if x[2] else []
                        rows.append((one * times, one, period, name, f, inner[0] if inner else x[0]))
            for m in re.finditer(r'\bon_actions\s*=\s*\{([^{}]*)\}', body):
                for x in m.group(1).split():
                    if x in acts and x not in seen:
                        walk(x, period, times * hard, seen | {x})
    for name in list(acts):
        if name.startswith('on_'):
            for word, per_year in PULSE:
                if word in name:
                    walk(name, word, per_year * (COUNTRIES if 'country' in name else 1), {name})
                    break
    return sorted(rows, reverse=True)


def entries(cost):
    """[(cost for one country, entry, file)] of is_shown_when_inactive and possible."""
    rows = []
    for name, found in load('common/journal_entries/**/*.txt').items():
        for body, f in found:
            top = {k: v for k, v, block in items(body) if block and k in ('is_shown_when_inactive', 'possible')}
            shown = cost.trigger(top['is_shown_when_inactive']) if 'is_shown_when_inactive' in top else 0
            ask = cost.trigger(top['possible']) if 'possible' in top else 0
            if top:
                rows.append((shown + (GATED if 'is_shown_when_inactive' in top else 1) * ask, name, f))
    return sorted(rows, reverse=True)


def faults():
    """[(file name, message)] for check_mod.py rule 16. The limits are where a look is worth the time, not where it breaks."""
    cost, out = Cost(), []
    for total, one, period, name, f, what in pulses(cost):
        if total >= 1e6 and name.startswith('cwp_'):
            out.append((f, f'{name} ({what}) reads about {total / 1e6:.1f} million statements a year ({period})'))
    acts = load('common/on_actions/**/*.txt')
    for name in {r[3] for r in pulses(cost) if r[2] in ('weekly', 'monthly')}:
        for body, f in acts[name]:
            seen, todo = set(), re.findall(r'\w+', body)
            while todo:
                w = todo.pop()
                if w in cost.defs and w not in seen:
                    seen.add(w)
                    text = cost.defs[w][0][0]
                    if re.search(r'\bevery(?:_scope)?_pop\b', text):
                        out.append((f, f'{name} can go through pops each {period_word(name)} ({w}): do it yearly, or keep a value'))
                    todo += re.findall(r'\w+', text)
    for per_country, name, f in entries(cost):
        if per_country >= 150 and name.startswith('je_cwp_'):
            out.append((f, f'{name}: its opening conditions read about {per_country:.0f} statements for every country: put a cheap one first'))
    return sorted(set(out))


def period_word(name):
    return 'week' if 'week' in name else 'month'


def main():
    args = sys.argv[1:]
    top = int(args.pop(args.index('--top') + 1)) if '--top' in args else 40
    words = [a for a in args if not a.startswith('--')]
    cost = Cost()

    def wanted(row):
        return not words or any(w in str(x) for w in words for x in row)
    rows = pulses(cost)
    total = sum(r[0] for r in rows)
    print(f'{total / 1e6:.0f} million statements a year in pulses (estimate)')
    for r in [r for r in rows if wanted(r)][:top]:
        print(f'{r[0] / 1e6:7.2f}M {100 * r[0] / total:5.1f}%  {r[1]:9.0f} a run  {r[2]:11} {r[3]:36} {r[4]:42} {r[5]}')
    print('\nJournal entries: conditions checked for each country without the entry (statements each time)')
    for r in [r for r in entries(cost) if wanted(r)][:max(10, top // 3)]:
        print(f'{r[0]:9.0f}  {r[1]:40} {r[2]}')


if __name__ == '__main__':
    main()
