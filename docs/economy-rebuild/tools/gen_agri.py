"""Phase 7a (Module A, part a): the Fertilizer Plant, the farm cultivation ladder, mechanization, plantation and
ranch inputs, from one set of tables (design: docs/economy-rebuild/designs/phase7a.md; FP 26-28, 32; spec 5.1, 5.3).

Rerunnable and idempotent: every farm and plantation file is rebuilt from the copy at --base (the commit where 7a
started; phase 1 had already changed 02_agro.txt, so not the history pristine 16f95f818), never from the working
tree. Text keys that already exist are changed in place where they are; new keys go to cwp_agri_l_english.yml.

Usage: python gen_agri.py --mod <mod root> [--base <commit, default BASE>] [--dry]
Writes (unless --dry):
  common/production_methods/02_agro.txt, common/production_method_groups/02_agro.txt, common/buildings/02_agro.txt,
  common/production_methods/04_plantations.txt,
  common/buildings|production_method_groups|production_methods/cwp_agri_fertilizer_plant.txt,
  events/cwp_agri_debug_events.txt and common/script_values/cwp_agri_debug_values.txt (measurement event),
  localization/english/cwp/economy/cwp_agri_l_english.yml and in-place value changes in the agro and plantation
  production-method text files (cwp/ and replace/)
Prints: the cultivation table, the employment check over every PM combination of every farm, and the 1946 nominal
grain, fertilizer and chemicals totals before and after, from common/history/buildings (asserts world grain within
+-5%), from the history at --base.
"""
import argparse, itertools, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from gen_mines import git_show, top_blocks, pm_block, pmg_block, write_keep_eol, load_costs, COST, PMI, BOM

AGI = PMI + 'agriculture/'
BASE = '446fc0027'   # the commit where 7a started (PROGRESS.md phase table); conv_agri uses the same
CROPS = ['rye', 'wheat', 'rice', 'millet', 'maize']   # order of the base file

# ---------------------------------------------------------------- cultivation (FP 28.2, wheat column; FP 26.1 crop profiles)
WHEAT_OUT = [5, 20, 60, 110, 205]
# (key prefix, technology, inputs, jobs (laborers, farmers) at a 3,000 base, soil drift for 7c [FP 31.2])
LADDER = [
    ('pm_simple_farming_building', None, {}, (2700, 300), +0.5),
    ('pm_early_chemical_agriculture', 'chemical_synthesis', {'fertilizer': 3}, (2500, 350), 0),
    ('pm_high_yielding_varieties', 'intensive_fertilizer', {'fertilizer': 8}, (2400, 300), -1.0),
    ('pm_no_tillage_agriculture', 'no_tillage_agriculture', {'fertilizer': 10, 'chemicals': 3}, (2300, 300), +1.0),
    ('pm_early_genetic_modification', 'genetically_modified_crops', {'fertilizer': 10, 'chemicals': 3, 'pharmaceuticals': 3}, (2200, 300), -0.5),
]
LADDER_NAMES = ['Traditional Varieties', 'Improved Varieties', 'High-Yielding Varieties', 'Conservation Farming (No-Till)',
                'Genetically Modified Crops']
# crop: output factor F, fertilizer response R, job scale, mechanization PMG, HYV display name,
#       needs irrigation for HYV (7b), takes the Water PMG (7b)   [values default, shape FP 26.1]
CROP = {
    'wheat': dict(F=1.0, R=1.0, jobs=1.0, mech='pmg_agricultural_mechanization', hyv=None, hyv_water=True, water=True),
    'rye': dict(F=0.9, R=0.7, jobs=1.0, mech='pmg_agricultural_mechanization', hyv=None, hyv_water=False, water=True),
    'maize': dict(F=1.0, R=1.2, jobs=1.0, mech='pmg_agricultural_mechanization', hyv='Hybrid Maize', hyv_water=False, water=True),
    'millet': dict(F=0.8, R=0.6, jobs=1.0, mech='pmg_millet_mechanization', hyv='Hybrid Sorghum and Millet', hyv_water=False, water=True),
    'rice': dict(F=1.3, R=1.0, jobs=4 / 3, mech='pmg_paddy_mechanization', hyv=None, hyv_water=True, water=True),
}
WATER_ENABLED = False   # 7b: adds the Water PMG and the irrigation requirement of HYV where hyv_water
ORG_PMS = {}            # 7e: the Farm Organisation PMG, joined into the employment check

