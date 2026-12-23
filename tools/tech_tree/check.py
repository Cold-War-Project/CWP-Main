#!/usr/bin/env python3
"""Consistency checks for the tech tree against the real mod files. Run from the mod root:
    python3 tools/tech_tree/check.py [--removed key1,key2,...]

Checks:
  A. No live reference to a removed tech key (keys in --removed, plus removed.txt beside this script).
  B. Within every PM group, the era of each rung (max era of its unlocking techs) never decreases in file order.
  C. Every building has, in each of its PM groups, a PM available by the building's own era.
  D. No unlocking_technologies block names a tech that does not exist or names the same tech twice.
  E. Every tech either unlocks something (a PM, building, law, unit, ...) or carries a modifier.
  F. Every PM group used by a building offers at least one PM under every combination of laws (one law per
     law group that the group's PMs name in unlocking_laws / disallowing_laws). unlocking_laws is an exact
     match (a law variant does not satisfy its parent, as vanilla lists variants separately). PMs gated on
     identity, religion, principle or another PM count as unavailable; company-category gates count as met
     (every company has a category); techs are ignored (C covers them). Groups no PM of which names a law
     are skipped (that is not a law question).
Exit code 1 on any failure.
"""
import glob
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import pdx  # noqa: E402


def rd(p):
    return open(p, encoding='utf-8-sig', errors='replace').read()


def load_techs():
    techs = {}
    for f in glob.glob(ROOT + '/common/technology/technologies/*.txt'):
        for k, o, v, *_ in pdx.parse_file(f)[0]:
            if isinstance(v, list):
                era = (pdx.get(v, 'era') or ['era_0'])[0]
                mods = pdx.get(v, 'modifier')
                techs[k] = dict(era=int(era.split('_')[1]), mods=bool(mods and mods[0]))
    return techs


def objects(folder):
    out = {}
    for f in sorted(glob.glob(ROOT + f'/common/{folder}/*.txt')):
        for k, o, v, *_ in pdx.parse_file(f)[0]:
            if isinstance(v, list) and k:
                out[k] = v
    return out


def unlocks(v):
    ut = pdx.get(v, 'unlocking_technologies')
    return pdx.bare(ut[0]) if ut and isinstance(ut[0], list) else []


