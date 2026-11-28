"""Phase 1 (mining): generate the mine buildings, production method groups, production methods, mining
building groups and their text from one data table (build spec 5.2-5.4, FP 20).

Rerunnable. Reads the pristine mine files from git (--pristine, default HEAD at first run; pass the commit
recorded in PROGRESS.md) so coal, rare earth and uranium extraction methods and the shared transport
methods are copied verbatim, and reads the 1946 model (gdp-calibration/model.json, built from the pristine
history) to size each group's output so world supply is about 1.05 x demand at start (FP 22.4).

Usage: python gen_mines.py --mod <mod root> --pristine <commit> [--dry]
Writes (unless --dry):
  common/buildings/03_mines.txt, common/production_method_groups/03_mines.txt,
  common/production_methods/03_mines.txt, the mining child groups in common/building_groups/00_building_groups.txt,
  localization/english/cwp/buildings/cwp_buildings_mines_l_english.yml,
  localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml
"""
import argparse, json, os, re, subprocess, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
BOM = '﻿'
PMI = 'gfx/interface/icons/production_method_icons/'

# ---------------------------------------------------------------- data
# extraction tiers: (suffix, technology, output index, (laborers, machinists, engineers) share, inputs)
TIERS = [
    ('artisanal_mining', None, 1.0, (1.0, 0.0, 0.0), {'tools': 5}, PMI + 'resources/picks_and_shovels.dds', 'Artisanal Mining'),
    ('mechanized_mining', 'industrial_shaft_mining', 2.0, (0.8, 0.2, 0.0), {'tools': 5, 'explosives': 5}, PMI + 'resources/mechanized_resource_extraction.dds', 'Mechanized Shaft and Pit Mining'),
    ('open_pit_mining', 'bucket_wheel_excavators', 3.0, (0.6, 1/3, 1/15), {'tools': 5, 'explosives': 5, 'engines': 5}, PMI + 'resources/heavy_equipment_extraction.dds', 'Open Pit Mining'),
    ('block_caving', 'tunnel_boring', 5.3, (0.467, 0.433, 0.1), {'tools': 5, 'explosives': 5, 'engines': 5, 'electricity': 5}, PMI + 'resources/diesel_pump.dds', 'Block Caving and Tunnel Boring'),
    # automated mining also needs digital_services (spec 5.4; added in phase 5 when the good exists)
    ('automated_mining', 'programmable_industrial_robots', 12.0, (0.13, 0.43, 0.17), {'tools': 5, 'explosives': 5, 'engines': 5, 'electricity': 10, 'computers': 5, 'digital_services': 2}, PMI + 'assembly_lines.dds', 'Automated Mining'),
]
# ore processing: share of the group's processing base added as output; inputs; jobs added; pollution
PROC = {
    'gravity': dict(tech='industrial_metallurgy', share=0.6, inputs={'electricity': 2}, jobs={'machinists': 200}, poll=5,
                    tex=PMI + 'centrifugal_machine.dds', name='Crushing and Gravity Concentration'),
    'advanced': dict(tech='computerized_heavy_industrial_processes', share=1.5, inputs={'chemicals': 5, 'electricity': 10, 'computers': 2},
                     jobs={'engineers': 400}, poll=5, tex=PMI + 'electric_arc_process.dds', name='Advanced Separation and Tailings Reprocessing'),
}
GROUP_STEP = {  # FP 20.3
    'ferroalloy': ('pelletising', 'oxygen_steelmaking_process', 'Pelletising', PMI + 'bessemer_process.dds', 10),
    'nonferrous': ('flotation_sxew', 'inorganic_synthesis', 'Flotation and Solvent Extraction', PMI + 'vaccum_evaporation.dds', 10),
    'precious_metals': ('heap_leaching', 'advanced_chemical_synthesis', 'Cyanide Heap Leaching', PMI + 'gold_mining.dds', 30),
    'industrial_minerals': ('beneficiation', 'intensive_fertilizer', 'Beneficiation and Solution Mining', PMI + 'ammonia_soda_process.dds', 10),
    'coal': ('coal_washing', 'mechanical_process_control', 'Coal Washing', PMI + 'pumps.dds', 5),
}
GROUP_STEP_SHARE, GROUP_STEP_INPUTS, GROUP_STEP_JOBS = 1.0, {'chemicals': 5, 'electricity': 5}, {'engineers': 300}

