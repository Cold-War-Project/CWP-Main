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
        for law, w in (('law_religious_schools', THEOCRACY_RELIGIOUS), ('law_private_schools', THEOCRACY_OTHERS)):   # law_no_schools: ai_will_do is always = no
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

# ------------------------------------------------------------------------------------------------------------ own files
import gen_urban_center, gen_providers_db, gen_agri_mega

HEAD = '﻿# Generated by %s: edit the generator, not this file.\n# Economy rebuild phase 10: politics, AI, interface (FP 37 to 40; designs/phase10.md).\n' % TOOL
SVC = ['healthcare', 'education', 'public_security']
SVC_NAME = {'healthcare': 'Healthcare', 'education': 'Education', 'public_security': 'Public Security'}
SVC_LOWER = {'healthcare': 'healthcare', 'education': 'education', 'public_security': 'public security'}
PROVIDER = {'healthcare': 'hospital', 'education': 'school', 'public_security': 'police_station'}
PROVIDER_NAME = {'healthcare': 'hospitals', 'education': 'schools', 'public_security': 'police stations'}
# what a law promises, as a share of full funding (FP 37.3: the groups behind a law expect it funded) [default]
PROMISE = {
    'law_no_health_system': 0, 'law_charitable_health_system': 0.5, 'law_public_health_insurance': 1.0,
    'law_mixed_healthcare': 0.75, 'law_private_health_insurance': 0,
    'law_no_schools': 0, 'law_religious_schools': 0.5, 'law_private_schools': 0, 'law_public_schools': 1.0, 'law_mixed_schools': 0.75,
    'law_no_police': 0, 'law_local_police': 0.5, 'law_dedicated_police': 1.0, 'law_militarized_police': 0.75,
}
SVC_LAWS = {svc: list(gen_urban_center.SERVICES[svc][2]) for svc in SVC}
GOV_LAWS = {svc: [l for l, (gov, priv, m) in gen_providers_db.PROVIDERS[PROVIDER[svc]]['laws'].items() if gov] for svc in SVC}
PARAMS = [   # (name, value, comment)
    ('pol_floor', 0.75, 'a state is underfunded below this share of what the law promises (FP 37.3)'),
    ('pol_served', 0.9, 'a state is served at or above this share of the promise (Universal Health Coverage)'),
    ('pol_share_per_point', 0.25, 'one point of disapproval per this share of the people in underfunded states'),
    ('pol_points_max', 3, 'most approval lost per service'),
    ('pol_ai_mult', 1, 'multiplier on the penalty for AI countries (0 turns it off for the AI while V45 is open)'),
    ('pol_rural_neglect_cap', 3, 'Rural Folk get no underfunding penalty while Rural Neglect is at least this (no double count)'),
    ('ai_fund_months', 3, 'Q14 (user 2026-11-29): months between the AI budget checks of the Spending Ceiling'),
    ('ai_fund_debt_floor', 0.02, 'Q14: debt (share of the ceiling, scaled_debt) below which a rise does not cut funding'),
    ('ai_fund_debt_rise', 0.005, 'Q14: a rise of scaled_debt since the last check of at least this cuts one step'),
    ('ai_provider_fallback', 1, 'yearly AI construction of providers where coverage is low (0 = off, if V17 shows the engine builds them)'),
    ('ai_provider_coverage', 0.6, 'the AI fallback builds where coverage is below this'),
    ('ai_provider_min_pop', 250000, 'and the state has at least this many people'),
    ('ai_provider_queue_max', 10, 'not while the government construction queue holds this many levels or more'),
    ('alert_min_pop', 250000, 'the low-coverage alert shows for states with at least this many people'),
    ('alert_coverage', 0.75, 'and a funded service with coverage below this'),
    ('emergency_coverage', 0.6, 'emergency programmes: states with coverage below this are badly served'),
    ('emergency_min_states', 3, 'emergency programmes need at least this many badly served states'),
    ('uhc_served_share', 0.75, 'Universal Health Coverage: share of the people in served states'),
]
RESET_DAYS = 90             # the funding-changed alert stays this long [default]
EMERGENCY_COOLDOWN = 10     # years between emergency programmes of one kind [default]
UHC_YEARS = 10              # years of the Universal Health Coverage reward [default]
STAGES = ['service', 'postindustrial', 'industrial', 'industrialising', 'agrarian', 'subsistence']
SHARES = ['subsistence', 'agriculture', 'industry', 'services']

def P(n): return f'cwp_econ_param_{n}'

def values():
    o = [HEAD, '\n# Parameters\n'] + [f'{P(n)} = {v}\t# {c}\n' for n, v, c in PARAMS]
    o.append('\n# What each law promises (FP 37.3; designs/phase10.md 2.6)\n')
    for law, v in PROMISE.items(): o.append(f'{P("pol_promise_" + law)} = {v}\n')
    for svc in SVC:
        o.append(f'\n# country: the promise of the active {svc} law\ncwp_econ_pol_promise_{svc} = {{\n\tvalue = 0\n')
        for law in SVC_LAWS[svc]:
            o.append(f'\tif = {{ limit = {{ has_law_or_variant = law_type:{law} }} value = {P("pol_promise_" + law)} }}\n')
        o.append('}\n')
    o.append('\n# state: tooltip values for the Economic Stage item (the owner\'s sector shares, stored yearly)\n')
    for sh in SHARES:
        o.append(f'cwp_econ_ui_share_{sh} = {{\n\tvalue = 0\n\tif = {{ limit = {{ owner ?= {{ has_variable = cwp_econ_share_{sh} }} }} value = owner.var:cwp_econ_share_{sh} }}\n}}\n')
    return ''.join(o)

def modifiers():
    o = [HEAD]
    for svc in SVC:
        o.append(f'\ncwp_econ_underfunded_{svc} = {{\t# interest group, multiplied by the points\n'
                 f'\ticon = "gfx/interface/icons/timed_modifier_icons/modifier_fist_negative.dds"\n\tinterest_group_approval_add = -1\n}}\n')
    o.append('\ncwp_econ_uhc = {\t# country, Universal Health Coverage\n\ticon = "gfx/interface/icons/timed_modifier_icons/modifier_fist_positive.dds"\n'
             '\tstate_mortality_mult = -0.05\n}\n'
             '\ncwp_econ_uhc_approval = {\t# interest groups that back the law\n\ticon = "gfx/interface/icons/timed_modifier_icons/modifier_fist_positive.dds"\n'
             '\tinterest_group_approval_add = 2\n}\n')
    return ''.join(o)

