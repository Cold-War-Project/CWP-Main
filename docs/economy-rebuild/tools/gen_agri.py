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
  phase 7b (WATER_ENABLED; design docs/economy-rebuild/designs/phase7b.md): common/buildings/04_plantations.txt,
  common/buildings/cwp_agri_irrigation_works.txt, common/production_methods|production_method_groups/cwp_agri_water.txt,
  common/production_methods/cwp_agri_secondary.txt, common/script_values/cwp_agri_parameters.txt and
  cwp_agri_water_values.txt, common/scripted_effects/cwp_agri_water_effects.txt,
  common/scripted_triggers/cwp_agri_triggers.txt, common/on_actions/cwp_agri_on_actions.txt. Asserts the hand-edited
  pmg_hydro_reservoir_use line in common/buildings/06_urban.txt.
Prints: the cultivation table, the employment check over every PM combination of every farm, and the 1946 nominal
grain, fertilizer and chemicals totals before and after, from common/history/buildings (asserts world grain within
+-5%), from the history at --base.
"""
import argparse, itertools, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from gen_mines import git_show, top_blocks, pm_block, pmg_block, write_keep_eol, load_costs, COST, PMI, BOM
import gen_agri_policy   # phase 7d (POLICY_ENABLED)
import gen_agri_land     # phase 7c (LAND_ENABLED)
import gen_agri_org      # phase 7e (ORG_ENABLED)
import gen_agri_climate  # phase 7f (CLIMATE_ENABLED)
import gen_agri_mega     # phase 7g (MEGA_ENABLED)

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
WATER_ENABLED = True    # 7b: adds the Water PMG and the irrigation requirement of HYV where hyv_water
POLICY_ENABLED = True   # 7d: Agricultural Policy laws, Strategic Grain Reserve, food security (gen_agri_policy.py)
LAND_ENABLED = True     # 7c: land potential, soil, land loss, land projects (gen_agri_land.py)
CLIMATE_ENABLED = True  # 7f: emissions, warming, harvest-condition factors, climate land shifts (gen_agri_climate.py)
MEGA_ENABLED = True    # 7g: megaprojects and the extreme-megaprojects rule (gen_agri_mega.py)
ORG_ENABLED = True      # 7e: Farm Organization PMG, small-farm mechanization, transition shocks (gen_agri_org.py)
MOD_ROOT = '.'          # set by main(): the employment check reads the plantation PMG file
ORG_PMS = {}            # 7e: the Farm Organisation PMG, joined into the employment check

# ---------------------------------------------------------------- 7b: water and irrigation (design phase7b.md; FP 28.3, 29) [defaults]
WATER_IN = 10            # water a farm or plantation level buys when irrigated (FP 28.3)
IRRIGATED_MULT = 0.4     # +40% of the building's main crop (FP 28.3); a multiplier, so fertilizer and water inputs don't scale
WATER_PMG = 'pmg_farm_water'
PLANT_WATER = {'cotton': 'fabric', 'sugar': 'sugar'}   # plantations with a Water PMG: crop -> main good (FP 26.3)
IRRIGATED = ['pm_irrigated_farm'] + [f'pm_irrigated_{p}_plantation' for p in PLANT_WATER]
# Irrigation Works, Delivery: (key, technology, inputs, water out, jobs, icon, name)
DELIVERY = [
    ('pm_gravity_canal_irrigation', None, {'cement': 2, 'wood': 1}, 40,
     {'laborers': 800, 'engineers': 150, 'bureaucrats': 50}, PMI + 'canals.dds', 'Gravity Canal Irrigation'),
    ('pm_lift_irrigation', 'industrial_pneumatics_and_hydraulics', {'cement': 2, 'electricity': 5, 'engines': 1}, 60,
     {'laborers': 650, 'machinists': 150, 'engineers': 150, 'bureaucrats': 50}, PMI + 'diesel_pump.dds', 'Lift Irrigation'),
    ('pm_sprinkler_and_drip_irrigation', 'variety_plastics', {'cement': 1, 'electricity': 5, 'plastics': 3}, 90,
     {'laborers': 500, 'machinists': 200, 'engineers': 250, 'bureaucrats': 50}, PMI + 'automatic_irrigation.dds', 'Sprinkler and Drip Irrigation'),
]
# Drainage (7c reads these keys for salinity): (key, technology, inputs, jobs, disallowing laws, icon, name); V18 lock by law
DRAINAGE = [
    ('pm_no_drainage', None, {}, {}, ['law_regulatory_bodies', 'law_worker_protections'], PMI + 'no_specialists.dds', 'No Drainage'),
    ('pm_drainage_channels', None, {'cement': 2}, {'laborers': 200}, [], PMI + 'canals.dds', 'Drainage Channels'),
    ('pm_tile_drainage', 'variety_plastics', {'plastics': 2}, {'machinists': 50}, [], PMI + 'pumps.dds', 'Tile Drainage'),
]
WORKS_JOBS = 1000        # spec 5.3; the employment check asserts every Delivery x Drainage combination has jobs
RESERVOIR = [  # hydroelectric dam (FP 29.3): (key, water out, electricity out, icon, name)
    ('pm_reservoir_power_only', 0, 0, PMI + 'urban/power_plant.dds', 'Power Only'),
    ('pm_reservoir_multipurpose', 40, -14, PMI + 'canals.dds', 'Multipurpose Reservoir'),
]
# extra Secondary PMs for farms in general (judge's consolidated list): (key, crops, technology, unlocking PMs, inputs,
# outputs, grain multiplier, jobs, icon, name, description)
SECONDARY_NEW = [
    ('pm_double_cropping', ['wheat', 'rice', 'maize'], 'intensive_fertilizer', ['pm_irrigated_farm'], {'fertilizer': 3, 'water': 5}, {},
     0.3, {'laborers': 300}, AGI + 'seed_development_farming_base.dds', 'Double Cropping',
     'Short-season varieties and an assured water supply allow a second harvest in the same year.'),
    # 'improved': needs Improved Varieties or better (review 2026-11-25: on Traditional farms a fixed output for a share of
    # 4-6.5 grain beat the main crop everywhere); outputs about the grain they take at Improved Varieties [default]
    ('pm_sugar_beet', ['rye', 'wheat'], None, 'improved', {}, {'sugar': 4}, -0.3, {}, PMI + 'sugar_beets.dds', 'Sugar Beet',
     'Sugar beet in the crop rotation: the sugar crop of temperate farmland.'),
    ('pm_dairy_farming', ['rye', 'wheat'], 'refrigeration', 'improved', {}, {'meat': 2, 'groceries': 3}, -0.4, {'farmers': 100},
     AGI + 'intensive_grazing.dds', 'Dairy Farming',
     'Part of the land feeds dairy herds; milk, butter and cheese reach the market as groceries.'),
    ('pm_mixed_crop_livestock', ['maize', 'millet'], None, 'improved', {}, {'meat': 5}, -0.4, {}, PMI + 'simple_ranching.dds',
     'Mixed Crop-Livestock Farming', 'Part of the harvest and the crop residues feed livestock raised on the same farm.'),
    ('pm_rice_fish_culture', ['rice'], None, 'improved', {}, {'meat': 3.5}, -0.2, {}, PMI + 'simple_fishing.dds', 'Rice-Fish Culture',
     'Fish are raised in the flooded paddies alongside the rice.'),
]
SECONDARY_NEW.append(   # 7c (design phase7c.md): Agroforestry, on every farm from Improved Varieties; soil drift in SOIL_SECONDARY
    ('pm_agroforestry', ['rye', 'wheat', 'rice', 'millet', 'maize'], 'no_tillage_agriculture', 'improved', {}, {'wood': 3}, -0.15, {},
     PMI + 'simple_forestry.dds', 'Agroforestry', 'Rows of trees among the fields shelter the soil and give timber and fuel.'))
SOIL_SECONDARY = {'pm_agroforestry': 0.5}   # soil drift a year (7c)
SECONDARY_OLD = ['pm_potatoes', 'pm_apple_orchards', 'pm_citrus_orchards', 'pm_fig_orchards_rice', 'pm_fig_orchards_millet']
SECONDARY_OLD_MULT = -0.3   # was goods_output_grain_add -10 (rice -30): negative net grain on Traditional farms. Their
                            # fixed fruit/sugar/liquor outputs still pay on Traditional and Improved farms (secondary_values
                            # prints it); -0.5 would cut 1946 farm grain 15% (many orchards on higher steps): phase 12 [default]
WORKS_BUILDING = '''building_irrigation_works = {
	building_group = bg_irrigation
	icon = "gfx/interface/icons/building_icons/kiel_canal.dds"
	city_type = farm
	levels_per_mesh = 50

	production_method_groups = {
		pmg_irrigation_delivery
		pmg_irrigation_drainage
	}

	required_construction = construction_cost_high
	ownership_type = self

	background = "gfx/interface/icons/building_icons/backgrounds/building_panel_bg_light_industry.dds"
}
'''
WATER_BUILDINGS = [f'building_{c}_farm' for c in CROPS] + [f'building_{p}_plantation' for p in PLANT_WATER]
IRRIGABLE = ['building_wheat_farm', 'building_rice_farm'] + [f'building_{p}_plantation' for p in PLANT_WATER]   # AI bootstrap (design)
PARAMS = {   # common/script_values/cwp_agri_parameters.txt (spec 6.1)
    'drought_irrigation_relief': (0.5, 'drought chance x (1 - this x irrigated share) (FP 29.4; hook only once V4 passes)'),
    'ai_works_min_farm_levels': (5, 'AI bootstrap: wheat, rice, cotton and sugar levels a state needs before the AI builds Irrigation Works'),
    'ai_works_water_pricier': (0.2, 'AI bootstrap: a state with works gets more when water is this much above base price'),
}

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
         AGI + 'mechanized_harvesting_farming_auto.dds', 'Power Tillers'),
        ('pm_paddy_combine_harvesters', 'no_tillage_agriculture', {'tools': 2, 'engines': 2, 'refined_fuel': 2}, 12, 940, 0, 2,
         AGI + 'advanced_agricultural_machinery_farming_auto.dds', 'Paddy Combines'),
        ('pm_precision_paddy_farming', 'programmable_industrial_robots',
         {'tools': 5, 'engines': 3, 'electronics': 2, 'computers': 2, 'digital_services': 2}, 50, 1246, 0, 6,
         AGI + 'ai_analyzed_harvesting_farming_auto.dds', 'Precision Paddy Farming'),
    ]),
    'pmg_millet_mechanization': ('Sorghum and Millet Mechanization', [
        ('pm_manual_harvesting', None, {}, 0, 0, 0, 0, None, None),
        ('pm_animal_traction_and_tools', None, {'tools': 2}, 4, 150, 0, 0,
         AGI + 'traditional_harvesting_farming_auto.dds', 'Animal Traction'),
        ('pm_small_tractors', 'agricultural_mechanization', {'tools': 1, 'engines': 1, 'refined_fuel': 1}, 15, 578, 0, 1,
         AGI + 'mechanized_harvesting_farming_auto.dds', 'Small Tractors'),
        ('pm_precision_millet_farming', 'programmable_industrial_robots',
         {'tools': 5, 'engines': 3, 'electronics': 2, 'computers': 2, 'digital_services': 2}, 60, 941, 0, 6,
         AGI + 'ai_analyzed_harvesting_farming_auto.dds', 'Precision Millet Farming'),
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
DEBUG_GOODS = ['fertilizer', 'chemicals', 'grain', 'industrial_minerals', 'natural_gas', 'coal', 'water']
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
    # phase 10 (V22): switching Water back to Rain-fed sends Cultivation to the group's first method, not the next valid one
    'pm_high_yielding_varieties_wheat_farm_desc': 'Needs Irrigated water. If the farm goes back to Rain-fed, Cultivation falls back to Traditional Varieties, not Improved Varieties.',
    'pm_high_yielding_varieties_rice_farm_desc': 'Needs Irrigated water. If the farm goes back to Rain-fed, Cultivation falls back to Traditional Varieties, not Improved Varieties.',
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

def pm_from(key, tex, tech, inputs, outputs, jobs, poll, unlock_pms=None):
    """pm_block; jobs may be negative (mechanization cuts), and zero entries are left out"""
    return pm_block(key, tex, tech=tech, inputs=inputs, outputs=outputs, jobs={p: n for p, n in jobs.items() if n}, poll=poll,
                    unlock_pms=unlock_pms)

def needs_water(block):
    """V21 fallback (launch 2026-11-26): required_input_goods = water greyed Irrigated out where a state has no water, as
    intended, but also at game start everywhere, because no water is on the market when the history loads: every
    1946 Irrigated PM fell back to Rain-fed (California, Middle Egypt). The line is dropped; a farm on Irrigated
    without water now shows a shortage instead."""
    return block   # the gate was: re.sub(r'(\n\ttexture = "[^"]+")', r'\1\n\trequired_input_goods = water', block, count=1)

# ---------------------------------------------------------------- build
def build(mod, base):
    out = {}
    # ---- farm and ranch production methods
    pmt = git_show(mod, base, 'common/production_methods/02_agro.txt')
    blocks = top_blocks(pmt)
    for crop in CROPS:
        for i, (pre, tech, inputs, _, _) in enumerate(LADDER):
            key = f'{pre}_{crop}_farm'
            # 7b: wheat and rice HYV need irrigation (FP 28.2); higher steps don't (no-till and GM wheat grow rain-fed) [default]
            unlock = ['pm_irrigated_farm'] if WATER_ENABLED and i == 2 and CROP[crop]['hyv_water'] else None
            pmt = replace_block(pmt, key, pm_from(key, tex_of(blocks[key]), tech, inputs, {'grain': crop_output(crop, i)},
                                                   crop_jobs(crop, i), 0, unlock))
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
        'cwp_agri_debug.1 = {\n\ttype = country_event\n\thidden = yes\n\n\timmediate = {\n'	# not an orphan: the calibration snapshot calls it
        '\t\tevery_country = {\n\t\t\tlimit = { any_scope_state = { count >= 1 } }\n'
        '\t\t\tdebug_log = "CWP_AGRI;[THIS.GetCountry.GetNameNoFormatting];' + ';'.join(parts) + '"\n\t\t}\n\t}\n}\n')
    if WATER_ENABLED: build_water(mod, base, out)
    if POLICY_ENABLED:
        gen_agri_policy.build(out, NEW_TEXT, PARAMS)
        ev = out['events/cwp_agri_debug_events.txt']
        out['events/cwp_agri_debug_events.txt'] = ev.replace('"\n\t\t}\n\t}\n}\n',
            ";grain_stock=[THIS.GetCountry.MakeScope.ScriptValue('cwp_agri_debug_grain_stock')|0]"
            ";worst_food_stage=[THIS.GetCountry.MakeScope.ScriptValue('cwp_agri_country_worst_stage')|0]"
            '"\n\t\t}\n\t}\n}\n', 1)
    if CLIMATE_ENABLED: gen_agri_climate.register(gen_agri_land)   # its land-loss cause, drift term and AI priority
    if ORG_ENABLED and '_small_farm' not in gen_agri_land.MECH_SUFFIXES: gen_agri_land.MECH_SUFFIXES.append('_small_farm')   # 7e twins wear virgin land too
    if MEGA_ENABLED: gen_agri_mega.patch_land(gen_agri_land)   # megaproject upkeep in the Land Projects line
    if LAND_ENABLED:
        gen_agri_land.build(out, NEW_TEXT, PARAMS, mod, LADDER, MECH, SOIL_SECONDARY)
    gen_agri_climate.GREEN_WALL = MEGA_ENABLED   # 7g sets the Great Green Wall adaptation
    if CLIMATE_ENABLED:
        gen_agri_climate.build(out, NEW_TEXT, PARAMS, mod, lambda m: gen_agri_land.load_map(m)[0])
    if MEGA_ENABLED:
        gen_agri_mega.build(out, NEW_TEXT, PARAMS, mod, lambda m: gen_agri_land.load_map(m)[0], gen_agri_land.land_tables)
    if ORG_ENABLED:
        gen_agri_org.build(out, NEW_TEXT, PARAMS, MECH, pm_from)
    # one writer for the parameters file: every sub-phase adds its rows to PARAMS first
    f = lambda x: ('%.5f' % x).rstrip('0').rstrip('.')
    out['common/script_values/cwp_agri_parameters.txt'] = BOM + HEAD_B + ''.join(
        f'cwp_agri_param_{k} = {{ value = {f(v)} }}\t# {n}\n' for k, (v, n) in PARAMS.items())
    return out

HEAD_B = '# Generated by docs/economy-rebuild/tools/gen_agri.py (Module A, phase 7b): edit the generator, not this file.\n'

def build_water(mod, base, out):
    """7b: water PMGs on farms and cotton/sugar plantations, Irrigation Works, dam Reservoir Use, Secondary PMs, the
    yearly irrigated-share pass and the AI bootstrap for building works (design phase7b.md)"""
    # ---- production methods: water
    w = []
    w.append(pm_block('pm_rain_fed', AGI + 'simple_farming_base.dds'))
    w.append(needs_water(pm_block('pm_irrigated_farm', AGI + 'advanced_irrigation_farming_base.dds', inputs={'water': WATER_IN},
                                  unscaled={'goods_output_grain_mult': IRRIGATED_MULT})))
    for p, g in PLANT_WATER.items():
        w.append(needs_water(pm_block(f'pm_irrigated_{p}_plantation', AGI + 'advanced_irrigation_farming_base.dds',
                                      inputs={'water': WATER_IN}, unscaled={f'goods_output_{g}_mult': IRRIGATED_MULT})))
    NEW_TEXT.update({
        'pm_rain_fed': 'Rain-fed',
        'pm_rain_fed_desc': 'Fields depend on rainfall alone.',
        'pm_irrigated_farm': 'Irrigated',
        'pm_irrigated_farm_desc': 'Buys @water![Nbsp]Water from Irrigation Works or a multipurpose dam in this state. Needed for High-Yielding Varieties of wheat and rice and for Double Cropping.',
    })
    for p in PLANT_WATER:
        NEW_TEXT[f'pm_irrigated_{p}_plantation'] = 'Irrigated'
        NEW_TEXT[f'pm_irrigated_{p}_plantation_desc'] = 'Buys @water![Nbsp]Water from Irrigation Works or a multipurpose dam in this state.'
    w.append('# Irrigation Works: Delivery (FP 29.2)')
    for key, tech, inputs, wo, jobs, tex, name in DELIVERY:
        w.append(pm_block(key, tex, tech=tech, inputs=inputs, outputs={'water': wo}, jobs=jobs)); NEW_TEXT[key] = name
    NEW_TEXT['pm_lift_irrigation_desc'] = 'Electric and diesel pumps lift water from rivers and canals onto higher fields.'
    w.append('# Irrigation Works: Drainage (FP 29.2; No Drainage is locked by law, V18)')
    for key, tech, inputs, jobs, dis, tex, name in DRAINAGE:
        w.append(pm_block(key, tex, tech=tech, inputs=inputs, jobs=jobs, disallow=dis)); NEW_TEXT[key] = name
        NEW_TEXT[key + '_desc'] = ('Surplus water is left on the fields; without drainage, irrigated land can salinize over time.' if key == 'pm_no_drainage'
                                   else 'Carries surplus water away from irrigated fields, which keeps the soil from salinizing.')
    w.append('# Hydroelectric dam: Reservoir Use (FP 29.3)')
    for key, wo, eo, tex, name in RESERVOIR:
        w.append(pm_block(key, tex, outputs={g: a for g, a in (('water', wo), ('electricity', eo)) if a})); NEW_TEXT[key] = name
    NEW_TEXT['pm_reservoir_multipurpose_desc'] = 'Part of the reservoir is released for irrigation: @water![Nbsp]Water for the state, at some cost in @electricity![Nbsp]Electricity.'
    out['common/production_methods/cwp_agri_water.txt'] = BOM + HEAD_B + '\n' + '\n\n'.join(w) + '\n'
    # ---- PMGs
    g = [pmg_block(WATER_PMG, ['pm_rain_fed', 'pm_irrigated_farm'])]
    for p in PLANT_WATER: g.append(pmg_block(f'pmg_water_{p}_plantation', ['pm_rain_fed', f'pm_irrigated_{p}_plantation']))
    g.append(pmg_block('pmg_irrigation_delivery', [d[0] for d in DELIVERY]))
    g.append(pmg_block('pmg_irrigation_drainage', [d[0] for d in DRAINAGE]))
    g.append(pmg_block('pmg_hydro_reservoir_use', [r[0] for r in RESERVOIR]))
    out['common/production_method_groups/cwp_agri_water.txt'] = BOM + HEAD_B + '\n' + '\n\n'.join(g) + '\n'
    for k in [WATER_PMG] + [f'pmg_water_{p}_plantation' for p in PLANT_WATER]: NEW_TEXT[k] = 'Water'
    NEW_TEXT.update({'pmg_irrigation_delivery': 'Delivery', 'pmg_irrigation_drainage': 'Drainage', 'pmg_hydro_reservoir_use': 'Reservoir Use'})
    # ---- Irrigation Works
    out['common/buildings/cwp_agri_irrigation_works.txt'] = BOM + HEAD_B + '\n' + WORKS_BUILDING
    NEW_TEXT.update({
        'water': 'Water',
        'water_desc': 'Irrigation water delivered to fields by canals, pumps and reservoirs. It cannot be traded beyond the state.',
        'goods_input_water_add': '@water![Nbsp]Water input', 'goods_input_water_add_desc': 'The amount of @water![Nbsp]Water consumed by buildings',
        'goods_output_water_add': 'Building @water![Nbsp]Water output', 'goods_output_water_add_desc': 'The amount of @water![Nbsp]Water produced by buildings',
        'goods_input_water_mult': '@water![Nbsp]Water input', 'goods_input_water_mult_desc': 'A bonus or penalty to the amount of @water![Nbsp]Water consumed by buildings',
        'goods_output_water_mult': 'Building @water![Nbsp]Water output', 'goods_output_water_mult_desc': 'A bonus or penalty to the amount of @water![Nbsp]Water produced by buildings',
        'bg_irrigation': 'Irrigation',
        'building_irrigation_works': 'Irrigation Works',
        'building_irrigation_works_desc': 'Canals, pumps and field channels that deliver @water![Nbsp]Water to the farms and plantations of the state.',
        'building_irrigation_works_lens_option': 'Expand $building_irrigation_works$',
        'building_irrigation_works_throughput_add': '$building_irrigation_works$ building [concept_throughput]',
        'building_irrigation_works_throughput_add_desc': 'A bonus or penalty to both input and output of $building_irrigation_works$',
    })
    # ---- Secondary PMs: the five old ones take land by a multiplier; five new ones
    pmt = out['common/production_methods/02_agro.txt']
    for key in SECONDARY_OLD:
        b = top_blocks(pmt)[key]
        outs = {gg: float(a) for gg, a in re.findall(r'goods_output_(\w+)_add = (-?[\d.]+)', b) if gg != 'grain'}
        pmt = pmt.replace(b, pm_block(key, tex_of(b), outputs=outs, unscaled={'goods_output_grain_mult': SECONDARY_OLD_MULT}), 1)
    out['common/production_methods/02_agro.txt'] = pmt
    s = []
    for key, crops, tech, unl, inputs, outputs, mult, jobs, tex, name, desc in SECONDARY_NEW:
        if unl == 'improved': unl = [f'{l[0]}_{c}_farm' for c in crops for l in LADDER[1:]]
        s.append(pm_block(key, tex, tech=tech, unlock_pms=unl, inputs=inputs, outputs=outputs, jobs=jobs,
                          unscaled={'goods_output_grain_mult': mult}))
        NEW_TEXT[key] = name; NEW_TEXT[key + '_desc'] = desc
    out['common/production_methods/cwp_agri_secondary.txt'] = BOM + HEAD_B + '\n' + '\n\n'.join(s) + '\n'
    pmgt = out['common/production_method_groups/02_agro.txt']
    for crop in CROPS:
        k = f'pmg_secondary_building_{crop}_farm'
        b = top_blocks(pmgt)[k]
        add = ''.join(f'\t\t{n[0]}\n' for n in SECONDARY_NEW if crop in n[1])
        nb = re.sub(r'(\tproduction_methods = \{\n(?:\t\t\w+\n)+)', lambda m: m.group(1) + add, b, count=1)
        assert nb != b or not add, k
        pmgt = pmgt.replace(b, nb, 1)
    out['common/production_method_groups/02_agro.txt'] = pmgt
    # ---- buildings: Water PMG after Cultivation (farms: Cultivation, Water, Mechanization, [Organisation, 7e], Secondary, Transportation)
    bt = out['common/buildings/02_agro.txt']
    for crop in CROPS:
        b = top_blocks(bt)[f'building_{crop}_farm']
        nb = b.replace(f'\t\tpmg_base_building_{crop}_farm\n', f'\t\tpmg_base_building_{crop}_farm\n\t\t{WATER_PMG}\n', 1)
        assert nb != b, crop
        bt = bt.replace(b, nb, 1)
    out['common/buildings/02_agro.txt'] = bt
    plb = git_show(mod, base, 'common/buildings/04_plantations.txt')
    for p in PLANT_WATER:
        b = top_blocks(plb)[f'building_{p}_plantation']
        nb = b.replace(f'\t\tpmg_base_building_{p}_plantation\n', f'\t\tpmg_base_building_{p}_plantation\n\t\tpmg_water_{p}_plantation\n', 1)
        assert nb != b, p
        plb = plb.replace(b, nb, 1)
    out['common/buildings/04_plantations.txt'] = BOM + plb
    # ---- the dam's PMG line is a hand edit in 06_urban.txt (no generator owns that file)
    assert 'pmg_hydro_reservoir_use' in open(os.path.join(mod, 'common/buildings/06_urban.txt'), encoding='utf-8-sig').read(), \
        'add the tagged pmg_hydro_reservoir_use line to building_hydroelectric_power_plant in common/buildings/06_urban.txt'
    # ---- plantation text: the misnamed "Automated Irrigation" (engines, fewer laborers) is tractor cultivation
    RENAMES['pm_automated_irrigation_plantation'] = 'Tractor Cultivation'
    for k in ('banana', 'coffee', 'cotton', 'sugar', 'tea', 'tobacco'):
        RENAMES[f'pm_automated_irrigation_plantation_for_{k}_plantation'] = 'Tractor Cultivation'
    RENAMES['pm_automated_irrigation_plantation_for_vineyard'] = 'Tractor Cultivation'
    NEW_TEXT['pm_automated_irrigation_plantation_desc'] = 'Tractors and powered implements do the field work with fewer hands.'
    # ---- script: parameters, irrigated share, AI bootstrap, on_actions
    def lv_sum(name, cond, blds=None):
        L = [f'{name} = {{', '\tvalue = 0']
        for bld in blds or WATER_BUILDINGS:
            pm = 'pm_irrigated_farm' if bld.endswith('_farm') else f'pm_irrigated_{bld[9:-11]}_plantation'
            lim = f'has_building = {bld}' + (f' b:{bld} = {{ has_active_production_method = {pm} }}' if cond else '')
            L.append(f'\tif = {{ limit = {{ {lim} }} add = b:{bld}.level }}')
        L.append('}')
        return '\n'.join(L) + '\n'
    out['common/script_values/cwp_agri_water_values.txt'] = BOM + HEAD_B + (
        '\n# state scope: levels of the farms and the cotton and sugar plantations, all and irrigated\n'
        + lv_sum('cwp_agri_state_farm_levels', False) + lv_sum('cwp_agri_state_irrigated_levels', True) +
        '\n# state scope: levels where irrigation pays most (wheat, rice, cotton, sugar): the AI bootstrap threshold\n'
        + lv_sum('cwp_agri_state_irrigable_levels', False, IRRIGABLE) +
        '\n# state_region scope: irrigated share of those levels, over every state of the region (FP 29.4)\n'
        'cwp_agri_region_irrigated_share = {\n\tvalue = 0\n\tevery_scope_state = { add = cwp_agri_state_irrigated_levels }\n'
        '\tdivide = {\n\t\tvalue = 0\n\t\tevery_scope_state = { add = cwp_agri_state_farm_levels }\n\t\tmin = 1\n\t}\n\tmax = 1\n}\n'
        '\n# state_region scope: factor for drought chance (FP 29.4); read by the drought hook once V4 passes\n'
        'cwp_agri_drought_irrigation_factor = {\n\tvalue = 1\n\tif = {\n\t\tlimit = { has_variable = cwp_agri_irrigated_share }\n'
        '\t\tsubtract = {\n\t\t\tvalue = var:cwp_agri_irrigated_share\n\t\t\tmultiply = cwp_agri_param_drought_irrigation_relief\n\t\t}\n\t}\n\tmin = 0\n}\n'
        '\n# country scope: irrigated levels, and the stored irrigated share summed over the states (x100), for the debug event\n'
        'cwp_agri_debug_irrigated_levels = {\n\tvalue = 0\n\tevery_scope_state = { add = cwp_agri_state_irrigated_levels }\n}\n'
        'cwp_agri_debug_irrigated_share_x100 = {\n\tvalue = 0\n\tevery_scope_state = {\n\t\tif = {\n'
        '\t\t\tlimit = { state_region = { has_variable = cwp_agri_irrigated_share } }\n'
        '\t\t\tadd = { value = state_region.var:cwp_agri_irrigated_share multiply = 100 }\n\t\t}\n\t}\n}\n')
    out['common/scripted_effects/cwp_agri_water_effects.txt'] = BOM + HEAD_B + (
        '\n# state_region scope: store the irrigated share (yearly, and at game start)\n'
        'cwp_agri_set_irrigated_share = {\n\tset_variable = { name = cwp_agri_irrigated_share value = cwp_agri_region_irrigated_share }\n}\n'
        '\n# state scope, yearly: each state of a split region writes the same value\n'
        'cwp_agri_yearly_state = {\n\tstate_region = { cwp_agri_set_irrigated_share = yes }\n}\n'
        '\n# country scope, yearly, AI only: bootstrap of the water supply. Irrigated needs water before a farm can switch\n'
        '# (required_input_goods), and no demand can appear before supply, so the AI starts one Irrigation Works at a time\n'
        '# where many farm levels have none, or where water is dear. Construction, not a PM choice, so V18 does not apply\n'
        'cwp_agri_ai_irrigation_works = {\n\tif = {\n\t\tlimit = {\n\t\t\tis_ai = yes\n\t\t\thas_technology_researched = chemical_synthesis\n'
        '\t\t\tNOT = {\n\t\t\t\tany_scope_building = {\n\t\t\t\t\tis_building_type = building_irrigation_works\n\t\t\t\t\tis_under_construction = yes\n\t\t\t\t}\n\t\t\t}\n'
        '\t\t\tany_scope_state = { cwp_agri_ai_works_candidate = yes }\n\t\t}\n'
        '\t\tordered_scope_state = {\n\t\t\tlimit = { cwp_agri_ai_works_candidate = yes }\n\t\t\torder_by = cwp_agri_state_irrigable_levels\n'
        '\t\t\tposition = 0\n\t\t\tcheck_range_bounds = no\n\t\t\tstart_building_construction = building_irrigation_works\n\t\t}\n\t}\n}\n')
    out['common/scripted_triggers/cwp_agri_triggers.txt'] = BOM + HEAD_B + (
        '\n# state scope: where the AI bootstrap may start Irrigation Works\n'
        'cwp_agri_ai_works_candidate = {\n\tis_incorporated = yes\n\tcan_construct_building = building_irrigation_works\n'
        '\tcwp_agri_state_irrigable_levels >= cwp_agri_param_ai_works_min_farm_levels\n'
        '\tOR = {\n\t\tNOT = { has_building = building_irrigation_works }\n'
        '\t\tsg:water ?= { state_goods_pricier > cwp_agri_param_ai_works_water_pricier }\n\t}\n}\n')
    out['common/on_actions/cwp_agri_on_actions.txt'] = BOM + HEAD_B + (
        '\non_yearly_pulse_state = { on_actions = { cwp_agri_on_yearly_state } }\n'
        'on_yearly_pulse_country = { on_actions = { cwp_agri_on_yearly_country } }\n'
        'on_game_started = { on_actions = { cwp_agri_on_game_started } }\n\n'
        'cwp_agri_on_yearly_state = { effect = { cwp_agri_yearly_state = yes } }\n'
        'cwp_agri_on_yearly_country = { effect = { cwp_agri_ai_irrigation_works = yes } }\n'
        'cwp_agri_on_game_started = { effect = { every_state_region = { cwp_agri_set_irrigated_share = yes } } }\n')
    # ---- debug event: irrigated levels
    ev = out['events/cwp_agri_debug_events.txt']
    ev = ev.replace('"\n\t\t}\n\t}\n}\n', ";irrigated_levels=[THIS.GetCountry.MakeScope.ScriptValue('cwp_agri_debug_irrigated_levels')|0]"
                    ";irrigated_share_x100_sum=[THIS.GetCountry.MakeScope.ScriptValue('cwp_agri_debug_irrigated_share_x100')|0]"
                    '"\n\t\t}\n\t}\n}\n', 1)
    out['events/cwp_agri_debug_events.txt'] = ev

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

def grain_mult(text):
    """{pm: goods_output_grain_mult} of every PM in text"""
    return {k: float(m.group(1)) for k, b in top_blocks(text).items()
            for m in [re.search(r'goods_output_grain_mult = (-?[\d.]+)', b)] if m}

def unlock_map(text):
    """{pm: [PMs one of which must be active]} from unlocking_production_methods"""
    r = {}
    for k, b in top_blocks(text).items():
        m = re.search(r'unlocking_production_methods = \{([^}]*)\}', b)
        if k.startswith('pm_') and m: r[k] = re.findall(r'\w+', m.group(1))
    return r

def employment_check(out):
    """every pop type of every farm, plantation and ranch keeps at least JOB_FLOOR jobs a level in every PM combination
    the engine allows (combinations that break an unlocking_production_methods requirement are skipped; 7e review)"""
    pm_text = '\n'.join(out.get(k, '') for k in (
        'common/production_methods/02_agro.txt', 'common/production_methods/04_plantations.txt',
        'common/production_methods/cwp_agri_secondary.txt', 'common/production_methods/cwp_agri_water.txt',
        'common/production_methods/cwp_agri_org.txt'))
    eff = pm_effects(pm_text)
    mult = grain_mult(pm_text)
    unl = unlock_map(pm_text)
    pl_pmg = open(os.path.join(MOD_ROOT, 'common/production_method_groups/04_plantations.txt'), encoding='utf-8-sig').read()
    groups, blds = pmgs_of(out['common/production_method_groups/02_agro.txt'] + '\n' + pl_pmg + '\n' +
                           out.get('common/production_method_groups/cwp_agri_water.txt', '') + '\n' +
                           out.get('common/production_method_groups/cwp_agri_org.txt', ''),
                           out['common/buildings/02_agro.txt'] + '\n' + out['common/buildings/04_plantations.txt'])
    worst, n, low_mult = {}, 0, (9, None)
    for b in sorted(blds):
        lists = [groups[g] for g in blds[b] if g in groups]
        for combo in itertools.product(*lists):
            cs = set(combo)
            if any(p in unl and not cs & set(unl[p]) for p in combo): continue
            n += 1
            tot = {}
            for pm in combo:
                for p, a in eff.get(pm, ({}, {}, {}))[2].items(): tot[p] = tot.get(p, 0) + a
            for p, a in tot.items():
                if a < worst.get((b, p), (1e9,))[0]: worst[(b, p)] = (a, combo)
            if b.endswith('_farm'):
                m = sum(mult.get(pm, 0) for pm in combo)
                if m < low_mult[0]: low_mult = (m, combo)
    bad = [(k, v) for k, v in worst.items() if v[0] < JOB_FLOOR]
    print(f'employment check: {n} allowed combinations over {len(blds)} buildings; minimum laborers / farmers:')
    for b in sorted(blds):
        lab = worst.get((b, 'laborers'), (None,))[0]; far = worst.get((b, 'farmers'), (None,))[0]
        others = min((v[0] for (bb, p), v in worst.items() if bb == b and p not in ('laborers', 'farmers')), default=None)
        print(f'  {b:34s} {lab if lab is not None else "-":>7} / {far if far is not None else "-":>7}   other pop types min {others if others is not None else "-"}')
    assert not bad, [(k, v[0], v[1]) for k, v in bad][:5]
    if mult:
        print(f'  lowest summed grain multiplier {low_mult[0]:+.2f} ({" ".join(low_mult[1])}): net grain stays positive')
        assert low_mult[0] > -1, low_mult
    if WATER_ENABLED:   # Irrigation Works: every Delivery x Drainage combination keeps its laborers
        for d, dr in itertools.product(DELIVERY, DRAINAGE):
            jobs = dict(d[4])
            for p, a in dr[3].items(): jobs[p] = jobs.get(p, 0) + a
            assert sum(jobs.values()) >= WORKS_JOBS - 50 and jobs['laborers'] >= JOB_FLOOR, (d[0], dr[0], jobs)
        print(f'  irrigation works: {len(DELIVERY) * len(DRAINAGE)} combinations, {WORKS_JOBS} jobs a level or more')
    return eff

def secondary_values(out):
    """weekly value a level each Secondary PM adds over No Secondary, at base prices, per crop and cultivation step
    (outputs - inputs + grain multiplier x the step's grain); a PM that pays on every step crowds out the main crop"""
    txt = out['common/production_methods/02_agro.txt'] + '\n' + out.get('common/production_methods/cwp_agri_secondary.txt', '')
    eff, mult, blocks = pm_effects(txt), grain_mult(txt), top_blocks(txt)
    groups, _ = pmgs_of(out['common/production_method_groups/02_agro.txt'], out['common/buildings/02_agro.txt'])
    print('\nsecondary PMs: weekly value added a level at base prices, by cultivation step (- = not allowed on that step):')
    for crop in CROPS:
        for pm in groups[f'pmg_secondary_building_{crop}_farm']:
            if pm == 'pm_no_secondary': continue
            i, o, _ = eff.get(pm, ({}, {}, {}))
            base = sum(a * COST[g] for g, a in o.items() if g != 'grain') - sum(a * COST[g] for g, a in i.items())
            unl = re.search(r'unlocking_production_methods = \{([^}]*)\}', blocks[pm])
            unl = set(re.findall(r'\w+', unl.group(1))) if unl else None
            row = []
            for s, l in enumerate(LADDER):
                ok = unl is None or f'{l[0]}_{crop}_farm' in unl or bool(unl & set(IRRIGATED))
                row.append(f'{base + mult.get(pm, 0) * crop_output(crop, s) * COST["grain"]:+6.0f}' if ok else '     -')
            print(f'  {crop:7s} {pm:28s} ' + ' '.join(row))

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

def nominal(rows, eff, goods, mult=None):
    """net nominal output of goods over history rows; grain output times (1 + the entry's summed goods_output_grain_mult)"""
    mult = mult or {}
    tot = {g: 0.0 for g in goods}
    for b, lv, pms in rows:
        m = 1 + sum(mult.get(pm, 0) for pm in pms)
        for pm in pms:
            if pm not in eff: continue
            i, o, _ = eff[pm]
            for g in goods: tot[g] += lv * (o.get(g, 0) * (m if g == 'grain' else 1) - i.get(g, 0))
    return tot

def report(mod, base, out):
    eff_new = employment_check(out)
    if WATER_ENABLED: secondary_values(out)
    eff_new.update(pm_effects(out['common/production_methods/04_plantations.txt']))
    mult_new = grain_mult(out['common/production_methods/02_agro.txt'] + out.get('common/production_methods/cwp_agri_secondary.txt', ''))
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
        a, b = nominal(rs, eff_old, G), nominal(rs, eff_new, G, mult_new)
        print(f'  {label}: net nominal per week before -> after: ' + ', '.join(f'{g} {a[g]:.0f} -> {b[g]:.0f}' for g in G))
    for crop in CROPS:
        rs = [r for r in farms if r[0] == f'building_{crop}_farm']
        a, b = nominal(rs, eff_old, ['grain']), nominal(rs, eff_new, ['grain'], mult_new)
        print(f'  {crop:7s} grain {a["grain"]:9.0f} -> {b["grain"]:9.0f} ({(b["grain"] / a["grain"] - 1) * 100:+.1f}%)' if a['grain'] else crop)
    a, b = nominal(farms, eff_old, ['grain']), nominal(farms, eff_new, ['grain'], mult_new)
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

SET_RE = re.compile(r'set_variable\s*=\s*(?:\{\s*name\s*=\s*)?(\w+)')
CHG_RE = re.compile(r'change_variable\s*=\s*\{\s*name\s*=\s*(\w+)')

def init_counters(out):
    """Before every change_variable, set the variable to 0 when absent, inline, so the init stays inside
    the same branch. Two causes: the engine's variable checker does not count change_variable as setting
    a variable (launch of 2026-11-26: 38 'used but never set' lines), and change_variable on an absent
    variable fails at run time even where a set_variable elsewhere names it (second launch of
    2026-11-26: 'Variable not of the value scope type. Type: empty' for cwp_agri_salinity_years and
    cwp_agri_grain_stock)."""
    txt = {k: v for k, v in out.items() if k.endswith('.txt')}
    fixed = set()
    def rep(m):
        n = m.group(1)
        fixed.add(n)
        return f'if = {{ limit = {{ NOT = {{ has_variable = {n} }} }} set_variable = {{ name = {n} value = 0 }} }} ' + m.group(0)
    for k, v in txt.items(): out[k] = CHG_RE.sub(rep, v)
    print(f'counters initialised before change_variable: {len(fixed)}')

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--mod', required=True); ap.add_argument('--base', default=BASE); ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    load_costs(a.mod)
    global MOD_ROOT
    MOD_ROOT = a.mod
    out = build(a.mod, a.base)
    report(a.mod, a.base, out)
    changed, left = text_files(a.mod)
    new_text = dict(NEW_TEXT); new_text.update(left)
    loc = BOM + 'l_english:\n\n# Generated by docs/economy-rebuild/tools/gen_agri.py (Module A, phase 7a): edit the generator, not this file.\n\n'
    loc += ''.join(f' {k}: "' + v.replace('\n', '\\n') + '"\n' for k, v in new_text.items())   # line breaks written as \n
    out['localization/english/cwp/economy/cwp_agri_l_english.yml'] = loc
    out[REPLACE_FILE] = BOM + 'l_english:\n\n# Generated by docs/economy-rebuild/tools/gen_agri.py (Module A, phase 7a): keys vanilla also defines.\n\n' + \
        ''.join(f' {k}: "{v}"\n' for k, v in VANILLA_TEXT.items())
    print(f'\ntext: {len(RENAMES) - len(left)} existing keys changed in place in {len(changed)} files; {len(new_text)} keys in cwp_agri_l_english.yml'
          + (f' (of which renamed keys not found elsewhere: {sorted(left)})' if left else ''))
    if POLICY_ENABLED: gen_agri_policy.patch_shared(a.mod, a.dry)
    if ORG_ENABLED: gen_agri_org.patch_shared(a.mod, a.dry, gen_agri_policy.rw)
    if CLIMATE_ENABLED: gen_agri_climate.patch_shared(a.mod, a.dry, gen_agri_policy.rw)
    init_counters(out)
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
