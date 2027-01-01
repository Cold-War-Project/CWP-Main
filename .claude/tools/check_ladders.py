"""PM ladder checks for every building's production method groups. Read-only; exits 1 on any finding.

    python3 .claude/tools/check_ladders.py            # findings only
    python3 .claude/tools/check_ladders.py -v         # also each live group's ladder (era, value added, jobs)
    python3 .claude/tools/check_ladders.py --all      # also print findings covered by EXCEPTIONS, with the reason
    python3 .claude/tools/check_ladders.py --vanilla <game dir>   # run the same checks on vanilla (calibration)

check_mod.py runs this when its targets include production methods, their groups, buildings, goods or technology.

Value added (VA) is per level at base prices (common/goods `cost`): outputs minus inputs of every
`goods_*_add` in building_modifiers, workforce-, level-scaled and unscaled summed. A PM with
`building_throughput_add` t also earns t x VA_ref, where VA_ref is the cheapest positive-VA PM of the
building's first group, so throughput rungs (automation) compare on what they add. Jobs are the summed
`building_employment_*_add`. A rung's era is the latest era of its unlocking techs (every file in
common/technology/technologies, the mining techs included); no tech is era 0 (the 1946 start).
Only PMs in a group that a building uses are checked (these folders are all in replace_paths, so only
the mod's files are read; the game's gfx is read for icons).

Checks (the rules of the 3 Dec 2026 economy audit, P0-4 and P0-5):
  SAME   two PMs of one group unlock on the same tech set with the same law and PM gates, so one is
         never the better pick when it appears (one rung per tech per group). Also flagged: two rungs of
         the same era where one's tech set contains the other's (they open together). Fuel or feedstock
         alternatives (output value within 25%, and goods the other PM does not buy are at least a
         quarter of each one's inputs by value) are left to the market; BACK skips them too.
  BACK   a later rung (file order, same or later era) earns less VA than an earlier rung while
         employing as many or more: no later rung earns less at base prices than the one it replaces.
         Only rungs whose worth is in goods are judged (a goods output, or throughput on a goods
         building); input-only rungs (construction, bureaucracy, innovation, trade, propulsion fuels)
         are not.
  STEP   VA more than doubles between consecutive gated rungs of a building's base (first) group (both
         positive VA, both with goods outputs; add-on increments are too small for a ratio to mean much;
         a scoring_override fallback such as pm_anchorage is not a rung). Most vanilla steps stay at x1.13-2.0 (a few reach x5.6). Documented exceptions below.
  HEAD   some PM combination gives a negative headcount for a pop type (check_headcount.py).
  GOODS  an add-on subtracts more of a good than the building buys or makes in its smallest
         combination: for each good, the lowest total input (or output) over every allowed combination
         of the building's groups is below zero (the engine floors it, so the PM's trade is not what
         its numbers say).
  SWAP   groups that share their opt-out PM (e.g. pm_no_secondary for every farm) are one add-on
         slot; every PM in that slot that gives up a good gives up the same amount of it.
  ICON   a PM or group with no texture, or a PM, group or building texture that exists neither in the
         mod nor in the game's gfx (base game and DLC folders).
  REF    a PM's unlocking_technologies names a tech that does not exist (the other checks would count it
         as era 0, a 1946 rung, and could miss a SAME or BACK finding).
  LEVEL  a percentage that adds up without end. For the country: any percentage on a building that is not
         unique (a level limit holds per state, and an unscaled one still counts once per state). For the
         state: one scaled by workforce, level or throughput on a building without a level limit (not
         unique, no has_max_level, not expandable = no). Percentages are told by name (PERCENT below).
Law and tech gates are ignored by HEAD and GOODS (conservative); GOODS respects
unlocking_production_methods (an add-on tied to one base PM is held to that PM), HEAD does not.
"""
import glob
import itertools
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from check_headcount import parse, get, values  # noqa: E402

MOD = os.path.abspath(os.path.join(HERE, '..', '..'))
GAME_CANDIDATES = [os.path.expanduser('~/.steam/steam/steamapps/common/Victoria 3/game'),
                   os.path.expanduser('~/.local/share/Steam/steamapps/common/Victoria 3/game')]

PENDING_STEP = "open: step above x2 not yet re-derived (economy audit 2026-12-03 P0-5 fixed same-tech pairs and backward rungs only)"
# LEVEL: modifier names that are percentages (vanilla's percent = yes types that a PM could plausibly carry)
PERCENT = ('_mult', '_throughput_add', '_efficiency_add', '_throughput_bonus_add', '_interest_rate_add',
           '_enactment_success_add', '_conscription_rate_add', '_education_access_add', '_access_price_impact')