def law_backed(svc, who='root'):
    """IG scope: this group backs the country's active law for svc (base stance above neutral), and the law promises funding."""
    alts = ''.join(f'\t\t\t\tAND = {{ {who} = {{ has_law_or_variant = law_type:{l} }} law_stance = {{ law = law_type:{l} value > neutral }} }}\n'
                   for l in SVC_LAWS[svc] if PROMISE[l] > 0)
    return f'\t\t\tOR = {{\n{alts}\t\t\t}}\n'

def triggers():
    o = [HEAD]
    for svc in SVC:
        b = f'building_{PROVIDER[svc]}'
        o.append(f'\n# state: where the AI fallback (and the emergency programme) builds {PROVIDER_NAME[svc]}\n'
                 f'cwp_econ_pol_provider_target_{svc} = {{\n\tis_incorporated = yes\n\tstate_population >= {P("ai_provider_min_pop")}\n'
                 f'\thas_variable = cwp_econ_{svc}_coverage\n\tvar:cwp_econ_{svc}_coverage < {P("ai_provider_coverage")}\n'
                 f'\tcan_construct_building = {b}\n\tcwp_econ_{svc}_step > 0\t# a "No ..." law orders nothing: coverage reads 0 there\n}}\n'
                 f'\n# country: the {svc} law lets the government build {PROVIDER_NAME[svc]}\ncwp_econ_pol_gov_builds_{svc} = {{\n\tOR = {{\n'
                 + ''.join(f'\t\thas_law_or_variant = law_type:{l}\n' for l in GOV_LAWS[svc]) + '\t}\n}\n'
                 f'\n# state: badly served (emergency programmes)\ncwp_econ_pol_badly_served_{svc} = {{\n\tis_incorporated = yes\n\tcwp_econ_{svc}_step > 0\n'
                 f'\thas_variable = cwp_econ_{svc}_coverage\n\tvar:cwp_econ_{svc}_coverage < {P("emergency_coverage")}\n}}\n'
                 f'\n# state: alert, a funded service short of providers\ncwp_econ_pol_short_{svc} = {{\n\thas_variable = cwp_econ_{svc}_coverage\n'
                 f'\tvar:cwp_econ_{svc}_coverage < {P("alert_coverage")}\n\tcwp_econ_{svc}_step > 0\n}}\n')
    o.append('\n# country: a megaproject journal entry waits for its next stage, and the money is there (alert)\ncwp_econ_pol_mega_stage_ready = {\n\tOR = {\n')
    for k, *_ in gen_agri_mega.MEGA:
        o.append(f'\t\tAND = {{\n\t\t\thas_journal_entry = je_cwp_agri_mega_{k}\n\t\t\tNOT = {{ has_variable = cwp_agri_mega_{k}_active }}\n'
                 f'\t\t\tNOT = {{ has_variable = cwp_agri_mega_{k}_complete }}\n\t\t\tcwp_agri_mega_{k}_halted = no\n\t\t\tcwp_agri_mega_{k}_margin >= 0\n\t\t}}\n')
    o.append('\t}\n}\n')
    return ''.join(o)