def half(x):
    return round(x * 2) / 2

def crop_output(crop, i):
    c = CROP[crop]
    return half(c['F'] * (5 + (WHEAT_OUT[i] - 5) * c['R']))

def crop_jobs(crop, i):
    s = CROP[crop]['jobs']
    lab, far = LADDER[i][3]
    return {'laborers': round(lab * s, -1), 'farmers': round(far * s, -1)}

# ---------------------------------------------------------------- mechanization (FP 28.5)
# (key, technology, inputs, grain added, laborer cut, farmer cut, pollution, icon, name); cuts cumulative per level
MECH = {
    'pmg_agricultural_mechanization': ('Dryland Mechanization', [
        ('pm_manual_harvesting', None, {}, 0, 0, 0, 0, AGI + 'traditional_harvesting_farming_auto.dds', None),
        ('pm_early_mechanized_harvesting', 'agricultural_mechanization', {'tools': 1, 'engines': 1, 'refined_fuel': 1}, 7, 450, 0, 1,
         AGI + 'mechanized_harvesting_farming_auto.dds', None),
        ('pm_high_powered_self_propelled_machinery', 'no_tillage_agriculture', {'tools': 2, 'engines': 3, 'refined_fuel': 3}, 9, 1088, 0, 2,
         AGI + 'advanced_agricultural_machinery_farming_auto.dds', None),
        ('pm_integrated_electronic_systems', 'genetically_modified_crops', {'tools': 10, 'engines': 3, 'electronics': 2, 'refined_fuel': 4}, 35, 1470, 0, 4,
         AGI + 'iot_sensors_farming_auto.dds', None),
        ('pm_precision_farming_machinery', 'programmable_industrial_robots',
         {'tools': 15, 'engines': 10, 'electronics': 10, 'refined_fuel': 10, 'computers': 5, 'digital_services': 5}, 140, 1540, 236, 10,
         AGI + 'ai_analyzed_harvesting_farming_auto.dds', None),
    ]),
    'pmg_paddy_mechanization': ('Paddy Mechanization', [
        ('pm_manual_harvesting', None, {}, 0, 0, 0, 0, None, None),
        ('pm_power_tillers_and_transplanters', 'agricultural_mechanization', {'tools': 1, 'engines': 1, 'refined_fuel': 1}, 3, 400, 0, 1,
         AGI + 'mechanized_harvesting_farming_auto.dds', 'Power Tillers and Transplanters'),
        ('pm_paddy_combine_harvesters', 'no_tillage_agriculture', {'tools': 2, 'engines': 2, 'refined_fuel': 2}, 12, 940, 0, 2,
         AGI + 'advanced_agricultural_machinery_farming_auto.dds', 'Paddy Combine Harvesters'),
        ('pm_precision_paddy_farming', 'programmable_industrial_robots',
         {'tools': 5, 'engines': 3, 'electronics': 2, 'computers': 2, 'digital_services': 2}, 50, 1246, 0, 6,
         AGI + 'ai_analyzed_harvesting_farming_auto.dds', 'Precision Paddy Farming'),
    ]),
    'pmg_millet_mechanization': ('Sorghum and Millet Mechanization', [
        ('pm_manual_harvesting', None, {}, 0, 0, 0, 0, None, None),
        ('pm_animal_traction_and_tools', None, {'tools': 2}, 4, 150, 0, 0,
         AGI + 'traditional_harvesting_farming_auto.dds', 'Animal Traction and Improved Tools'),
        ('pm_small_tractors', 'agricultural_mechanization', {'tools': 1, 'engines': 1, 'refined_fuel': 1}, 15, 578, 0, 1,
         AGI + 'mechanized_harvesting_farming_auto.dds', 'Small Tractors'),
        ('pm_precision_millet_farming', 'programmable_industrial_robots',
         {'tools': 5, 'engines': 3, 'electronics': 2, 'computers': 2, 'digital_services': 2}, 60, 941, 0, 6,
         AGI + 'ai_analyzed_harvesting_farming_auto.dds', 'Precision Sorghum and Millet Farming'),
    ]),
}
INTERMODAL_CUT = 560   # was 1,120: with GM cultivation and precision machinery it pushed laborers below zero
JOB_FLOOR = 50         # employment check: every pop type of every farm, for every PM combination

