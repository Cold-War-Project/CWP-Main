"""Phase 10 (politics, AI, interface; FP 37 to 40). Design note: docs/economy-rebuild/designs/phase10.md.

Two parts:
- patch_shared(): idempotent edits to files other content owns (ideologies, laws, the Devout pop weight, AI strategies),
  each marked with TAG. Rerunning changes nothing once applied.
- the files this generator owns (all cwp_econ_politics_*, the alert types and groups, the decisions, the journal entry).

Usage: python gen_econ_politics.py --mod <mod root> [--dry]
"""
import argparse, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
TOOL = 'docs/economy-rebuild/tools/gen_econ_politics.py'
TAG = '# economy rebuild phase 10'

ST = {'SA': 'strongly_approve', 'A': 'approve', 'N': 'neutral', 'D': 'disapprove', 'SD': 'strongly_disapprove'}
LAWS = {   # order of the stance strings below
    'lawgroup_health_system': ['law_no_health_system', 'law_charitable_health_system', 'law_public_health_insurance',
                               'law_mixed_healthcare', 'law_private_health_insurance'],
    'lawgroup_education_system': ['law_no_schools', 'law_religious_schools', 'law_private_schools', 'law_public_schools',
                                  'law_mixed_schools'],
    'lawgroup_policing': ['law_no_police', 'law_local_police', 'law_dedicated_police', 'law_militarized_police'],
}
G = {'h': 'lawgroup_health_system', 'e': 'lawgroup_education_system', 'p': 'lawgroup_policing'}
# FP 37.2 (design note 2.1): ideology -> {group: stances in LAWS order}. Existing stances are kept where the FP agrees.
STANCES = {
    'ideology_proletarian': {'h': 'D N A N D', 'e': 'SD D D SA N', 'p': 'N A A D'},                # Trade Unions
    'ideology_cwp_professional_managerial': {'h': 'D N A A N', 'e': 'SD D A SA N', 'p': 'N N A D'},  # Intelligentsia
    'ideology_cwp_organized_employers': {'h': 'N N D A A', 'e': 'N N A N A', 'p': 'D N A N'},      # Industrialists
    'ideology_cwp_small_proprietors': {'h': 'N N D A A', 'e': 'N N A N A'},                        # Petty Bourgeoisie
    'ideology_cwp_commercial_landowners': {'h': 'A A D N N', 'e': 'N A A D N'},                    # Landowners
    'ideology_paternalistic': {'p': 'D N N A'},                                                    # Landowners only
    'ideology_pious': {'h': 'D A N A D', 'e': 'N A D D N', 'p': 'N A N N'},                        # Devout
    'ideology_cwp_security_establishment': {'h': 'N A N N N', 'e': 'N N N A N'},                   # Armed Forces
    'ideology_cwp_cooperative_agrarianism': {'h': 'N A A N D', 'e': 'SD A N SA N', 'p': 'N A N N'},  # Rural Folk
    'ideology_state_paternalism': {'h': 'D N A A D', 'e': 'D N D A N'},                            # Bureaucrats
}
PRIVATE = ['law_private_health_insurance', 'law_private_schools']
PLANNED = ['law_command_economy', 'law_cooperative_ownership']
THEOCRACY_RELIGIOUS = 150    # AI enact weight for Religious Schools under Theocracy [default]
THEOCRACY_OTHERS = -100      # Private and No Schools under Theocracy [default]
STRATEGY_WEIGHTS = {'ai_strategy_placate_population': 1.5, 'ai_strategy_postwar_reconstruction': 1.5}   # bg_public_services

def rw(path, f, dry, label):
    raw = open(path, 'rb').read(); bom = raw.startswith(b'\xef\xbb\xbf')
    t = raw.decode('utf-8-sig'); crlf = '\r\n' in t; u = t.replace('\r\n', '\n')
    n = f(u)
    if n == u:
        print(f'  {label}: no change'); return
    if crlf: n = n.replace('\n', '\r\n')
    print(f'  {label}: {"(dry) would write" if dry else "written"}')
    if not dry: open(path, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + n.encode('utf-8'))

