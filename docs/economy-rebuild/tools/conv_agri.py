"""History chain step 'agri' (phase 7a, Module A; design docs/economy-rebuild/designs/phase7a.md).

1. Farm mechanization. Rice entries on the old shared `pm_early_mechanized_harvesting` move to the paddy PMG
   (`pm_power_tillers_and_transplanters`), millet entries to the sorghum-millet PMG (`pm_small_tractors`); each
   falls back (rice: manual harvesting; millet: animal traction) where the owner lacks `agricultural_mechanization`,
   which now gates the dryland step too (dryland entries without it go to manual harvesting).
2. Every farm cultivation PM is checked against the owner's 1946 technologies and lowered to the highest step it
   unlocks (none expected).
3. Fertilizer. Farms and plantations now buy fertilizer instead of most of their chemicals. For each owner tag the
   chemicals its farms and plantations no longer buy are taken out of its chemical plants (levels, largest remainder
   over its entries, every entry keeps a level), and fertilizer plants covering 1.05 x its farms' and plantations'
   fertilizer demand are added in the states where it has chemical plants (one entry per state, owned like the
   chemical plant's first owner). Demand of tags without chemical plants is pooled and spread over all chemical-plant
   states by their share of chemical-plant levels, so world supply covers world demand. Coke-oven ammonia
   everywhere (no natural gas wells in the 1946 history).
Inputs are frozen: country technologies are read from the pristine commit (PRISTINE, set by chain.py), the
production methods from gen_agri's tables and the 7a base commit. Prints totals before and after.
"""
import os, re, subprocess, sys
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from conv_mines import read, write, blocks, match_brace
import gen_agri
from gen_mines import git_show, load_costs

PRISTINE = None      # set by chain.py
BASE = gen_agri.BASE
TARGET = 1.05
FARMS = {f'building_{c}_farm': c for c in gen_agri.CROPS}
CHEM = 'building_chemical_plants'
CHEM_DEFAULT_PM = 'pm_pre_war_chemicals'   # first PM of pmg_base_fertilizer: entries naming none get it
CHEM_BASE_PMS = ['pm_pre_war_chemicals', 'pm_inorganic_synthesis', 'pm_bulk_petrochemical_production',
                 'pm_advanced_catalytic_synthesis', 'pm_integrated_specialty_production']   # pmg_base_fertilizer (the automation PMs only add throughput)

def techs_by_tag(mod, worktree=False):
    """{tag: 1946 technologies}, from the pristine commit (frozen input), or from the working tree with worktree=True
    (what the game checks: gdp_additions skips rows the owner cannot build, and round 3 E added technologies there)"""
    if worktree:
        def show(path): return open(os.path.join(mod, path), encoding='utf-8-sig').read()
        def ls(path): return sorted(os.listdir(os.path.join(mod, path)))
    else:
        def show(path): return git_show(mod, PRISTINE, path)
        def ls(path): return subprocess.run(['git', '-C', mod, 'ls-tree', '--name-only', f'{PRISTINE}:{path}'],
                                            capture_output=True, check=True).stdout.decode('utf-8').split('\n')
    eff_text = show('common/scripted_effects/00_starting_inventions.txt')
    eff = {}
    for s, o, c, k in blocks(eff_text, r'effect_starting_\w+'):
        body = eff_text[o + 1:c]
        eff[k] = (set(re.findall(r'add_technology_researched\s*=\s*(\w+)', body)),
                  re.findall(r'\b(effect_starting_\w+)\s*=\s*yes', body))
    def expand(name, seen=()):
        if name not in eff or name in seen: return set()
        t, calls = eff[name]
        out = set(t)
        for c in calls: out |= expand(c, seen + (name,))
        return out
    files = ls('common/history/countries')
    tags = defaultdict(set)
    for f in files:
        if not f.endswith('.txt'): continue
        t = show(f'common/history/countries/{f}')
        for m0 in re.finditer(r'\b(c:\w+)\s*\??=\s*\{', t):   # history files use 'c:TAG ?= {' (7e review of the parser)
            k = m0.group(1); o = m0.end() - 1; c = match_brace(t, o)
            body = t[o + 1:c]
            tag = k[2:]
            tags[tag] |= set(re.findall(r'add_technology_researched\s*=\s*(\w+)', body))
            for call in re.findall(r'\b(effect_starting_\w+)\s*=\s*yes', body): tags[tag] |= expand(call)
    return tags