# ---------------------------------------------------------------- plantations (FP 26.3) and ranches (FP 32) [defaults]
PLANT_SPLIT = {'pm_pesticides_': {'fertilizer': 3, 'chemicals': 2}, 'pm_crop_sanitation_': {'fertilizer': 4, 'chemicals': 2},
               'pm_disease_resistant_crops_': {'fertilizer': 6, 'chemicals': 4}}
PLANT_NAMES = {'pm_pesticides_': 'Fertilizers and Pesticides'}
RANCH_GRAIN = {'pm_slaughterhouses': (3, {}), 'pm_mechanized_slaughtering': (10, {}),
               'pm_concentrated_animal_feeding_operations': (15, {'pharmaceuticals': 2}), 'pm_hormone_treatment': (15, {})}

# ---------------------------------------------------------------- Fertilizer Plant (FP 27.2; spec 5.3: 3,000 jobs, one PMG of four)
FERT = [  # key, technology, inputs, fertilizer out, jobs, pollution, icon, name
    ('pm_coke_oven_ammonia', None, {'coal': 10, 'industrial_minerals': 18, 'electricity': 5}, 80,
     {'laborers': 1800, 'machinists': 900, 'engineers': 300}, 10, PMI + 'ammonia_soda_process.dds', 'Coke-Oven By-Product Ammonia'),
    ('pm_haber_bosch_ammonia', 'intensive_fertilizer', {'natural_gas': 20, 'industrial_minerals': 18, 'electricity': 10}, 160,
     {'laborers': 1500, 'machinists': 1100, 'engineers': 400}, 10, PMI + 'nitrogen_fixation.dds', 'Haber-Bosch Ammonia from Natural Gas'),
    ('pm_integrated_npk_complex', 'bulk_petrochemical_production',
     {'natural_gas': 25, 'industrial_minerals': 30, 'electricity': 15, 'professional_services': 3}, 240,
     {'laborers': 1200, 'machinists': 1300, 'engineers': 500}, 15, PMI + 'chemical_fertilizers.dds', 'Integrated NPK Complex'),
    ('pm_precision_fertilizer_blends', 'designer_chemical_synthesis',
     {'natural_gas': 25, 'industrial_minerals': 30, 'electricity': 15, 'professional_services': 3, 'digital_services': 3}, 300,
     {'laborers': 900, 'machinists': 1400, 'engineers': 700}, 10, PMI + 'improved_fertilizer.dds', 'Precision Fertilizer Blends'),
]
FERT_BUILDING = '''building_fertilizer_plant = {
	building_group = bg_heavy_industry
	icon = "gfx/interface/icons/building_icons/chemicals_industry.dds"
	city_type = city
	levels_per_mesh = 50

	unlocking_technologies = {
		industrial_chemistry
	}

	production_method_groups = {
		pmg_fertilizer_production
	}

	required_construction = construction_cost_high
	ownership_type = self

	possible = {
		owner = {
			not = {
				has_law_or_variant = law_type:law_industry_banned
			}
		}
	}

	background = "gfx/interface/icons/building_icons/backgrounds/building_panel_bg_light_industry.dds"
}
'''
DEBUG_GOODS = ['fertilizer', 'chemicals', 'grain', 'industrial_minerals', 'natural_gas', 'coal']
HEAD = '# Generated by docs/economy-rebuild/tools/gen_agri.py (Module A, phase 7a): edit the generator, not this file.\n'