def effects():
    o = [HEAD]
    # law change -> clamp (FP 40)
    o.append('\n# country (on_law_activated). $SVC$: the service whose law changed. Steps the new law rules out move to the nearest\n'
             '# allowed one (cwp_econ_clamp_<svc>_funding, gen_urban_center.py); a player is told\n'
             'cwp_econ_pol_law_changed = {\n\tevery_scope_state = {\n\t\tlimit = { has_building = building_urban_center }\n'
             '\t\tcwp_econ_repair_ceilings = yes\t# Q14: each Spending Ceiling at least its law\'s minimum step, so the clamp has a step to go to\n'
             '\t\tcwp_econ_clamp_$SVC$_funding = yes\n\t}\n\tif = {\n\t\tlimit = { is_ai = no }\n'
             f'\t\tset_variable = {{ name = cwp_econ_funding_reset_$SVC$ days = {RESET_DAYS} }}\n'
             '\t\tpost_notification = cwp_econ_funding_reset_$SVC$\n\t}\n}\n')
    # yearly pass (FP 37.3) and census
    o.append('\n# country (on_yearly_pulse_country): who is underfunded where, the interest groups that back the law react (FP 37.3)\n'
             'cwp_econ_politics_yearly = {\n\tset_local_variable = { name = cwp_econ_pol_pop value = 0 }\n')
    for svc in SVC:
        o.append(f'\tset_local_variable = {{ name = cwp_econ_pol_short_{svc} value = 0 }}\n\tset_local_variable = {{ name = cwp_econ_pol_served_{svc} value = 0 }}\n'
                 f'\tset_local_variable = {{ name = cwp_econ_pol_steps_{svc} value = 0 }}\n\tset_local_variable = {{ name = cwp_econ_pol_pop_{svc} value = 0 }}\n'
                 f'\tset_local_variable = {{ name = cwp_econ_pol_igs_{svc} value = 0 }}\n'
                 f'\tset_local_variable = {{ name = cwp_econ_pol_line_short_{svc} value = {{ value = cwp_econ_pol_promise_{svc} multiply = {P("pol_floor")} }} }}\n'
                 f'\tset_local_variable = {{ name = cwp_econ_pol_line_served_{svc} value = {{ value = cwp_econ_pol_promise_{svc} multiply = {P("pol_served")} }} }}\n')
    o.append('\tevery_scope_state = {\n\t\tlimit = { is_incorporated = yes }\n\t\tchange_local_variable = { name = cwp_econ_pol_pop add = state_population }\n')
    for svc in SVC:
        o.append(f'\t\tif = {{\n\t\t\tlimit = {{ has_variable = cwp_econ_{svc}_step has_variable = cwp_econ_{svc}_coverage }}\n'
                 # funding x coverage: what the government orders and gets; reach (town per head) is left out, so a rural
                 # state is not 'underfunded' at full funding (phase 10 review; Rural Neglect already answers for reach)
                 f'\t\t\tset_local_variable = {{ name = cwp_econ_pol_fund value = {{ value = var:cwp_econ_{svc}_step multiply = var:cwp_econ_{svc}_coverage }} }}\n'
                 f'\t\t\tchange_local_variable = {{ name = cwp_econ_pol_pop_{svc} add = state_population }}\n'
                 f'\t\t\tchange_local_variable = {{ name = cwp_econ_pol_steps_{svc} add = {{ value = state_population multiply = var:cwp_econ_{svc}_step }} }}\n'
                 f'\t\t\tif = {{\n\t\t\t\tlimit = {{ local_var:cwp_econ_pol_fund < local_var:cwp_econ_pol_line_short_{svc} }}\n'
                 f'\t\t\t\tchange_local_variable = {{ name = cwp_econ_pol_short_{svc} add = state_population }}\n\t\t\t}}\n'
                 f'\t\t\tif = {{\n\t\t\t\tlimit = {{ local_var:cwp_econ_pol_fund >= local_var:cwp_econ_pol_line_served_{svc} }}\n'
                 f'\t\t\t\tchange_local_variable = {{ name = cwp_econ_pol_served_{svc} add = state_population }}\n\t\t\t}}\n\t\t}}\n')
    o.append('\t}\n\tif = {\n\t\tlimit = { local_var:cwp_econ_pol_pop > 0 }\n')
    for svc in SVC:
        o.append(f'\t\tset_variable = {{ name = cwp_econ_pol_{svc}_short_share value = {{ value = local_var:cwp_econ_pol_short_{svc} divide = local_var:cwp_econ_pol_pop }} }}\n'
                 f'\t\tset_variable = {{ name = cwp_econ_pol_{svc}_served_share value = {{ value = local_var:cwp_econ_pol_served_{svc} divide = local_var:cwp_econ_pol_pop }} }}\n'
                 f'\t\tset_variable = {{ name = cwp_econ_pol_{svc}_mean_step value = {{ value = local_var:cwp_econ_pol_steps_{svc} divide = {{ value = local_var:cwp_econ_pol_pop_{svc} min = 1 }} }} }}\n'
                 f'\t\tset_variable = {{ name = cwp_econ_pol_{svc}_points value = {{\n\t\t\tvalue = var:cwp_econ_pol_{svc}_short_share\n'
                 f'\t\t\tdivide = {P("pol_share_per_point")}\n\t\t\tfloor = yes\n\t\t\tmax = {P("pol_points_max")}\n'
                 f'\t\t\tif = {{ limit = {{ cwp_econ_pol_promise_{svc} <= 0 }} value = 0 }}\n'
                 f'\t\t\tif = {{ limit = {{ is_ai = yes }} multiply = {P("pol_ai_mult")} }}\n\t\t}} }}\n')
    o.append('\t}\n\tset_local_variable = { name = cwp_econ_pol_neglect value = { value = cwp_econ_rural_neglect_points floor = yes } }\n\tevery_interest_group = {\n')
    for svc in SVC:
        o.append(f'\t\tremove_modifier = cwp_econ_underfunded_{svc}\n\t\tif = {{\n\t\t\tlimit = {{\n\t\t\t\troot = {{ has_variable = cwp_econ_pol_{svc}_points var:cwp_econ_pol_{svc}_points > 0 }}\n'
                 f'\t{law_backed(svc)}'
                 f'\t\t\t\tNOT = {{ AND = {{ is_interest_group_type = ig_rural_folk local_var:cwp_econ_pol_neglect >= {P("pol_rural_neglect_cap")} }} }}\n'
                 f'\t\t\t}}\n\t\t\tadd_modifier = {{ name = cwp_econ_underfunded_{svc} multiplier = root.var:cwp_econ_pol_{svc}_points }}\n'
                 f'\t\t\tchange_local_variable = {{ name = cwp_econ_pol_igs_{svc} add = 1 }}\n\t\t}}\n')
    o.append('\t}\n' + ''.join(f'\tset_variable = {{ name = cwp_econ_pol_{svc}_igs value = local_var:cwp_econ_pol_igs_{svc} }}\n' for svc in SVC)
             + '\tcwp_econ_politics_census = yes\n}\n')
    # census (Launches 22): mean step, underfunded and served shares, points per service
    fields = 'budget=[THIS.GetCountry.MakeScope.Var(\'cwp_econ_aif_last_mode\').GetValue|0];' + ';'.join(f'{svc}=step [THIS.GetCountry.MakeScope.Var(\'cwp_econ_pol_{svc}_mean_step\').GetValue|2] short [THIS.GetCountry.MakeScope.Var(\'cwp_econ_pol_{svc}_short_share\').GetValue|2] '
                      f'served [THIS.GetCountry.MakeScope.Var(\'cwp_econ_pol_{svc}_served_share\').GetValue|2] points [THIS.GetCountry.MakeScope.Var(\'cwp_econ_pol_{svc}_points\').GetValue|0] groups [THIS.GetCountry.MakeScope.Var(\'cwp_econ_pol_{svc}_igs\').GetValue|0]' for svc in SVC)
    o.append(f'\n# country: one debug.log line a year (V45: does the AI follow the funding gradient?)\ncwp_econ_politics_census = {{\n'
             # every variable the line prints is tested: a read in text alone is 'set but never used' (launch 2026-11-28)
             f'\tif = {{\n\t\tlimit = {{ '
             + ' '.join(f'has_variable = cwp_econ_pol_{svc}_{v}' for svc in SVC for v in ('mean_step', 'short_share', 'served_share', 'points', 'igs'))
             + ' has_variable = cwp_econ_aif_last_mode'
             + ' }\n'
             f'\t\tdebug_log = "CWP_P10_FUND;[THIS.GetCountry.GetNameNoFormatting];{fields}"\n\t}}\n}}\n')
    # Q14 (user 2026-11-29): the AI raises funding only while the budget is in surplus and cuts a step as debt climbs
    o.append('\n# country (monthly; a check every ai_fund_months): the Spending Ceiling of an AI country\'s Urban Centers (Q14).\n'
             '# Debt climbing (in default, or scaled_debt up since the last check and above the floor): in each state the\n'
             '# most-funded service one step down. Otherwise, a budget surplus (net_total_income > 0): every ceiling one step\n'
             '# above its step. Otherwise every ceiling at its step. Never under the law\'s minimum. The first check is in the\n'
             '# first month (the game starts with each ceiling at the opening step); a player\'s ceilings are kept at 200%\n'
             'cwp_econ_ai_funding_budget = {\n'
             f'\tif = {{\n\t\tlimit = {{ NOT = {{ has_variable = cwp_econ_aif_clock }} }}\n\t\tset_variable = {{ name = cwp_econ_aif_clock value = {{ value = {P("ai_fund_months")} subtract = 1 }} }}\n\t}}\n'
             '\tchange_variable = { name = cwp_econ_aif_clock add = 1 }\n'
             f'\tif = {{\n\t\tlimit = {{ var:cwp_econ_aif_clock >= {P("ai_fund_months")} }}\n'
             '\t\tset_variable = { name = cwp_econ_aif_clock value = 0 }\n'
             '\t\tif = {\n\t\t\tlimit = { is_ai = yes }\n'
             '\t\t\tset_local_variable = { name = cwp_econ_aif_mode value = 0 }\n'
             '\t\t\tif = {\n\t\t\t\tlimit = { has_variable = cwp_econ_aif_debt }\n'
             '\t\t\t\tif = {\n\t\t\t\t\tlimit = {\n\t\t\t\t\t\tOR = {\n\t\t\t\t\t\t\tin_default = yes\n'
             f'\t\t\t\t\t\t\tAND = {{\n\t\t\t\t\t\t\t\tscaled_debt >= {P("ai_fund_debt_floor")}\n'
             f'\t\t\t\t\t\t\t\tscaled_debt >= {{ value = var:cwp_econ_aif_debt add = {P("ai_fund_debt_rise")} }}\n'
             '\t\t\t\t\t\t\t}\n\t\t\t\t\t\t}\n\t\t\t\t\t}\n'
             '\t\t\t\t\tset_local_variable = { name = cwp_econ_aif_mode value = -1 }\n\t\t\t\t}\n'
             '\t\t\t\telse_if = {\n\t\t\t\t\tlimit = { net_total_income > 0 }\n'
             '\t\t\t\t\tset_local_variable = { name = cwp_econ_aif_mode value = 1 }\n\t\t\t\t}\n\t\t\t}\n'
             '\t\t\tset_variable = { name = cwp_econ_aif_last_mode value = local_var:cwp_econ_aif_mode }\n'
             '\t\t\tevery_scope_state = {\n\t\t\t\tlimit = { has_building = building_urban_center }\n'
             '\t\t\t\tif = {\n\t\t\t\t\tlimit = { local_var:cwp_econ_aif_mode < 0 }\n\t\t\t\t\tcwp_econ_ceilings_cut = yes\n\t\t\t\t}\n'
             '\t\t\t\telse_if = {\n\t\t\t\t\tlimit = { local_var:cwp_econ_aif_mode > 0 }\n\t\t\t\t\tcwp_econ_ceilings_raise = yes\n\t\t\t\t}\n'
             '\t\t\t\telse = {\n\t\t\t\t\tcwp_econ_ceilings_hold = yes\n\t\t\t\t}\n\t\t\t}\n\t\t}\n'
             '\t\telse = {\t# a player: every ceiling at 200% (the budget rule is the AI\'s); 2 = not managed (the census reads it)\n'
             '\t\t\tset_variable = { name = cwp_econ_aif_last_mode value = 2 }\n'
             '\t\t\tset_local_variable = { name = cwp_econ_ceil_t value = 2 }\n'
             '\t\t\tevery_scope_state = {\n\t\t\t\tlimit = { has_building = building_urban_center }\n'
             + ''.join(f'\t\t\t\tcwp_econ_set_{svc}_ceiling = yes\n' for svc in SVC) + '\t\t\t}\n\t\t}\n'
             '\t\tset_variable = { name = cwp_econ_aif_debt value = scaled_debt }\n\t}\n}\n')
    # AI providers fallback (FP 39)
    o.append('\n# country (yearly, AI): one provider level per service where coverage is low (FP 39 fallback; V17)\ncwp_econ_ai_providers = {\n'
             f'\tif = {{\n\t\tlimit = {{\n\t\t\tis_ai = yes\n\t\t\t{P("ai_provider_fallback")} > 0\n\t\t\tin_default = no\n\t\t\tnet_total_income > 0\n'
             f'\t\t\tconstruction_queue_num_queued_government_levels < {P("ai_provider_queue_max")}\n\t\t}}\n')
    for svc in SVC:
        b = f'building_{PROVIDER[svc]}'
        o.append(f'\t\tif = {{\n\t\t\tlimit = {{ cwp_econ_pol_gov_builds_{svc} = yes any_scope_state = {{ cwp_econ_pol_provider_target_{svc} = yes }} }}\n'
                 f'\t\t\tordered_scope_state = {{\n\t\t\t\tlimit = {{ cwp_econ_pol_provider_target_{svc} = yes }}\n\t\t\t\torder_by = state_population\n'
                 f'\t\t\t\tposition = 0\n\t\t\t\tcheck_range_bounds = no\n\t\t\t\tstart_building_construction = {b}\n\t\t\t}}\n\t\t}}\n')
    o.append('\t}\n}\n')
    # emergency programmes (FP 40)
    for svc in ('healthcare', 'education'):
        b = f'building_{PROVIDER[svc]}'
        o.append(f'\n# country: the emergency programme: one {PROVIDER[svc].replace("_", " ")} level in each of the three worst-served states\n'
                 f'cwp_econ_emergency_{svc} = {{\n\tordered_scope_state = {{\n\t\tlimit = {{ cwp_econ_pol_badly_served_{svc} = yes can_construct_building = {b} }}\n'
                 f'\t\torder_by = {{ value = state_population multiply = {{ value = 1 subtract = var:cwp_econ_{svc}_coverage }} }}\n'
                 f'\t\tmin = 0\n\t\tmax = 2\n\t\tcheck_range_bounds = no\n\t\tstart_building_construction = {b}\n\t}}\n'
                 f'\tset_variable = {{ name = cwp_econ_emergency_{svc}_cooldown years = {EMERGENCY_COOLDOWN} }}\n}}\n')
    # Universal Health Coverage
    o.append('\n# country: the reward of Universal Health Coverage (FP 40)\ncwp_econ_uhc_declare = {\n\tset_variable = cwp_econ_uhc_declared\n'
             f'\tadd_modifier = {{ name = cwp_econ_uhc years = {UHC_YEARS} }}\n\tevery_interest_group = {{\n\t\tlimit = {{\n{law_backed("healthcare", "root")}\t\t}}\n'
             f'\t\tadd_modifier = {{ name = cwp_econ_uhc_approval years = {UHC_YEARS} }}\n\t}}\n}}\n')
    return ''.join(o)