def pm_table(text):
    return gen_agri.pm_effects(text)

def entry_levels(body):
    return sum(int(x) for x in re.findall(r'\blevels\s*=\s*(\d+)', body))

def reduce_levels(body, k):
    """take k levels out of an entry, largest owner first, every owner keeping at least 1"""
    owners = []
    ao = blocks(body, 'add_ownership')[0]
    for s, o, c, kk in blocks(body, 'building|country', ao[1] + 1, ao[2]):
        m = re.search(r'\blevels\s*=\s*(\d+)', body[o:c])
        owners.append([o + m.start(1), o + m.end(1), int(m.group(1))])
    left = k
    for ow in sorted(owners, key=lambda x: -x[2]):
        take = min(left, ow[2] - 1)
        ow.append(ow[2] - take); left -= take
    assert left == 0, (k, [o[2] for o in owners])
    for s, e, old, new in sorted(owners, key=lambda x: -x[0]):
        body = body[:s] + str(new) + body[e:]
    return body

def largest_remainder(total, weights):
    """integer shares of total proportional to weights {key: w}"""
    W = sum(weights.values())
    if total <= 0 or W <= 0: return {k: 0 for k in weights}
    raw = {k: total * w / W for k, w in weights.items()}
    out = {k: int(v) for k, v in raw.items()}
    for k in sorted(raw, key=lambda k: (-(raw[k] - out[k]), str(k)))[:total - sum(out.values())]: out[k] += 1
    return out

