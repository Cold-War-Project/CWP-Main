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
    python3 tools/tech_tree/start.py --close      # write the grants the closure rules below ask for into each
                                                  # country's history file (idempotent)

Closure rules, checked on every run (each miss is printed as a CLOSE line and counted as a problem):
  baseline   every country holds the tier 5 techs of each category (the baseline), and every tier N package holds
             every tech of tier N+1 (tiers nest)
  building   the techs of every start building and its listed PMs (era 1-2, with prerequisites) are start techs
  prereq     every start tech's prerequisites are start techs too (a grant brings its era 1-2 prerequisites; a
             prerequisite of era 3+ is reported as prereq-late: drop the grant that needs it and step its PMs down)
  producer   every good that a country's start buildings (and the UNIVERSAL buildings every country has) consume, under
             their listed PMs or any PM of the same group the owner can switch to, can be produced by the owner: some buildable non-subsistence
             building that outputs it has, in every PM group, a PM the owner has the techs for. Where none does,
             --close grants the techs (with prerequisites, era 1-2 only) of the producer that needs the fewest.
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

# Buildings every country has: the financial district (the ownership building of private owners) and the construction sector.
CLOSE_NOTE = '# Closure (tools/tech_tree/start.py --close)'
UNIVERSAL = ['building_financial_district', 'building_construction_sector']


def prereqs():
    out = {}
    for f in sorted(glob.glob(ROOT + '/common/technology/technologies/*.txt')):
        for k, o, v, *_ in pdx.parse_file(f)[0]:
            if isinstance(v, list) and k:
                out[k] = unlocks(v)
    return out


def close_up(s, pre):
    """s plus every prerequisite, recursively."""
    out, todo = set(s), list(s)
    while todo:
        for p in pre.get(todo.pop(), []):
            if p not in out:
                out.add(p)
                todo.append(p)
    return out


def pm_goods(v, kind):
    out = set()

    def rec(b):
        for k, o, x, *_ in b:
            if isinstance(x, list):
                rec(x)
            elif k and k.startswith(f'goods_{kind}_') and k.endswith('_add'):
                out.add(k[len(f'goods_{kind}_'):-4])
    rec(v or [])
    return out


def closure(H, C, eff, techs, pms, blds, groups, bgroups, need):
    """{tag: (adds, notes)}: the grants each country needs for the baseline, prereq and producer rules."""
    pre = prereqs()
    base = set()
    for cat in ('production', 'society', 'military'):
        base |= set(eff.get(f'effect_starting_{cat}_technologies_tier_5', ([], []))[0])
    gl = {b: [groups[g] for g in bgroups.get(b, []) if g in groups] for b in blds}
    producers = collections.defaultdict(set)
    for b, lists in gl.items():
        if (pdx.get(blds[b], 'buildable') or ['yes'])[0] == 'no' or 'subsistence' in b:
            continue
        for lst in lists:
            for p in lst:
                for g in pm_goods(pms.get(p), 'output'):
                    producers[g].add(b)

    def ok(x, hv):
        return all(t in hv for t in need.get(x, []))

    def cost(b, g, hv):
        """Techs (closed, era <= 2) the owner lacks to run b with some PM that outputs g; None if impossible."""
        want = set(need.get(b, []))
        for lst in gl[b]:
            want |= set(need.get(min(lst, key=lambda p: (len(close_up(need.get(p, []), pre) - hv), lst.index(p))), []))
        outs = [p for lst in gl[b] for p in lst if g in pm_goods(pms.get(p), 'output')]
        best = None
        for p in outs:
            add = close_up(want | set(need.get(p, [])), pre) - hv
            if any(techs.get(t, {}).get('era', 99) > 2 for t in add):
                continue
            if best is None or len(add) < len(best):
                best = add
        return best

    used = collections.defaultdict(list)
    for owner, state, bl, pml, f, lines in slots():
        if owner not in H or bl not in blds:
            continue
        used[owner].append((bl, pml))
    out = {}
    for tag, hv0 in H.items():
        hv = set(hv0)
        notes = []
        miss = base - hv
        if miss:
            notes.append('baseline ' + ' '.join(sorted(miss)))
        hv |= base
        for bl, pml in used.get(tag, ()):
            want = close_up({t for x in [bl] + pml for t in need.get(x, [])}, pre) - hv
            if want and all(techs.get(t, {}).get('era', 99) <= 2 for t in want):
                notes.append(f'building {bl}: ' + ' '.join(sorted(want)))
                hv |= want
        n = close_up(hv, pre) - hv
        late = {t for t in n if techs.get(t, {}).get('era', 99) > 2}
        # do not grant era 1-2 prerequisites reached only through a late tech that is itself not granted
        n = close_up(hv | {t for t in hv if not any(q in late for q in pre.get(t, []))}, {
            k: [q for q in v if q not in late] for k, v in pre.items()}) - hv if late else n
        if late:
            notes.append('prereq-late (not granted; drop the grant that needs it and step its PMs down) '
                         + ' '.join(sorted(late)))
        n -= late
        if n:
            notes.append('prereq ' + ' '.join(sorted(n)))
        hv |= n
        seen = set()
        while True:  # producer techs open new PMs, whose inputs need producers too
            consumed = set()
            for bl, pml in used.get(tag, []) + [(b, []) for b in UNIVERSAL]:
                for lst in gl[bl]:
                    # the listed PM, and every PM of the group the owner can switch to (the AI picks among them)
                    for p in set(x for x in pml if x in lst) | {x for x in lst if ok(x, hv)}:
                        for g in pm_goods(pms.get(p), 'input'):
                            consumed.add((g, bl))
            todo = [(g, bl) for g, bl in sorted(consumed) if g not in seen]
            if not todo:
                break
            for g, bl in todo:
                if g in seen:
                    continue
                seen.add(g)
                if any(all(any(ok(p, hv) for p in lst) for lst in gl[b]) and ok(b, hv)
                       and any(g in pm_goods(pms.get(p), 'output') and ok(p, hv) for lst in gl[b] for p in lst)
                       for b in producers.get(g, ())):
                    continue
                if not producers.get(g):
                    continue  # no buildable producer anywhere (deposits come from pops' savings)
                opts = [(len(c), sorted(c), b) for b in sorted(producers.get(g, ())) for c in [cost(b, g, hv)] if c is not None]
                if not opts:
                    notes.append(f'producer {g} (for {bl}): no era 1-2 producer')
                    continue
                k, add, b = min(opts)
                notes.append(f'producer {g} (for {bl}): {b} needs ' + ' '.join(add))
                hv |= set(add)
        out[tag] = (sorted(hv - set(hv0)), notes)
    return out


