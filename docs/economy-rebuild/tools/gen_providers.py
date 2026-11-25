"""History chain step 'providers' (phase 3; build spec 7 gen_providers, correction C6).

Writes 1946 Hospital, School and Police Station levels into each state's history from its demand, divided by the
provider's output per level (first infrastructure PM, 100% staffing; gen_providers_db). Demand is public plus other:
public = Urban Center levels x the funding input per level (gen_urban_center.INPUT_PER_STEP) x the country's opening
funding step; other = pop needs (phase 5) and university inputs. Both come from a measurement in game, frozen in
tools/data/svc_demand_1946.tsv (fit_services.py; Launches needed 11, 2026-11-25). States missing from it: public from
the phase 3 estimate (pristine Urban Center estimate of conv_urban_center, x100 scale), other from the measured states'
median demand per head x the state's 1946 history population. At least one level wherever the law opens funding; under 'No ...' laws private providers for the other demand
where it fills half a level and the law lets private owners build.

Opening step [default]: the lowest step the country's 1946 law allows (the engine opens on it), but 25% where the
law's range starts at 0 and goes higher (Private laws), so private provision has somewhere to start; 'No ...' laws
give no providers. Laws come from the country's starting package (common/scripted_effects/00_starting_law_packages.txt)
and later activate_law lines in its common/history/countries file (current files: laws are not pre-rebuild values).
Owner: the government where the law lets it build; otherwise the state's financial district, or the government if
the state has none. Prints levels, jobs and entries per provider. Rerun after the funding steps or X are calibrated.
"""
import glob, math, os, re, sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from conv_mines import read, write, blocks
import conv_urban_center, gen_urban_center, gen_providers_db

MGMT_PREF = ['religious', 'public', 'private']   # under Religious Schools the church runs them

def law_ranges():
    out = {}
    for svc, (pmg, icon, laws) in gen_urban_center.SERVICES.items():
        for law, r in laws.items(): out[law] = (svc, r)
    return out

def opening_step(lo, hi):
    if lo > 0: return lo
    return 25 if hi > 0 else 0

def country_laws(mod):
    ranges = law_ranges()
    pk = read(os.path.join(mod, 'common/scripted_effects/00_starting_law_packages.txt'))[0]
    packages = {}
    for s, o, c, k in blocks(pk, r'effect_starting_laws_1946_\w+'):
        packages[k] = re.findall(r'activate_law\s*=\s*law_type:(\w+)', pk[o + 1:c])
    out = {}
    for f in glob.glob(os.path.join(mod, 'common/history/countries/*.txt')):
        tag = os.path.basename(f).split(' ')[0]
        t = read(f)[0]
        laws = {}
        for m in re.finditer(r'(effect_starting_laws_1946_\w+)\s*=\s*yes|activate_law\s*=\s*law_type:(\w+)', t):
            seq = packages.get(m.group(1), []) if m.group(1) else [m.group(2)]
            for l in seq:
                if l in ranges: laws[ranges[l][0]] = l
        out[tag] = laws
    return out

def provider_urbanization(mod):
    """Urban Center levels one provider level adds: bg_public_services urbanization (current file) / 100"""
    t = read(os.path.join(mod, 'common/building_groups/00_building_groups.txt'))[0]
    for s, o, c, k in blocks(t, 'bg_public_services'):
        return float(re.search(r'^\s*urbanization\s*=\s*([\d.]+)', t[o + 1:c], re.M).group(1)) / 100
    return 0.0

MEASURED = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'svc_demand_1946.tsv')
SERVICES = ('healthcare', 'education', 'public_security')

def measured(path=MEASURED):
    """{(state, tag): (Urban Center levels, population, {svc: other demand})} from fit_services.py (frozen)"""
    out = {}
    if not os.path.exists(path): return out
    for line in open(path, encoding='utf-8'):
        if line.startswith('#') or line.startswith('state\t'): continue
        p = line.rstrip('\n').split('\t')
        out[(p[0], p[1])] = (float(p[2]), float(p[3]), dict(zip(SERVICES, map(float, p[4:7]))))
    return out

def history_population(mod):
    """{(state, tag): population} from the create_pop sizes in common/history/pops"""
    out = Counter()
    for f in glob.glob(os.path.join(mod, 'common/history/pops/*.txt')):
        t = read(f)[0]
        for ss, so, sc, sk in blocks(t, r's:STATE_\w+'):
            for rs, ro, rc, rk in blocks(t, r'region_state:\w+', so + 1, sc):
                out[(sk[2:], rk.split(':')[1])] += sum(int(x) for x in re.findall(r'\bsize\s*=\s*(\d+)', t[ro:rc]))
    return out

