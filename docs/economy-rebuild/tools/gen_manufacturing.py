"""Phase 8 (Manufacturing, FP 16.2): business-service inputs on manufacturing production methods by tier.

Every production method in common/production_methods/01_industry.txt whose unlocking technology belongs to the 1960s
era or later gets `professional_services` (and from the 1980s `digital_services`) inputs worth a share of its other
input value; the first two tiers (era_1 to era_3: before 1960) get none. Methods with no goods inputs get none.
The share rises with the era (SHARES). Amounts are set, not added, so the script is idempotent, and service inputs a
method already carried (three pharmaceutical and chip methods with 5 professional services, set before the rebuild)
are replaced by the computed amount. Each changed method's '# balance:' comment is recomputed.

The fertilizer plant (Module A, cwp_agri_fertilizer_plant.txt) is left to gen_agri.py, which sets its own services.

Usage: python gen_manufacturing.py --mod <mod root> [--dry] [--report]
"""
import argparse, glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from conv_inputs import costs, top_blocks, rebalance, num

PM_FILE = 'common/production_methods/01_industry.txt'
# era -> (professional services, digital services) as shares of the method's other input value (FP 16.2 table).
# [default] points inside the FP's ranges: 1960s 3%, 1970s 5% (FP: 3-5%); 1980s 8% / 1%, 1990s 10% / 3%
# (FP: 8-12% / 0-3%); 2000s 10% / 4%, 2010s 11% / 6%, later 12% / 8% (FP: 8-12% / 3-8%)
SHARES = {4: (0.03, 0.0), 5: (0.05, 0.0), 6: (0.08, 0.01), 7: (0.10, 0.03), 8: (0.10, 0.04), 9: (0.11, 0.06)}
LATE = (0.12, 0.08)   # era_10 and later
# The tree beyond 1980 is unbuilt, so several later technologies sit in era_4 or era_5 (review 2026-11-26: smartphones
# and stealth jets got the 1960s share and no digital services). Their tier follows the decade the technology belongs
# to: 4 = 1960s, 5 = 1970s, 6 = 1980s, 7 = 1990s, 8 = 2000s. Only raises a tree era of 4 or more, so the first two
# tiers stay exempt. [default] Decades from general knowledge, not checked against a source; redo when the
# post-1980 tree is built
DECADE = {
    'computerized_heavy_industrial_processes': 5, 'universal_barcode_system': 5, 'programmable_industrial_robots': 5,
    'central_processing': 5, 'self_assembly': 5, 'bottom_blown_converters': 5, 'twin_wire_forming_process': 5,
    'stealth_aircraft': 6, 'thermal_guidance': 6, 'fourth_generation_computers': 6, 'video_game_consoles': 6,
    'designer_polymers': 6, 'hyperprocessed_foods': 6, 'composite_glassmaking': 6, 'ultraprecision_measuring': 6,
    'depleted_uranium_rounds': 6, 'chemithermomechanical_pulping': 6, 'antiviral_drugs': 6,
    'hybrid_vehicles': 7, 'lithium_ion_batteries': 7, 'globalized_logistics': 7, 'biodiesel': 7, 'conductive_fibers': 7,
    'designer_chemical_synthesis': 7, 'carbine_assault_rifles': 7,
    'autonomous_industrial_robots': 8, 'high_performance_personal_computers': 8, 'flash_drive_storage': 8,
}

def tier(tech, eras):
    e = eras.get(tech, 0)
    return max(e, DECADE.get(tech, 0)) if e >= 4 else e
SERVICES = ('professional_services', 'digital_services')

def share(era):
    if era <= 3: return (0.0, 0.0)
    return SHARES.get(era, LATE)

def tech_eras(mod):
    eras = {}
    for f in glob.glob(os.path.join(mod, 'common/technology/technologies/*.txt')):
        t = open(f, encoding='utf-8-sig').read()
        for key, a, b in top_blocks(t):
            m = re.search(r'\bera\s*=\s*era_(\d+)', t[a:b])
            if m: eras[key] = int(m.group(1))
    return eras

def amount(value, price):
    """service amount for a target value: tenths, at least 0.1 when the target is positive"""
    if value <= 0: return 0.0
    return max(0.1, round(value / price, 1))

def set_services(block, ps, ds):
    """set the two service input lines in the workforce_scaled block (insert after the last goods input line)"""
    bm = re.search(r'building_modifiers\s*=\s*\{', block)
    wm = re.compile(r'workforce_scaled\s*=\s*\{(.*?)\n(\s*)\}', re.S).search(block, bm.end())
    body = wm.group(1)
    for g in SERVICES:   # drop existing lines, then add what is due
        body = re.sub(r'\n[ \t]*goods_input_%s_add\s*=\s*[-\d.]+[^\n]*' % g, '', body)
    goods = list(re.finditer(r'\n([ \t]*)goods_input_\w+_add\s*=\s*[-\d.]+[^\n]*', body))
    ind = goods[-1].group(1) if goods else '\t\t\t'
    add = ''.join(f'\n{ind}goods_input_{g}_add = {num(a)}' for g, a in zip(SERVICES, (ps, ds)) if a > 0)
    pos = goods[-1].end() if goods else 0
    body = body[:pos] + add + body[pos:]
    return block[:wm.start(1)] + body + block[wm.end(1):]