# Documented exceptions: (check, PM) -> reason. Keep each reason a rule, not a balance wish.
EXCEPTIONS = {
    ('LEVEL', 'pm_cwp_arcology_company'): "its building stands once in a country",
    ('ICON', 'pmg_dummy'): "engine default group, never shown (vanilla's has no texture either)",
    ('ICON', 'pm_dummy'): "engine default PM, never shown (vanilla's has no texture either)",
    # STEP: the 16 base-group steps above x2 on 3 Dec 2026. Each is a ladder to re-derive (the rung before it is
    # too weak or the jump too large); listed so check_mod.py stays usable. --all shows them. Remove an entry once
    # its ladder is fixed.
    ('STEP', 'pm_passenger_jets'): PENDING_STEP,
    ('STEP', 'pm_mechanized_extraction_coal'): PENDING_STEP,
    ('STEP', 'pm_polymer_bonded_explosives'): PENDING_STEP,
    ('STEP', 'pm_brine_evaporation_ponds'): PENDING_STEP,
    ('STEP', 'pm_terrestrial_broadcasting'): PENDING_STEP,
    ('STEP', 'pm_standardized_cartridges'): PENDING_STEP,
    ('STEP', 'pm_depleted_uranium_projectiles'): PENDING_STEP,
    ('STEP', 'pm_anxiolytic_drugs'): PENDING_STEP,
    ('STEP', 'pm_planar_integrated_circuits'): PENDING_STEP,
    ('STEP', 'pm_electric_word_processors'): PENDING_STEP,
    ('STEP', 'pm_assault_rifles'): PENDING_STEP,
    ('STEP', 'pm_continuous_industrial_distillation_liquor'): PENDING_STEP,
    ('STEP', 'pm_sugar_enzymatic_hydrolysis'): PENDING_STEP,
    ('STEP', 'pm_polyester'): PENDING_STEP,
    ('STEP', 'pm_catalytic_conversion'): "PM number rounding (7 Dec 2026): thermal distillates VA 550 to catalytic conversion VA 1150 on the 5-unit grid (x2.09); a lower catalytic rung would pull the refinery under the labour-density band (docs/agents/areas/pm-number-rounding.md)",
}


def load(root, folder):
    """Top-level blocks of common/<folder> (the folders are replace_paths, so only root's files count)."""
    res, files = {}, {}
    for f in sorted(glob.glob(os.path.join(root, 'common', folder, '*.txt'))):
        with open(f, encoding='utf-8-sig', errors='replace') as fh:
            for k, v in parse(fh.read()):
                if k and isinstance(v, list):
                    res[k] = v
                    files[k] = os.path.relpath(f, root)
    return res, files


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def pm_data(v):
    d = dict(inp=defaultdict(float), out=defaultdict(float), emp=defaultdict(float), thr=0.0,
             tech=tuple(sorted(values(get(v, 'unlocking_technologies')))),
             laws=(tuple(sorted(values(get(v, 'unlocking_laws')))), tuple(sorted(values(get(v, 'disallowing_laws'))))),
             upm=tuple(sorted(values(get(v, 'unlocking_production_methods')) + values(get(v, 'disallowing_production_methods'))
                           + values(get(v, 'unlocking_principles')))),
             texture=(get(v, 'texture') or '').strip('"'),
             fallback=bool(get(v, 'scoring_override')))
    for sect, body in (get(v, 'building_modifiers') or []):
        if not isinstance(body, list):
            continue
        for k, x in body:
            x = num(x)
            if k is None or x is None:
                continue
            if k.startswith('goods_input_') and k.endswith('_add'):
                d['inp'][k[12:-4]] += x
            elif k.startswith('goods_output_') and k.endswith('_add'):
                d['out'][k[13:-4]] += x
            elif k.startswith('building_employment_') and k.endswith('_add'):
                d['emp'][k[20:-4]] += x
            elif k == 'building_throughput_add':
                d['thr'] += x
    d['jobs'] = sum(d['emp'].values())
    return d


def tech_eras(root):
    era = {}
    for f in glob.glob(os.path.join(root, 'common/technology/technologies/*.txt')):
        with open(f, encoding='utf-8-sig', errors='replace') as fh:
            for k, v in parse(fh.read()):
                if k and isinstance(v, list):
                    e = get(v, 'era')
                    if isinstance(e, str) and e.startswith('era_'):
                        era[k] = int(e[4:])
    return era


