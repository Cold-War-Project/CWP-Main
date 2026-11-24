"""Builds the 1946 production model of the mod from its own files.
Output: model.json with goods, PM data and per-country flows. Rerunnable, read-only on the mod."""
import json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(__file__))
from pdx import parse_file, parse_dir, get, getall, values

MOD = sys.argv[1] if len(sys.argv) > 1 else 'D:/mod'
OUT = os.environ.get('MODEL_OUT', os.path.join(os.path.dirname(__file__), 'model.json'))
# History buildings are read from HISTORY_DIR when set: the planner must run on the pristine (pre-L3) history
HIST = os.environ.get('HISTORY_DIR', f'{MOD}/common/history/buildings')

goods = {}
for k, op, v in parse_dir(f'{MOD}/common/goods'):
    if isinstance(v, list):
        goods[k] = dict(cost=float(get(v, 'cost', 0)), category=get(v, 'category'),
                        local=get(v, 'local') == 'yes', tradeable=get(v, 'tradeable', 'yes') != 'no',
                        fixed=get(v, 'fixed_price') == 'yes')

GI = re.compile(r'goods_(input|output)_(\w+)_add$')
EMP = re.compile(r'building_employment_(\w+)_add$')
pms = {}
for k, op, v in parse_dir(f'{MOD}/common/production_methods'):
    if not isinstance(v, list):
        continue
    bm = get(v, 'building_modifiers', [])
    d = dict(inp={}, out={}, emp={}, thr=0.0, subs=0.0)
    for sect in ('workforce_scaled', 'level_scaled', 'unscaled'):
        for kk, oo, vv in get(bm, sect, []) or []:
            if kk is None or isinstance(vv, list):
                continue
            try:
                x = float(vv)
            except ValueError:
                continue
            m = GI.match(kk)
            if m:
                d['inp' if m.group(1) == 'input' else 'out'][m.group(2)] = d['inp' if m.group(1) == 'input' else 'out'].get(m.group(2), 0) + x
                continue
            m = EMP.match(kk)
            if m:
                d['emp'][m.group(1)] = d['emp'].get(m.group(1), 0) + x
                continue
            if kk == 'building_throughput_add':
                d['thr'] += x
            if kk == 'building_subsistence_output_add':
                d['subs'] += x
    pms[k] = d

pmgs = {}
for k, op, v in parse_dir(f'{MOD}/common/production_method_groups'):
    if isinstance(v, list):
        pmgs[k] = values(get(v, 'production_methods', []))

buildings = {}
for k, op, v in parse_dir(f'{MOD}/common/buildings'):
    if isinstance(v, list):
        buildings[k] = dict(group=get(v, 'building_group'), pmgs=values(get(v, 'production_method_groups', [])))

# building group parents (for sector classification)
bgs = {}
for k, op, v in parse_dir(f'{MOD}/common/building_groups'):
    if isinstance(v, list):
        bgs[k] = get(v, 'parent_group')

def root_group(g):
    seen = 0
    while g in bgs and bgs[g] and seen < 10:
        g = bgs[g]; seen += 1
    return g

# history buildings
hist = []  # (state, tag, building, levels, pms)
for p in sorted(os.listdir(HIST)):
    tree = parse_file(f'{HIST}/{p}')
    for k, op, v in tree:
        if k != 'BUILDINGS':
            continue
        for sk, so, sv in v:
            if not isinstance(sv, list):
                continue
            for rk, ro, rv in sv:
                if not (rk and rk.startswith('region_state:')):
                    continue
                tag = rk.split(':')[1]
                for ck, co, cv in rv:
                    if ck != 'create_building':
                        continue
                    b = get(cv, 'building')
                    lv = 0; owns = []
                    lvl = get(cv, 'level')
                    if lvl:
                        lv += float(lvl); owns.append(float(lvl))
                    own = get(cv, 'add_ownership')
                    if own:
                        for ok, oo, ov in own:
                            if isinstance(ov, list):
                                l = get(ov, 'levels')
                                if l:
                                    lv += float(l); owns.append(float(l))
                    act = values(get(cv, 'activate_production_methods', []) or [])
                    hist.append((sk.split(':')[1], tag, b, lv, act, owns))

