"""Plan the 1946 building-level correction (lever L3) for every country tag.

Target per tag = sum over its (state, tag) pops x Maddison GDP per head of the matched modern country
(state_country.csv). 1946 GDP per head where Maddison has it, otherwise 1950 x the median 1946/1950 ratio.
Model GDP is recomputed for a level multiplier m applied to scalable buildings (rounded per ownership
entry, minimum 1, no entry removed); staffing is capped at the workforce and freed workers go to
subsistence. The money unit k is chosen so that the population-weighted median required m is 1.

Classes:  scale    0.2 <= m <= 2 (and, for m > 1, the country has spare workforce)
          L2       m > 1 but buildings already employ the whole workforce: needs output per worker
          research m outside 0.2..2: sector-by-sector proposal for the user
Writes plan_levels.csv. Usage: python plan_levels.py"""
import csv, json, math, os, statistics, collections
from gdp import M, BASE, SUBS, work_ratio, NO_OUTPUT_GROUPS

HERE = os.path.dirname(os.path.abspath(__file__))
UP_DOWN = {'bg_manufacturing', 'bg_urban_facilities', 'bg_power'}
DOWN_ONLY = {'bg_plantations'}   # phase 12: farms (bg_agriculture) left out: Module A's food security reads them, and a calibration cut
# would start a food crisis no player could see the cause of; mines and oil (bg_extraction, bg_fossil_fuels) left out (review):
# the cuts fell on exporters, and world supply of ferroalloys, coal and refined fuel dropped below demand (FP 22.4: 1.05)
FIXED = {'bg_skyscraper', 'bg_company_headquarter', 'bg_company_regional_headquarter', 'bg_manor_houses'}   # landmarks and owner buildings: never scaled
CAPPED_GROUPS = {'bg_renewable_power', 'bg_solar_power', 'bg_wind_power', 'bg_hydroelectric_power', 'bg_tidal_power', 'bg_biomass_power'}  # resource-capped: down only
LO, HI = 0.2, 2.0   # lower limit 0.5 -> 0.2 on 2026-11-24 (group B: cuts keep structure, invent nothing)
NO_UP = set(filter(None, os.environ.get('L3_NO_UP', '').split(',')))   # phase 12b: tags given researched additions, not scaled up
# round 3 H2 (review 2026-11-28): the countries given researched cuts keep the L3 class they had when the cuts were
# approved, so a replan never stacks a floor cut the cuts were not sized for (L3_FIXED='TAG:class,...')
MECH = set(filter(None, os.environ.get('L3_MECH', '').split(',')))   # L2 by production methods: mechanized in 1946, not scaled up
FIXED_CLS = dict(x.split(':') for x in filter(None, os.environ.get('L3_FIXED', '').split(',')))
FULL = 0.9   # buildings employ >= 90% of the workforce: scaling up cannot add output (L2 instead)

# ---- GDP per head by entity
pc = collections.defaultdict(dict)
for r in csv.DictReader(open(os.path.join(HERE, 'maddison_2023_gdppc_owid.csv'), encoding='utf-8')):
    if r['year'] in ('1946', '1950') and r['gdp_per_capita']:
        pc[r['entity']][r['year']] = float(r['gdp_per_capita'])
RATIO = statistics.median(v['1946'] / v['1950'] for v in pc.values() if '1946' in v and '1950' in v)
def gdppc(e):
    v = pc[e]
    return v['1946'] if '1946' in v else v['1950'] * RATIO

# ---- targets
mapping = {(r['state'], r['tag']): r for r in csv.DictReader(open(os.path.join(HERE, 'state_country.csv'), encoding='utf-8'))}
target = collections.Counter(); unmapped = []
for key, pop in M['state_pops'].items():
    s, t = key.split('|')
    m = mapping.get((s, t))
    if not m or m['entity'] not in pc:
        unmapped.append(key); continue
    target[t] += pop * gdppc(m['entity'])

# ---- prices (phase 12, user 2026-11-28, Q11 option a): the prices the game settled at in an observer run, from
# PLAN_PRICES (tools/extract_prices.py: four capitals' markets, the median of the four for every other country);
# without it, base prices. The second run found grain at the floor in most large markets, so base prices overvalued
# food economies (V52)
_PF = os.environ.get('PLAN_PRICES')
_P = json.load(open(_PF, encoding='utf-8')) if _PF else None
_WORLD = {g: _P['world'].get(g, BASE[g]) for g in BASE} if _P else BASE
_MKT = {t: {g: p.get(g, _WORLD[g]) for g in BASE} for t, p in _P['markets'].items()} if _P else {}
def prices(tag):
    return _MKT.get(tag, _WORLD)

# ---- model per tag as a function of m
SUBS_VA = 52 * sum(x * BASE[g] for g, x in SUBS.items())   # per subsistence worker per year, at base prices (other tools)
_SUBS_VA = {}
def subs_va(tag):
    """per subsistence worker per year, at the tag's prices"""
    p = prices(tag)
    if id(p) not in _SUBS_VA: _SUBS_VA[id(p)] = 52 * sum(x * p[g] for g, x in SUBS.items())
    return _SUBS_VA[id(p)]
rows_by = collections.defaultdict(list)
for r in M['rows']:
    rows_by[r['tag']].append(r)

