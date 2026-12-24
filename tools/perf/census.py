"""What a save makes the game work on: pops, how many are tiny, and how many could merge at most.

The mergeable columns are a ceiling: the game's own rule leaves many pops that meet its limits. They assume that the largest
pop of the group absorbs the rest, and leave out pops without a workplace.

    python3 -I tools/perf/census.py save.v3 [...]        # plain text saves (unpack .zst first)

One line per save, tab separated, so that saves can be compared with the minutes a game year took.
"""
import collections
import re
import sys

COUNTS = {b'building_manager': 'buildings', b'building_ownership_manager': 'ownerships', b'country_manager': 'countries',
          b'political_movement_manager': 'movements', b'new_combat_unit_manager': 'units', b'ship_manager': 'ships',
          b'journal_entry_manager': 'journal'}
QUOTED = re.compile(rb'"[^"]*"')


def read(path):
    """(pops as dicts, {section: number of live database entries}, date)"""
    pops, counts, date = [], collections.Counter(), ''
    depth, top, pop, opened = 0, None, None, False
    with open(path, 'rb') as fh:
        for line in fh:
            s = line.strip()
            if b'"' in s:
                s = QUOTED.sub(lambda m: m[0].replace(b'{', b'').replace(b'}', b''), s)
            o, c = s.count(b'{'), s.count(b'}')
            if depth == 0 and b'=' in s:
                top, value = s.split(b'=', 1)
                if top == b'date':
                    date = value.decode()
            elif depth == 1:
                opened = s.startswith(b'database')
            elif depth == 2 and opened:
                if o > c and top == b'pops':
                    pop = {}
                elif o > c:
                    counts[top] += 1
            elif depth == 3 and pop is not None and not o and b'=' in s:
                k, v = s.split(b'=', 1)
                pop[k] = v.strip(b'"')
            depth += o - c
            if depth == 2 and pop:
                pops.append(pop)
                pop = None
    return pops, counts, date


def number(pop, key):
    return int(pop.get(key, 0))


def people(pop):
    return number(pop, b'workforce') + number(pop, b'dependents')


def mergeable(pops, limit):
    """Pops under `limit` workers that share a building and profession with another pop, and people whose culture changes."""
    groups = collections.defaultdict(list)
    for p in pops:
        if b'workplace' in p:
            groups[p[b'workplace'], p.get(b'type')].append(p)
    gone = moved = 0
    for g in groups.values():
        g.sort(key=lambda p: number(p, b'workforce'))
        for p in g[:-1]:
            if number(p, b'workforce') < limit:
                gone += 1
                if p.get(b'culture') != g[-1].get(b'culture'):
                    moved += people(p)
    return gone, moved


if __name__ == '__main__':
    print('save', 'date', 'people_m', 'pops', 'live_pops', 'under_1000_people', 'mergeable_250', 'mergeable_500',
          'culture_change_250_m', *COUNTS.values(), sep='\t')
    for path in sys.argv[1:]:
        pops, counts, date = read(path)
        live = [p for p in pops if people(p)]
        small, large = mergeable(live, 250), mergeable(live, 500)
        print(path.rsplit('/', 1)[-1], date, round(sum(map(people, live)) / 1e6), len(pops), len(live),
              sum(people(p) < 1000 for p in live), small[0], large[0], round(small[1] / 1e6, 2),
              *(counts[k] for k in COUNTS), sep='\t')
