#!/usr/bin/env python3
"""The army's political weight: what the numbers in the mod give (docs/agents/areas/army-weight.md).

python3 docs/agents/areas/army_weight_calc.py --floor
    Sums the largest negative terms that can be in force together and compares them with the base (exit 1 if they reach it).
python3 docs/agents/areas/army_weight_calc.py SAVE [--build COMMIT] [TAG ...]
    SAVE: a text save (.v3, or .v3.zst with Python 3.14) of a build from BEFORE the change (officers x3, soldiers x1.5 in base_values).
    Recomputes every pop's strength with the terms now in the mod and prints, per country: clout in the save, clout
    predicted, clout if officers and soldiers had no strength at all, share of the officers' base left, the group's own
    multiplier, and the ruling groups' clout before and after. Without tags: every country.
    --build: the commit the save was made with. Its wealth table (common/buy_packages) is needed to read the save. Builds
    before 241881500 hold an older, steeper one. Without the option the table now in the mod is used.

Pop strength in a save is workforce x wealth table x (1 + sum of multipliers) x a factor for dependents who take part in
politics (1.0 to about 1.6, by state). Sum and factor of an army pop are read off its neighbours: engineers, machinists and
farmers of the same state and culture. The flat terms are taken to join the wealth table inside the bracket, per head:
(table + flat) x (1 + sum) x factor. That part is NOT measured.
"""
import os, re, subprocess, sys
from collections import defaultdict

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
sys.path.insert(0, ROOT)

IG = ['ig_armed_forces', 'ig_bureaucrats', 'ig_devout', 'ig_industrialists', 'ig_intelligentsia', 'ig_landowners',
      'ig_petty_bourgeoisie', 'ig_rural_folk', 'ig_trade_unions']  # the index order of a pop's support array
OFF, SOL = 'country_officers_pol_str_add', 'country_soldiers_pol_str_add'
OLD_BASE = ('officers', 'soldiers')  # x3 and x1.5 in a save from before the change
# Amendments whose terms on the Armed Forces group came with the change (a save from before it does not hold these terms).
CHANGED = ('cwp_amendment_civilian_control', 'cwp_amendment_nomenklatura', 'cwp_amendment_parliamentary_sovereignty')
NEUTRAL = ('engineers', 'machinists', 'farmers')  # types that no law or modifier multiplies, except Technocracy (engineers)
# Group multipliers the change removed: a save from before it still holds them.
OLD_GROUP = {'law_corporate_state': (.10, None), 'law_national_guard': (.05, 'institution_home_affairs'),
             'law_militarized_police': (.10, 'institution_police'),
             'law_chiefs_distribute_aid': (.10, 'institution_social_security')}
PACKAGES = 'common/buy_packages/00_buy_packages.txt'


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
    return laws, groups, inst, (val(base, OFF), val(base, SOL)), wealth_table(read(PACKAGES))


def wealth_table(text):
    return {int(a): float(b) for a, b in re.findall(r'wealth_(\d+)\s*=\s*\{\s*political_strength\s*=\s*([\d.]+)', text)}


def floor():
    laws, groups, inst, base, _ = terms()
    for _, b in entries(read('common/amendments/cwp_amendments.txt') + read('common/amendments/cwp_army_weight_amendments.txt')):
        for k in re.findall(r'law_\w+', re.search(r'allowed_laws = \{(.*?)\}', b, re.S)[1]):
            laws[k] = (laws[k][0] + min(0, val(b, OFF)), laws[k][1] + min(0, val(b, SOL)))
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