# ---------------------------------------------------------------- text
NEW_TEXT = {
    'fertilizer_desc': 'Nitrogen, phosphate and potash fertilizers. With improved seed and reliable water they multiply what a field yields.',
    'goods_input_fertilizer_mult': '@fertilizer![Nbsp]Fertilizer input',
    'goods_input_fertilizer_mult_desc': 'A bonus or penalty to the amount of @fertilizer![Nbsp]Fertilizer consumed by buildings',
    'goods_output_fertilizer_mult': 'Building @fertilizer![Nbsp]Fertilizer output',
    'goods_output_fertilizer_mult_desc': 'A bonus or penalty to the amount of @fertilizer![Nbsp]Fertilizer produced by buildings',
    'building_fertilizer_plant': 'Fertilizer Plant',
    'building_fertilizer_plant_desc': 'Makes ammonia and blends it with phosphate and potash into the fertilizers that farms and plantations buy.',
    'building_fertilizer_plant_lens_option': 'Expand $building_fertilizer_plant$',
    'building_fertilizer_plant_throughput_add': '$building_fertilizer_plant$ building [concept_throughput]',
    'building_fertilizer_plant_throughput_add_desc': 'A bonus or penalty to both input and output of $building_fertilizer_plant$',
}
RENAMES = {}   # existing keys whose text changes: filled in build()
VANILLA_TEXT = {'pmg_fertilizer_production': 'Production'}   # keys vanilla's text already defines: the replace tree
REPLACE_FILE = 'localization/english/replace/production_methods/cwp_production_methods_agri_l_english.yml'

# ---------------------------------------------------------------- helpers
def block_key_re(key):
    return re.compile(r'(?m)^' + re.escape(key) + r' = \{')

def replace_block(text, key, new):
    blocks = top_blocks(text)
    assert key in blocks, key
    return text.replace(blocks[key], new, 1)

def tex_of(block):
    return re.search(r'texture = "([^"]+)"', block).group(1)

def pm_from(key, tex, tech, inputs, outputs, jobs, poll):
    """pm_block; jobs may be negative (mechanization cuts), and zero entries are left out"""
    return pm_block(key, tex, tech=tech, inputs=inputs, outputs=outputs, jobs={p: n for p, n in jobs.items() if n}, poll=poll)

