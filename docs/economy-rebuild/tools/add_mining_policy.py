"""Phase 1: wire the Mining Royalties law group (FP 23, 37.2) into the mod. Idempotent.
- law group entry in common/law_groups/00_laws.txt
- stances in one base ideology per interest group (FP 37.2; Devout and Rural Folk have none)
- a starting law in every 1946 law package (communist packages: State Mining Company, others Concessions) [default]
- localization
Usage: python add_mining_policy.py --mod <mod root>
"""
import argparse, os, re

GROUP = """lawgroup_mining_policy = {
	law_group_category = economy
	ideological_opinion_impact = 1.0
}

"""
STANCES = {  # ideology key -> (concessions, royalty regime, state mining company)
    'ideology_proletarian': ('disapprove', 'approve', 'strongly_approve'),               # Trade Unions
    'ideology_liberal': ('neutral', 'approve', 'disapprove'),                            # Intelligentsia
    'ideology_plutocratic': ('strongly_approve', 'disapprove', 'strongly_disapprove'),   # Industrialists
    'ideology_cwp_small_proprietors': ('neutral', 'approve', 'disapprove'),             # Petty Bourgeoisie
    'ideology_cwp_commercial_landowners': ('approve', 'neutral', 'disapprove'),         # Landowners
    'ideology_cwp_security_establishment': ('disapprove', 'neutral', 'approve'),        # Armed Forces
    'ideology_statist': ('disapprove', 'approve', 'approve'),                           # Bureaucrats
}
STATE_COMPANY = {'effect_starting_laws_1946_soviet_socialist_republic', 'effect_starting_laws_1946_peoples_democracy',
                 'effect_starting_laws_1946_chinese_communist_base_area'}
LOC = {
    'lawgroup_mining_policy': 'Mining Royalties',
    'lawgroup_mining_policy_desc': 'Who owns the mines, and how much of their earnings the state takes. Between 1945 and 1980 almost every developing mineral exporter renegotiated or nationalised foreign-owned mines.',
    'law_mining_concessions': 'Mining Concessions',
    'law_mining_concessions_desc': 'Private and foreign companies work the mines under long concessions at low royalties, bringing capital and know-how.',
    'law_royalty_regime': 'Royalty Regime',
    'law_royalty_regime_desc': 'The state keeps private ownership of the mines but takes a much larger share of their earnings through royalties and taxes.',
    'law_state_mining_company': 'State Mining Company',
    'law_state_mining_company_desc': 'A state enterprise runs the mines. Nationalisation is cheaper, but governments whose investors own mines here take offence.',
}

def rw(p, f):
    raw = open(p, 'rb').read(); bom = raw.startswith(b'\xef\xbb\xbf'); t = raw.decode('utf-8-sig')
    n = f(t)
    if n != t: open(p, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + n.encode('utf-8')); return True
    return False

def close(t, o):
    d, i = 0, o
    while True:
        c = t[i]
        if c == '#': i = t.index('\n', i); continue
        if c == '{': d += 1
        elif c == '}':
            d -= 1
            if d == 0: return i
        i += 1

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--mod', required=True); a = ap.parse_args(); mod = a.mod
    lg = os.path.join(mod, 'common/law_groups/00_laws.txt')
    print('law group:', rw(lg, lambda t: t if 'lawgroup_mining_policy' in t else t.replace('lawgroup_trade_policy = {', GROUP + 'lawgroup_trade_policy = {', 1)))
    idir = os.path.join(mod, 'common/ideologies')
    for ideo, (c, r, s) in STANCES.items():
        hit = False
        for f in os.listdir(idir):
            p = os.path.join(idir, f)
            def add(t):
                m = re.search(rf'^{ideo}\s*=\s*\{{', t, re.M)
                if not m: return t
                e = close(t, m.end() - 1)
                if 'lawgroup_mining_policy' in t[m.start():e]: return t
                nl = '\r\n' if '\r\n' in t else '\n'
                blk = (f'{nl}\tlawgroup_mining_policy = {{ # economy rebuild, FP 37.2{nl}\t\tlaw_mining_concessions = {c}{nl}'
                       f'\t\tlaw_royalty_regime = {r}{nl}\t\tlaw_state_mining_company = {s}{nl}\t}}{nl}')
                return t[:e] + blk + t[e:]
            if re.search(rf'^{ideo}\s*=\s*\{{', open(p, encoding='utf-8-sig').read(), re.M):
                rw(p, add); hit = True; print(f'stance: {ideo} in {f}')
        if not hit: print(f'MISSING ideology {ideo}')
    pk = os.path.join(mod, 'common/scripted_effects/00_starting_law_packages.txt')
    def packages(t):
        out, pos = [], 0
        for m in re.finditer(r'^(effect_starting_laws_1946_\w+)\s*=\s*\{', t, re.M):
            e = close(t, m.end() - 1)
            if 'lawgroup_mining_policy' in t[m.start():e] or 'law_mining_concessions' in t[m.start():e] or 'law_state_mining_company' in t[m.start():e]:
                continue
            law = 'law_state_mining_company' if m.group(1) in STATE_COMPANY else 'law_mining_concessions'
            nl = '\r\n' if '\r\n' in t else '\n'
            out += [t[pos:e], f'\tactivate_law = law_type:{law} # economy rebuild: Mining Royalties [default]{nl}']; pos = e
        out.append(t[pos:]); return ''.join(out)
    print('packages:', rw(pk, packages))
    lp = os.path.join(mod, 'localization/english/cwp/economy/cwp_mine_l_english.yml')
    def loc(t):
        add = ''.join(f' {k}: "{v}"\n' for k, v in LOC.items() if f' {k}:' not in t)
        return t if not add else t.rstrip('\n') + '\n\n' + add
    print('loc:', rw(lp, loc))

if __name__ == '__main__':
    main()