def on_actions():
    o = [HEAD, '\non_game_started = { on_actions = { cwp_econ_politics_on_game_started } }\n'
         'on_law_activated = { on_actions = { cwp_econ_politics_on_law_activated } }\n'
         'on_yearly_pulse_country = { on_actions = { cwp_econ_politics_on_yearly_country } }\n'
         'on_monthly_pulse_country = { on_actions = { cwp_econ_politics_on_monthly_country } }\n'
         'on_state_owner_change = { on_actions = { cwp_econ_politics_on_state_owner_change } }\n'
         '\n# Q14 (review 2026-11-29): root = the state; its Spending Ceilings at least the new owner\'s law minimums\n'
         'cwp_econ_politics_on_state_owner_change = {\n\ttrigger = { has_global_variable = cwp_econ_politics_ready has_building = building_urban_center }\n'
         '\teffect = { cwp_econ_repair_ceilings = yes }\n}\n'
         '\n# Q14 (user 2026-11-29): the AI\'s budget check of the Spending Ceiling\ncwp_econ_politics_on_monthly_country = {\n\teffect = { cwp_econ_ai_funding_budget = yes }\n}\n'
         '\ncwp_econ_politics_on_game_started = {\n\teffect = { set_global_variable = cwp_econ_politics_ready }\n}\n'
         '\n# root = the law, owner = the country; only after the start (history laws are set before the Urban Centers run)\n'
         'cwp_econ_politics_on_law_activated = {\n\ttrigger = { has_global_variable = cwp_econ_politics_ready }\n\teffect = {\n']
    for i, svc in enumerate(SVC):
        conds = ''.join(f'\t\t\t\t\ttype = law_type:{l}\n' for l in SVC_LAWS[svc])
        o.append(f'\t\t{"if" if i == 0 else "else_if"} = {{\n\t\t\tlimit = {{\n\t\t\t\tOR = {{\n{conds}\t\t\t\t}}\n\t\t\t}}\n'
                 f'\t\t\towner ?= {{ cwp_econ_pol_law_changed = {{ SVC = {svc} }} }}\n\t\t}}\n')
    o.append('\t}\n}\n\ncwp_econ_politics_on_yearly_country = {\n\teffect = {\n\t\tcwp_econ_politics_yearly = yes\n\t\tcwp_econ_ai_providers = yes\n\t}\n}\n')
    return ''.join(o)