# ---------------------------------------------------------------- build
def build(mod, base):
    out = {}
    # ---- farm and ranch production methods
    pmt = git_show(mod, base, 'common/production_methods/02_agro.txt')
    blocks = top_blocks(pmt)
    for crop in CROPS:
        for i, (pre, tech, inputs, _, _) in enumerate(LADDER):
            key = f'{pre}_{crop}_farm'
            pmt = replace_block(pmt, key, pm_from(key, tex_of(blocks[key]), tech, inputs, {'grain': crop_output(crop, i)},
                                                   crop_jobs(crop, i), 0))
            name = LADDER_NAMES[i]
            if i == 2 and CROP[crop]['hyv']: name = CROP[crop]['hyv']
            RENAMES[key] = name
    new_mech = []
    for pmg, (pname, pms) in MECH.items():
        RENAMES[pmg] = pname
        for key, tech, inputs, grain, lcut, fcut, poll, tex, name in pms:
            if key == 'pm_manual_harvesting': continue
            jobs = {'laborers': -lcut, 'farmers': -fcut}
            blk = pm_from(key, tex, tech, inputs, {'grain': grain}, jobs, poll)
            if key in blocks:
                pmt = replace_block(pmt, key, blk)
            else:
                new_mech.append(blk)
                NEW_TEXT[key] = name
    anchor = top_blocks(pmt)['pm_precision_farming_machinery']
    pmt = pmt.replace(anchor, anchor + '\n\n# Paddy and sorghum-millet mechanization (generated by gen_agri.py, Module A phase 7a; FP 28.5)\n'
                      + '\n\n'.join(new_mech), 1)
    b = top_blocks(pmt)['pm_intermodal_containers_agro']
    pmt = pmt.replace(b, re.sub(r'building_employment_laborers_add = -\d+', f'building_employment_laborers_add = -{INTERMODAL_CUT}', b), 1)
    for key, (grain, extra) in RANCH_GRAIN.items():
        b = top_blocks(pmt)[key]
        nb = re.sub(r'goods_input_grain_add = [\d.]+', f'goods_input_grain_add = {grain}', b)
        for g, a in extra.items():
            if f'goods_input_{g}_add' in nb:
                nb = re.sub(rf'goods_input_{g}_add = [\d.]+', f'goods_input_{g}_add = {a}', nb)
            else:
                nb = nb.replace(f'goods_input_grain_add = {grain}', f'goods_input_grain_add = {grain}\n\t\t\tgoods_input_{g}_add = {a}')
        pmt = pmt.replace(b, rebalance(nb), 1)
    out['common/production_methods/02_agro.txt'] = BOM + pmt
    # ---- PMGs and buildings
    pmgt = git_show(mod, base, 'common/production_method_groups/02_agro.txt')
    a = top_blocks(pmgt)['pmg_agricultural_mechanization']
    extra = ['# Paddy and sorghum-millet mechanization (generated by gen_agri.py, Module A phase 7a)']
    for pmg in ('pmg_paddy_mechanization', 'pmg_millet_mechanization'):
        extra.append(pmg_block(pmg, [p[0] for p in MECH[pmg][1]]))
    pmgt = pmgt.replace(a, a + '\n\n' + '\n\n'.join(extra), 1)
    for crop in CROPS: RENAMES[f'pmg_base_building_{crop}_farm'] = 'Cultivation'
    out['common/production_method_groups/02_agro.txt'] = BOM + pmgt
    bt = git_show(mod, base, 'common/buildings/02_agro.txt')
    for crop in CROPS:
        b = top_blocks(bt)[f'building_{crop}_farm']
        nb = b.replace('\t\tpmg_agricultural_mechanization\n', f'\t\t{CROP[crop]["mech"]}\n')
        assert f'\t\t{CROP[crop]["mech"]}\n' in nb, crop
        bt = bt.replace(b, nb, 1)
    out['common/buildings/02_agro.txt'] = BOM + bt
    # ---- plantations
    plt = git_show(mod, base, 'common/production_methods/04_plantations.txt')
    n = 0
    for key, blk in top_blocks(plt).items():
        pre = next((p for p in PLANT_SPLIT if key.startswith(p)), None)
        if not pre: continue
        assert 'goods_input_chemicals_add' in blk, key
        rep = '\n'.join(f'goods_input_{g}_add = {a}' for g, a in PLANT_SPLIT[pre].items())
        ind = re.search(r'\n(\t+)goods_input_chemicals_add', blk).group(1)
        nb = re.sub(r'goods_input_chemicals_add = [\d.]+', rep.replace('\n', '\n' + ind), blk)
        plt = plt.replace(blk, rebalance(nb), 1); n += 1
        if pre in PLANT_NAMES: RENAMES[key] = PLANT_NAMES[pre]
    assert n == 21, n
    out['common/production_methods/04_plantations.txt'] = BOM + plt
    # ---- Fertilizer Plant
    out['common/buildings/cwp_agri_fertilizer_plant.txt'] = BOM + HEAD + '\n' + FERT_BUILDING
    out['common/production_method_groups/cwp_agri_fertilizer_plant.txt'] = BOM + HEAD + '\n' + pmg_block(
        'pmg_fertilizer_production', [f[0] for f in FERT]) + '\n'
    fb = []
    for key, tech, inputs, fo, jobs, poll, tex, name in FERT:
        fb.append(pm_block(key, tex, tech=tech, inputs=inputs, outputs={'fertilizer': fo}, jobs=jobs, poll=poll))
        NEW_TEXT[key] = name
    out['common/production_methods/cwp_agri_fertilizer_plant.txt'] = BOM + HEAD + '\n' + '\n\n'.join(fb) + '\n'
    # ---- measurement event (console: event cwp_agri_debug.1, while playing a country): one CWP_AGRI line per country
    sv = [HEAD, "# country scope: sums over the country's states, for the debug event only\n"]
    parts = []
    for g in DEBUG_GOODS:
        for kind, fld in (('supply', 'state_goods_production'), ('demand', 'state_goods_consumption')):
            sv.append(f'cwp_agri_debug_{g}_{kind} = {{\n\tvalue = 0\n\tevery_scope_state = {{\n\t\tadd = sg:{g}.{fld}\n\t}}\n}}\n')
        parts.append(f"{g}=[THIS.GetCountry.MakeScope.ScriptValue('cwp_agri_debug_{g}_supply')|1]"
                     f"/[THIS.GetCountry.MakeScope.ScriptValue('cwp_agri_debug_{g}_demand')|1]")
    out['common/script_values/cwp_agri_debug_values.txt'] = BOM + ''.join(sv)
    out['events/cwp_agri_debug_events.txt'] = BOM + HEAD + (
        'namespace = cwp_agri_debug\n\n'
        '# Console: event cwp_agri_debug.1 (play a country first, as with cwp_econ_debug.1). Writes one CWP_AGRI line per\n'
        '# country with states to debug.log: country;good=supply/demand a week, summed over its states\n'
        'cwp_agri_debug.1 = {\n\ttype = country_event\n\thidden = yes\n\torphan = yes\n\n\timmediate = {\n'
        '\t\tevery_country = {\n\t\t\tlimit = { any_scope_state = { count >= 1 } }\n'
        '\t\t\tdebug_log = "CWP_AGRI;[THIS.GetCountry.GetNameNoFormatting];' + ';'.join(parts) + '"\n\t\t}\n\t}\n}\n')
    return out