# groups: key, building, old buildings merged in, total jobs per level at tiers 1-4, goods, processing base
NEW = [
    dict(g='ferroalloy', name='Ferro-Alloy', good='ferroalloys', old=['iron'], jobs=4500, icon='iron_mine'),
    dict(g='nonferrous', name='Non-Ferrous Metals', good='nonferrous_metals', old=['copper', 'lead', 'bauxite'], jobs=3000, icon='copper_mine'),
    dict(g='precious_metals', name='Precious Metals', good='precious_metals', old=['gold'], jobs=6000, icon='gold_mine'),
    dict(g='industrial_minerals', name='Industrial Minerals', good='industrial_minerals', old=['sulfur'], jobs=3500, icon='sulfur_mine'),
]
KEPT = [  # extraction PMs copied verbatim; ore processing base = output that keeps 1946 supply (coal) or tier-1 output
    dict(g='coal', name='Coal', good='coal', proc_base=17, discoverable=False),
    dict(g='rare_earth_elements', name='Rare Earth Elements', good='rare_earth_elements', proc_base=None, discoverable=True),
    dict(g='uranium', name='Uranium', good='uranium', proc_base=None, discoverable=True),
]
COST = {}   # filled by load_costs(): the mod's goods costs, then the new and changed goods below
NEW_COSTS = {'ferroalloys': 40, 'nonferrous_metals': 45, 'precious_metals': 120, 'industrial_minerals': 40,
             'rare_earth_elements': 60}   # spec 5.1

def load_costs(mod):
    t = open(os.path.join(mod, 'common/goods/00_goods.txt'), encoding='utf-8-sig').read()
    for m in re.finditer(r'^(\w+) = \{(.*?)^\}', t, re.M | re.S):
        c = re.search(r'\bcost = ([\d.]+)', m.group(2))
        if c: COST[m.group(1)] = float(c.group(1))
    COST.update(NEW_COSTS)
OLD_COST = {'iron': 40, 'copper': 40, 'lead': 40, 'bauxite': 40, 'sulfur': 50, 'gold': 100}
PRECIOUS_PER_GOLD = 100 / 120   # equal value: gold 100, precious_metals 120
MIN_LABORERS = 700              # largest laborer cut by a transport PM is 600
TARGET = 1.05                   # world supply / demand at start (FP 22.4)

ENV = [  # shared Environment and Safety PMG (FP 20.6); disallowed by labour-rights laws [default]
    ('pm_mine_unregulated', None, {}, {}, 15, 0.0005, ['law_regulatory_bodies', 'law_worker_protections'], PMI + 'exploitative_practices.dds', 'Unregulated'),
    # Basic Safety stays allowed under every law: in 1946 no country has the technologies of the higher steps (review finding 2)
    ('pm_mine_basic_safety', None, {'tools': 2, 'cement': 1}, {'clerks': 50}, 10, 0, [], PMI + 'first_aid.dds', 'Basic Safety'),
    ('pm_mine_tailings_management', 'clean_air_measures', {'cement': 3, 'chemicals': 2}, {'clerks': 50}, 5, 0, [], PMI + 'standard_fences.dds', 'Tailings Management'),
    ('pm_mine_full_reclamation', 'urban_ecology', {'cement': 5, 'chemicals': 3}, {'clerks': 50, 'engineers': 100}, 1, 0, [], PMI + 'soil_enriching_farming.dds', 'Full Reclamation'),
]
EXPLO = [  # shared Exploration PMG (FP 20.4)
    ('pm_no_exploration', {}, {}, PMI + 'no_specialists.dds', 'No Exploration'),
    ('pm_exploration_programme', {'professional_services': 2}, {'engineers': 100}, PMI + 'precision_tools.dds', 'Exploration Programme'),
    ('pm_intensive_exploration', {'professional_services': 5, 'engines': 2}, {'engineers': 200}, PMI + 'lathes.dds', 'Intensive Exploration'),
]
# mapping of 1946 history PMs (used by conv_mines.py too)
OLD_EXTRACTION = {'manual_resource_extraction': 'artisanal_mining', 'mechanized_extraction': 'mechanized_mining',
                  'bucket_wheel_excavators': 'open_pit_mining', 'borehole_tunneling': 'block_caving',
                  'deep_vein_mining': 'automated_mining'}
OLD_PROCESS = {'conventional_blasting': 'gravity', 'bulk_explosives': 'gravity', 'safe_mining_explosives': 'advanced',
               'computer_aided_mine_planning': 'advanced'}