def close(t, o):
    """Index of the brace closing the one at o (comments skipped)."""
    d, i = 0, o
    while True:
        c = t[i]
        if c == '#': i = t.index('\n', i); continue
        if c == '{': d += 1
        elif c == '}':
            d -= 1
            if d == 0: return i
        i += 1

def block(t, key, start=0, end=None, indent=''):
    """(start, end) of `key = {` ... `}` at the given indent within t[start:end], or None."""
    end = len(t) if end is None else end
    m = re.compile(rf'(?m)^{indent}{re.escape(key)}\s*=\s*\{{').search(t, start, end)
    if not m: return None
    return m.start(), close(t, m.end() - 1) + 1

def stance_block(group, s):
    vals = s.split()
    assert len(vals) == len(LAWS[group]), (group, s)
    return (f'\t{group} = {{ {TAG}: FP 37.2\n' + ''.join(f'\t\t{l} = {ST[v]}\n' for l, v in zip(LAWS[group], vals)) + '\t}')

def patch_shared(mod, dry):
    J = lambda *p: os.path.join(mod, *p)
    print('phase 10 shared-file edits:')
    # 1. stances
    idir = J('common/ideologies')
    for ideo, groups in STANCES.items():
        files = [f for f in sorted(os.listdir(idir)) if re.search(rf'(?m)^{ideo}\s*=\s*\{{', open(os.path.join(idir, f), encoding='utf-8-sig').read())]
        assert len(files) == 1, (ideo, files)
        def edit(t, ideo=ideo, groups=groups):
            s, e = block(t, ideo)
            body = t[s:e]
            for g, st in groups.items():
                grp = G[g]; new = stance_block(grp, st)
                b = block(body, grp, indent='\t')
                if b: body = body[:b[0]] + new + body[b[1]:]
                else:
                    k = body.rindex('}')
                    body = body[:k].rstrip('\n') + '\n\n' + new + '\n' + body[k:]
            return t[:s] + body + t[e:]
        rw(os.path.join(idir, files[0]), edit, dry, f'stances {ideo}')
    def agrarian(t):
        s, e = block(t, 'ideology_agrarian'); body = t[s:e]
        a = '\t\tlaw_collectivized_agriculture = neutral\n'
        if a not in body: return t
        body = body.replace(a, f'\t\tlaw_collectivized_agriculture = strongly_disapprove\t{TAG}: Rural Folk resist collectivization (FP 35, phase 7e)\n', 1)
        return t[:s] + body + t[e:]
    rw(J('common/ideologies/interest_group_ideology_agrarian.txt'), agrarian, dry, 'agrarian on collectivization')

    # 2. restrictions (FP 37.1), mirrored both ways
    def add_disallowed(t, law, keys):
        s, e = block(t, law); body = t[s:e]
        d = block(body, 'disallowing_laws', indent='\t')
        missing = [k for k in keys if not re.search(rf'(?m)^\t\t{k}\b', body[d[0]:d[1]] if d else '')]
        if not missing: return t
        lines = ''.join(f'\t\t{k}\t{TAG}: FP 37.1\n' for k in missing)
        if d:
            k = d[0] + body[d[0]:d[1]].rindex('}'); assert body[k - 1] == '\t', law
            body = body[:k - 1] + lines + body[k - 1:]
        else:
            m = re.search(r'(?m)^\tprogressiveness = [^\n]*\n', body)
            assert m, law
            body = body[:m.end()] + '\n\tdisallowing_laws = {\n' + lines + '\t}\n' + body[m.end():]
        return t[:s] + body + t[e:]
    def econ(t):
        for law in PLANNED: t = add_disallowed(t, law, PRIVATE)
        return t
    rw(J('common/laws/00_economic_system.txt'), econ, dry, 'planned economies rule out private health and schools')
    rw(J('common/laws/00_health_system.txt'), lambda t: add_disallowed(t, 'law_private_health_insurance', PLANNED), dry, 'private health insurance')
    def edu(t):
        t = add_disallowed(t, 'law_private_schools', PLANNED)
        for law, w in (('law_religious_schools', THEOCRACY_RELIGIOUS), ('law_private_schools', THEOCRACY_OTHERS), ('law_no_schools', THEOCRACY_OTHERS)):
            s, e = block(t, law); body = t[s:e]
            if TAG in body and 'law_theocracy' in body: continue
            a = block(body, 'ai_enact_weight_modifier', indent='\t')
            assert a, law
            k = a[0] + body[a[0]:a[1]].rindex('}'); assert body[k - 1] == '\t', law
            add = (f'\n\t\tif = {{\t{TAG}: FP 37.1, theocratic governance favors religious schools\n'
                   f'\t\t\tlimit = {{ has_law_or_variant = law_type:law_theocracy }}\n\t\t\tadd = {w}\n\t\t}}\n')
            body = body[:k - 1] + add + body[k - 1:]
            t = t[:s] + body + t[e:]
        return t
    rw(J('common/laws/00_education_system.txt'), edu, dry, 'private schools; theocracy weights')

    # 3. Devout pop weight under Religious Schools follows education funding
    def devout(t):
        a = ('\t\t\tmultiply = {\n\t\t\t\tdesc = "RELIGIOUS_SCHOOLS_LAW"\n'
             '\t\t\t\tvalue = 1.25\t# economy rebuild phase 2: was 1 + schools institution level / 10; the institution is out of play\n\t\t\t}\n')
        if a not in t:
            assert 'cwp_econ_education_effective' in t; return t
        b = ('\t\t\tmultiply = {\n\t\t\t\tdesc = "RELIGIOUS_SCHOOLS_LAW"\n'
             f'\t\t\t\tvalue = 1.25\t{TAG}: 1 + 0.25 x effective education funding (max 1); 1.25 before the first monthly pass\n'
             '\t\t\t\tif = {\n\t\t\t\t\tlimit = { state = { has_variable = cwp_econ_education_effective } }\n'
             '\t\t\t\t\tvalue = { value = state.var:cwp_econ_education_effective max = 1 multiply = 0.25 add = 1 }\n'
             '\t\t\t\t}\n\t\t\t}\n')
        return t.replace(a, b, 1)
    rw(J('common/interest_groups/cwp_devout.txt'), devout, dry, 'Devout weight under Religious Schools')

    # 4. AI strategies: weight public-service providers where the strategy is about welfare or rebuilding
    def strat(t):
        for name, w in STRATEGY_WEIGHTS.items():
            s, e = block(t, name); body = t[s:e]
            if 'bg_public_services' in body: continue
            b = block(body, 'building_group_weights', indent='\t')
            assert b, name
            k = b[0] + body[b[0]:b[1]].rindex('}'); assert body[k - 1] == '\t', name
            body = body[:k - 1] + f'\t\tbg_public_services = {w}\t{TAG}: FP 39, hospitals, schools and police stations\n' + body[k - 1:]
            t = t[:s] + body + t[e:]
        return t
    rw(J('common/ai_strategies/01_admin_strategies.txt'), strat, dry, 'AI strategy weights')

    # 5. check: no 1946 law package or country history pairs a planned economy with a private law
    bad = []
    for rel in ['common/scripted_effects/00_starting_law_packages.txt'] + [
            os.path.join('common/history/countries', f) for f in sorted(os.listdir(J('common/history/countries')))]:
        t = open(J(rel), encoding='utf-8-sig').read()
        for m in re.finditer(r'(?m)^(\s*)(effect_starting_laws_1946_\w+|c:\w+(?:\s*\?)?)\s*=\s*\{', t):
            e = close(t, m.end() - 1); body = t[m.start():e]
            if any(f'law_type:{p}' in body for p in PLANNED) and any(f'law_type:{p}' in body for p in PRIVATE):
                bad.append(f'{rel}: {m.group(2)}')
    print(f'  1946 planned economy with a private health or school law: {len(bad)}')
    assert not bad, bad

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--mod', required=True); ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    patch_shared(a.mod, a.dry)

if __name__ == '__main__':
    main()