def rebalance(block):
    """recompute the '# balance:' comment of an edited block from its goods lines; productivity scaled to the old
    comment's implied workforce"""
    ins = {g: float(a) for g, a in re.findall(r'goods_input_(\w+)_add = ([\d.]+)', block)}
    outs = {g: float(a) for g, a in re.findall(r'goods_output_(\w+)_add = (-?[\d.]+)', block)}
    iv = sum(a * COST[g] for g, a in ins.items()); ov = sum(a * COST[g] for g, a in outs.items())
    m = re.search(r'# balance: inputs ([\d.]+).*?; outputs (-?[\d.]+).*?; weekly productivity( per worker removed)? (-?[\d.]+)', block)
    f = lambda x: str(int(x)) if x == int(x) else str(round(x, 1))
    ins_s = ' + '.join(f'{g} {f(a)}x{f(COST[g])}' for g, a in ins.items()) or 'none'
    outs_s = ' + '.join(f'{g} {f(a)}x{f(COST[g])}' for g, a in outs.items()) or 'none'
    line = f'# balance: inputs {f(iv)} ({ins_s}); outputs {f(ov)} ({outs_s})'
    if m:
        old_net = float(m.group(2)) - float(m.group(1)); old_p = float(m.group(4))
        if old_p:
            line += f'; weekly productivity{m.group(3) or ""} {(ov - iv) / (old_net / old_p):.3f}'
    return re.sub(r'# balance:[^\n]*', line, block, count=1) if '# balance:' in block else block

# ---------------------------------------------------------------- checks and reports
def pm_effects(text):
    """{pm: (inputs, outputs, jobs)} of every top-level PM in text"""
    r = {}
    for k, b in top_blocks(text).items():
        if not k.startswith('pm_'): continue
        r[k] = ({g: float(a) for g, a in re.findall(r'goods_input_(\w+)_add = (-?[\d.]+)', b)},
                {g: float(a) for g, a in re.findall(r'goods_output_(\w+)_add = (-?[\d.]+)', b)},
                {p: float(a) for p, a in re.findall(r'building_employment_(\w+)_add = (-?[\d.]+)', b)})
    return r