def messages():
    o = [HEAD]
    for svc in SVC:
        o.append(f'\ncwp_econ_funding_reset_{svc} = {{\n\ttype = country\n\ttexture = "gfx/interface/icons/alert_icons/expensive_goods.dds"\n'
                 '\tnotification_type = toast\n\tcolor = neutral\n}\n')
    return ''.join(o)

def decisions():
    o = [HEAD]
    for svc in ('healthcare', 'education'):
        o.append(f'\ncwp_econ_emergency_{svc}_decision = {{\n\tis_shown = {{\n\t\tcwp_econ_pol_gov_builds_{svc} = yes\n\t}}\n'
                 f'\tpossible = {{\n\t\tNOT = {{ has_variable = cwp_econ_emergency_{svc}_cooldown }}\n\t\tin_default = no\n'
                 f'\t\tcustom_tooltip = {{\n\t\t\ttext = cwp_econ_emergency_{svc}_need_tt\n'
                 f'\t\t\tany_scope_state = {{ count >= {dict((n, v) for n, v, c in PARAMS)["emergency_min_states"]} cwp_econ_pol_badly_served_{svc} = yes }}\t# = {P("emergency_min_states")} (count takes a number)\n\t\t}}\n\t}}\n'
                 f'\twhen_taken = {{\n\t\tcustom_tooltip = {{ text = cwp_econ_emergency_{svc}_effect_tt cwp_econ_emergency_{svc} = yes }}\n\t}}\n'
                 '\tai_chance = {\n\t\tvalue = 5\n\t\tif = { limit = { has_strategy = ai_strategy_placate_population } add = 20 }\n\t}\n}\n')
    return ''.join(o)

def sguis():
    o = [HEAD]
    for svc in SVC:
        o.append(f'\ncwp_econ_apply_{svc}_sgui = {{\n\tscope = state\n\tis_shown = {{\n\t\towner ?= {{ is_ai = no }}\n\t\thas_building = building_urban_center\n\t}}\n'
                 f'\tis_valid = {{\n\t\thas_building = building_urban_center\n\t}}\n\teffect = {{ cwp_econ_apply_{svc}_to_all = yes }}\n}}\n')
    return ''.join(o)

def buttons():
    return HEAD + f'''
cwp_econ_uhc_declare_button = {{
	name = "cwp_econ_uhc_declare_button"
	desc = "cwp_econ_uhc_declare_button_desc"
	visible = {{ NOT = {{ has_variable = cwp_econ_uhc_declared }} }}
	possible = {{
		custom_tooltip = {{
			text = cwp_econ_uhc_law_tt
			OR = {{
				has_law_or_variant = law_type:law_public_health_insurance
				has_law_or_variant = law_type:law_mixed_healthcare
			}}
		}}
		custom_tooltip = {{
			text = cwp_econ_uhc_served_tt
			has_variable = cwp_econ_pol_healthcare_served_share
			var:cwp_econ_pol_healthcare_served_share >= {P("uhc_served_share")}
		}}
		custom_tooltip = {{
			text = cwp_econ_uhc_food_tt
			NOT = {{ any_scope_state = {{ OR = {{ has_modifier = cwp_agri_food_crisis has_modifier = cwp_agri_food_famine }} }} }}
		}}
	}}
	effect = {{ cwp_econ_uhc_declare = yes }}
	ai_chance = {{ value = 50 }}
}}
'''