def run(work, mod):
    assert PRISTINE, 'run through chain.py'
    load_costs(mod)
    gen = gen_agri.build(mod, BASE)
    new_eff = pm_table(gen['common/production_methods/02_agro.txt']); new_eff.update(pm_table(gen['common/production_methods/04_plantations.txt']))
    old_eff = pm_table(git_show(mod, BASE, 'common/production_methods/02_agro.txt'))
    old_eff.update(pm_table(git_show(mod, BASE, 'common/production_methods/04_plantations.txt')))
    chem_eff = pm_table(git_show(mod, PRISTINE, 'common/production_methods/01_industry.txt'))
    fert_eff = pm_table(gen['common/production_methods/cwp_agri_fertilizer_plant.txt'])
    # 7b: Secondary PMs take land by goods_output_grain_mult; the totals apply it (the pre-7a PMs have none)
    new_mult = gen_agri.grain_mult('\n'.join(gen[k] for k in gen if k.startswith('common/production_methods/')))
    tech = techs_by_tag(mod)
    tech_of = {pre: t for pre, t, *_ in gen_agri.LADDER}
    hb = os.path.join(work, 'common/history/buildings')
    files = [f for f in sorted(os.listdir(hb)) if f.endswith('.txt')]
    texts = {f: read(os.path.join(hb, f)) for f in files}
    assert not any('building_fertilizer_plant' in t for t, _ in texts.values()), 'run from the pristine copy (chain.py)'

    # ---- pass 1: per-tag fertilizer demand, chemicals no longer bought, chemical plant entries
    dem = defaultdict(float); dchem = defaultdict(float)
    chem_entries = defaultdict(list)   # tag -> [(file, entry start, state key, levels, output per level)]
    stats = defaultdict(int)
    for f in files:
        t, _ = texts[f]
        for ss, so, sc, sk in blocks(t, r's:STATE_\w+'):
            for rs, ro, rc, rk in blocks(t, r'region_state:\w+', so + 1, sc):
                tag = rk.split(':')[1]
                for bs, bo, bc, bk in blocks(t, r'create_building', ro + 1, rc):
                    body = t[bo:bc + 1]
                    b = re.search(r'\bbuilding\s*=\s*"?(\w+)', body).group(1)
                    lv = entry_levels(body)
                    pms = re.findall(r'"(pm_\w+)"', body)
                    if b == CHEM:
                        base = [p for p in pms if p in CHEM_BASE_PMS] or [CHEM_DEFAULT_PM]
                        out_pl = chem_eff[base[0]][1]['chemicals']
                        n_own = len(re.findall(r'\blevels\s*=', body))
                        chem_entries[tag].append((f, bs, sk, lv, out_pl, lv - n_own))
                        stats['chem_entries'] += 1; stats['chem_levels'] += lv
                        continue
                    for p in pms:
                        if p in new_eff: dem[tag] += lv * new_eff[p][0].get('fertilizer', 0)
                        if p in old_eff and p in new_eff:
                            dchem[tag] += lv * (old_eff[p][0].get('chemicals', 0) - new_eff[p][0].get('chemicals', 0))
    world_dem, world_dchem = sum(dem.values()), sum(dchem.values())
    importers = {t for t in dem if not chem_entries.get(t)}
    pool_dem = sum(dem[t] for t in importers); pool_dchem = sum(dchem[t] for t in importers)
    chem_lv = {t: sum(e[3] for e in es) for t, es in chem_entries.items()}
    share_dem = {t: pool_dem * lv / sum(chem_lv.values()) for t, lv in chem_lv.items()}
    share_dchem = {t: pool_dchem * lv / sum(chem_lv.values()) for t, lv in chem_lv.items()}

    # ---- plan per tag: chemical levels out, fertilizer levels in (by state)
    cut = {}       # (file, entry start) -> levels to remove
    add = defaultdict(int)   # (file, entry start) -> fertilizer levels to add after that chemical entry
    fpm = {}       # (file, entry start) -> fertilizer PM
    for tag, es in chem_entries.items():
        out_avg = sum(e[3] * e[4] for e in es) / sum(e[3] for e in es)
        removable = sum(e[5] for e in es)   # every owner of an entry keeps a level
        n_cut = min(removable, round((dchem[tag] + share_dchem[tag]) / out_avg))
        for (f, bs, *_), k in largest_remainder(n_cut, {(e[0], e[1]): e[5] for e in es}).items():
            if k: cut[(f, bs)] = k
        # coke-oven everywhere in 1946: the 1946 history has no natural gas wells, so Haber-Bosch plants would start
        # without their main input (review 2026-11-25); the AI switches where it has gas and the technology
        pm = 'pm_coke_oven_ammonia'
        per = fert_eff[pm][1]['fertilizer']
        n_add = round(TARGET * (dem[tag] + share_dem[tag]) / per)
        by_state = defaultdict(int); first = {}
        for f, bs, sk, lv, *_ in es:
            by_state[sk] += lv; first.setdefault(sk, (f, bs))
        for sk, k in largest_remainder(n_add, by_state).items():
            if k: add[first[sk]] += k; fpm[first[sk]] = pm
        stats[f'fert_{pm}'] += n_add; stats['chem_cut'] += n_cut

    # ---- pass 2: rewrite
    before = {f: texts[f][0] for f in files}
    for f in files:
        t, bom = texts[f]
        out, pos = [], 0
        for ss, so, sc, sk in blocks(t, r's:STATE_\w+'):
            for rs, ro, rc, rk in blocks(t, r'region_state:\w+', so + 1, sc):
                tag = rk.split(':')[1]
                have = tech[tag]
                for bs, bo, bc, bk in blocks(t, r'create_building', ro + 1, rc):
                    body = t[bo:bc + 1]
                    b = re.search(r'\bbuilding\s*=\s*"?(\w+)', body).group(1)
                    new = body
                    if b in FARMS:
                        crop = FARMS[b]
                        lv = entry_levels(body)
                        stats['farm_entries'] += 1; stats['farm_levels'] += lv
                        if '"pm_early_mechanized_harvesting"' in new:
                            if crop == 'rice':
                                to = 'pm_power_tillers_and_transplanters' if 'agricultural_mechanization' in have else 'pm_manual_harvesting'
                            elif crop == 'millet':
                                to = 'pm_small_tractors' if 'agricultural_mechanization' in have else 'pm_animal_traction_and_tools'
                            else:
                                to = 'pm_early_mechanized_harvesting' if 'agricultural_mechanization' in have else 'pm_manual_harvesting'
                            if to != 'pm_early_mechanized_harvesting':
                                new = new.replace('"pm_early_mechanized_harvesting"', f'"{to}"')
                                stats[f'mech {crop} -> {to}'] += lv
                        for i, (pre, tk, *_) in enumerate(gen_agri.LADDER):
                            key = f'{pre}_{crop}_farm'
                            if f'"{key}"' in new and tk and tk not in have:
                                j = max(x for x in range(i) if not gen_agri.LADDER[x][1] or gen_agri.LADDER[x][1] in have)
                                new = new.replace(f'"{key}"', f'"{gen_agri.LADDER[j][0]}_{crop}_farm"')
                                stats[f'cultivation lowered {crop}'] += lv
                    elif b == CHEM and (f, bs) in cut:
                        new = reduce_levels(new, cut[(f, bs)])
                    if (f, bs) in add:
                        ind = re.match(r'[ \t]*', t[t.rfind('\n', 0, bs) + 1:]).group(0)
                        ao = blocks(new, r'add_ownership')[0]
                        first = blocks(new, r'building|country', ao[1] + 1, ao[2])[0]
                        sub = re.sub(r'\blevels\s*=\s*\d+', f'levels={add[(f, bs)]}', new[first[0]:first[2] + 1])
                        new += (f'\n{ind}create_building={{\n{ind}\tbuilding="building_fertilizer_plant"\n{ind}\tadd_ownership={{\n'
                                f'{ind}\t\t{sub}\n{ind}\t}}\n{ind}\treserves=1\n{ind}\tactivate_production_methods={{ "{fpm[(f, bs)]}" }}\n{ind}}}')
                        stats['fert_entries'] += 1
                    if new != body:
                        out.append(t[pos:bo]); out.append(new); pos = bc + 1
        out.append(t[pos:])
        write(os.path.join(hb, f), ''.join(out), bom)
        texts[f] = (''.join(out), bom)

    # ---- totals
    supply = sum(add[k] * fert_eff[fpm[k]][1]['fertilizer'] for k in add)
    chem_out_cut = sum(cut[k] * next(e[4] for es in chem_entries.values() for e in es if (e[0], e[1]) == k) for k in cut)
    print(f'  farms: {stats["farm_entries"]} entries, {stats["farm_levels"]} levels')
    for k in sorted(s for s in stats if s.startswith('mech ') or s.startswith('cultivation')):
        print(f'    {k}: {stats[k]} levels')
    print(f'  chemical plants: {stats["chem_entries"]} entries, {stats["chem_levels"]} levels; {stats["chem_cut"]} levels removed '
          f'({chem_out_cut:.0f} chemicals a week); chemicals no longer bought by farms and plantations {world_dchem:.0f}')
    print(f'  fertilizer: demand {world_dem:.0f} a week (of which {pool_dem:.0f} in {len(importers)} tags without chemical plants); '
          f'plants {stats["fert_entries"]} entries, levels coke-oven {stats["fert_pm_coke_oven_ammonia"]}, '
          f'Haber-Bosch {stats["fert_pm_haber_bosch_ammonia"]}; supply {supply:.0f} ({supply / world_dem:.2f} x demand)')
    assert 0.95 <= supply / world_dem <= 1.15
    # nominal world supply/demand of the goods the step moves (named PMs at full staffing; defaults not modelled)
    old_all, new_all = all_pm_effects(mod), all_pm_effects(mod)
    new_all.update(new_eff); new_all.update(fert_eff)
    a = nominal_sd(before, old_all); b = nominal_sd({f: texts[f][0] for f in files}, new_all, new_mult)
    for g in REPORT_GOODS:
        (sa, da), (sb, db) = a.get(g, (0, 0)), b.get(g, (0, 0))
        r = lambda s, d: f'{s / d:.3f}' if d else '-'
        print(f'    {g:20s} supply/demand {sa:9.0f}/{da:9.0f} ({r(sa, da)}) -> {sb:9.0f}/{db:9.0f} ({r(sb, db)})')
    fa, fb = farm_totals(before, old_all), farm_totals({f: texts[f][0] for f in files}, new_all, new_mult)
    for crop in gen_agri.CROPS:
        (ga, ja), (gb, jb) = fa[crop], fb[crop]
        print(f'    {crop:7s} grain {ga:8.0f} -> {gb:8.0f} ({(gb / ga - 1) * 100 if ga else 0:+.1f}%), jobs {ja:10.0f} -> {jb:10.0f}')
    ga, gb = sum(v[0] for v in fa.values()), sum(v[0] for v in fb.values())
    ja, jb = sum(v[1] for v in fa.values()), sum(v[1] for v in fb.values())
    print(f'    farms   grain {ga:8.0f} -> {gb:8.0f} ({(gb / ga - 1) * 100:+.1f}%), jobs {ja:10.0f} -> {jb:10.0f}')