def pmgs_of(pmg_text, bld_text):
    groups = {k: re.findall(r'\b(pm_\w+)', re.search(r'production_methods = \{(.*?)\}', b, re.S).group(1))
              for k, b in top_blocks(pmg_text).items() if k.startswith('pmg_')}
    blds = {k: re.findall(r'\b(pmg_\w+)', re.search(r'production_method_groups = \{(.*?)\}', b, re.S).group(1))
            for k, b in top_blocks(bld_text).items() if k.startswith('building_')}
    return groups, blds

def employment_check(out):
    eff = pm_effects(out['common/production_methods/02_agro.txt'])
    groups, blds = pmgs_of(out['common/production_method_groups/02_agro.txt'], out['common/buildings/02_agro.txt'])
    worst, n = {}, 0
    for crop in CROPS:
        lists = [groups[g] for g in blds[f'building_{crop}_farm']]
        for combo in itertools.product(*lists):
            n += 1
            tot = {}
            for pm in combo:
                for p, a in eff.get(pm, ({}, {}, {}))[2].items(): tot[p] = tot.get(p, 0) + a
            for p, a in tot.items():
                if a < worst.get((crop, p), (1e9,))[0]: worst[(crop, p)] = (a, combo)
    bad = [(k, v) for k, v in worst.items() if v[0] < JOB_FLOOR]
    print(f'employment check: {n} combinations over 5 farms; minimum per pop type:')
    for (crop, p), (a, _) in sorted(worst.items()): print(f'  {crop:7s} {p:9s} {a:7.0f}')
    assert not bad, bad
    return eff

def history_entries(mod, commit):
    """farm and other entries of common/history/buildings at commit (the pre-7a history: the chain rewrites the
    working tree's mechanization PMs, so the working tree is no baseline)"""
    rows = []
    names = subprocess.run(['git', '-C', mod, 'ls-tree', '--name-only', f'{commit}:common/history/buildings'],
                           capture_output=True, check=True).stdout.decode('utf-8').split()
    for f in names:
        t = git_show(mod, commit, f'common/history/buildings/{f}')
        for m in re.finditer(r'create_building=\{', t):
            i, d = m.end(), 1
            j = i
            while d: d += {'{': 1, '}': -1}.get(t[j], 0); j += 1
            b = t[i:j]
            bt = re.search(r'building="(\w+)"', b)
            if not bt: continue
            lv = sum(int(x) for x in re.findall(r'levels=(\d+)', b))
            pms = re.findall(r'"(pm_\w+)"', b)
            rows.append((bt.group(1), lv, pms))
    return rows

def nominal(rows, eff, goods):
    tot = {g: 0.0 for g in goods}
    for b, lv, pms in rows:
        for pm in pms:
            if pm not in eff: continue
            i, o, _ = eff[pm]
            for g in goods: tot[g] += lv * (o.get(g, 0) - i.get(g, 0))
    return tot