def journal():
    return HEAD + '''
# FP 40 'healthcare for all': a mission confirmed by a button (je-design-patterns pattern 3). The player gets there through
# the health law, the funding steps and hospitals; the yearly pass (cwp_econ_politics_yearly) stores the served share.
je_cwp_econ_universal_health_coverage = {
	icon = "gfx/interface/icons/event_icons/event_portrait.dds"
	group = je_group_internal_affairs
	activation_description = { always = yes }

	is_shown_when_inactive = {
		OR = {
			has_law_or_variant = law_type:law_charitable_health_system
			has_law_or_variant = law_type:law_public_health_insurance
			has_law_or_variant = law_type:law_mixed_healthcare
		}
	}
	possible = { always = yes }

	scripted_button = cwp_econ_uhc_declare_button

	status_desc = {
		first_valid = {
			triggered_desc = { desc = je_cwp_econ_universal_health_coverage_status_law trigger = { NOR = { has_law_or_variant = law_type:law_public_health_insurance has_law_or_variant = law_type:law_mixed_healthcare } } }
			desc = je_cwp_econ_universal_health_coverage_status
		}
	}

	outcome = {
		header = je_standard_completion_header
		effect_header = je_standard_on_completion_header
		conclusion_desc = je_cwp_econ_universal_health_coverage_complete_desc
		color = "gold_positive"
		trigger = { custom_tooltip = { text = je_cwp_econ_universal_health_coverage_complete_tt has_variable = cwp_econ_uhc_declared } }
	}
	outcome = {	# quiet: the entry comes back when a health law that funds provision does
		flags = { hidden invalid_outcome }
		conclusion_desc = je_cwp_econ_universal_health_coverage_dropped_desc
		trigger = {
			custom_tooltip = {
				text = je_cwp_econ_universal_health_coverage_dropped_tt
				OR = {
					has_law_or_variant = law_type:law_no_health_system
					has_law_or_variant = law_type:law_private_health_insurance
				}
			}
		}
	}

	transferable = no
	can_revolution_inherit = yes
	weight = 100
}
'''

def alert_types():
    o = [HEAD, '\n# The valid blocks read stored variables, modifiers and the nine-branch step values; the megaproject check runs only\n# for countries with a megaproject journal entry.\n']
    short = ''.join(f'\t\t\tcwp_econ_pol_short_{svc} = yes\n' for svc in SVC)
    o.append(f'''
cwp_econ_low_coverage_alert = {{
	script_context = player_state
	texture = "gfx/interface/icons/alert_icons/goods_shortage.dds"
	valid = {{
		is_incorporated = yes
		state_population >= {P("alert_min_pop")}
		OR = {{
{short}		}}
	}}
	open_panel = states_panel
	type = important_action
	color = red
	alert_group = cwp_econ_low_coverage_states
}}

cwp_econ_funding_reset_alert = {{
	script_context = player_country
	texture = "gfx/interface/icons/alert_icons/expensive_goods.dds"
	valid = {{
		OR = {{
			has_variable = cwp_econ_funding_reset_healthcare
			has_variable = cwp_econ_funding_reset_education
			has_variable = cwp_econ_funding_reset_public_security
		}}
	}}
	open_panel = politics|default
	type = alert
	color = yellow
}}

cwp_agri_food_stress_alert = {{
	script_context = player_state
	texture = "gfx/interface/icons/alert_icons/starving.dds"
	valid = {{
		OR = {{
			has_modifier = cwp_agri_food_stress
			has_modifier = cwp_agri_food_crisis
			has_modifier = cwp_agri_food_famine
		}}
	}}
	open_panel = states_panel
	type = important_action
	color = red
	alert_group = cwp_agri_food_stress_states
}}

cwp_agri_land_warning_alert = {{
	script_context = player_state
	texture = "gfx/interface/icons/alert_icons/secession_growing.dds"
	valid = {{
		state_region = {{
			OR = {{
				has_variable = cwp_agri_warn_soil
				has_variable = cwp_agri_warn_salinity
				has_variable = cwp_agri_warn_sprawl
				has_variable = cwp_agri_warn_war
			}}
		}}
	}}
	open_panel = states_panel
	type = important_action
	color = yellow
	alert_group = cwp_agri_land_warning_states
}}

cwp_agri_mega_stage_ready_alert = {{
	script_context = player_country
	texture = "gfx/interface/icons/alert_icons/formable_possible.dds"
	valid = {{
		cwp_econ_pol_mega_stage_ready = yes
	}}
	open_panel = journal
	type = alert
	color = green
}}
''')
    return ''.join(o)

ALERT_GROUPS = HEAD + '\ncwp_econ_low_coverage_states = {}\ncwp_agri_food_stress_states = {}\ncwp_agri_land_warning_states = {}\n'

DEBUG = HEAD + '''namespace = cwp_econ_politics_debug

# Console: event cwp_econ_politics_debug.1 while playing a country (Launches 22): the yearly politics pass for every
# country now (CWP_P10_FUND lines in debug.log; underfunding modifiers applied as on 1 January)
cwp_econ_politics_debug.1 = {
	type = country_event
	hidden = yes
	orphan = yes
	immediate = {
		every_country = {
			cwp_econ_politics_yearly = yes
		}
	}
}
'''