def other_rates(meas):
    """median over measured states of the other demand per head, {svc: rate}: the states missing from the measurement
    are mostly unincorporated (the 2026-11-25 log covered incorporated states only), poorer than their owners' cores"""
    out = {}
    for svc in SERVICES:
        r = sorted(other[svc] / p for (uc, p, other) in meas.values() if p > 0)
        out[svc] = (r[len(r) // 2] + r[(len(r) - 1) // 2]) / 2 if r else 0.0
    return out

def plan(uc, laws, ranges, prov, per_level, meas, popn):
    """{(state, tag): {svc: (levels, demand)}}, demand = public + other.
    Measured states (phase 5, 2026-11-25): public = measured Urban Center levels x funding input x opening step, other
    = measured (pops, universities); no loop (in game the Urban Center follows X, which a provider moves only through
    its workers). Other states: public from the phase 3 estimate (pristine Urban Center estimate plus the providers'
    own urbanization, iterated; review of phase 3, finding 2), other = the measured states' median other demand per
    head x the state's 1946 history population [default 2026-11-25]. Under 'No ...' laws
    only the other demand, and only where private owners may build."""
    world = other_rates(meas)
    def other_of(st, svc):
        if st in meas: return meas[st][2][svc]
        return world[svc] * popn.get(st, 0)
    out = {}
    for st, base in uc.items():
        tag = st[1]
        if base < 1 or tag not in laws: continue
        lv = {}
        for _ in range(50):
            ucl = meas[st][0] if st in meas else base + per_level * sum(v[0] for v in lv.values())
            new = {}
            for svc in SERVICES:
                law = laws[tag].get(svc)
                if not law: continue
                lo, hi = ranges[law][1]; step = opening_step(lo, hi)
                d = prov[svc][1]
                if step: demand = ucl * gen_urban_center.INPUT_PER_STEP * step / 100 + other_of(st, svc)
                elif d['laws'][law][1]: demand = other_of(st, svc)   # 'No ...' law, private owners may build
                else: continue
                levels = int(math.floor(demand / d['infra'][0][3] + 0.5))
                if levels < 1 and not step: continue   # under 'No ...' laws only where demand fills half a level
                new[svc] = (max(1, levels), demand)
            if new == lv: break
            lv = new
        out[st] = lv
    return out, world

def run(work, mod):
    assert conv_urban_center.PRISTINE, 'run through chain.py (it sets the pristine commit)'
    urb, _ = conv_urban_center.estimate(mod)
    uc = {k: v for k, v in urb.items()}                       # x100 scale: Urban Center levels = pristine urbanization sum
    laws = country_laws(mod); ranges = law_ranges()
    prov = {d['good']: (key, d) for key, d in gen_providers_db.PROVIDERS.items()}
    per_level = provider_urbanization(mod)
    meas = measured()
    planned, world = plan(uc, laws, ranges, prov, per_level, meas, history_population(mod))
    hb = os.path.join(work, 'common/history/buildings')
    fd = set()   # financial districts exist in history only as owners of other buildings
    for f in os.listdir(hb):
        for m in re.finditer(r'type="building_financial_district"\s*country="c:(\w+)"\s*levels=\d+\s*region="(\w+)"', read(os.path.join(hb, f))[0]):
            fd.add((m.group(2), m.group(1)))
    stats = Counter(); seen = set(); notag = Counter()
    for f in sorted(os.listdir(hb)):
        if not f.endswith('.txt'): continue
        t, bom = read(os.path.join(hb, f)); out, pos = [], 0
        assert 'building_hospital' not in t
        for ss, so, sc, sk in blocks(t, r's:STATE_\w+'):
            state = sk[2:]
            for rs, ro, rc, rk in blocks(t, r'region_state:\w+', so + 1, sc):
                tag = rk.split(':')[1]
                if (state, tag) in seen or uc.get((state, tag), 0) < 1: continue
                seen.add((state, tag))
                if tag not in laws: notag[tag] += 1; continue
                ind = re.match(r'[ \t]*', t[t.rfind('\n', 0, rs) + 1:]).group(0)
                i1, i2, i3, i4 = ind + '\t', ind + '\t\t', ind + '\t\t\t', ind + '\t\t\t\t'
                new = ''
                for svc in ('healthcare', 'education', 'public_security'):
                    if svc not in planned[(state, tag)]: continue
                    law = laws[tag][svc]
                    key, d = prov[svc]
                    lv, demand = planned[(state, tag)][svc]
                    gov, priv, mg = d['laws'][law]
                    if gov:
                        own = f'{i3}country={{\n{i4}country="c:{tag}"\n{i4}levels={lv}\n{i3}}}\n'; stats[f'{key}_owner_government'] += 1
                    else:
                        owner = 'building_financial_district' if (state, tag) in fd else f'building_{key}'   # else self-owned
                        own = (f'{i3}building={{\n{i4}type="{owner}"\n{i4}country="c:{tag}"\n{i4}levels={lv}\n'
                               f'{i4}region="{state}"\n{i3}}}\n'); stats[f'{key}_owner_{owner}'] += 1
                    m = next(x for x in MGMT_PREF if x in mg and x in d['mgmt'])
                    pms = [f'pm_{key}_staffing_100', f'pm_{key}_{d["infra"][0][0]}', f'pm_{key}_paper_records', f'pm_{key}_{m}_management']
                    new += (f'{i1}create_building={{\n{i2}building="building_{key}"\n{i2}add_ownership={{\n{own}{i2}}}\n'
                            f'{i2}reserves=1\n{i2}activate_production_methods={{ ' + ' '.join(f'"{x}"' for x in pms) + f' }}\n{i1}}}\n')
                    stats[f'{key}_levels'] += lv; stats[f'{key}_entries'] += 1; stats[f'{key}_jobs'] += lv * d['jobs']
                    stats[f'{key}_demand'] += demand
                if not new: continue
                ls = t.rfind('\n', 0, rc) + 1
                out += [t[pos:ls], new]; pos = ls
        out.append(t[pos:])
        t2 = ''.join(out)
        if t2 != t: write(os.path.join(hb, f), t2, bom)
    print(f'measured states {sum(1 for k in planned if k in meas)} of {len(planned)}; median other demand per million '
          'people (states not measured): ' + ', '.join(f'{k} {v * 1e6:.1f}' for k, v in world.items()))
    print('providers:', ', '.join(f'{k} {round(v)}' for k, v in sorted(stats.items())))
    if notag: print('states whose tag has no history/countries file (skipped):', dict(notag))
    hc = [(k, laws.get('GBR', {}).get(k)) for k in ('healthcare', 'education', 'public_security')]
    print(f'check GBR laws: {hc}; Home Counties Urban Center estimate {uc.get(("STATE_HOME_COUNTIES", "GBR"), 0):.0f}')