REPORT_GOODS = ['fertilizer', 'chemicals', 'grain', 'industrial_minerals', 'coal', 'natural_gas', 'electricity']

def all_pm_effects(mod):
    """every production method at BASE (the pre-7a database)"""
    names = subprocess.run(['git', '-C', mod, 'ls-tree', '--name-only', f'{BASE}:common/production_methods'],
                           capture_output=True, check=True).stdout.decode('utf-8').split()
    eff = {}
    for n in names: eff.update(pm_table(git_show(mod, BASE, f'common/production_methods/{n}')))
    return eff

def nominal_sd(texts, eff, mult=None):
    """world supply/demand; grain output times (1 + the entry's summed goods_output_grain_mult)"""
    sd = defaultdict(lambda: [0.0, 0.0])
    for b, lv, pms in each_entry_nested(texts):
        m = 1 + sum((mult or {}).get(p, 0) for p in pms)
        for p in pms:
            if p not in eff: continue
            i, o, _ = eff[p]
            for g, x in o.items():
                x = x * m if g == 'grain' and x > 0 else x
                if x > 0: sd[g][0] += lv * x
                else: sd[g][1] -= lv * x
            for g, x in i.items(): sd[g][1] += lv * x
    return {g: tuple(v) for g, v in sd.items()}

def farm_totals(texts, eff, mult=None):
    out = {c: [0.0, 0.0] for c in gen_agri.CROPS}
    for b, lv, pms in each_entry_nested(texts):
        if b not in FARMS: continue
        m = 1 + sum((mult or {}).get(p, 0) for p in pms)
        for p in pms:
            if p not in eff: continue
            i, o, j = eff[p]
            out[FARMS[b]][0] += lv * (o.get('grain', 0) * (m if o.get('grain', 0) > 0 else 1) - i.get('grain', 0))
            out[FARMS[b]][1] += lv * sum(j.values())
    return {c: tuple(v) for c, v in out.items()}

def each_entry_nested(texts):
    for f, t in texts.items():
        for ss, so, sc, sk in blocks(t, r's:STATE_\w+'):
            for rs, ro, rc, rk in blocks(t, r'region_state:\w+', so + 1, sc):
                for bs, bo, bc, bk in blocks(t, r'create_building', ro + 1, rc):
                    body = t[bo:bc + 1]
                    yield (re.search(r'\bbuilding\s*=\s*"?(\w+)', body).group(1), entry_levels(body),
                           re.findall(r'"(pm_\w+)"', body))
