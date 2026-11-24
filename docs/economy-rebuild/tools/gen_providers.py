"""History chain step 'providers' (phase 3; build spec 7 gen_providers, correction C6).

Writes 1946 Hospital, School and Police Station levels into each state's history from its estimated demand:
Urban Center levels (the pristine estimate of conv_urban_center, on the x100 scale) x the funding input per level
(gen_urban_center.INPUT_PER_STEP) x the country's opening funding step, divided by the provider's output per level
(first infrastructure PM, 100% staffing; gen_providers_db). At least one level wherever there is demand.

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

def run(work, mod):
    conv_urban_center.PRISTINE = conv_urban_center.PRISTINE   # set by chain.py
    urb, _ = conv_urban_center.estimate(mod)
    uc = {k: v for k, v in urb.items()}                       # x100 scale: Urban Center levels = pristine urbanization sum
    laws = country_laws(mod); ranges = law_ranges()
    prov = {d['good']: (key, d) for key, d in gen_providers_db.PROVIDERS.items()}
    hb = os.path.join(work, 'common/history/buildings')
    # financial districts present at start, per (state, tag)
    fd = set()
    for f in os.listdir(hb):
        t = read(os.path.join(hb, f))[0]
        for ss, so, sc, sk in blocks(t, r's:STATE_\w+'):
            for rs, ro, rc, rk in blocks(t, r'region_state:\w+', so + 1, sc):
                if 'building="building_financial_district"' in t[ro:rc]: fd.add((sk[2:], rk.split(':')[1]))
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
                    law = laws[tag].get(svc)
                    if not law: stats[f'{svc}_no_law'] += 1; continue
                    lo, hi = ranges[law][1]; step = opening_step(lo, hi)
                    if not step: continue
                    key, d = prov[svc]
                    demand = uc[(state, tag)] * gen_urban_center.INPUT_PER_STEP * step / 100
                    lv = max(1, int(math.floor(demand / d['infra'][0][3] + 0.5)))
                    gov, priv, mg = d['laws'][law]
                    if gov or (state, tag) not in fd:
                        own = f'{i3}country={{\n{i4}country="c:{tag}"\n{i4}levels={lv}\n{i3}}}\n'
                    else:
                        own = (f'{i3}building={{\n{i4}type="building_financial_district"\n{i4}country="c:{tag}"\n{i4}levels={lv}\n'
                               f'{i4}region="{state}"\n{i3}}}\n')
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
    print('providers:', ', '.join(f'{k} {round(v)}' for k, v in sorted(stats.items())))
    if notag: print('states whose tag has no history/countries file (skipped):', dict(notag))
    hc = [(k, laws.get('GBR', {}).get(k)) for k in ('healthcare', 'education', 'public_security')]
    print(f'check GBR laws: {hc}; Home Counties Urban Center estimate {uc.get(("STATE_HOME_COUNTIES", "GBR"), 0):.0f}')