# ---------------------------------------------------------------- helpers
def git_show(mod, commit, path):
    return subprocess.run(['git', '-C', mod, 'show', f'{commit}:{path}'], capture_output=True, check=True).stdout.decode('utf-8-sig')

def top_blocks(text):
    """{key: full block text} for top-level 'key = {' blocks, in order"""
    out = {}
    for m in re.finditer(r'^(\w+) = \{', text, re.M):
        i, depth = m.end() - 1, 0
        while True:
            c = text[i]
            if c == '#':
                i = text.index('\n', i); continue
            if c == '{': depth += 1
            elif c == '}':
                depth -= 1
                if depth == 0: break
            i += 1
        out[m.group(1)] = text[m.start():i + 1]
    return out

def fmt(x):
    x = round(x, 1)
    return str(int(x)) if x == int(x) else str(x)

def balance(inputs, outputs, jobs):
    iv = sum(a * COST[g] for g, a in inputs.items()); ov = sum(a * COST[g] for g, a in outputs.items())
    ins = ' + '.join(f'{g} {fmt(a)}x{fmt(COST[g])}' for g, a in inputs.items())
    outs = ' + '.join(f'{g} {fmt(a)}x{fmt(COST[g])}' for g, a in outputs.items())
    if 'gold' in outputs and 'precious_metals' in outputs:   # the Output PMG keeps only one of them (equal value)
        ov = outputs['gold'] * COST['gold']; outs = outs.replace(' + ', ' or ')
    s = f'# balance: inputs {fmt(iv)}' + (f' ({ins})' if ins else '') + f'; outputs {fmt(ov)}' + (f' ({outs})' if outs else '')
    if jobs and sum(jobs.values()) > 0:
        s += f'; weekly productivity {(ov - iv) / sum(jobs.values()):.3f}'
    return s

def pm_block(key, tex, tech=None, inputs=None, outputs=None, jobs=None, poll=0, mortality=0, unscaled=None,
             disallow=None, unlock_pms=None, comment=None):
    inputs, outputs, jobs = inputs or {}, outputs or {}, jobs or {}
    inputs = {g: round(a, 1) for g, a in inputs.items()}; outputs = {g: round(a, 1) for g, a in outputs.items()}
    L = [f'{key} = {{', f'\ttexture = "{tex}"']
    if comment: L.insert(0, f'# {comment}')
    if tech: L += ['\tunlocking_technologies = {', f'\t\t{tech}', '\t}']
    if unlock_pms: L += ['\tunlocking_production_methods = {'] + [f'\t\t{p}' for p in unlock_pms] + ['\t}']
    if disallow: L += ['\tdisallowing_laws = {'] + [f'\t\t{l}' for l in disallow] + ['\t}']
    if poll or mortality:
        L += ['\tstate_modifiers = {', '\t\tworkforce_scaled = {']
        if poll: L.append(f'\t\t\tstate_pollution_generation_add = {fmt(poll)}')
        if mortality: L.append(f'\t\t\tstate_mortality_mult = {mortality}')
        L += ['\t\t}', '\t}']
    if inputs or outputs or jobs or unscaled:
        L.append('\tbuilding_modifiers = {')
        if inputs or outputs:
            L.append('\t\tworkforce_scaled = {')
            L += [f'\t\t\tgoods_input_{g}_add = {fmt(a)}' for g, a in inputs.items()]
            L += [f'\t\t\tgoods_output_{g}_add = {fmt(a)}' for g, a in outputs.items()]
            L.append('\t\t\t' + balance(inputs, outputs, jobs))
            L.append('\t\t}')
        if jobs:
            L.append('\t\tlevel_scaled = {')
            L += [f'\t\t\tbuilding_employment_{p}_add = {int(round(n))}' for p, n in jobs.items() if round(n)]
            L.append('\t\t}')
        if unscaled:
            L.append('\t\tunscaled = {')
            L += [f'\t\t\t{k} = {v}' for k, v in unscaled.items()]
            L.append('\t\t}')
        L.append('\t}')
    L.append('}')
    return '\n'.join(L)

def pmg_block(key, pms, tex='gfx/interface/icons/generic_icons/mixed_icon_base.dds', ai=None):
    L = [f'{key} = {{', f'\ttexture = "{tex}"']
    if ai: L.append(f'\tai_selection = {ai}')
    L += ['\tproduction_methods = {'] + [f'\t\t{p}' for p in pms] + ['\t}', '}']
    return '\n'.join(L)