def drop_grants(f, tag, dup):
    """Remove add_technology_researched lines for dup from the country file (one c: block per file) (and a grant comment left with no grant)."""
    p = os.path.join(ROOT, f)
    L = open(p, encoding='utf-8-sig', newline='').read().split('\n')
    pat = re.compile(r'\s*add_technology_researched\s*=\s*(\w+)\s*(#.*)?\r?$')
    L = [l for l in L if not (pat.match(l) and pat.match(l).group(1) in dup)]
    L = [l for i, l in enumerate(L) if not ((l.strip().startswith('# Technologies in use in 1946') or l.strip().startswith(CLOSE_NOTE))
                                            and (i + 1 >= len(L) or not pat.match(L[i + 1])))]
    open(p, 'w', encoding='utf-8-sig', newline='').write('\n'.join(L))


def write_grants(C, adds):
    """Append the closure grants to each country's history block, after its last tech line."""
    n = 0
    for tag, (add, _) in sorted(adds.items()):
        if not add:
            continue
        p = os.path.join(ROOT, C[tag]['file'])
        L = open(p, encoding='utf-8-sig', newline='').read().split('\n')
        start = next(i for i, l in enumerate(L) if re.match(r'\s*c:' + tag + r'\s*\??=', l))
        depth, end = 0, start
        for end in range(start, len(L)):
            depth += L[end].split('#')[0].count('{') - L[end].split('#')[0].count('}')
            if depth == 0 and end > start:
                break
        note = [i for i in range(start, end) if L[i].strip().startswith(CLOSE_NOTE)]
        if note:  # extend the existing closure block
            at = note[0]
            while re.match(r'\s*add_technology_researched', L[at + 1]):
                at += 1
            new = []
        else:
            at = max(i for i in range(start, end) if re.match(r'\s*(add_technology_researched|effect_starting_\w*technologies)', L[i]))
            new = [re.match(r'\s*', L[at]).group(0) + CLOSE_NOTE + ': prerequisites of the technologies above, and the technologies '
                   'of a producer for each good the start buildings consume']
        ind = re.match(r'\s*', L[at]).group(0)
        new += [f'{ind}add_technology_researched = {t}' for t in add]
        L[at + 1:at + 1] = new
        open(p, 'w', encoding='utf-8-sig', newline='').write('\n'.join(L))
        n += 1
    print(f'closure grants written to {n} country files', file=sys.stderr)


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

    def have(tag, grants=True):
        s = set(C[tag]['grants']) if grants else set()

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
    for t in sorted(C):
        dup = sorted(set(C[t]['grants']) & have(t, grants=False))
        if dup:
            errs.append(f'GRANT {t}: already in its tier packages (--close removes the line): ' + ' '.join(dup))
            if '--close' in sys.argv:
                drop_grants(C[t]['file'], t, dup)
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
    for cat in ('production', 'society', 'military'):
        for n in range(1, 5):
            hi, lo = (set(eff.get(f'effect_starting_{cat}_technologies_tier_{k}', ([], []))[0]) for k in (n, n + 1))
            if lo - hi:
                errs.append(f'TIER {cat} {n} lacks tier {n + 1} techs: ' + ' '.join(sorted(lo - hi)))
    adds = closure(H, C, eff, techs, pms, blds, groups, bgroups, need)
    for t, (add, notes) in sorted(adds.items()):
        for x in notes:
            errs.append(f'CLOSE {t}: {x}')
    if '--close' in sys.argv:
        write_grants(C, adds)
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
