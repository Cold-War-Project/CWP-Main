"""Propose removals of single-level 1946 entries for group C (tags whose buildings alone exceed the GDP
target and cannot be cut further by scaling). Decision 2026-11-24: removals are listed for the lead
developer to check before anything is applied.

Reads model_stage.json (the staged history after scaling and additions). For each tag still above
START x target: candidate entries are productive, single-level, in the groups below; they are taken in
order of implausibility for a poor 1946 economy (RANK, then highest value added first) and removed
one by one until the tag is at or below STOP x target. Farms, plantations, mines, logging, fishing and oil
are never proposed. Writes removals_proposed.csv (copy approved rows to removals.csv)."""
import csv, json, io, contextlib, collections
with contextlib.redirect_stdout(io.StringIO()):
    import plan_levels as PL
import gdp as G

START, STOP = 1.5, 1.2
RANK = [  # most implausible for a poor, mostly colonial 1946 economy first
    ('arms', {'building_small_arms_manufactories', 'building_munitions_plants', 'building_tank_factory', 'building_aircraft_manufactories', 'building_explosives_industry'}),
    ('high technology', {'building_electronic_components_manufactories', 'building_computer_manufactories', 'building_consumer_electronics_manufactories', 'building_pharmaceutical_industry', 'building_plastic_refineries', 'building_synthetics_plant'}),
    ('heavy industry', {'building_chemical_plants', 'building_steelworks', 'building_aluminum_refinery', 'building_automobile_manufactories', 'building_motor_industry', 'building_shipyard', 'building_oil_refineries'}),
    ('metropolitan services', {'building_skyscraper', 'building_office_blocks', 'building_media_industry', 'building_telecommunications', 'building_hotels', 'building_banks'}),
    ('light industry', {'building_tool_manufactories', 'building_furniture_manufactories', 'building_paper_manufactories', 'building_glassworks', 'building_textile_manufactories', 'building_cement_plants', 'building_beverage_industries'}),
    ('power', {'building_combustion_plant'}),
]
RANK_OF = {b: (i, name) for i, (name, s) in enumerate(RANK) for b in s}

# phase 12b (this branch): the model of the chain's final history (REMOVALS_MODEL; the offline copy read model_stage.json),
# the too-rich tags of class research as well as scale_floor (REMOVALS_CLASSES), the output in REMOVALS_OUT. Run with
# GDP_MODEL = the same model and PLAN_CSV pointing at scratch: importing plan_levels replans and writes its CSV.
# Office blocks: one 1946 skyscraper level is 4 office-block levels after step offices, so up to 4 count as 'single'.
import os
A = json.load(open(os.environ.get('REMOVALS_MODEL', 'model_stage.json')))
CLASSES = set(os.environ.get('REMOVALS_CLASSES', 'scale_floor').split(','))
SINGLE = {'building_office_blocks': 4}
rows_by = collections.defaultdict(list)
for r in A['rows']: rows_by[r['tag']].append(r)
SV = PL.SUBS_VA

def gdp(tag, drop):
    pop = A['pops'][tag]; wf = pop * G.work_ratio(tag); va = jobs = 0.0
    for i, r in enumerate(rows_by[tag]):
        if i in drop: continue
        va += 0 if (r['root'] in G.NO_OUTPUT_GROUPS and not r['out']) else 52 * (sum(x * G.BASE[g] for g, x in r['out'].items()) - sum(x * G.BASE[g] for g, x in r['inp'].items()))
        jobs += sum(r['emp'].values())
    f = min(1, wf / jobs) if jobs else 1
    return va * f + SV * max(0, wf - jobs)

plan = {r['tag']: r for r in csv.DictReader(open('plan_levels.csv', encoding='utf-8'))}
out = []
for t in sorted(rows_by, key=lambda t: -A['pops'].get(t, 0)):
    if t not in plan or plan[t]['cls'] not in CLASSES: continue
    goal = PL.target[t] / PL.K
    if goal <= 0 or gdp(t, set()) / goal <= START: continue
    cands = [(RANK_OF[r['b']][0], -PL.entry_va(r), i) for i, r in enumerate(rows_by[t]) if r['b'] in RANK_OF and r['lv'] <= SINGLE.get(r['b'], 1)]
    drop = set(); before = gdp(t, drop) / goal
    for rank, negva, i in sorted(cands):
        if gdp(t, drop) / goal <= STOP: break
        drop.add(i); r = rows_by[t][i]
        out.append(dict(tag=t, state=r['state'], building=r['b'], levels=int(r['lv']), category=RANK_OF[r['b']][1],
                        ratio_before=round(before, 2), ratio_after_this=round(gdp(t, drop) / goal, 2)))
if not out: raise SystemExit('no removals proposed')
with open(os.environ.get('REMOVALS_OUT', 'removals_proposed.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
c = collections.Counter(o['tag'] for o in out)
print(len(out), 'removals proposed in', len(c), 'tags')
last = {}
for o in out: last[o['tag']] = o
for t, o in last.items(): print(f"{t}: {c[t]} entries, {o['ratio_before']} -> {o['ratio_after_this']}")