# ---------------------------------------------------------------- sizing
def size_groups(model_path):
    """B (tier-1 output per level) per new group so 1946 supply = TARGET x converted demand"""
    m = json.load(open(model_path, encoding='utf-8'))
    demand = Counter()
    for b, d in m['per_building'].items():
        for g, a in d['inp'].items():
            if g in OLD_COST: demand[g] += a
    idx = {t[0]: t[2] for t in TIERS}
    report, B = [], {}
    for n in NEW:
        dem_new = sum(demand[o] * OLD_COST[o] for o in n['old']) / COST[n['good']] if n['g'] != 'precious_metals' else None
        units = 0.0
        for r in m['rows']:
            old = r['b'].removeprefix('building_').removesuffix('_mine')
            if old not in n['old']: continue
            ex = next((v for k, v in OLD_EXTRACTION.items() if r['pms'][0].startswith('pm_' + k)), 'artisanal_mining')
            pr = next((v for k, v in OLD_PROCESS.items() if len(r['pms']) > 1 and r['pms'][1].startswith('pm_' + k)), None)
            units += r['lv'] * (idx[ex] + (PROC[pr]['share'] if pr else 0))
        if n['g'] == 'precious_metals':   # keep 1946 mint income: gold output equal to today's
            gold = sum(d['out'].get('gold', 0) for d in m['per_building'].values())
            B[n['g']] = gold / units
            report.append(f"{n['g']:20} gold supply today {gold:9.0f}; output units {units:7.1f} -> {B[n['g']]:.2f} gold per tier-1 level")
        else:
            B[n['g']] = TARGET * dem_new / units
            report.append(f"{n['g']:20} 1946 demand {dem_new:9.0f} (new units); output units {units:7.1f} -> B {B[n['g']]:.2f}; supply {B[n['g']]*units:9.0f}")
    return B, report