_VA = {}
def entry_va(r):
    """value added per level, at the row's owner's prices (cached: the grid search calls it often)"""
    k = id(r)
    if k not in _VA:
        if r['root'] in NO_OUTPUT_GROUPS and not r['out']:
            _VA[k] = 0.0
        else:
            p = prices(r['tag'])
            _VA[k] = 52 * (sum(x * p[g] for g, x in r['out'].items()) - sum(x * p[g] for g, x in r['inp'].items())) / r['lv']
    return _VA[k]

def scaled_levels(r, m):
    if r['group'] in FIXED: return r['lv']
    up_ok = r['root'] in UP_DOWN and r['group'] not in CAPPED_GROUPS
    if up_ok or ((r['root'] in DOWN_ONLY or r['group'] in CAPPED_GROUPS) and m < 1):
        return sum(max(1, round(o * m)) for o in r['owns'])
    return r['lv']

def model(tag, m):
    pop = M['pops'].get(tag, 0); wf = pop * work_ratio(tag)
    va = jobs = 0.0
    for r in rows_by.get(tag, []):
        L = scaled_levels(r, m)
        va += L * entry_va(r)
        jobs += L * sum(r['emp'].values()) / r['lv']
    f = min(1.0, wf / jobs) if jobs else 1.0
    return va * f + subs_va(tag) * max(0.0, wf - jobs), jobs, wf

def required_m(tag, goal):
    lo, hi = 0.01, 50.0
    if model(tag, lo)[0] > goal: return lo
    if model(tag, hi)[0] < goal: return hi
    for _ in range(50):
        mid = math.sqrt(lo * hi)
        lo, hi = (mid, hi) if model(tag, mid)[0] < goal else (lo, mid)
    return math.sqrt(lo * hi)

tags = [t for t in M['pops'] if target[t] > 0 and M['pops'][t] > 0]
def median_m(k):
    ms = sorted((required_m(t, target[t] / k), math.log(M['pops'][t])) for t in tags)
    half, acc = sum(w for _, w in ms) / 2, 0
    for m, w in ms:
        acc += w
        if acc >= half: return m
lo, hi = 100.0, 100000.0
for _ in range(30):
    k = math.sqrt(lo * hi)
    lo, hi = (k, hi) if median_m(k) > 1 else (lo, k)
K = math.sqrt(lo * hi)

out = []
for t in sorted(tags, key=lambda t: -M['pops'][t]):
    goal = target[t] / K
    g0, jobs, wf = model(t, 1.0)
    m = required_m(t, goal)
    full = jobs >= FULL * wf
    if t in FIXED_CLS:
        cls = FIXED_CLS[t]; m = LO if cls == 'scale_floor' else 1.0
    elif t in NO_UP and m > 1:
        cls = 'mechanized' if t in MECH else 'additions'; m = 1.0   # phase 12b additions / L2 mechanization already sized this economy; L3 may only cut it
    elif LO <= m <= HI and not (m > 1 and full):
        cls = 'scale'
        # levels are whole numbers (min 1 per ownership entry), so GDP is a step function of m:
        # take the grid point that actually lands closest, and do nothing if none beats m = 1
        grid = [LO * (HI / LO) ** (i / 200) for i in range(201)]
        best = min(grid, key=lambda x: abs(math.log(max(model(t, x)[0], 1e-9) / goal)))
        if abs(math.log(model(t, best)[0] / goal)) < abs(math.log(g0 / goal)) - 0.01:
            m = best
        else:
            cls = 'ok'; m = 1.0
    elif m > 1 and full:
        cls = 'L2'
    # too rich: cut to the floor where that lowers GDP, or where the country is clearly too rich (over 1.1 of its goal)
    # and its buildings offer more jobs than its workforce (the cut brings jobs towards the workforce even when the
    # modelled GDP hardly moves; m_required reads 0.01 for any over-staffed country, so the goal test is needed: the
    # review of 2026-11-28 found Saudi Arabia at 1.01 floored without it) [default]
    elif m < LO and (model(t, LO)[0] < g0 * 0.99 or (jobs > wf and g0 > 1.1 * goal)):
        cls = 'scale_floor'; m = LO   # too rich even at the floor: cut as far as allowed, removals (group C) do the rest
    else:
        cls = 'research'
    ach = model(t, m)[0] if cls in ('scale', 'scale_floor') else g0
    out.append(dict(tag=t, pop_m=round(M['pops'][t] / 1e6, 3), target_pc=round(target[t] / M['pops'][t]),
                    model_pc_now=round(g0 * K / M['pops'][t]), ratio_now=round(g0 / goal, 2),
                    m_required=round(m, 6), cls=cls, ratio_after=round(ach / goal, 2),
                    jobs_per_workforce=round(jobs / wf, 2) if wf else 0))
with open(os.environ.get('PLAN_CSV', os.path.join(HERE, 'plan_levels.csv')), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
print(f'1946/1950 per-head ratio used for backcasts: {RATIO:.3f}; money unit k = {K:,.0f} 2011 $ per game money')
print('unmapped (state|tag):', len(unmapped), unmapped[:10])
c = collections.Counter(o['cls'] for o in out); print(dict(c))
def err(key):
    e = [(math.log(o[key]), math.log(o['pop_m'] * 1e6)) for o in out if o[key] > 0]
    return math.exp((sum(x * x * w for x, w in e) / sum(w for _, w in e)) ** .5), sum(1 for x, w in e if abs(x) < math.log(1.5)) / len(e)
a, b = err('ratio_now'); c, d = err('ratio_after')
print(f'typical error now x{a:.2f} (within x1.5: {b:.0%}); after scaling the "scale" class: x{c:.2f} ({d:.0%})')