def report(mod, base, out):
    eff_new = employment_check(out)
    eff_new.update(pm_effects(out['common/production_methods/04_plantations.txt']))
    eff_old = pm_effects(git_show(mod, base, 'common/production_methods/02_agro.txt'))
    eff_old.update(pm_effects(git_show(mod, base, 'common/production_methods/04_plantations.txt')))
    print('\ncultivation ladder (grain out per level; jobs laborers/farmers):')
    for crop in CROPS:
        print(f'  {crop:7s} ' + ' | '.join(f'{crop_output(crop, i):g} ({crop_jobs(crop, i)["laborers"]:.0f}/{crop_jobs(crop, i)["farmers"]:.0f})'
                                         for i in range(5)))
    rows = history_entries(mod, base)
    farms = [r for r in rows if r[0] in {f'building_{c}_farm' for c in CROPS}]
    print(f'\n1946 history: {len(farms)} farm entries, {sum(r[1] for r in farms)} levels')
    G = ['grain', 'fertilizer', 'chemicals']
    for label, rs in (('farms', farms), ('all buildings', rows)):
        a, b = nominal(rs, eff_old, G), nominal(rs, eff_new, G)
        print(f'  {label}: net nominal per week before -> after: ' + ', '.join(f'{g} {a[g]:.0f} -> {b[g]:.0f}' for g in G))
    for crop in CROPS:
        rs = [r for r in farms if r[0] == f'building_{crop}_farm']
        a, b = nominal(rs, eff_old, ['grain']), nominal(rs, eff_new, ['grain'])
        print(f'  {crop:7s} grain {a["grain"]:9.0f} -> {b["grain"]:9.0f} ({(b["grain"] / a["grain"] - 1) * 100:+.1f}%)' if a['grain'] else crop)
    a, b = nominal(farms, eff_old, ['grain']), nominal(farms, eff_new, ['grain'])
    ch = b['grain'] / a['grain'] - 1
    print(f'  world farm grain change {ch * 100:+.1f}% at the pre-7a mechanization PMs (assert within 5%; the chain step agri prints the change with its remap)')
    assert abs(ch) <= 0.05, ch

# ---------------------------------------------------------------- text
def text_files(mod):
    """change existing values in place; return new keys for cwp_agri_l_english.yml"""
    roots = [os.path.join(mod, 'localization/english', d) for d in ('cwp', 'replace')]
    files = sorted(os.path.join(dp, f) for r in roots for dp, _, fs in os.walk(r) for f in fs
                   if f.endswith('.yml') and f != 'cwp_agri_l_english.yml')
    changed, left = {}, dict(RENAMES)
    for path in files:
        t = open(path, encoding='utf-8-sig').read()
        t2 = t
        for k, v in list(left.items()):
            pat = re.compile(r'(?m)^(\s+' + re.escape(k) + r':\d*\s*)"[^"\n]*"')
            if pat.search(t2):
                t2 = pat.sub(lambda m: m.group(1) + '"' + v + '"', t2); left.pop(k)
        if t2 != t: changed[path] = t2
    return changed, left

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--mod', required=True); ap.add_argument('--base', default=BASE); ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    load_costs(a.mod)
    out = build(a.mod, a.base)
    report(a.mod, a.base, out)
    changed, left = text_files(a.mod)
    new_text = dict(NEW_TEXT); new_text.update(left)
    loc = BOM + 'l_english:\n\n# Generated by docs/economy-rebuild/tools/gen_agri.py (Module A, phase 7a): edit the generator, not this file.\n\n'
    loc += ''.join(f' {k}: "{v}"\n' for k, v in new_text.items())
    out['localization/english/cwp/economy/cwp_agri_l_english.yml'] = loc
    out[REPLACE_FILE] = BOM + 'l_english:\n\n# Generated by docs/economy-rebuild/tools/gen_agri.py (Module A, phase 7a): keys vanilla also defines.\n\n' + \
        ''.join(f' {k}: "{v}"\n' for k, v in VANILLA_TEXT.items())
    print(f'\ntext: {len(RENAMES) - len(left)} existing keys changed in place in {len(changed)} files; {len(new_text)} keys in cwp_agri_l_english.yml'
          + (f' (of which renamed keys not found elsewhere: {sorted(left)})' if left else ''))
    if a.dry: return
    for rel, text in out.items():
        p = os.path.join(a.mod, rel)
        write_keep_eol(p, text)
    for p, text in changed.items():
        old = open(p, 'rb').read()
        crlf = b'\r\n' in old
        data = BOM + text.replace('\r\n', '\n')
        if crlf: data = data.replace('\n', '\r\n')
        open(p, 'w', encoding='utf-8', newline='').write(data)
    print('written:', len(out) + len(changed), 'files')

if __name__ == '__main__':
    main()