# ---------------------------------------------------------------- build
def build(mod, pristine, model_path):
    load_costs(mod)
    B, report = size_groups(model_path)
    old_pm = top_blocks(git_show(mod, pristine, 'common/production_methods/03_mines.txt'))
    old_bld = top_blocks(git_show(mod, pristine, 'common/buildings/03_mines.txt'))
    old_pmg = top_blocks(git_show(mod, pristine, 'common/production_method_groups/03_mines.txt'))
    pm_txt, pmg_txt, bld_txt, loc_pm, loc_pmg = [], [], [], {}, {}

    def ore_processing(g, base, step):
        keys = ['pm_direct_shipping_ore', f'pm_gravity_concentration_{g}']
        out = [pm_block(f'pm_gravity_concentration_{g}', PROC['gravity']['tex'], PROC['gravity']['tech'],
                        PROC['gravity']['inputs'], base('gravity'), PROC['gravity']['jobs'], PROC['gravity']['poll'])]
        loc_pm[f'pm_gravity_concentration_{g}'] = PROC['gravity']['name']
        if step:
            sk, tech, nm, tex, poll = step
            keys.append(f'pm_{sk}')
            out.append(pm_block(f'pm_{sk}', tex, tech, GROUP_STEP_INPUTS, base('step'), GROUP_STEP_JOBS, poll))
            loc_pm[f'pm_{sk}'] = nm
        keys.append(f'pm_advanced_separation_{g}')
        out.append(pm_block(f'pm_advanced_separation_{g}', PROC['advanced']['tex'], PROC['advanced']['tech'],
                            PROC['advanced']['inputs'], base('advanced'), PROC['advanced']['jobs'], PROC['advanced']['poll']))
        loc_pm[f'pm_advanced_separation_{g}'] = PROC['advanced']['name']
        return keys, out

    shares = {'gravity': PROC['gravity']['share'], 'step': GROUP_STEP_SHARE, 'advanced': PROC['advanced']['share']}

    # shared PMs
    pm_txt.append('############### Shared ###############\n### Ore processing\n' +
                  pm_block('pm_direct_shipping_ore', PMI + 'resources/no_explosives.dds'))
    loc_pm['pm_direct_shipping_ore'] = 'Direct-Shipping Ore'
    pm_txt.append('### Environment and safety (FP 20.6)')
    for key, tech, ins, jobs, poll, mort, dis, tex, nm in ENV:
        pm_txt.append(pm_block(key, tex, tech, ins, None, jobs, poll, mort, disallow=dis)); loc_pm[key] = nm
    pm_txt.append('### Exploration (FP 20.4)')
    for key, ins, jobs, tex, nm in EXPLO:
        pm_txt.append(pm_block(key, tex, None, ins, None, jobs)); loc_pm[key] = nm
    pm_txt.append('### Transportation (unchanged)')
    for k in ('pm_manual_transportation_mines', 'pm_hauling_trucks_mines', 'pm_bulk_rail_transportation_mines',
              'pm_intermodal_containers_mines', 'pm_double_stack_containers_mines'):
        pm_txt.append(old_pm[k])
    pmg_txt.append(pmg_block('pmg_mine_environment', [e[0] for e in ENV]))
    pmg_txt.append(pmg_block('pmg_mine_exploration', [e[0] for e in EXPLO]))
    loc_pmg.update(pmg_mine_environment='Environment and Safety', pmg_mine_exploration='Exploration')

    def building(g, bkey, group, icon, pmgs, extra=''):
        return '\n'.join([f'{bkey} = {{', f'\tbuilding_group = {group}', f'\ticon = "gfx/interface/icons/building_icons/{icon}.dds"',
                          '\tcity_type = mine', '\tlevels_per_mesh = 50', '\trequired_construction = construction_cost_medium',
                          '\tterrain_manipulator = mining', '\tunlocking_technologies = {', '\t\tindustrial_revolution', '\t}'] +
                         ([extra] if extra else []) +
                         ['\tproduction_method_groups = {'] + [f'\t\t{p}' for p in pmgs] + ['\t}', '\townership_type = self', '',
                          '\tbackground = "gfx/interface/icons/building_icons/backgrounds/building_panel_bg_light_industry.dds"', '}'])

    for n in NEW:
        g, good, b = n['g'], n['good'], B[n['g']]
        both = g == 'precious_metals'
        def outs(x):
            return {'gold': x, 'precious_metals': x * PRECIOUS_PER_GOLD} if both else {good: x}
        pm_txt.append(f'############### {n["name"]} Mine ###############\n##### Extraction')
        ext = []
        for suf, tech, idx, sh, ins, tex, nm in TIERS:
            key = f'pm_{suf}_{g}'
            jobs = dict(zip(('laborers', 'machinists', 'engineers'), (n['jobs'] * s for s in sh)))
            # transport PMs remove up to 600 laborers (double-stack containers): never let laborers go negative
            jobs['laborers'] = max(jobs['laborers'], MIN_LABORERS)
            pm_txt.append(pm_block(key, tex, tech, ins, outs(b * idx), jobs)); ext.append(key); loc_pm[key] = nm
        pm_txt.append('##### Ore processing')
        keys, out = ore_processing(g, lambda s: outs(b * shares[s]), GROUP_STEP[g])
        pm_txt += out
        pmgs = [f'pmg_base_{g}_mine', f'pmg_ore_processing_{g}_mine', 'pmg_mine_environment', 'pmg_mine_exploration']
        pmg_txt.append(pmg_block(f'pmg_base_{g}_mine', ext))
        pmg_txt.append(pmg_block(f'pmg_ore_processing_{g}_mine', keys))
        loc_pmg[f'pmg_base_{g}_mine'] = 'Extraction'; loc_pmg[f'pmg_ore_processing_{g}_mine'] = 'Ore Processing'
        if g == 'precious_metals':
            pm_txt.append('##### Output (FP 22.3): both goods are produced by extraction; each PM cancels the other [VERIFY V8b]')
            pm_txt.append(pm_block('pm_bullion_for_reserves', PMI + 'gold_mining.dds', unscaled={'goods_output_precious_metals_mult': -1}))
            pm_txt.append(pm_block('pm_refined_metals_for_market', PMI + 'trade_center.dds', unscaled={'goods_output_gold_mult': -1}))
            pmg_txt.append(pmg_block('pmg_precious_metals_output', ['pm_bullion_for_reserves', 'pm_refined_metals_for_market']))
            loc_pm.update(pm_bullion_for_reserves='Bullion for Reserves', pm_refined_metals_for_market='Refined Metals for Market')
            loc_pmg['pmg_precious_metals_output'] = 'Output'
            pmgs.append('pmg_precious_metals_output')
        if g == 'nonferrous':
            pm_txt.append('##### Precious metals recovery from anode slimes (FP 20.3)')
            pm_txt.append(pm_block('pm_no_precious_metals_recovery', PMI + 'no_specialists.dds'))
            pm_txt.append(pm_block('pm_anode_slime_recovery', PMI + 'vaccum_brine_electrolysis.dds', None, {'chemicals': 1},
                                   {'precious_metals': 2}, {'engineers': 100}, unlock_pms=['pm_advanced_separation_nonferrous']))
            pmg_txt.append(pmg_block('pmg_precious_metals_recovery', ['pm_no_precious_metals_recovery', 'pm_anode_slime_recovery']))
            loc_pm.update(pm_no_precious_metals_recovery='No Recovery', pm_anode_slime_recovery='Anode Slime Recovery')
            loc_pmg['pmg_precious_metals_recovery'] = 'Precious Metals Recovery'
            pmgs.append('pmg_precious_metals_recovery')
        pmgs.append(f'pmg_mine_transportation_{g}_mine')
        pmg_txt.append(old_pmg['pmg_mine_transportation_coal_mine'].replace('pmg_mine_transportation_coal_mine', f'pmg_mine_transportation_{g}_mine'))
        loc_pmg[f'pmg_mine_transportation_{g}_mine'] = 'Mine Transportation'
        extra = ''
        if g == 'precious_metals':
            extra = '\tai_value = 5000\n\tai_nationalization_desire = 1.0'
        bld_txt.append(building(g, f'building_{g}_mine', f'bg_{g}_mining', n['icon'], pmgs, extra))

    for k in KEPT:
        g = k['g']
        pm_txt.append(f'############### {k["name"]} Mine ###############\n##### Extraction (unchanged)')
        ext = [p for p in old_pm if p.startswith('pm_') and p.endswith('_' + g) and any(p.startswith('pm_' + o) for o in OLD_EXTRACTION)]
        pm_txt += [old_pm[p] for p in ext]
        base = k['proc_base'] or float(re.search(rf'goods_output_{g}_add = ([\d.]+)', old_pm[f'pm_manual_resource_extraction_{g}']).group(1))
        pm_txt.append('##### Ore processing')
        keys, out = ore_processing(g, lambda s: {k['good']: base * shares[s]}, GROUP_STEP.get(g))
        pm_txt += out
        pmg_txt.append(old_pmg[f'pmg_base_{g}_mine'])
        pmg_txt.append(pmg_block(f'pmg_ore_processing_{g}_mine', keys))
        pmg_txt.append(old_pmg[f'pmg_mine_transportation_{g}_mine'])
        loc_pmg.update({f'pmg_base_{g}_mine': 'Extraction', f'pmg_ore_processing_{g}_mine': 'Ore Processing',
                        f'pmg_mine_transportation_{g}_mine': 'Mine Transportation'})
        b = old_bld[f'building_{g}_mine']
        b = re.sub(r'production_method_groups = \{[^}]*\}', 'production_method_groups = {\n' + ''.join(
            f'\t\t{p}\n' for p in (f'pmg_base_{g}_mine', f'pmg_ore_processing_{g}_mine', 'pmg_mine_environment',
                                   'pmg_mine_exploration', f'pmg_mine_transportation_{g}_mine')) + '\t}', b)
        bld_txt.append(b)

    head = '# Cold War Project economy rebuild, phase 1: generated by docs/economy-rebuild/tools/gen_mines.py. Edit the generator, not this file.\n'
    files = {
        'common/buildings/03_mines.txt': BOM + head + '\n' + '\n\n'.join(bld_txt) + '\n',
        'common/production_method_groups/03_mines.txt': BOM + head + '\n' + '\n\n'.join(pmg_txt) + '\n',
        'common/production_methods/03_mines.txt': BOM + head + '\n' + '\n\n'.join(pm_txt) + '\n',
    }
    # loc: copied PMs (kept extraction ladders, transport) keep their text from the pristine loc file
    old_loc = git_show(mod, pristine, 'localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml')
    for k in re.findall(r'^(pm_\w+) = \{', '\n\n'.join(pm_txt), re.M):
        if k not in loc_pm:
            m = re.search(rf'^\s*{k}:\d*\s*"([^"\n]*)"', old_loc, re.M)
            if not m: raise SystemExit(f'no text for copied PM {k}')
            loc_pm[k] = m.group(1)
    L = [BOM + 'l_english:', '', '### Production methods and groups: mines (generated by gen_mines.py)', '']
    L += [f' {k}: "{v}"' for k, v in sorted(loc_pmg.items())] + ['']
    L += [f' {k}: "{v}"' for k, v in sorted(loc_pm.items())]
    files['localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml'] = '\n'.join(L) + '\n'
    L = [BOM + 'l_english:', '', '### Mines (generated by gen_mines.py)', '']
    for n in NEW + KEPT:
        g = n['g']
        if g == 'coal': continue   # vanilla buildings_l_english.yml defines the coal mine's text (a duplicate key logs an error)
        L += [f' building_{g}_mine: "{n["name"]} Mine"', f' building_{g}_mine_lens_option: "Expand $building_{g}_mine$"',
              f' building_{g}_mine_discovered_resource: "{n["name"]}"', '']
    files['localization/english/cwp/buildings/cwp_buildings_mines_l_english.yml'] = '\n'.join(L)
    return files, report, B

