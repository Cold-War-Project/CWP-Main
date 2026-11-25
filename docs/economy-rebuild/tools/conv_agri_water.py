"""History chain step 'agri_water' (phase 7b, Module A; design docs/economy-rebuild/designs/phase7b.md).

1. Irrigation potential. Every state region with arable land and a farm, cotton or sugar plantation among its
   arable resources gets `building_irrigation_works = N` in capped_resources:
   N = ceil(arable land x p x WATER_IN / gravity-canal water per level), with p the share of arable land that can be
   irrigated: 0.5 in the 1946 irrigated regions (below), 0.25 with a river, delta, floodplain, valley, basin or plain
   trait, 0.05 with a desert trait and none of those, 0.10 otherwise [default; FP 29.2 "from map data"]. At least
   1.25 x the region's 1946 works levels.
2. 1946 irrigated regions: data/cwp_agri_irrigation_1946.tsv (general knowledge, unchecked) and every region with
   one of IRRIGATED_TRAITS. There, cotton and sugar plantation entries and farm entries on Improved Varieties or
   better get Irrigated; Traditional farms stay rain-fed (at 4-6.5 grain a level, water costs more than it adds).
3. Wheat and rice High-Yielding Varieties left rain-fed are lowered to Improved Varieties (HYV needs Irrigated).
4. One government-owned Irrigation Works entry per state with irrigated demand, on Gravity Canal Irrigation and
   Drainage Channels (valid under every law), levels = ceil(1.05 x water demand / 40).
5. Checks plantation and ranch history PMs against the owner's 1946 technologies (prints; plantations expected 0).
Inputs are frozen: state-region traits and arable land from the chain's work copy (no earlier step changes them),
technologies from the pristine commit (conv_agri.techs_by_tag), production methods from gen_agri's tables.
Prints totals before and after; strip-and-compare check at the end.
"""
import difflib, math, os, re, sys
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from conv_mines import read, write, blocks
import conv_agri, gen_agri
from gen_mines import top_blocks, load_costs

TARGET = 1.05
CORE_FILE = os.path.join(HERE, 'data', 'cwp_agri_irrigation_1946.tsv')
IRRIGATED_TRAITS = ['nile_river', 'indus_river', 'indus_valley', 'tigris_river', 'euphrates_river', 'mesopotamian_floodplain',
                    'rio_grande_river', 'central_valley', 'murray_darling_basin', 'ganges_river', 'bengal_delta', 'cauvery_delta',
                    'yangtze_river', 'pearl_river', 'yellow_river', 'the_red_basin', 'po_river', 'kanto_plain', 'honam_plain',
                    'nara_basin', 'longitudinal_valley', 'mekong_delta', 'chao_phraya_delta', 'irrwaddy_delta']
RIVER_RX = re.compile(r'river|delta|floodplain|valley|basin|plain')
NOT_RIVER = {'zonguldak_basin', 'kuznetsk_basin', 'khouribga_basin', 'riotinto_basin', 'south_wales_valleys', 'somorrostro_valley',
             'lake_maracaibo', 'great_lakes', 'yukon_river_salmon_run', 'the_great_basin_desert'}   # mining, lake and desert traits
P = {'core': 0.5, 'river': 0.25, 'desert': 0.05, 'other': 0.10}
CAP_FLOOR = 1.25
WORKS = 'building_irrigation_works'
WORKS_PMS = ['pm_gravity_canal_irrigation', 'pm_drainage_channels']
FARMS = {f'building_{c}_farm': c for c in gen_agri.CROPS}
PLANTS = {f'building_{p}_plantation': p for p in gen_agri.PLANT_WATER}

def gravity_water():
    return next(d[3] for d in gen_agri.DELIVERY if d[0] == WORKS_PMS[0])

