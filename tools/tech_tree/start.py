#!/usr/bin/env python3
"""1946 start consistency: is every building and PM placed by common/history/buildings available to its owner
at start (tier effects in 00_starting_inventions.txt plus add_technology_researched grants in history/countries)?

Run from the mod root:
    python3 tools/tech_tree/start.py              # list conflicts
    python3 tools/tech_tree/start.py --stepdown   # also print, for each PM conflict, the highest earlier rung
                                                  # of the same group the owner has (CSV: file,line,owner,building,old,new)
    python3 tools/tech_tree/start.py --write      # apply those step-downs to the history files in place
                                                  # (and keep each stepped slot's bureaucracy, see restore())
    python3 tools/tech_tree/start.py --restore REV  # re-apply that bureaucracy rule to slots whose PMs differ from
                                                  # git revision REV (for step-downs written before the rule)
    python3 tools/tech_tree/start.py --unused     # list granted techs that are later than era_2 and that no
                                                  # start building or PM of that owner needs
"""
import collections
import glob
import math
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import pdx  # noqa: E402
from check import load_techs, objects, unlocks  # noqa: E402


def walk(e):
    for k, op, v, *_ in e:
        yield k, v


def tier_effects():
    eff = {}
    for k, v in walk(pdx.parse_file(ROOT + '/common/scripted_effects/00_starting_inventions.txt')[0]):
        if isinstance(v, list):
            ts, calls = [], []
            for k2, v2 in walk(v):
                if k2 == 'add_technology_researched':
                    ts.append(v2)
                elif k2 and k2.startswith('effect_'):
                    calls.append(k2)
            eff[k] = (ts, calls)
    return eff


def countries():
    out = {}
    for f in sorted(glob.glob(ROOT + '/common/history/countries/*.txt')):
        for k, v in walk(pdx.parse_file(f)[0]):
            if k != 'COUNTRIES' or not isinstance(v, list):
                continue
            for tag, body in walk(v):
                if not tag or not tag.startswith('c:') or not isinstance(body, list):
                    continue
                o = out.setdefault(tag[2:], dict(grants=[], calls=[], file=os.path.relpath(f, ROOT)))

                def rec(b):
                    for k2, v2 in walk(b):
                        if k2 == 'add_technology_researched':
                            o['grants'].append(v2)
                        elif k2 and k2.startswith('effect_starting') and 'tech' in k2:
                            o['calls'].append(k2)
                        elif isinstance(v2, list):
                            rec(v2)
                rec(body)
    return out


def slots():
    """(owner, state, building, [pms], file, {pm: line})"""
    out = []
    for f in sorted(glob.glob(ROOT + '/common/history/buildings/*.txt')):
        text = open(f, encoding='utf-8-sig', errors='replace').read()
        ents = pdx.parse_text(text)[0]

        def rec(b, owner, state):
            for k, op, v, s, e in b:
                if not isinstance(v, list):
                    continue
                if k and k.startswith('region_state:'):
                    rec(v, k.split(':')[1], state)
                elif k and k.startswith('s:'):
                    rec(v, owner, k)
                elif k == 'create_building':
                    bl, pms, lines = None, [], {}
                    for k2, op2, v2, s2, e2 in v:
                        if k2 == 'building':
                            bl = v2
                        if k2 == 'activate_production_methods' and isinstance(v2, list):
                            for x in v2:
                                pms.append(x[2])
                                lines[x[2]] = text.count('\n', 0, x[3]) + 1
                    out.append((owner, state, bl, pms, os.path.relpath(f, ROOT), lines))
                else:
                    rec(v, owner, state)
        rec(ents, None, None)
    return out


def bureaucracy(pm):
    """Country bureaucracy a PM adds per fully staffed level (country_modifiers workforce_scaled)."""
    tot = 0.0
    for cm in pdx.get(pm or [], 'country_modifiers'):
        for ws in pdx.get(cm, 'workforce_scaled'):
            for x in pdx.get(ws, 'country_bureaucracy_add'):
                tot += float(x)
    return tot