def plan(mod):
    cost = costs(mod)
    eras = tech_eras(mod)
    t = open(os.path.join(mod, PM_FILE), encoding='utf-8-sig').read()
    rows = []
    for key, a, b in top_blocks(t):
        blk = t[a:b]
        tm = re.search(r'unlocking_technologies\s*=\s*\{([^}]*)\}', blk)
        techs = re.findall(r'\w+', re.sub(r'#[^\n]*', '', tm.group(1))) if tm else []
        era = max([tier(x, eras) for x in techs] or [0])
        bm = re.search(r'building_modifiers\s*=\s*\{', blk)
        wm = re.compile(r'workforce_scaled\s*=\s*\{(.*?)\n\s*\}', re.S).search(blk, bm.end()) if bm else None
        ins = [(g, float(v)) for g, v in re.findall(r'goods_input_(\w+?)_add\s*=\s*([-\d.]+)', wm.group(1))] if wm else []
        other = sum(v * cost.get(g, 0) for g, v in ins if g not in SERVICES)
        old = {g: v for g, v in ins if g in SERVICES}
        sp, sd = share(era)
        ps, ds = amount(sp * other, cost['professional_services']), amount(sd * other, cost['digital_services'])
        unknown = [x for x in techs if x not in eras]
        rows.append(dict(key=key, a=a, b=b, techs=techs, era=era, unknown=unknown, other=other, old=old, ps=ps, ds=ds, has_wf=bool(wm)))
    return t, rows, cost

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--mod', required=True); ap.add_argument('--dry', action='store_true'); ap.add_argument('--report', action='store_true')
    a = ap.parse_args()
    t, rows, cost = plan(a.mod)
    by_era = {}
    for r in rows: by_era.setdefault(r['era'], []).append(r)
    if a.report:
        for e in sorted(by_era):
            print(f'era {e}: {len(by_era[e])} methods')
            for r in by_era[e]:
                print(f"  {r['key']:55s} techs={','.join(r['techs']) or '-':40s} other={r['other']:7.0f} old={r['old']} -> ps {num(r['ps'])} ds {num(r['ds'])}")
    # write
    out, changed, ps_tot, ds_tot, old_tot = [], 0, 0.0, 0.0, 0.0
    pos = 0
    for r in rows:
        blk = t[r['a']:r['b']]
        new = blk
        want = {'professional_services': r['ps'], 'digital_services': r['ds']}
        if r['has_wf'] and any(abs(want[g] - r['old'].get(g, 0)) > 1e-9 for g in SERVICES):
            new = rebalance(set_services(blk, r['ps'], r['ds']), cost)
            changed += 1
        if r['ps'] or r['ds']:
            # the 'per worker removed' figure is kept as written by rebalance (no single formula behind it): say it
            # predates the service inputs (review 2026-11-26)
            # (?![\d.]) stops the number backtracking to a shorter match before an existing tag (phase 12: a doubled tag)
            new = re.sub(r'(weekly productivity per worker removed -?[\d.]+)(?![\d.])(?! \(before services\))', r'\1 (before services)', new, count=1)
        ps_tot += r['ps']; ds_tot += r['ds']; old_tot += sum(r['old'].values())
        out.append(t[pos:r['a']]); out.append(new); pos = r['b']
    out.append(t[pos:])
    res = ''.join(out)
    unk = sorted({x for r in rows for x in r['unknown']})
    if unk: print(f'unlocking technologies not found in common/technology: {unk}')
    print(f'methods {len(rows)}; by era: ' + ', '.join(f'era_{e} {len(v)}' for e, v in sorted(by_era.items())))
    print(f'methods changed {changed}; professional services per workforce unit, summed over methods: {num(ps_tot)} '
          f'(before: services {num(old_tot)}); digital services {num(ds_tot)}')
    first_two = [r['key'] for r in rows if r['era'] <= 3 and (r['ps'] or r['ds'])]
    print('acceptance, first two tiers carry no business-service input: ' + ('PASS' if not first_two else f'FAIL {first_two}'))
    if a.dry: return
    p = os.path.join(a.mod, PM_FILE)
    raw = open(p, 'rb').read()
    crlf = b'\r\n' in raw
    data = res.replace('\r\n', '\n')
    if crlf: data = data.replace('\n', '\r\n')
    open(p, 'wb').write(b'\xef\xbb\xbf' + data.encode('utf-8'))
    print(f'written {PM_FILE}')

if __name__ == '__main__':
    main()