def load_regions(work):
    """{STATE_X: dict(file, traits, arable, resources)}"""
    out = {}
    sd = os.path.join(work, 'map_data/state_regions')
    for f in sorted(os.listdir(sd)):
        t, _ = read(os.path.join(sd, f))
        for s, o, c, k in blocks(t, r'STATE_\w+'):
            b = t[o:c + 1]
            ar = re.search(r'\barable_land\s*=\s*(\d+)', b)
            res = re.search(r'arable_resources\s*=\s*\{([^}]*)\}', b)
            tr = re.search(r'\btraits\s*=\s*\{([^}]*)\}', b)
            out[k] = dict(file=f, arable=int(ar.group(1)) if ar else 0,
                          resources=re.findall(r'"(\w+)"', res.group(1)) if res else [],
                          traits=[x.removeprefix('state_trait_') for x in re.findall(r'"(\w+)"', tr.group(1))] if tr else [])
    return out

def core_regions():
    return {ln.split('\t')[0] for ln in open(CORE_FILE, encoding='utf-8') if ln.startswith('STATE_')}

def classify(regions):
    core = core_regions()
    missing = sorted(core - set(regions))
    assert not missing, f'unknown state regions in {CORE_FILE}: {missing}'
    irrigated = set(core) | {k for k, r in regions.items() if set(r['traits']) & set(IRRIGATED_TRAITS)}
    cls = {}
    for k, r in regions.items():
        tr = [t for t in r['traits'] if t not in NOT_RIVER]
        if k in irrigated: cls[k] = 'core'
        elif any(RIVER_RX.search(t) for t in tr): cls[k] = 'river'
        elif any('desert' in t for t in r['traits']): cls[k] = 'desert'
        else: cls[k] = 'other'
    return irrigated, cls

def pm_mults(text):
    """{pm: {good: goods_output_<good>_mult}}"""
    return {k: {g: float(a) for g, a in re.findall(r'goods_output_(\w+)_mult = (-?[\d.]+)', b)}
            for k, b in top_blocks(text).items() if k.startswith('pm_')}

def pm_techs(text):
    out = {}
    for k, b in top_blocks(text).items():
        m = re.search(r'unlocking_technologies\s*=\s*\{([^}]*)\}', b)
        if k.startswith('pm_') and m: out[k] = re.findall(r'\w+', re.sub(r'#[^\n]*', '', m.group(1)))
    return out

def totals(texts, eff, mult, goods):
    """world nominal output of goods (outputs x (1 + summed multipliers) minus inputs), farm/plantation jobs"""
    tot = defaultdict(float)
    for b, lv, pms in conv_agri.each_entry_nested(texts):
        m = defaultdict(float)
        for p in pms:
            for g, a in mult.get(p, {}).items(): m[g] += a
        for p in pms:
            if p not in eff: continue
            i, o, _ = eff[p]
            for g in goods:
                tot[g] += lv * (o.get(g, 0) * (1 + m[g]) - i.get(g, 0))
    return tot

def add_pm(body, pm):
    """append pm to the entry's activate_production_methods (or add that line before the entry's closing brace)"""
    m = re.search(r'activate_production_methods\s*=\s*\{([^}]*)\}', body)
    if m:
        return body[:m.end(1)].rstrip() + f' "{pm}" ' + body[m.end(1):]
    i = body.rindex('}'); nl = body.rfind('\n', 0, i)
    close_ind = body[nl + 1:i]
    return body[:nl] + f'\n{close_ind}\tactivate_production_methods={{ "{pm}" }}\n{close_ind}' + body[i:]

