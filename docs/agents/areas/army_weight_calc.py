#!/usr/bin/env python3
"""The army's political weight: what the numbers in the mod give (docs/agents/areas/army-weight.md).

python3 docs/agents/areas/army_weight_calc.py --floor
    Sums the largest negative terms that can be in force together and compares them with the base (exit 1 if they reach it).
python3 docs/agents/areas/army_weight_calc.py SAVE [TAG ...]
    SAVE: a text save (.v3, or .v3.zst with Python 3.14) of a build from BEFORE the change (officers x3, soldiers x1.5 in base_values).
    Recomputes every pop's strength with the terms now in the mod and prints, per country: clout in the save, clout
    predicted, clout if officers and soldiers had no strength at all, share of the officers' base left, and the group's
    own multiplier. Without tags: every country.

Pop strength in a save is workforce x wealth table x (1 + sum of multipliers), to the last digit. Flat terms are taken to
join the wealth table inside the bracket: (table + flat) x (1 + sum). That part is NOT measured.
"""
import os, re, sys
from collections import defaultdict

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
sys.path.insert(0, ROOT)

IG = ['ig_armed_forces', 'ig_bureaucrats', 'ig_devout', 'ig_industrialists', 'ig_intelligentsia', 'ig_landowners',
      'ig_petty_bourgeoisie', 'ig_rural_folk', 'ig_trade_unions']  # the index order of a pop's support array
OFF, SOL = 'country_officers_pol_str_add', 'country_soldiers_pol_str_add'
# What the change removed: the multipliers a pre-change save still holds.
OLD_BASE = {'officers': 3.0, 'soldiers': 1.5}
OLD_OFFICERS = {'law_professional_army': .5, 'law_national_militia': -.25, 'law_mass_conscription': .25, 'law_autocracy': .5,
                'law_neo_absolutism': .5, 'law_technocracy': .33, 'law_oligarchy': .5, 'law_organic_regulation': .25,
                'law_elder_council': .5, 'law_colonial_administration': 1.0}
OLD_GROUP = {'law_corporate_state': (.10, None), 'law_national_guard': (.05, 'institution_home_affairs'),
             'law_militarized_police': (.10, 'institution_police'),
             'law_chiefs_distribute_aid': (.10, 'institution_social_security')}
CIVILIAN_CONTROL = (-.25, -.50)  # cwp_amendment_civilian_control: group strength, attraction


def read(p):
    with open(os.path.join(ROOT, p), encoding='utf-8-sig') as f:
        return re.sub(r'#.*', '', f.read())


def entries(text):
    return re.findall(r'^(?:REPLACE:)?(\w+) = \{(.*?)^\}', text, re.S | re.M)


def val(block, key):
    m = re.search(r'\b' + key + r'\s*=\s*(-?[\d.]+)', block)
    return float(m[1]) if m else 0.0


def terms():
    laws, groups = {}, defaultdict(list)
    d = os.path.join(ROOT, 'common/laws')
    for f in sorted(os.listdir(d)):
        if f.endswith('.txt'):
            for k, b in entries(read('common/laws/' + f)):
                if k.startswith('law_'):
                    laws[k] = (val(b, OFF), val(b, SOL))
                    g = re.search(r'group\s*=\s*(\w+)', b)
                    groups[g[1] if g else k].append(k)
    inst = {k: (val(b, OFF), val(b, SOL)) for k, b in entries(read('common/institutions/00_institutions.txt'))}
    base = dict(entries(read('common/static_modifiers/zz_vanilla_static_modifiers.txt')))['base_values']
    table = {int(a): float(b) for a, b in re.findall(r'wealth_(\d+)\s*=\s*\{\s*political_strength\s*=\s*([\d.]+)',
                                                     read('common/buy_packages/00_buy_packages.txt'))}
    return laws, groups, inst, (val(base, OFF), val(base, SOL)), table


def floor():
    laws, groups, inst, base, _ = terms()
    bad = 0
    for i, who in enumerate(('officers', 'soldiers')):
        worst = {g: min(((laws[k][i], k) for k in ks)) for g, ks in groups.items()}
        worst = {g: w for g, w in worst.items() if w[0] < 0}
        lvl = sum(5 * min(0, v[i]) for v in inst.values())
        s = lvl + sum(w[0] for w in worst.values())
        print(f'{who}: base {base[i]:g}, institutions at level 5 {lvl:g}, laws {", ".join(f"{k} {v:g}" for v, k in worst.values())}')
        print(f'  worst case {s:g}, left {base[i] + s:g}')
        bad |= base[i] + s <= 0
    return bad


