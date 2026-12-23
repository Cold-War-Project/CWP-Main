#!/usr/bin/env python3
"""Snapshot of every country's interest-group clout at game setup, for gen.py --rules.

Under parliamentary_elective the engine seats, at setup, the leader of the ruling IG with the most clout at that
moment, so the IG a head of government must lead depends on the clout the build's start laws and leaders give,
not on the order of the history list (docs/agents/areas/start-governments.md). Clout moves between builds (the
round-3 probe of Dec 2026 flipped the strongest ruling IG in eight countries against the previous probe), so the
check reads a measured snapshot: the first clout sample of each IG in a probe's first save (debug text save). That is the
first weekly sample (1 to 22 January, staggered by country); clout is recomputed about every four weeks, so it still holds
the value the engine seated on.

Usage: python3 tools/character_roster/setup_clout.py SAVE BUILD   (BUILD: the probed commit, recorded in the file)
Writes tools/character_roster/setup_clout.json: {"source": {...}, "clout": {TAG: {ig: percent of the country's clout}}}.
Re-run it on a fresh probe after any change to start laws, ruling sets, IG pop weights or IG leaders.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', '..')))
from tools.econ_bench.save import read_text, top_section, db_entries, field  # noqa: E402

OUT = os.path.join(HERE, 'setup_clout.json')


def snapshot(path):
    t = read_text(path)
    date = re.search(r'^date=([\d.]+)', t, re.M).group(1)
    tag = {}
    for cid, b in db_entries(top_section(t, 'country_manager')):
        d = field(b, 'definition')
        if d:
            tag[cid] = d.strip('"')
    raw = {}
    for _, b in db_entries(top_section(t, 'interest_groups')):
        tg = tag.get(field(b, 'country'))
        m = re.search(r'clout_trend=\{.*?values=\{ ([^}]*)\}', b, re.S)
        vals = m.group(1).split() if m else []
        # a country created after setup (fewer samples than the others) has no setup value
        if tg and len(vals) >= 30:
            raw.setdefault(tg, {})[(field(b, 'definition') or '').strip('"')] = float(vals[0])
    clout = {}
    for tg, d in sorted(raw.items()):
        tot = sum(d.values())
        if tot > 0:
            clout[tg] = {ig: round(100 * v / tot, 1) for ig, v in sorted(d.items())}
    return date, clout


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    date, clout = snapshot(sys.argv[1])
    if not date.startswith('1946.'):
        sys.exit(f'save date {date}: use the first save of a probe (1946), whose first clout sample is the setup clout')
    src = dict(build=sys.argv[2], save_date=date,
               note='first clout_trend sample of each IG, percent of the country total')
    with open(OUT, 'w', encoding='utf-8') as f:
        # one country per line, so a re-snapshot diffs by country
        f.write('{"source": ' + json.dumps(src, sort_keys=True) + ',\n"clout": {\n')
        f.write(',\n'.join(f'{json.dumps(tg)}: {json.dumps(d, sort_keys=True)}' for tg, d in clout.items()))
        f.write('\n}}\n')
    print(f'{len(clout)} countries from the {date} save of build {sys.argv[2]} -> {os.path.relpath(OUT)}')