def loc():
    NL = '\\n'
    L = {}
    for svc in SVC:
        n, low = SVC_NAME[svc], SVC_LOWER[svc]
        L[f'cwp_econ_underfunded_{svc}'] = f'Underfunded {n}'
        L[f'cwp_econ_underfunded_{svc}_desc'] = (f'This group backs our {low} law, but many of our people live in states where funding times coverage of {low} is below three quarters of what that law promises.')
        L[f'notification_cwp_econ_funding_reset_{svc}_name'] = f'{n} Funding Changed by Law'
        L[f'notification_cwp_econ_funding_reset_{svc}_desc'] = (f'The new law sets a different range for {low} funding. Urban Centers outside it now fund the nearest step the law allows.')
        L[f'cwp_econ_apply_{svc}_button_tt'] = (f'#header Apply to All States#!{NL}Fund {low} in every one of our states at this state\'s step: '
                                                 f'#v [State.MakeScope.ScriptValue(\'cwp_econ_{svc}_step\')|%0]#!.')
    L['CWP_ECON_UI_FUNDING'] = 'Apply to all states'
    L['CWP_ECON_UI_FUNDING_TT'] = (f'#header Apply to All States#!{NL}Each button sets that service\'s funding in every one of our states to the step this state has. '
                                   'Funding stays within what the law allows.')
    L['CWP_ECON_UI_STAGE'] = "#v Economic Stage#!\\n[State.GetCustom('cwp_econ_ui_stage_name')]"
    shares = NL.join(f'• {s.capitalize()}: #v [State.MakeScope.ScriptValue(\'cwp_econ_ui_share_{s}\')|%0]#!' for s in SHARES)
    L['CWP_ECON_UI_STAGE_TT'] = (f'#header Economic Stage: [State.GetCustom(\'cwp_econ_ui_stage_name\')]#!{NL}{NL}#title Where the country works#!{NL}{shares}{NL}{NL}'
                                 '#lore Shares of the employed workforce, counted on 1 January. The stage follows from them; see the country\'s Economic Stage modifier for its rule.#!')
    L['cwp_econ_ui_stage_none'] = 'Not yet counted'
    L['alert_cwp_econ_low_coverage_alert_name'] = 'Public services short in [SCOPE.GetRootScope.GetState.GetName]'
    L['alert_cwp_econ_low_coverage_alert_desc'] = ('Our Urban Centers in [SCOPE.GetRootScope.GetState.GetName] fund hospitals, schools or police, '
                                                   'but local providers supply less than three quarters of what they order.')
    L['alert_cwp_econ_low_coverage_alert_hint'] = 'Build hospitals, schools or police stations in the state, or check that they are staffed. The state overview shows coverage per service.'
    L['alert_cwp_econ_low_coverage_alert_action'] = 'State Panel for [SCOPE.GetRootScope.GetState.GetName]'
    L['cwp_econ_low_coverage_alert_setting_name'] = 'Public Services Short'
    L['ag_cwp_econ_low_coverage_states_name'] = 'Public Services Short'
    L['ag_cwp_econ_low_coverage_states_desc'] = 'Some of our states have too few hospitals, schools or police stations for what their Urban Centers fund.'
    L['ag_cwp_econ_low_coverage_states_tooltip'] = '#header $ag_cwp_econ_low_coverage_states_name$#!\\n$TOOLTIP_DELIMITER$\\n$ag_cwp_econ_low_coverage_states_desc$\\n\\n$ALERT_GROUP_TOOLTIP_FOOTER$'
    L['alert_cwp_econ_funding_reset_alert_name'] = 'Funding changed by law'
    L['alert_cwp_econ_funding_reset_alert_desc'] = 'A new health, education or policing law changed the funding our Urban Centers may give. Steps outside its range moved to the nearest allowed one.'
    L['alert_cwp_econ_funding_reset_alert_hint'] = 'Check the funding production methods of our Urban Centers; Apply to all states in a state\'s overview sets one step everywhere.'
    L['alert_cwp_econ_funding_reset_alert_action'] = 'Politics'
    L['cwp_econ_funding_reset_alert_setting_name'] = 'Funding Changed by Law'
    L['alert_cwp_agri_food_stress_alert_name'] = '[SCOPE.GetRootScope.GetState.GetName] short of food'
    L['alert_cwp_agri_food_stress_alert_desc'] = 'Food in [SCOPE.GetRootScope.GetState.GetName] is at Food Stress or worse: prices are high for its poorer people, or the harvest failed.'
    L['alert_cwp_agri_food_stress_alert_hint'] = 'The Food Security item in the state overview names the cause. Release grain from the Strategic Grain Reserve, lower food prices, or raise farm output.'
    L['alert_cwp_agri_food_stress_alert_action'] = 'State Panel for [SCOPE.GetRootScope.GetState.GetName]'
    L['cwp_agri_food_stress_alert_setting_name'] = 'Food Stress'
    L['ag_cwp_agri_food_stress_states_name'] = 'Food Stress'
    L['ag_cwp_agri_food_stress_states_desc'] = 'Some of our states are at Food Stress, Food Crisis or Famine.'
    L['ag_cwp_agri_food_stress_states_tooltip'] = '#header $ag_cwp_agri_food_stress_states_name$#!\\n$TOOLTIP_DELIMITER$\\n$ag_cwp_agri_food_stress_states_desc$\\n\\n$ALERT_GROUP_TOOLTIP_FOOTER$'
    L['alert_cwp_agri_land_warning_alert_name'] = 'Farmland at risk in [SCOPE.GetRootScope.GetState.GetName]'
    L['alert_cwp_agri_land_warning_alert_desc'] = 'Exhausted soil, salt, spreading cities or war will take farmland out of use in [SCOPE.GetRootScope.GetState.GetName] unless the cause ends.'
    L['alert_cwp_agri_land_warning_alert_hint'] = 'The Land and Soil item in the state overview shows each warning and the years left.'
    L['alert_cwp_agri_land_warning_alert_action'] = 'State Panel for [SCOPE.GetRootScope.GetState.GetName]'
    L['cwp_agri_land_warning_alert_setting_name'] = 'Farmland at Risk'
    L['ag_cwp_agri_land_warning_states_name'] = 'Farmland at Risk'
    L['ag_cwp_agri_land_warning_states_desc'] = 'Some of our states will lose farmland in a few years unless the cause ends.'
    L['ag_cwp_agri_land_warning_states_tooltip'] = '#header $ag_cwp_agri_land_warning_states_name$#!\\n$TOOLTIP_DELIMITER$\\n$ag_cwp_agri_land_warning_states_desc$\\n\\n$ALERT_GROUP_TOOLTIP_FOOTER$'
    L['alert_cwp_agri_mega_stage_ready_alert_name'] = 'A megaproject stage can begin'
    L['alert_cwp_agri_mega_stage_ready_alert_desc'] = 'One of our megaprojects has finished a stage or waits to start, and we can pay for the next.'
    L['alert_cwp_agri_mega_stage_ready_alert_hint'] = 'Open its journal entry to commit the next stage.'
    L['alert_cwp_agri_mega_stage_ready_alert_action'] = 'Journal'
    L['cwp_agri_mega_stage_ready_alert_setting_name'] = 'Megaproject Stage Ready'
    for svc, title in (('healthcare', 'Emergency Hospital Programme'), ('education', 'Emergency School Building Programme')):
        L[f'cwp_econ_emergency_{svc}_decision'] = title
        L[f'cwp_econ_emergency_{svc}_decision_desc'] = (f'Too many of our people live where {PROVIDER_NAME[svc]} are too few. The government can start building at once in the worst-served states.')
        L[f'cwp_econ_emergency_{svc}_need_tt'] = f'At least three of our states have {SVC_LOWER[svc]} coverage below 60%'
        L[f'cwp_econ_emergency_{svc}_effect_tt'] = (f'Government construction of a {PROVIDER[svc].replace("_", " ")} begins in each of the three states with the most people short of {SVC_LOWER[svc]}. '
                                                     f'The programme can be repeated after {EMERGENCY_COOLDOWN} years.')
    L['cwp_econ_uhc'] = 'Universal Health Coverage'
    L['cwp_econ_uhc_desc'] = 'Health care is within reach of nearly everyone, whatever they can pay.'
    L['cwp_econ_uhc_approval'] = 'Universal Health Coverage'
    L['cwp_econ_uhc_approval_desc'] = 'This group backed the health law that now covers nearly everyone.'
    L['cwp_econ_uhc_declare_button'] = 'Declare Universal Health Coverage'
    L['cwp_econ_uhc_declare_button_desc'] = 'Proclaim that health care now reaches nearly all of our people.'
    L['cwp_econ_uhc_law_tt'] = 'Public Health Insurance or Mixed Healthcare is in force'
    L['cwp_econ_uhc_served_tt'] = ('At least 75% of our people live in states where healthcare funding times coverage is nine tenths of what the law promises '
                                   '(counted on 1 January)')
    L['cwp_econ_uhc_food_tt'] = 'No state is in Food Crisis or Famine'
    L['je_cwp_econ_universal_health_coverage'] = 'Universal Health Coverage'
    L['je_cwp_econ_universal_health_coverage_reason'] = ('Our health law promises care to all, but hospitals and doctors reach only part of the country. '
                                                         'Universal health coverage means that nearly everyone can get the care they need without being ruined by its cost.')
    L['je_cwp_econ_universal_health_coverage_status'] = 'Fund healthcare to what the law promises and build hospitals where coverage is short. Once three quarters of the people are served, we can declare it.'
    L['je_cwp_econ_universal_health_coverage_status_law'] = 'Only Public Health Insurance or Mixed Healthcare can cover everyone.'
    L['je_cwp_econ_universal_health_coverage_complete_tt'] = 'We have declared Universal Health Coverage'
    L['je_cwp_econ_universal_health_coverage_complete_desc'] = 'Health care now reaches nearly all of our people.'
    L['je_cwp_econ_universal_health_coverage_dropped_tt'] = 'Our health law no longer funds public provision'
    L['je_cwp_econ_universal_health_coverage_dropped_desc'] = 'With public provision gone, health care for all is off the table.'
    o = ['﻿l_english:\n # Generated by %s: edit the generator, not this file.\n' % TOOL]
    for k, v in L.items():
        o.append(f' {k}: "{v}"\n')
    return ''.join(o)

