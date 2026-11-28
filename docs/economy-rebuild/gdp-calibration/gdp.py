"""Country GDP from the model at a given price vector. GDP = 52 x sum(output - input) x price,
the engine's definition (concept_gdp_desc: value of production minus value of inputs)."""
import json, os, collections, math
HERE = os.path.dirname(__file__)
M = json.load(open(os.environ.get('GDP_MODEL', os.path.join(HERE, 'model.json'))))   # the chain's step uses its own model
GOODS = list(M['goods'])
BASE = {g: v['cost'] for g, v in M['goods'].items()}
WOMEN = json.load(open(os.path.join(HERE, 'women_law.json')))
RATIO_ADD = {'law_no_womens_rights': 0.0, 'law_women_in_the_fields': 0.30, 'law_women_own_property': 0.15,
             'law_women_in_the_workplace': 0.20, 'law_womens_suffrage': 0.30, None: 0.15}
def work_ratio(tag):  # WORKING_ADULT_RATIO_BASE 0.25 + the law's state_working_adult_ratio_add
    return 0.25 + RATIO_ADD[WOMEN.get(tag)]
NO_OUTPUT_GROUPS = {'bg_government', 'bg_military', 'bg_monuments_hidden'}  # counted as 0 GDP [VERIFY]

def subs_per_worker():
    b = M['buildings']['building_subsistence_farm']
    o = collections.Counter(); emp = 0
    for g in b['pmgs']:
        pm = M['pmgs'][g][0]
        for k, x in M['pms'][pm]['out'].items(): o[k] += x
        emp += sum(M['pms'][pm]['emp'].values())
    return {k: x / emp for k, x in o.items()}
SUBS = subs_per_worker()

SECTOR = {  # root building group -> sector for share comparisons
    'bg_agriculture': 'agri', 'bg_plantations': 'agri', 'subsistence': 'agri',
    'bg_extraction': 'industry', 'bg_fossil_fuels': 'industry', 'bg_manufacturing': 'industry', 'bg_power': 'industry',
    'bg_urban_facilities': 'services', 'bg_infrastructure': 'services', 'bg_government': 'services', 'bg_military': 'services',
}

ROWS_BY_TAG = collections.defaultdict(list)
for r in M['rows']:
    ROWS_BY_TAG[r['tag']].append(r)

def country(tags, staffing=True):
    """returns dict sector -> net flow Counter (per week), jobs, subsistence workers, pop.
    Buildings are scaled down by workforce/jobs where jobs exceed the workforce (workforce_scaled)."""
    sec = collections.defaultdict(collections.Counter); jobs = 0; pop = 0; wf = 0
    for t in tags:
        pop += M['pops'].get(t, 0); wf += M['pops'].get(t, 0) * work_ratio(t)
        jobs += sum(sum(r['emp'].values()) for r in ROWS_BY_TAG.get(t, []))
    f = min(1.0, wf / jobs) if (staffing and jobs) else 1.0
    for t in tags:
        for r in ROWS_BY_TAG.get(t, []):
            if r['root'] in NO_OUTPUT_GROUPS and not r['out']:
                continue
            s = SECTOR.get(r['root'], 'other')
            for g, x in r['out'].items(): sec[s][g] += x * f
            for g, x in r['inp'].items(): sec[s][g] -= x * f
    subs_workers = max(0.0, wf - jobs)
    for g, x in SUBS.items():
        sec['agri'][g] += x * subs_workers
    return sec, jobs, subs_workers, pop

def gdp(sec, price):
    by = {s: 52 * sum(x * price[g] for g, x in c.items()) for s, c in sec.items()}
    return sum(by.values()), by