def main():
    errs = []
    techs = load_techs()
    removed = set()
    rf = os.path.join(HERE, 'removed.txt')
    if os.path.exists(rf):
        removed |= {l.split('#')[0].strip() for l in open(rf) if l.split('#')[0].strip()}
    for a in sys.argv[1:]:
        if a.startswith('--removed='):
            removed |= set(a.split('=', 1)[1].split(','))
    # A
    if removed:
        pat = r'\b(' + '|'.join(sorted(removed)) + r')\b'
        res = subprocess.run(['git', 'grep', '-n', '-P', pat, '--', 'common', 'events', 'gfx', 'history', 'map_data',
                              'localization', 'tools/state_traits/spec.json'], cwd=ROOT, capture_output=True, text=True).stdout
        for line in res.splitlines():
            body = line.split(':', 2)[2]
            if body.strip().startswith('#'):
                continue
            # textures and loc of other keys may contain the word inside a path or a sentence
            if re.search(r'\.(dds|png)', body) or line.startswith('localization/english/cwp/technology/'):
                continue
            errs.append('A removed key referenced: ' + line[:200])
    pms = objects('production_methods')
    groups = objects('production_method_groups')
    blds = objects('buildings')

    def era_of(item, v):
        ts = unlocks(v)
        for t in ts:
            if t not in techs:
                errs.append(f'D {item}: unknown tech {t}')
        if len(ts) != len(set(ts)):
            errs.append(f'D {item}: duplicate tech in unlocking_technologies {ts}')
        return max([techs[t]['era'] for t in ts if t in techs], default=0)
    pm_era = {k: era_of(k, v) for k, v in pms.items()}
    b_era = {k: era_of(k, v) for k, v in blds.items()}
    g_list = {}
    for g, v in groups.items():
        pl = pdx.get(v, 'production_methods')
        g_list[g] = pdx.bare(pl[0]) if pl else []
    # B
    for g, lst in g_list.items():
        for i in range(1, len(lst)):
            a, b = lst[i - 1], lst[i]
            if a in pm_era and b in pm_era and pm_era[b] < pm_era[a]:
                errs.append(f'B {g}: {a} (era {pm_era[a]}) before {b} (era {pm_era[b]})')
        for p in lst:
            if p not in pms:
                errs.append(f'B {g}: unknown PM {p}')
    # C
    nb = 0
    for b, v in blds.items():
        gl = pdx.get(v, 'production_method_groups')
        for g in (pdx.bare(gl[0]) if gl else []):
            lst = [p for p in g_list.get(g, []) if p in pm_era]
            if lst and min(pm_era[p] for p in lst) > b_era[b]:
                errs.append(f'C {b} (era {b_era[b]}): group {g} has no PM before era {min(pm_era[p] for p in lst)}')
            nb += 1
    # E: anything that names a tech counts as an unlock
    named = set()
    for f in glob.glob(ROOT + '/common/**/*.txt', recursive=True):
        if '/technology/' in f:
            continue
        t = rd(f)
        for blk in re.findall(r'(?:unlocking_technologies|unlocked_by_technologies|disabling_technologies|required_techs_for_colonization|technologies)\s*=\s*\{([^{}]*)\}', t):
            named |= set(re.findall(r'[\w\-]+', re.sub(r'#.*', '', blk)))
        named |= set(re.findall(r'has_technology_researched\s*=\s*([\w\-]+)', t))
    for k, d in techs.items():
        if not d['mods'] and k not in named and k not in ('nationalism', 'pan-nationalism'):
            errs.append(f'E {k}: unlocks nothing and has no modifier')
    # F
    law_group = {}
    for k, v in objects('laws').items():
        g = pdx.get(v, 'group')
        if g and isinstance(g[0], str):
            law_group[k] = g[0]
    group_laws = {}
    for k, g in law_group.items():
        group_laws.setdefault(g, []).append(k)

    def law_list(v, key):
        b = pdx.get(v, key)
        return pdx.bare(b[0]) if b and isinstance(b[0], list) else []
    other_gates = ('unlocking_identity', 'unlocking_religions',
                   'unlocking_production_methods', 'unlocking_principles')
    used_groups = set()
    for b, v in blds.items():
        gl = pdx.get(v, 'production_method_groups')
        used_groups |= set(pdx.bare(gl[0]) if gl else [])
    import itertools
    for g in sorted(used_groups):
        lst = [p for p in g_list.get(g, []) if p in pms]
        rules = []
        lgs = set()
        for p in lst:
            v = pms[p]
            if any(pdx.get(v, k) for k in other_gates):
                continue
            un, dis = law_list(v, 'unlocking_laws'), law_list(v, 'disallowing_laws')
            for l in un + dis:
                if l not in law_group:
                    errs.append(f'F {p}: unknown law {l}')
                else:
                    lgs.add(law_group[l])
            rules.append((p, set(un), set(dis)))
        if not lst or not lgs:
            continue
        lgs = sorted(lgs)
        missing = []
        for combo in itertools.product(*[group_laws[x] for x in lgs]):
            cs = set(combo)
            if not any((not un or un & cs) and not (dis & cs) for _, un, dis in rules):
                missing.append(combo)
        if missing:
            ex = ', '.join('+'.join(c) for c in missing[:6])
            errs.append(f'F {g}: no PM under {len(missing)} law combination(s): {ex}')
    for e in errs:
        print(e)
    print(f'{len(techs)} techs, {len(pms)} PMs in {len(g_list)} groups, {len(blds)} buildings ({nb} building-groups); '
          f'{len(removed)} removed keys; {len(errs)} problems', file=sys.stderr)
    sys.exit(1 if errs else 0)


if __name__ == '__main__':
    main()