def predict(path, tags):
    from tools.econ_bench.save import read_text, top_section, db_entries, field
    laws, _, inst, base, table = terms()
    t = read_text(path)
    name = {c: (field(b, 'definition') or '').strip('"') for c, b in db_entries(top_section(t, 'country_manager'))}
    owner = {s: field(b, 'country') for s, b in db_entries(top_section(t, 'states'))}
    L, N, G, P, free = defaultdict(set), defaultdict(dict), defaultdict(dict), defaultdict(list), set()
    for _, b in db_entries(top_section(t, 'laws')):
        if field(b, 'active') == 'yes':
            L[field(b, 'country')].add(field(b, 'law').strip('"'))
    for _, b in db_entries(top_section(t, 'institutions')):
        N[field(b, 'country')][(field(b, 'institution') or '').strip('"')] = int(field(b, 'investment') or 0)
    for _, b in db_entries(top_section(t, 'interest_groups')):
        m = re.search(r'\n\s*political_strength=(\d+)', b)
        G[field(b, 'country')][field(b, 'definition').strip('"')] = (int(m[1]) if m else 0, float(field(b, 'clout') or 0),
                                                                    field(b, 'in_government') == 'yes')
    for _, b in db_entries(top_section(t, 'pops')):
        wf = int(field(b, 'workforce') or 0)
        m = re.search(r'interest_group_support_array=\{ \d+([^}]*)\}', b)
        if wf and m:
            P[owner.get(field(b, 'location'))].append((field(b, 'type'), wf, max(1, int(field(b, 'wealth') or 0)),
                int(field(b, 'political_strength') or 0) / wf, {int(x): int(y) for x, y in re.findall(r'(\d+)=(\d+)', m[1])}))
    # holders of Civilian Supremacy at the start: cwp_army_weight_start_1946 (amendments are not read from the save)
    control = set('USA GBR CAN AST NZL IRE SWI SWE NOR DEN NET BEL LUX ICL FIN FRA RUS'.split())
    print('tag   save  new  civilians-only  officers-left  group-multiplier')
    out = {}
    for c in sorted(name, key=name.get):
        tag = name[c]
        if (tags and tag not in tags) or not P[c] or not G[c]:
            continue
        left = [base[i] + sum(laws[k][i] for k in L[c] if k in laws)
                + sum(inst[k][i] * n for k, n in N[c].items() if k in inst) for i in (0, 1)]
        gs, att = CIVILIAN_CONTROL if tag in control and 'law_disarmed_nation' not in L[c] else (0, 0)
        gone = sum(v * (N[c].get(i, 0) if i else 1) for k, (v, i) in OLD_GROUP.items() if k in L[c])
        cut = sum(v for k, v in OLD_OFFICERS.items() if k in L[c])
        old, new, civ = [0.] * 9, [0.] * 9, [0.] * 9
        for kind, wf, w, ps, sup in P[c]:
            now, x, s = ps, sup.get(0, 0), sum(sup.values())
            if kind in OLD_BASE and ps:
                m = ps / table[w] - OLD_BASE[kind] - (cut if kind == 'officers' else 0)
                now = (table[w] + left[kind == 'soldiers']) * max(0, m)
            r = s / (s + att * x) if s else 1
            for i, n in sup.items():
                if i > 8: continue
                old[i] += ps * n
                k = n * r * (1 + att if i == 0 else 1)
                new[i] += now * k
                civ[i] += (0 if kind in OLD_BASE else now) * k
        act = [G[c].get(g, (0, 0, 0))[0] for g in IG]
        cl = [G[c].get(g, (0, 0, 0))[1] for g in IG]
        mult = [a / b if b else 1 for a, b in zip(act, old)]
        k = max([a / b for a, b in zip(act, cl) if b > .001] or [0])
        votes = [max(0, b * k - a) for a, b in zip(act, cl)]  # strength from votes, taken as unchanged
        f = mult[:]
        f[0] = max(0, f[0] - gone + gs)

        def share(a):
            r = [x * y + v for x, y, v in zip(a, f, votes)]
            return [x / (sum(r) or 1) for x in r]
        a, b = share(new), share(civ)
        out[tag] = (cl, a, [G[c].get(g, (0, 0, 0))[2] for g in IG])
        print(f'{tag:4} {100 * cl[0]:5.1f}{100 * a[0]:5.1f}{100 * b[0]:10.1f}{left[0] / base[0]:14.2f}{mult[0]:15.2f}')
    return out


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    if sys.argv[1] == '--floor':
        sys.exit(floor())
    predict(sys.argv[1], sys.argv[2:])