def run(work, mod):
    assert conv_agri.PRISTINE, 'run through chain.py'
    load_costs(mod)
    gen = gen_agri.build(mod, gen_agri.BASE)
    pm_text = '\n'.join(gen[k] for k in ('common/production_methods/02_agro.txt', 'common/production_methods/04_plantations.txt',
                                          'common/production_methods/cwp_agri_secondary.txt', 'common/production_methods/cwp_agri_water.txt'))
    eff = gen_agri.pm_effects(pm_text); mult = pm_mults(pm_text); ptech = pm_techs(pm_text)
    tech = conv_agri.techs_by_tag(mod)
    regions = load_regions(work)
    irrigated, cls = classify(regions)
    hb = os.path.join(work, 'common/history/buildings')
    files = [f for f in sorted(os.listdir(hb)) if f.endswith('.txt')]
    texts = {f: read(os.path.join(hb, f)) for f in files}
    assert not any(WORKS in t for t, _ in texts.values()), 'run from the pristine copy (chain.py)'
    before = {f: texts[f][0] for f in files}
    stats = defaultdict(int)
    works_by_region = defaultdict(int)
    hyv_low = []
    tech_gap = defaultdict(int)
    plant_pms = {k for k in eff if k.endswith('_plantation') or '_plantation_for_' in k or k.endswith('_vineyard')}
    ranch_pms = {k for k in eff if 'ranch' in k or k in gen_agri.RANCH_GRAIN}
    # ---- rewrite
    for f in files:
        t, bom = texts[f]
        out, pos = [], 0
        for ss, so, sc, sk in blocks(t, r's:STATE_\w+'):
            region = sk[2:]
            for rs, ro, rc, rk in blocks(t, r'region_state:\w+', so + 1, sc):
                tag = rk.split(':')[1]
                demand = 0; last_close = None; ind = None
                for bs, bo, bc, bk in blocks(t, r'create_building', ro + 1, rc):
                    body = t[bo:bc + 1]; new = body
                    b = re.search(r'\bbuilding\s*=\s*"?(\w+)', body).group(1)
                    lv = conv_agri.entry_levels(body)
                    pms = re.findall(r'"(pm_\w+)"', body)
                    last_close = bc; ind = t[t.rfind('\n', 0, bs) + 1:bs]
                    for p in pms:
                        if (p in plant_pms or p in ranch_pms) and any(x not in tech[tag] for x in ptech.get(p, [])):
                            tech_gap['ranch' if p in ranch_pms else 'plantation'] += 1
                    if b in FARMS:
                        crop = FARMS[b]
                        step = max([i for i, l in enumerate(gen_agri.LADDER) if f'{l[0]}_{crop}_farm' in pms] or [0])
                        if region in irrigated and step >= 1:
                            new = add_pm(new, 'pm_irrigated_farm'); demand += lv * gen_agri.WATER_IN
                            stats[f'irrigated {crop}'] += lv; stats['irrigated farm entries'] += 1
                        elif step == 2 and gen_agri.CROP[crop]['hyv_water']:
                            hyv = f'pm_high_yielding_varieties_{crop}_farm'
                            new = new.replace(f'"{hyv}"', f'"pm_early_chemical_agriculture_{crop}_farm"')
                            hyv_low.append((region, tag, crop, lv))
                        elif region in irrigated:
                            stats['core traditional farm levels left rain-fed'] += lv
                    elif b in PLANTS and region in irrigated:
                        new = add_pm(new, f'pm_irrigated_{PLANTS[b]}_plantation'); demand += lv * gen_agri.WATER_IN
                        stats[f'irrigated {PLANTS[b]} plantation'] += lv; stats['irrigated plantation entries'] += 1
                    if new != body:
                        out.append(t[pos:bo]); out.append(new); pos = bc + 1
                if demand and last_close is not None:
                    n = math.ceil(TARGET * demand / gravity_water())
                    works_by_region[region] += n
                    stats['works entries'] += 1; stats['works levels'] += n; stats['water demand'] += demand
                    out.append(t[pos:last_close + 1])
                    pm_s = ' '.join(f'"{p}"' for p in WORKS_PMS)
                    out.append(f'\n{ind}create_building={{\n{ind}\tbuilding="{WORKS}"\n{ind}\tadd_ownership={{\n'
                               f'{ind}\t\tcountry={{\n{ind}\t\t\tcountry="c:{tag}"\n{ind}\t\t\tlevels={n}\n{ind}\t\t}}\n'
                               f'{ind}\t}}\n{ind}\treserves=1\n{ind}\tactivate_production_methods={{ {pm_s} }}\n{ind}}}')
                    pos = last_close + 1
                    if demand and n * gravity_water() / demand > 1.5: stats['works states with supply over 1.5 x demand'] += 1
        out.append(t[pos:])
        write(os.path.join(hb, f), ''.join(out), bom)
        texts[f] = (''.join(out), bom)
    # ---- caps
    sd = os.path.join(work, 'map_data/state_regions')
    caps = defaultdict(int); by_class = defaultdict(lambda: [0, 0])
    eligible = set(gen_agri.WATER_BUILDINGS)
    for f in sorted(os.listdir(sd)):
        t, bom = read(os.path.join(sd, f))
        out, pos = [], 0
        for s, o, c, k in blocks(t, r'STATE_\w+'):
            r = regions[k]
            if not r['arable'] or not eligible & set(r['resources']): continue
            n = max(math.ceil(r['arable'] * P[cls[k]] * gen_agri.WATER_IN / gravity_water()),
                    math.ceil(CAP_FLOOR * works_by_region.get(k, 0)))
            caps[k] = n; by_class[cls[k]][0] += 1; by_class[cls[k]][1] += n
            b = t[o:c + 1]
            cr = blocks(b, 'capped_resources')
            if cr:
                _, co, cc, _ = cr[0]
                assert '\n' in b[co:cc], k   # one line per cap
                li = re.search(r'\n([ \t]+)\S', b[co:cc + 1]).group(1)
                nl = b.rfind('\n', 0, cc)   # the newline before the block's closing brace
                nb = b[:nl] + f'\n{li}{WORKS} = {n}' + b[nl:]
            else:
                m = re.search(r'\n([ \t]*)arable_resources\s*=\s*\{[^}]*\}', b)
                li = m.group(1)
                nb = b[:m.end()] + f'\n{li}capped_resources = {{\n{li}    {WORKS} = {n}\n{li}}}' + b[m.end():]
                stats['capped_resources blocks added'] += 1
            out.append(t[pos:o]); out.append(nb); pos = c + 1
        out.append(t[pos:])
        write(os.path.join(sd, f), ''.join(out), bom)
    over = [k for k, n in works_by_region.items() if n > caps.get(k, 0)]
    assert not over, over
    # ---- report
    G = ['grain', 'fabric', 'sugar', 'water', 'cement', 'wood', 'fertilizer']
    a = totals(before, eff, mult, G); b = totals({f: texts[f][0] for f in files}, eff, mult, G)
    supply = stats['works levels'] * gravity_water()
    print(f'  1946 irrigated regions: {len(irrigated)} ({len(core_regions())} from the data file, the rest from map traits)')
    for k in sorted(stats): print(f'    {k}: {stats[k]}')
    print(f'  water: demand {stats["water demand"]} a week, works supply {supply} ({supply / max(stats["water demand"], 1):.2f} x demand)')
    print(f'  HYV wheat/rice lowered to Improved Varieties (rain-fed): ' +
          (', '.join(f'{r} {t} {c} {lv} levels' for r, t, c, lv in hyv_low) or 'none'))
    print(f'  plantation and ranch history PMs whose owner lacks the technology (entries x PMs): '
          f'plantation {tech_gap["plantation"]}, ranch {tech_gap["ranch"]} (printed only; none changed)')
    print(f'  irrigation caps: {len(caps)} regions, {sum(caps.values())} levels; by class ' +
          ', '.join(f'{c} {v[0]} regions / {v[1]} levels' for c, v in sorted(by_class.items())))
    print('  nominal world output a week before -> after (named PMs at full staffing; multipliers applied):')
    for g in G: print(f'    {g:10s} {a[g]:10.0f} -> {b[g]:10.0f}' + (f' ({(b[g] / a[g] - 1) * 100:+.1f}%)' if a[g] else ''))
    ch = b['grain'] / a['grain'] - 1
    assert abs(ch) <= 0.05, ch
    # ---- strip and compare: only the Irrigated strings, the works entries and the HYV lowering differ
    for f in files:
        x = re.sub(r' "pm_irrigated_\w+"', '', texts[f][0])
        x = re.sub(r'\n[ \t]*create_building=\{\n[ \t]*building="' + WORKS + r'"\n(?:.*\n)*?[ \t]*activate_production_methods=\{[^}]*\}\n[ \t]*\}', '', x)
        y = before[f]
        d =[l for l in difflib.unified_diff(y.split('\n'), x.split('\n'), lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---')]
        rest = [l for l in d if 'pm_high_yielding_varieties_' not in l and 'pm_early_chemical_agriculture_' not in l
                and not re.search(r'activate_production_methods=\{\s*\}', l)]
        assert not rest, (f, rest[:6])
    print('  strip-and-compare: only Irrigated PM strings, works entries and the HYV lowering changed')