def custom_loc():
    o = [HEAD, '\n# state: the owner\'s Economic Stage (modifier names from gen_econ_yearly.py)\ncwp_econ_ui_stage_name = {\n\ttype = state\n\trandom_valid = no\n']
    for st in STAGES:
        o.append(f'\ttext = {{\n\t\ttrigger = {{ owner ?= {{ has_modifier = cwp_econ_stage_{st} }} }}\n\t\tlocalization_key = cwp_econ_stage_{st}\n\t}}\n')
    o.append('\ttext = {\n\t\ttrigger = { always = yes }\n\t\tlocalization_key = cwp_econ_ui_stage_none\n\t}\n}\n')
    return ''.join(o)

def write(mod, rel, text):
    p = os.path.join(mod, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8', newline='\n').write(text)
    print('written', rel)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--mod', required=True); ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    patch_shared(a.mod, a.dry)
    if a.dry: return
    files = {
        'common/script_values/cwp_econ_politics_values.txt': values(),
        'common/static_modifiers/cwp_econ_politics_modifiers.txt': modifiers(),
        'common/scripted_triggers/cwp_econ_politics_triggers.txt': triggers(),
        'common/scripted_effects/cwp_econ_politics_effects.txt': effects(),
        'common/on_actions/cwp_econ_politics_on_actions.txt': on_actions(),
        'common/messages/cwp_econ_politics_messages.txt': messages(),
        'common/decisions/cwp_econ_politics_decisions.txt': decisions(),
        'common/scripted_guis/cwp_econ_funding_sguis.txt': sguis(),
        'common/scripted_buttons/cwp_econ_politics_buttons.txt': buttons(),
        'common/journal_entries/cwp_econ_journal_entries.txt': journal(),
        'common/alert_types/cwp_econ_alert_types.txt': alert_types(),
        'common/alert_groups/cwp_econ_alert_groups.txt': ALERT_GROUPS,
        'common/customizable_localization/cwp_econ_politics_custom_loc.txt': custom_loc(),
        'events/cwp_econ_politics_debug_events.txt': DEBUG,
        'localization/english/cwp/economy/cwp_econ_politics_l_english.yml': loc(),
    }
    for rel, text in files.items(): write(a.mod, rel, text)

if __name__ == '__main__':
    main()