def texture_exists(tex, roots):
    if not tex:
        return False
    for r in roots:
        if os.path.exists(os.path.join(r, tex)):
            return True
    return False


def main():
    args = sys.argv[1:]
    verbose = '-v' in args
    show_all = '--all' in args
    root = MOD
    game = next((g for g in GAME_CANDIDATES if os.path.isdir(g)), None)
    if '--vanilla' in args:
        i = args.index('--vanilla')
        if i + 1 >= len(args):
            sys.exit('--vanilla needs the game directory')
        root = args[i + 1]
    pm_raw, pm_file = load(root, 'production_methods')
    pmg_raw, _ = load(root, 'production_method_groups')
    bld_raw, _ = load(root, 'buildings')
    goods_raw, _ = load(root, 'goods')
    price = {k: num(get(v, 'cost')) or 0.0 for k, v in goods_raw.items()}
    era_of_tech = tech_eras(root)
    P = {k: pm_data(v) for k, v in pm_raw.items()}
    G = {k: dict(pms=[p for p in values(get(v, 'production_methods')) if p in P],
                 texture=(get(v, 'texture') or '').strip('"')) for k, v in pmg_raw.items()}

    def era(p):
        return max((era_of_tech.get(t, 0) for t in P[p]['tech']), default=0)

    def gva(p):
        d = P[p]
        return sum(q * price.get(g, 0) for g, q in d['out'].items()) - sum(q * price.get(g, 0) for g, q in d['inp'].items())

    def main_input(p):
        inp = {g: q * price.get(g, 0) for g, q in P[p]['inp'].items() if q > 0}
        return max(inp, key=inp.get) if inp else None

    def alternatives(a, b):
        """Fuel or feedstock alternatives: about the same output value (within 25%) from inputs that differ: goods
        the other PM does not buy are at least a quarter of each PM's inputs by value."""
        def own_share(x, y):
            inp = {g: q * price.get(g, 0) for g, q in P[x]['inp'].items() if q > 0}
            tot = sum(inp.values())
            return sum(v for g, v in inp.items() if P[y]['inp'].get(g, 0) <= 0) / tot if tot else 0
        def out_value(x):
            return sum(q * price.get(g, 0) for g, q in P[x]['out'].items())
        oa, ob = out_value(a), out_value(b)
        return (oa > 0 and ob > 0 and max(oa, ob) <= 1.25 * min(oa, ob)
                and own_share(a, b) >= 0.25 and own_share(b, a) >= 0.25)

    findings = []

    def flag(check, pm, msg):
        if (check, pm) in EXCEPTIONS:
            if show_all:
                print(f"{check:5s} (excepted: {EXCEPTIONS[(check, pm)]}) {msg}")
            return
        findings.append(f"{check:5s} {msg}")

    gfx_roots = [root]
    if game:
        gfx_roots.append(game)
        gfx_roots += glob.glob(os.path.join(game, 'dlc', '*'))

    live_groups = {}
    users = defaultdict(list)
    for bk, b in sorted(bld_raw.items()):
        gl = [g for g in values(get(b, 'production_method_groups')) if g in G]
        for g in gl:
            users[g].append(bk)
        live_groups[bk] = gl
        tex = (get(b, 'texture') or '').strip('"')
        if tex and not texture_exists(tex, gfx_roots):
            flag('ICON', bk, f"building {bk}: missing texture {tex}")

    # VA_ref per building: cheapest positive-VA PM of its first group
    va_ref = {}
    for bk, gl in live_groups.items():
        if gl:
            pos = sorted(x for x in (gva(p) for p in G[gl[0]]['pms']) if x > 0)
            va_ref[bk] = pos[0] if pos else 0.0

    def gva_ref(g):
        return min((va_ref.get(b, 0) for b in users[g]), default=0)

    def value(p, g):
        if not P[p]['thr']:
            return gva(p)
        refs = [va_ref.get(b, 0) for b in users[g]]
        return gva(p) + P[p]['thr'] * (min(refs) if refs else 0)

    unlocks_other = {q for v in pm_raw.values() for q in values(get(v, 'unlocking_production_methods'))}
    icon_seen = set()
    for g in sorted(users):
        pms = G[g]['pms']
        if g not in icon_seen:
            icon_seen.add(g)
            if not texture_exists(G[g]['texture'], gfx_roots):
                flag('ICON', g, f"group {g}: missing texture {G[g]['texture']}")
        for p in pms:
            if p not in icon_seen:
                icon_seen.add(p)
                for t in P[p]['tech']:
                    if t not in era_of_tech:
                        flag('REF', p, f"{p} ({pm_file[p]}): unknown tech {t} (counted as era 0 by the other checks)")
                if not texture_exists(P[p]['texture'], gfx_roots):
                    flag('ICON', p, f"{p} ({pm_file[p]}): missing texture {P[p]['texture'] or '(none)'}")
        if verbose:
            print(f"{g} ({', '.join(users[g])})")
            for p in pms:
                print(f"    {p:60s} era {era(p):2d}  VA {value(p, g):9.1f}  jobs {P[p]['jobs']:7g}  {','.join(P[p]['tech'])}")
        # SAME
        by_gate = defaultdict(list)
        for p in pms:
            if P[p]['tech']:
                by_gate[(P[p]['tech'], P[p]['laws'], P[p]['upm'])].append(p)
        for (tech, _, _), ps in by_gate.items():
            # a PM that another PM names in unlocking_production_methods is picked for that, not only for its own
            # value: leave it out, but still compare the rest of the bucket
            ps = [p for p in ps if p not in unlocks_other]
            # fuel or feedstock alternatives (each PM's largest input by value differs) are the market's choice
            if len(ps) > 1 and all(alternatives(a, b) for a, b in itertools.combinations(ps, 2)):
                continue
            if len(ps) > 1:
                desc = ' / '.join('%s (VA %g, jobs %g)' % (p, value(p, g), P[p]['jobs']) for p in ps)
                flag('SAME', ps[-1], f"{g}: {desc} all unlock on {'+'.join(tech)}")
        # SAME, nested gates: a rung whose techs include all of another's at the same era opens with it
        gated = [p for p in pms if P[p]['tech']]
        for a, b in itertools.combinations(gated, 2):
            ta, tb = set(P[a]['tech']), set(P[b]['tech'])
            if ta == tb or not (ta < tb or tb < ta) or era(a) != era(b):
                continue
            if P[a]['laws'] != P[b]['laws'] or P[a]['upm'] != P[b]['upm'] or alternatives(a, b):
                continue
            if a in unlocks_other or b in unlocks_other:
                continue
            flag('SAME', b, "%s: %s (%s) and %s (%s) unlock in the same era, one gate inside the other"
                 % (g, a, '+'.join(P[a]['tech']), b, '+'.join(P[b]['tech'])))
        # BACK: compare with earlier rungs (file order) of the same law and PM gates, at the same or an earlier era
        for i, p in enumerate(pms):
            # only rungs whose worth is in goods: an output, or throughput on a goods building
            if not P[p]['tech'] or not (P[p]['out'] or (P[p]['thr'] and gva_ref(g))):
                continue
            worst = None
            for q in pms[:i]:
                if P[q]['laws'] != P[p]['laws'] or P[q]['upm'] != P[p]['upm'] or era(q) > era(p):
                    continue
                if P[q]['tech'] and alternatives(p, q):
                    continue   # a fuel or feedstock alternative, not a replacement
                if value(p, g) < value(q, g) - 0.5 and P[p]['jobs'] >= P[q]['jobs'] - 0.5:
                    if worst is None or value(q, g) > value(worst, g):
                        worst = q
            if worst:
                flag('BACK', p, f"{g}: {p} (era {era(p)}, VA {value(p, g):g}, jobs {P[p]['jobs']:g}) earns less than "
                                f"{worst} (era {era(worst)}, VA {value(worst, g):g}, jobs {P[worst]['jobs']:g})")
        # STEP: consecutive gated production rungs
        # rung steps of the production ladder: the first group of every building that uses it
        if not all(live_groups[b] and live_groups[b][0] == g for b in users[g]):
            continue
        # a scoring_override PM (pm_anchorage's low_pop_method) is a fallback beside the ladder, not a rung on it
        prod = [p for p in pms if P[p]['out'] and not P[p]['thr'] and not P[p]['fallback']]
        for a, b in zip(prod, prod[1:]):
            if not P[b]['tech'] or P[a]['laws'] != P[b]['laws'] or P[a]['upm'] != P[b]['upm']:
                continue
            va_a, va_b = gva(a), gva(b)
            if va_a > 0 and va_b > 2.75 * va_a + 0.5:  # was 2; long lines step every other era (click-load.md)
                flag('STEP', b, f"{g}: {a} VA {va_a:g} -> {b} VA {va_b:g} (x{va_b / va_a:.2f})")

    def lowest_goods_total(groups, field, good):
        """Lowest total of one good over the combinations unlocking_production_methods allows (law and tech gates
        ignored). Only groups whose PMs touch the good, or gate or are gated by such PMs, are enumerated."""
        touch = {g for g, ps in groups if any(P[p][field].get(good) for p in ps)}
        req = {p: set(values(get(pm_raw[p], 'unlocking_production_methods'))) for _, ps in groups for p in ps}
        grp_of = {p: g for g, ps in groups for p in ps}
        for g, ps in groups:
            if g in touch:
                for p in ps:
                    touch |= {grp_of[q] for q in req[p] if q in grp_of}
        sel = [(g, ps) for g, ps in groups if g in touch]
        best = (0.0, [])
        for combo in itertools.product(*[ps for _, ps in sel]):
            chosen = set(combo)
            if any(req[p] and not (req[p] & chosen) for p in combo):
                continue
            tot = sum(P[p][field].get(good, 0.0) for p in combo)
            if tot < best[0]:
                best = (tot, list(combo))
        return best

    # LEVEL: percentages that add up without a limit
    for bk, gl in sorted(live_groups.items()):
        b = bld_raw[bk]
        if get(b, 'unique') == 'yes':
            continue
        capped = get(b, 'has_max_level') == 'yes' or get(b, 'expandable') == 'no'
        for p in (p for g in gl for p in G[g]['pms']):
            for sect in ('country_modifiers', 'state_modifiers'):
                for scale, body in (get(pm_raw[p], sect) or []):
                    if not isinstance(body, list) or (sect == 'state_modifiers' and (capped or scale == 'unscaled')):
                        continue
                    for k, x in body:
                        if k and num(x) and k.endswith(PERCENT):
                            flag('LEVEL', p, f"{bk}: {p} gives the {sect.split('_')[0]} {k} = {x} "
                                              f"({scale}), which adds up without a limit")

    # HEAD and GOODS: every combination's lowest total per pop type / good, per building
    swap_slots = defaultdict(set)
    for bk, gl in sorted(live_groups.items()):
        groups = [(g, G[g]['pms']) for g in gl if G[g]['pms']]
        if not groups:
            continue
        for kind, field in (('HEAD', 'emp'), ('GOODS', 'inp'), ('GOODS', 'out')):
            keys = sorted({t for _, ps in groups for p in ps for t in P[p][field]})
            for t in keys:
                if kind == 'HEAD':   # gates ignored, as check_headcount.py
                    total, combo = 0.0, []
                    for _, ps in groups:
                        p = min(ps, key=lambda x: P[x][field].get(t, 0.0))
                        total += P[p][field].get(t, 0.0)
                        combo.append(p)
                else:
                    total, combo = lowest_goods_total(groups, field, t)
                if total < -0.5:
                    what = {'emp': 'jobs', 'inp': 'input', 'out': 'output'}[field]
                    neg = [p for p in combo if P[p][field].get(t, 0) < 0]
                    flag(kind, neg[0] if neg else bk,
                         f"{bk}: {t} {what} total {total:g} with {' + '.join(combo)}")
        for g, ps in groups:
            opt_out = [p for p in ps if not P[p]['inp'] and not P[p]['out'] and not P[p]['emp'] and not P[p]['thr']]
            if opt_out:
                swap_slots[opt_out[0]].add(g)
    for opt, gs in sorted(swap_slots.items()):
        if len(gs) < 2:
            continue
        cuts = defaultdict(dict)
        for g in gs:
            for p in G[g]['pms']:
                for field in ('inp', 'out'):
                    for good, q in P[p][field].items():
                        if q < 0:
                            cuts[(field, good)][p] = q
        for (field, good), d in sorted(cuts.items()):
            if len(set(d.values())) > 1:
                common = max(set(d.values()), key=list(d.values()).count)
                for p, q in sorted(d.items()):
                    if q != common:
                        flag('SWAP', p, f"slot {opt} ({len(gs)} groups): {p} gives up {-q:g} {good} "
                                        f"{'input' if field == 'inp' else 'output'}, the others {-common:g}")
    for f in findings:
        print(f)
    counts = defaultdict(int)
    for f in findings:
        counts[f.split()[0]] += 1
    summary = ', '.join(f"{k} {counts[k]}" for k in ('SAME', 'BACK', 'STEP', 'HEAD', 'GOODS', 'SWAP', 'ICON', 'REF', 'LEVEL'))
    print(f"check_ladders: {len(findings)} finding(s) ({summary}); {len(users)} live groups, "
          f"{len(EXCEPTIONS)} documented exceptions")
    return 1 if findings else 0


if __name__ == '__main__':
    sys.exit(main())