def predict(path, tags, build=None):
    from tools.econ_bench.save import read_text, top_section, db_entries, field
    laws, _, inst, base, table = terms()
    old_table = wealth_table(subprocess.run(['git', '-C', ROOT, 'show', f'{build}:{PACKAGES}'], check=True, capture_output=True,
                                            encoding='utf-8').stdout) if build else table
    amd = {k: b for f in ('cwp_amendments', 'cwp_army_weight_amendments')
           for k, b in entries(read(f'common/amendments/{f}.txt'))}
    group_terms = {k: [val(amd[k], f'interest_group_ig_armed_forces_{x}') for x in ('pol_str_mult', 'pop_attraction_mult')] for k in CHANGED}
    t = read_text(path)
    name = {c: (field(b, 'definition') or '').strip('"') for c, b in db_entries(top_section(t, 'country_manager'))}
    owner = {s: field(b, 'country') for s, b in db_entries(top_section(t, 'states'))}
    L, N, G, P, A, law_owner = (defaultdict(set), defaultdict(dict), defaultdict(dict), defaultdict(list), defaultdict(set), {})
    for i, b in db_entries(top_section(t, 'laws')):
        if field(b, 'active') == 'yes':
            law_owner[i] = field(b, 'country')
            L[field(b, 'country')].add(field(b, 'law').strip('"'))
    for _, b in db_entries(top_section(t, 'amendment_manager')):
        A[law_owner.get(field(b, 'law'))].add((field(b, 'type') or '').strip('"'))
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
            st = field(b, 'location')
            P[owner.get(st)].append((field(b, 'type'), wf, max(1, int(field(b, 'wealth') or 0)),
                int(field(b, 'political_strength') or 0), {int(x): int(y) for x, y in re.findall(r'(\d+)=(\d+)', m[1])},
                st, field(b, 'culture')))
    print('tag   save   new  civilians-only  officers-left  group-multiplier  ruling-before  ruling-after')
    out = {}
    for c in sorted(name, key=name.get):
        tag = name[c]
        if (tags and tag not in tags) or not P[c] or not G[c]:
            continue
        left = [base[i] + sum(laws[k][i] for k in L[c] if k in laws) + sum(val(amd[k], (OFF, SOL)[i]) for k in A[c] if k in amd)
                + sum(inst[k][i] * n for k, n in N[c].items() if k in inst) for i in (0, 1)]
        # cwp_army_weight_start_1946: the long-established democracies and a party-state with Home Affairs at 4 or more
        holds = 'law_disarmed_nation' not in L[c] and 'cwp_amendment_military_guardianship' not in A[c] and (
            'amendment_tradition_of_free_elections' in A[c] or 'cwp_amendment_civilian_control' in A[c]
            or 'cwp_amendment_leading_role_of_the_party' in A[c] and N[c].get('institution_home_affairs', 0) >= 4)
        held = {k for k in CHANGED if k in A[c]} | ({'cwp_amendment_civilian_control'} if holds else set())
        gs, att = (sum(group_terms[k][i] for k in held) for i in (0, 1))
        gone = sum(v * (N[c].get(i, 0) if i else 1) for k, (v, i) in OLD_GROUP.items() if k in L[c])
        # Every multiplier an army pop keeps, read off its neighbours: strength / table value of pops of the same state and
        # culture whose type has no multiplier of its own. Falls back to the state, then to the country.
        near = [defaultdict(lambda: [0., 0.]) for _ in range(3)]
        for kind, wf, w, ps, _, st, cu in P[c]:
            if kind in NEUTRAL and ps:
                for d, key in zip(near, ((st, cu), st, 0)):
                    d[key][0] += ps
                    d[key][1] += wf * old_table[w]
        old, new, civ = [0.] * 9, [0.] * 9, [0.] * 9
        for kind, wf, w, ps, sup, st, cu in P[c]:
            now, x, s = ps, sup.get(0, 0), sum(sup.values())
            if kind in OLD_BASE and ps:
                a = next((d[key] for d, key in zip(near, ((st, cu), st, 0)) if d[key][1]), [1, 1])
                now = wf * (old_table[w] + left[kind == 'soldiers']) * a[0] / a[1]
            r = s / (s + att * x) if s else 1
            for i, n in sup.items():
                if i > 8: continue
                old[i] += ps * n / wf
                k = n / wf * r * (1 + att if i == 0 else 1)
                new[i] += now * k
                civ[i] += (0 if kind in OLD_BASE else now) * k
        act = [G[c].get(g, (0, 0, 0))[0] for g in IG]
        cl = [G[c].get(g, (0, 0, 0))[1] for g in IG]
        rules = [G[c].get(g, (0, 0, 0))[2] for g in IG]
        mult = [a / b if b else 1 for a, b in zip(act, old)]
        k = max([a / b for a, b in zip(act, cl) if b > .001] or [0])
        votes = [max(0, b * k - a) for a, b in zip(act, cl)]  # strength from votes, taken as unchanged
        f = mult[:]
        f[0] = max(0, f[0] - gone + gs)

        def share(a):
            r = [x * y + v for x, y, v in zip(a, f, votes)]
            return [x / (sum(r) or 1) for x in r]
        a, b = share(new), share(civ)
        gov = [100 * sum(x for x, y in zip(z, rules) if y) for z in (cl, a)]
        out[tag] = (cl, a, rules)
        print(f'{tag:4} {100 * cl[0]:5.1f}{100 * a[0]:6.1f}{100 * b[0]:10.1f}{left[0] / base[0]:14.2f}{mult[0]:15.2f}{gov[0]:16.1f}{gov[1]:14.1f}')
    return out


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    if sys.argv[1] == '--floor':
        sys.exit(floor())
    args = sys.argv[1:]
    commit = args.pop(args.index('--build') + 1) if '--build' in args else None
    predict(args[0], [a for a in args[1:] if a != '--build'], commit)