def building_groups_section():
    parts = []
    for n in NEW:
        parts.append(f'bg_{n["g"]}_mining = {{\n\tparent_group = bg_mining\n\tdefault_building = building_{n["g"]}_mine\n}}')
    parts.append('bg_coal_mining = {\n\tparent_group = bg_mining\n\tdefault_building = building_coal_mine\n}')
    parts.append('bg_uranium_mining = {\n\tparent_group = bg_mining\n\tdefault_building = building_uranium_mine\n\tdiscoverable_resource = yes\n}')
    parts.append('bg_rare_earth_elements_mining = {\n\tparent_group = bg_mining\n\tdefault_building = building_rare_earth_elements_mine\n\tdiscoverable_resource = yes\n}')
    return '\n\n'.join(parts) + '\n'

def write_keep_eol(path, text):
    """write text with the file's existing line endings (CRLF if the current file uses them)"""
    crlf = os.path.exists(path) and b'\r\n' in open(path, 'rb').read(4096)
    data = text.replace('\r\n', '\n')
    if os.sep + 'production_methods' + os.sep in os.path.normpath(path):
        # phase 12 (G1): blocks copied from a pristine commit carry the old prices in their balance comments; reprice them
        # the same way tools/reprice.py does, so a rerun of gen_agri or gen_mines cannot bring the old numbers back
        import reprice
        data = '\n'.join(reprice.redo(l)[0] if '# balance:' in l else l for l in data.split('\n'))
    if crlf: data = data.replace('\n', '\r\n')
    os.makedirs(os.path.dirname(path), exist_ok=True)   # a new folder (phase 7g: common/game_rules)
    open(path, 'w', encoding='utf-8', newline='').write(data)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--mod', required=True); ap.add_argument('--pristine', required=True)
    # a model of the pristine mod (old mines still defined), not of this branch: build it with
    #   git archive <pristine> common | tar -x -C <dir>;  MODEL_OUT=../tools/out/model_pristine.json python model.py <dir>  (in gdp-calibration/)
    # (phase 12: gdp-calibration/model.json is rebuilt from the current history and no longer serves)
    ap.add_argument('--model', default=os.path.join(HERE, 'out', 'model_pristine.json'))
    ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    files, report, B = build(a.mod, a.pristine, a.model)
    print('\n'.join(report))
    # building groups: replace the mining child groups, from the first to the last of them
    bgp = os.path.join(a.mod, 'common/building_groups/00_building_groups.txt')
    t = open(bgp, encoding='utf-8-sig').read().replace('\r\n', '\n')
    start = t.index('bg_gold_mining = {') if 'bg_gold_mining = {' in t else t.index('# cwp economy rebuild: mining groups')
    endkey = 'bg_bauxite_mining = {' if 'bg_bauxite_mining = {' in t else 'bg_rare_earth_elements_mining = {'
    e = t.index(endkey); e = t.index('\n}', e) + 3
    t = t[:start] + '# cwp economy rebuild: mining groups (generated by gen_mines.py)\n' + building_groups_section() + t[e:]
    files['common/building_groups/00_building_groups.txt'] = BOM + t
    for p, txt in files.items():
        print(f'{"(dry) " if a.dry else ""}{p}: {len(txt.splitlines())} lines')
        if not a.dry:
            write_keep_eol(os.path.join(a.mod, p), txt)

if __name__ == '__main__':
    main()