def restore(L, ln, old, hv, ctx, base=None):
    """Rule: a step-down never lowers a slot's start bureaucracy.

    L is the file's line list (edited in place), ln the 1-based line of the slot's activate_production_methods, old
    the slot's PMs before the step-down, hv the owner's techs, base the file's lines before the step-down (default L).
    First raise every bureaucracy-producing PM of the slot to the highest rung of its group the owner has (so it stays
    era-valid at start). If the slot still makes less per level than before, set each ownership's levels to
    ceil(levels before x old / new), never below the current levels, so re-running changes nothing.
    Returns (old per level, new per level, levels before, levels after), or None if nothing changed."""
    pms, groups, bgroups, need = ctx
    base = base or L

    def per_level(names):
        return sum(bureaucracy(pms.get(p)) for p in names)
    start = ln - 1
    while 'create_building' not in L[start]:
        start -= 1
    orig = L[start:ln]
    line = L[ln - 1]
    b_old = per_level(old)
    if per_level(re.findall(r'"(pm_\w+)"', line)) >= b_old:
        return None
    for p in re.findall(r'"(pm_\w+)"', line):
        lst = next((g for g in groups.values() if p in g), None)
        if not lst or not bureaucracy(pms.get(p)):
            continue
        best = p
        for q in lst[lst.index(p) + 1:]:
            if all(x in hv for x in need.get(q, [])) and bureaucracy(pms.get(q)) > bureaucracy(pms.get(best)):
                best = q
        line = line.replace(f'"{p}"', f'"{best}"', 1)
    L[ln - 1] = line
    b_new = per_level(re.findall(r'"(pm_\w+)"', line))
    lv_old = lv_new = 0
    for i in range(start, ln - 1):
        m = re.search(r'levels\s*=\s*(\d+)', L[i])
        if not m:
            continue
        n = int(m.group(1))
        mb = re.search(r'levels\s*=\s*(\d+)', base[i])
        n0 = int(mb.group(1)) if mb else n
        k = max(n, n0 if b_new >= b_old else math.ceil(n0 * b_old / b_new))
        lv_old += n0
        lv_new += k
        L[i] = L[i][:m.start(1)] + str(k) + L[i][m.end(1):]
    if L[start:ln] == orig:
        return None
    return b_old, b_new, lv_old, lv_new