# pops
pops = collections.Counter()
state_pops = collections.Counter()
poptype_pops = collections.defaultdict(collections.Counter)
for p in sorted(os.listdir(f'{MOD}/common/history/pops')):
    tree = parse_file(f'{MOD}/common/history/pops/{p}')
    for k, op, v in tree:
        if k != 'POPS':
            continue
        for sk, so, sv in v:
            if not isinstance(sv, list):
                continue
            for rk, ro, rv in sv:
                if not (rk and rk.startswith('region_state:')):
                    continue
                tag = rk.split(':')[1]
                for ck, co, cv in rv:
                    if ck == 'create_pop':
                        s = float(get(cv, 'size', 0))
                        pops[tag] += s
                        state_pops[(sk.split(':')[1], tag)] += s
                        pt = get(cv, 'pop_type')
                        if pt:
                            poptype_pops[tag][pt] += s

# per-building active PMs and per-level flows
def building_pms(b, act):
    sel = []
    for g in buildings.get(b, {}).get('pmgs', []):
        cands = pmgs.get(g, [])
        chosen = [a for a in act if a in cands]
        if chosen:
            sel.append(chosen[0])
        elif cands:
            sel.append(cands[0])
    return sel

missing = collections.Counter(); rows = []
flows = collections.defaultdict(lambda: dict(out=collections.Counter(), inp=collections.Counter(), emp=collections.Counter(), lv=collections.Counter()))
per_building = collections.defaultdict(lambda: dict(out=collections.Counter(), inp=collections.Counter(), emp=collections.Counter(), lv=0))
for st, tag, b, lv, act, owns in hist:
    if b not in buildings:
        missing[b] += lv; continue
    sel = building_pms(b, act)
    thr = 1.0 + sum(pms[p]['thr'] for p in sel if p in pms)
    o, i, e = collections.Counter(), collections.Counter(), collections.Counter()
    for p in sel:
        if p not in pms:
            missing[p] += 1; continue
        for g, x in pms[p]['out'].items(): o[g] += x
        for g, x in pms[p]['inp'].items(): i[g] += x
        for t, x in pms[p]['emp'].items(): e[t] += x
    F = flows[tag]
    grp = root_group(buildings[b]['group'])
    F['lv'][grp] += lv
    for g, x in o.items(): F['out'][g] += x * lv * thr
    for g, x in i.items(): F['inp'][g] += x * lv * thr
    for t, x in e.items(): F['emp'][t] += x * lv
    rows.append(dict(state=st, tag=tag, b=b, group=buildings[b]['group'], root=grp, lv=lv, owns=owns, pms=sel,
                     out={g: x * lv * thr for g, x in o.items()}, inp={g: x * lv * thr for g, x in i.items()},
                     emp={t: x * lv for t, x in e.items()}))
    key = b + '|' + '+'.join(sel)
    PB = per_building[key]
    PB['lv'] += lv
    PB['group'] = buildings[b]['group']; PB['root'] = grp; PB['tag_example'] = tag
    for g, x in o.items(): PB['out'][g] += x * lv * thr
    for g, x in i.items(): PB['inp'][g] += x * lv * thr
    for t, x in e.items(): PB['emp'][t] += x * lv

json.dump(dict(rows=rows, goods=goods, pms=pms, pmgs=pmgs, buildings=buildings, bgs=bgs,
               flows={t: {k: dict(v) for k, v in F.items()} for t, F in flows.items()},
               per_building={k: {kk: (dict(vv) if isinstance(vv, collections.Counter) else vv) for kk, vv in v.items()} for k, v in per_building.items()},
               pops=dict(pops), poptype_pops={t: dict(c) for t, c in poptype_pops.items()},
               state_pops={f'{s}|{t}': v for (s, t), v in state_pops.items()},
               missing=dict(missing)), open(OUT, 'w'), indent=0)
print('goods', len(goods), 'pms', len(pms), 'buildings', len(buildings), 'hist entries', len(hist), 'countries', len(flows), 'pop tags', len(pops))
print('missing', missing.most_common(15))