def main():
    techs = load_techs()
    eff = tier_effects()
    C = countries()
    pms = objects('production_methods')
    blds = objects('buildings')
    groups = {g: pdx.bare(pdx.get(v, 'production_methods')[0]) for g, v in objects('production_method_groups').items()
              if pdx.get(v, 'production_methods')}
    need = {k: unlocks(v) for k, v in list(pms.items()) + list(blds.items())}
    bgroups = {b: (pdx.bare(pdx.get(v, 'production_method_groups')[0]) if pdx.get(v, 'production_method_groups') else [])
               for b, v in blds.items()}

    def have(tag):
        s = set(C[tag]['grants'])

        def call(e):
            ts, calls = eff.get(e, ([], []))
            s.update(ts)
            for x in calls:
                call(x)
        for e in C[tag]['calls']:
            call(e)
        return s
    H = {t: have(t) for t in C}
    errs = []
    for t, s in H.items():
        for x in s:
            if x not in techs:
                errs.append(f'GRANT {t}: unknown tech {x}')
    for e, (ts, _) in eff.items():
        for x in ts:
            if x in techs and techs[x]['era'] > 2:
                errs.append(f'TIER {e}: grants {x} (era {techs[x]["era"]})')
    conflicts = collections.Counter()
    steps = []
    restored = []
    ctx = (pms, groups, bgroups, need)
    owner_at = {}
    used = collections.defaultdict(set)
    for owner, state, bl, pml, f, lines in slots():
        if owner not in H:
            continue
        for ln in set(lines.values()):
            owner_at[(f, ln)] = owner
        hv = H[owner]
        for it in [bl] + pml:
            used[owner] |= set(need.get(it, []))
            miss = [x for x in need.get(it, []) if x not in hv]
            if not miss:
                continue
            conflicts[(owner, it, ' '.join(miss))] += 1
            if it in pms:
                grp = [g for g in bgroups.get(bl, []) if it in groups.get(g, [])]
                new = ''
                if grp:
                    lst = groups[grp[0]]
                    for p in reversed(lst[:lst.index(it)]):
                        if all(x in hv for x in need.get(p, [])):
                            new = p
                            break
                steps.append((f, lines.get(it), state, owner, bl, it, new))
    for e in errs:
        print(e)
    for (o, it, m), n in sorted(conflicts.items()):
        print(f'CONFLICT {o} {it} needs {m} ({n} slots)')
    print(f'{len(errs)} grant/tier problems, {sum(conflicts.values())} conflicting slots', file=sys.stderr)
    if '--stepdown' in sys.argv or '--write' in sys.argv:
        print('file,line,state,owner,building,old_pm,new_pm')
        for s in steps:
            print(','.join(str(x) for x in s))
    if '--write' in sys.argv:
        byf = collections.defaultdict(list)
        for f, ln, st, o, b, old, new in steps:
            if new:
                byf[f].append((ln, old, new))
        for f, lst in byf.items():
            p = os.path.join(ROOT, f)
            raw = open(p, encoding='utf-8-sig', newline='').read()
            L = raw.split('\n')
            before = {}
            for ln, old, new in lst:
                assert f'"{old}"' in L[ln - 1], (f, ln, old)
                before.setdefault(ln, re.findall(r'"(pm_\w+)"', L[ln - 1]))
                L[ln - 1] = L[ln - 1].replace(f'"{old}"', f'"{new}"', 1)
            for ln, old in before.items():
                r = restore(L, ln, old, H[owner_at[(f, ln)]], ctx)
                if r:
                    restored.append((f, ln, owner_at[(f, ln)]) + r)
            open(p, 'w', encoding='utf-8-sig', newline='').write('\n'.join(L))
        print(f'stepped down {sum(len(v) for v in byf.values())} slots in {len(byf)} files', file=sys.stderr)
    if '--restore' in sys.argv:
        rev = sys.argv[sys.argv.index('--restore') + 1]
        for f in sorted({k[0] for k in owner_at}):
            try:
                base = subprocess.run(['git', '-C', ROOT, 'show', f'{rev}:{f}'], capture_output=True, check=True,
                                      text=True, encoding='utf-8-sig').stdout.split('\n')
            except subprocess.CalledProcessError:
                continue
            p = os.path.join(ROOT, f)
            raw = open(p, encoding='utf-8-sig', newline='').read()
            L = raw.split('\n')
            if len(L) != len(base):
                print(f'RESTORE skip {f}: line count differs from {rev}', file=sys.stderr)
                continue
            hit = False
            for i, (a, b) in enumerate(zip(base, L)):
                if a != b and 'activate_production_methods' in a and (f, i + 1) in owner_at:
                    r = restore(L, i + 1, re.findall(r'"(pm_\w+)"', a), H[owner_at[(f, i + 1)]], ctx, base)
                    if r:
                        restored.append((f, i + 1, owner_at[(f, i + 1)]) + r)
                        hit = True
            if hit:
                open(p, 'w', encoding='utf-8-sig', newline='').write('\n'.join(L))
    if restored:
        print('file,line,owner,bureaucracy_per_level_old,bureaucracy_per_level_new,levels_old,levels_new')
        for r in restored:
            print(','.join(str(x) for x in r))
        print(f'kept bureaucracy in {len(restored)} slots: levels {sum(r[5] for r in restored)} -> '
              f'{sum(r[6] for r in restored)}, bureaucracy {sum(r[3] * r[5] for r in restored):.0f} before step-down, '
              f'{sum(r[4] * r[6] for r in restored):.0f} after', file=sys.stderr)
    if '--unused' in sys.argv:
        for t in sorted(C):
            for g in C[t]['grants']:
                if g in techs and techs[g]['era'] > 2 and g not in used[t]:
                    print(f'UNUSED {t} {g} (era {techs[g]["era"]}) in {C[t]["file"]}')


if __name__ == '__main__':
    main()
