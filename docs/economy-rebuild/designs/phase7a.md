# Phase 7a design: fertilizer, the Fertilizer Plant, farm cultivation and mechanization

Chosen 2026-11-25 from three independent plans by a judge sub-agent that wrote none of them (AGENTS.md working rule 6). The winning plan follows unchanged; **the amendments at the end take precedence over it.**

## Phase 7a plan: Module A goods, the Fertilizer Plant, the farm cultivation ladder and mechanization

### 1. Summary of the design

Phase 7a adds the tradeable good `fertilizer` (cost 35). Its icon is `fertilizer.dds`, so `chemicals` moves to `dye.dds`. The vanilla key comes back, and with it two dormant `script_only` overrides in `unwanted_modifier_types.txt` that must be deleted.

A new `building_fertilizer_plant` (bg_heavy_industry, 3,000 jobs a level) has one Production PMG with four PMs: coke-oven ammonia, then Haber-Bosch, then an integrated NPK complex, then precision blends. Farm PMs are rewritten by one rerunnable generator, `tools/gen_agri.py`:
- **Cultivation.** The five existing cultivation PM keys of every grain farm are kept. Their values follow the FP 28.2 ladder: fertilizer replaces chemicals, chemicals stay only in the late herbicide and pesticide PMs, and output, labour and fertilizer response differ by crop (FP 26.1).
- **Mechanization.** The shared dryland mechanization PMG (wheat, maize, rye) is retuned to the FP 28.5 job cuts. Rice gets its own paddy mechanization PMG and millet its own sorghum and millet PMG.
- **Plantations.** Cultivation PMs switch most of their chemicals to fertilizer.
- **Employment check.** The generator checks every PMG combination and fails if any pop type goes negative. The mod can do that today (GM cultivation with precision machinery and intermodal containers leaves laborers at -440).

The 1946 history goes through one new chain step, `conv_agri.py`. It remaps the rice and millet mechanization PMs, checks every farm PM against the owner's 1946 technologies, and turns each country's surplus chemical-plant capacity into fertilizer plants. A plant's chemical demand falls by as much as its farms' new fertilizer demand rises, so the step can move capacity country by country at equal value and keep world supply of both goods near demand.

7a adds no scripted pass, law, static modifier or `on_action`, and creates neither `water` nor the Water PMG. Instead the generator holds switches and per-PM data columns that 7b (irrigation), 7c (soil drift) and 7e (farm organisation) fill in and rerun.

### 2. Object list

**Goods**

| Object | File | Fields |
|---|---|---|
| `fertilizer` (new, `# cwp_agri hook`) | `common/goods/00_goods.txt` | cost 35 [spec 5.1, FP 27.1]; category industrial; tradeable; prestige_factor 3, traded_quantity 14 (about 500 value) [default]; texture `goods_icons/fertilizer.dds` [default] |
| `chemicals` (changed) | same | texture `fertilizer.dds` -> `dye.dds` (in the mod's icon folder) [default]; so do the `chemicals` texticon in `gui/cwp_goods_texticons.gui` |

**Modifier types**
- `goods_input_fertilizer_add`, `goods_output_fertilizer_add`, `goods_input_fertilizer_mult`, `goods_output_fertilizer_mult` go in `common/modifier_type_definitions/cwp_goods_modifier_types.txt` as `REPLACE_OR_CREATE`, copying the ferroalloys block.
- **Required:** delete `TRY_REPLACE:goods_input_fertilizer_add` (line 3860) and `TRY_REPLACE:goods_output_fertilizer_add` (line 4000) from `unwanted_modifier_types.txt`. That file loads after `cwp_goods_*`, so the two entries would make the inputs `script_only` and fertilizer demand would silently do nothing. Main session only; record it under shared files touched.
- `building_fertilizer_plant_throughput_add` goes in `cwp_building_modifier_types.txt`.

**Building** `building_fertilizer_plant`, in new file `common/buildings/cwp_agri_fertilizer_plant.txt`:
- group `bg_heavy_industry` [FP 27.2; its urbanization is 1250 today, FP's "20" is the old scale];
- icon `building_icons/chemicals_industry.dds` (reused) [default]; `city_type = city`; `levels_per_mesh = 50`;
- `unlocking_technologies = { industrial_chemistry }`, as the chemical plant [default];
- `required_construction = construction_cost_high` [default]; `ownership_type = self`;
- `possible`: not `law_industry_banned`, copied from the chemical plant;
- `production_method_groups = { pmg_fertilizer_production }`.

**PMG** `pmg_fertilizer_production`, in new `common/production_method_groups/cwp_agri_fertilizer_plant.txt`. **PMs** in new `common/production_methods/cwp_agri_fertilizer_plant.txt`. Jobs per level are laborers 1,800, machinists 900, engineers 300 (3,000 [spec 5.3]); the later steps shift 300 laborers to machinists and engineers [default]. All amounts are [default] unless marked; inputs and techs follow FP 27.2.

| PM | Tech | Inputs | Fertilizer out | Icon |
|---|---|---|---|---|
| `pm_coke_oven_ammonia` | – | coal 15, industrial_minerals 8, electricity 5 | 60 | `ammonia_soda_process.dds` |
| `pm_haber_bosch_ammonia` | `intensive_fertilizer` [default; its tech text already describes Haber-Bosch] | natural_gas 20, industrial_minerals 8, electricity 10 | 120 (about 2x [FP]) | `nitrogen_fixation.dds` |
| `pm_integrated_npk_complex` | `bulk_petrochemical_production` (era 3) [default] | natural_gas 20, industrial_minerals 20, electricity 10, professional_services 3 | 160 | `chemical_fertilizers.dds` |
| `pm_precision_fertilizer_blends` | `designer_chemical_synthesis` (era 5) [default] | as NPK + electricity 15, digital_services 3 | 190 | `improved_fertilizer.dds` |

There is no automation PMG: the spec gives one PMG of 4 PMs. Weekly productivity is about 0.39, 0.93, 1.14 and 1.36, against the chemical plant's 0.52 to 0.81. The generator writes the balance comment.

**Farm cultivation**: the keys stay in `pmg_base_building_<crop>_farm`, generated into `common/production_methods/02_agro.txt`. PM keys are kept (no history or loc-key churn; 7c will read them with `has_active_production_method`). Only names and values change.

Output = F(crop) x (5 + (W − 5) x R(crop)), where W is the wheat value at each step [FP 28.2]: 5 / 20 / 60 / 110 / 205.

| PM (key kept) | Name | Tech | Inputs | Jobs, laborers / farmers |
|---|---|---|---|---|
| `pm_simple_farming_building_<c>` | Traditional Varieties | – | none | 2,700 / 300 |
| `pm_early_chemical_agriculture_<c>` | Improved Varieties | `chemical_synthesis` | fertilizer 3 | 2,500 / 350 |
| `pm_high_yielding_varieties_<c>` | High-Yielding Varieties (maize: Hybrid Maize; millet: Hybrid Sorghum and Millet) | `intensive_fertilizer` | fertilizer 8 | 2,400 / 300 |
| `pm_no_tillage_agriculture_<c>` | Conservation Farming (No-Till) | `no_tillage_agriculture` | fertilizer 10, chemicals 3 | 2,300 / 300 |
| `pm_early_genetic_modification_<c>` | Genetically Modified Crops | `genetically_modified_crops` | fertilizer 10, chemicals 3, pharmaceuticals 3 | 2,200 / 300 |

- The techs and inputs are [FP 28.2].
- The jobs fall about 5% a step [FP 28.5 "5-10%"]; the laborer/farmer split is [default].

Crop profile (FP 26.1 qualitative; the numbers are [default]):

| Crop | F | R | Jobs | Traditional to GM output |
|---|---|---|---|---|
| wheat | 1.0 | 1.0 | as above | 5 / 20 / 60 / 110 / 205 |
| rye | 0.9 | 0.7 | as above | 4.5 / 14 / 39 / 71 / 131 |
| maize | 1.0 | 1.2 | as above | 5 / 23 / 71 / 131 / 245 |
| millet | 0.8 | 0.6 | as above | 4 / 11 / 30 / 54 / 99 |
| rice | 1.3 | 1.0 | x4/3 (paddy; 4,000 at Traditional) | 6.5 / 26 / 78 / 143 / 266 |

The generator prints 1946 world grain output before and after; the hand estimate is about −2%. It asserts the change stays within ±5%.

**Mechanization** (FP 28.5; all three PMGs share `pm_manual_harvesting`)

Dryland: `pmg_agricultural_mechanization`, keys kept, on wheat, maize and rye. Display name "Dryland Mechanization".

| PM | Tech | Inputs | Grain + | Jobs cut |
|---|---|---|---|---|
| `pm_early_mechanized_harvesting` | `agricultural_mechanization` [default; today an empty block, which looks accidental] | tools 1, engines 1, refined_fuel 1 | 7 | −450 L (−15%) |
| `pm_high_powered_self_propelled_machinery` | `no_tillage_agriculture` (existing) | tools 2, engines 3, refined_fuel 3 | 9 | −1,088 L (−25%) |
| `pm_integrated_electronic_systems` | `genetically_modified_crops` (existing) | as today (adds electronics) | 35 | −1,470 L (−20%) |
| `pm_precision_farming_machinery` | `programmable_industrial_robots` (existing) | tools 15, engines 10, electronics 10, refined_fuel 10, computers 5, **digital_services 5** (replaces telecommunications 10 [FP]) | 140 | −1,540 L, −236 F (−20%) |

The cuts are cumulative against a 3,000-job level.

Paddy: new `pmg_paddy_mechanization`, rice only.
- `pm_power_tillers_and_transplanters`: `agricultural_mechanization`; tools 1, engines 1, refined_fuel 1; grain +3; −400 L (−10% of 4,000).
- `pm_paddy_combine_harvesters`: `no_tillage_agriculture`; tools 2, engines 2, refined_fuel 2; +12; −940 L (−15%).
- `pm_precision_paddy_farming`: `programmable_industrial_robots`; tools 5, engines 3, electronics 2, computers 2, digital_services 2; +50; −1,246 L (−10%).

Sorghum and millet: new `pmg_millet_mechanization`, millet only.
- `pm_animal_traction_and_tools`: no tech; tools 2; +4; −150 L (−5%).
- `pm_small_tractors`: `agricultural_mechanization`; tools 1, engines 1, refined_fuel 1; +15; −578 L (−15%).
- `pm_precision_millet_farming`: `programmable_industrial_robots`; inputs as precision paddy; +60; −941 L (−15%).

The job percentages are [FP]; the techs, inputs and outputs of the two new PMGs are [default].

**Transportation, retuned.** `pm_intermodal_containers_agro` laborers go from −1,120 to −560, equal to hauling trucks [default]. This is needed for the employment check. 1946 is unaffected, since no 1946 entry uses containers.

**Employment check** (in `gen_agri.py`, asserted on every `--dry` and write): for every building and every combination of PMs across its PMGs, each pop type's total is at least 50. 7b and 7e add their PMGs to the same check.

**Plantations**: 28 cultivation PMs in `common/production_methods/04_plantations.txt`, generated from the pre-7a file. Each chemicals input is split [default], outputs unchanged [FP 26.3]:

| PMs | Chemicals before | After |
|---|---|---|
| `pm_pesticides_*` | 5 | fertilizer 3 + chemicals 2 |
| `pm_crop_sanitation_*` | 5 | fertilizer 4 + chemicals 2 |
| `pm_disease_resistant_crops_*` | 10 | fertilizer 6 + chemicals 4 |

Harvesting and transport PMs are unchanged.

**Ranches (FP 32)**: no change in 7a. They already buy grain (slaughterhouses 5, mechanized slaughtering 5, feeding operations 10, hormone treatment 10), which is FP 32's "no feed good" rule. The FP 3/10/15 amounts are calibration, so phase 12; the meat weights in pop needs go to 7d or 12 [default].

**PMG display names**
- `pmg_base_building_<crop>_farm` becomes "Cultivation". These keys live in the replace tree.
- Plantation `pmg_base_building_*` become "Cultivation".
- `pmg_paddy_mechanization` "Paddy Mechanization"; `pmg_millet_mechanization` "Sorghum and Millet Mechanization"; `pmg_fertilizer_production` "Production".

**Urbanization table**: `'fertilizer': (4, 14)` [spec 6.2, FP App. B] goes in `GOODS` of `tools/gen_econ_passes.py` with `# cwp_agri hook`; then rerun it.

**Technology hooks**: no new technologies. Unlocks as above, and the tech descriptions stay as they are (the `intensive_fertilizer` text already fits).

**Law hooks, static modifiers, script values, scripted effects**: none in 7a. Every number in 7a is a production method or goods field, and those cannot be script values; the generator's data tables are where they are tuned. `cwp_agri_parameters.txt` is created by the first scripted system (7b or 7c).

**Localization**
- New file `localization/english/cwp/economy/cwp_agri_l_english.yml`: `fertilizer_desc` ("Nitrogen, phosphate and potash fertilizers..." [FP 5.2]), the building, its desc and `_lens_option`, the PMG and PMs of the plant, the new mechanization PMGs and PMs with descs, the cultivation PM names and descs (moved here from `cwp/production_methods/cwp_production_methods_agro_l_english.yml`, deleted there), `goods_input/output_fertilizer_mult`, `building_fertilizer_plant_throughput_add`.
- Vanilla-defined keys: `fertilizer` and `goods_input/output_fertilizer_add` already have vanilla text, so they are left alone. The `pmg_base_building_*` renames go to `localization/english/replace/economy/cwp_agri_l_english.yml` and are deleted from the old replace file.
- American spelling throughout (`docs/agents/loc-style.md`: "Fertilizer", "Mechanization"). Established terms only: high-yielding varieties, hybrid maize, no-till, Green Revolution in the HYV desc. No real plants or people named, so no unchecked facts.

### 3. Changes to existing objects and the 1946 history

**Buildings** (`common/buildings/02_agro.txt`, PMG lists generated):
- wheat, maize, rye: Cultivation, `pmg_agricultural_mechanization`, Secondary, Transportation;
- rice: Cultivation, `pmg_paddy_mechanization`, Secondary, Transportation;
- millet: Cultivation, `pmg_millet_mechanization`, Secondary, Transportation.

That is four PMGs as today. The order leaves a comment slot for Water (7b) after Cultivation and for Farm Organisation (7e) after Mechanization. Plantations keep their 3 PMGs; ranches and subsistence buildings are untouched.

**Chemicals as fertilizer**: no farm or plantation cultivation PM uses chemicals as fertilizer any more. The chemical plant (`pmg_base_fertilizer`, a misleading vanilla key) is not changed.

**History** (chain step 6, `agri` = `tools/conv_agri.py`, after `tourism_traits`). Counts measured on the current tree:
1. **Farms**: 333 entries (wheat 119, rice 70, maize 41, millet 50, rye 53); entry count unchanged.
   - Rice `pm_early_mechanized_harvesting` (24 entries, 95 levels) becomes `pm_power_tillers_and_transplanters`.
   - Millet (27 entries, 49 levels) becomes `pm_small_tractors`.
   - Each falls back to the manual or animal-traction step where the owner lacks `agricultural_mechanization`.
   - Dryland early mechanization whose owner lacks `agricultural_mechanization` becomes `pm_manual_harvesting`: about 16 entries, from a rough check.
   - Cultivation keys are unchanged. Each PM is validated against the owner's 1946 techs (tier effects in `00_starting_inventions.txt` plus explicit `add_technology_researched`, read from the pristine commit) and downgraded to the highest unlocked step if needed; the rough check found 0 (136 improved-varieties and 7 HYV entries, all owners holding the tech).
   - Prints per crop and PM: entries, levels, jobs before and after.
2. **Plantations**: 678 entries; keys unchanged; validation only.
3. **Fertilizer plants**, per country:
   - D = 1.05 x the fertilizer demand of its farms and plantations at the new PM values. Rough 1946 world figure: about 3,340 from farms plus 11,480 from plantations = about 14,800 a week.
   - ΔC = the chemicals its farms and plantations no longer buy. World: about 5,400 + 11,500 = about 16,900, a third of today's roughly 50,400 chemicals output.
   - In countries with chemical plants (209 entries, 1,418 levels), chemical plant levels worth ΔC (largest remainder over the country's states) are removed. Fertilizer plant levels covering D at that country's best unlocked PM (coke-oven except the few countries with `intensive_fertilizer`) go into the same states, owned by the chemical entry's first owner, one entry per state.
   - Countries with fertilizer demand and no chemical plants import, as they imported chemicals before.
   - Expected: about 470 chemical levels removed; about 250 fertilizer levels in about 120 to 180 new entries (at most 209); jobs about −470k chemicals, about +750k fertilizer.
   - Prints world and top-10-country supply and demand before and after for fertilizer, chemicals, grain, industrial_minerals, coal, natural_gas and electricity, plus levels, entries and ownership entries.
4. **Check**: strip the fertilizer blocks, chemical `levels=` lines and mechanization PM names, and the history diff must be empty otherwise, as `conv_urban_center` did.

### 4. Generators, tools and order of work

**Tools**
- **New `tools/gen_agri.py`**, modelled on `gen_mines.py`. It takes `--base <commit>`: the commit where 7a starts, **not** the history pristine `16f95f818`, because phase 1's `conv_inputs.py` already changed `02_agro.txt` (ferroalloys in fences). From that base it copies the ranch, secondary and transport PMs verbatim, apart from the intermodal retune.
  - Tables: `CROPS` (F, R, job scale, mechanization PMG, `hyv_needs_water`, `soil_drift` per PM, `water_pmg`), `LADDER`, `MECH`, `PLANT_SPLIT`, `FERT_PMS`, plus the switches `WATER_ENABLED = False` (7b) and `ORG_PMS = {}` (7e).
  - It writes the 02 and 04 PM, PMG and building files, the three `cwp_agri_fertilizer_plant.txt` files and the two `cwp_agri` loc files, prints the PM table with balance comments and runs the employment check.
- **New `tools/conv_agri.py`**: the chain step. It imports `gen_agri` tables (one source of numbers) and `read`, `write`, `blocks` from `conv_mines`; registered in `chain.py` `STEPS`.
- **Edited**: `gen_econ_passes.py` (fertilizer row); `chain.py`.

**Order** (each step ends in a commit with a check):
1. Merge `origin/CWP2`. If history changed, move the pristine and rerun the chain. Record the 7a base commit in PROGRESS. *Check: clean tree, chain rerun shows no diff.*
2. Inventory: grep vanilla's loaded folders and the mod for `fertilizer` and list each revived reference: vanilla `named_colors/00_goods_colors.txt` (colour, wanted), `messages/01_event_messages.txt`, `customizable_localization/99_fr|ru`, the mod's `treaty_articles/13_goods_transfer.txt` (`?=`), `00_victoria_scripted_triggers.txt:494`; `mobilization_option_chemical_weapons` is already `REPLACE`d. Grep the cultivation and mechanization keys too. *Check: list in PROGRESS; nothing harmful.*
3. Good, modifier types (including the `unwanted` deletion), chemicals icon and texticon, loc. *Check: `check_mod.py` on the touched paths is clean; `grep -c "TRY_REPLACE:goods_.*fertilizer" unwanted_modifier_types.txt` gives 0.*
4. `gen_agri.py --dry`, then write. *Check: employment check passes; balance comments printed; diff limited to 02/04 PM, PMG and building files and the new cwp_agri files.*
5. `gen_econ_passes.py` rerun. *Check: the diff only adds fertilizer reads.*
6. `conv_agri.py` in the chain: `chain.py --mod . --pristine 16f95f818 --dry`, then a real run. *Check: printouts pasted into PROGRESS; strip-and-compare empty.*
7. Key check: every new `pm_`/`pmg_`/`building_` key in the generated files has loc; every referenced key (goods, techs, icons) exists in the mod. Run `check_doc_facts.py`; update `.claude/rules/economy.md` (fertilizer good, the 7a generator owns 02/04 files) and PROGRESS ([default] table, chain step 6, shared files).
8. Independent review sub-agent (diff `7a-base..HEAD`), then fixes. Then the user's launch (section 6). Status `launched` and then `checkpoint pending`; the observer run comes after 7a or batched with 7b, per the user.

### 5. Hooks left for 7b to 7g

| Phase | 7a creates now | 7a does NOT create, and why |
|---|---|---|
| 7b water | `CROPS[*].hyv_needs_water` (wheat, rice) and `water_pmg` (5 farms; cotton and sugar plantations) columns; the `WATER_ENABLED` switch; a slot comment in the building PMG lists; the employment check covering any added PMG | **No `water` good, no Water PMG, no placeholder.** An Irrigated PM can't exist without `water`; a one-PM "Rain-fed" group is a dead slot on every farm panel; and `unlocking_production_methods` can't name a PM that doesn't exist. Cost: in 7a wheat and rice HYV is available rain-fed, as in the mod today, and the requirement arrives with the switch. No 1946 farm sits on wheat or rice HYV except 12 wheat levels (owner has the tech); 7b's irrigation history step handles them. 7b also adds the water urbanization row (2/4), the stage-label sector, the dam's Reservoir Use PMG, and should rename the display of `pm_automated_irrigation_plantation` (a harvesting PM named "irrigation") |
| 7c soil | `soil_drift` per cultivation PM in the table [FP 31.2]: +0.5 / 0 / −1.0 / +1.0 / −0.5. Cultivation PM keys stay stable for `has_active_production_method` counts | `cwp_agri_parameters.txt`, traits, variables: 7c is the first consumer and creates them from the table |
| 7d policy | `fertilizer` good; `building_group_bg_agriculture_*` already exists for law throughput | Law group, Grain Reserve, food security, meat weights |
| 7e organisation | `ORG_PMS` table and switch; slot after Mechanization; the employment check (Smallholdings "farmers only" can't hold under laborer-based mechanization cuts unless 7e moves cuts to farmers: flag for 7e) | Farm Organisation PMG (needs the land-law lock design, V18) |
| 7f climate | Per-crop groups `bg_<crop>_farms` already exist | `building_group_bg_<crop>_farms_throughput_add` modifier types (7f defines them) |
| 7g | – | – |
| Phase 10 | – | AI rules (mechanize when unemployment is low; fertilizer goods stances in `ai_strategies`) |
| Phase 12 | – | Yield calibration; teach `gdp-calibration/model.py` fertilizer |

### 6. Acceptance checks

**Commands**
- `python ".claude/tools/check_mod.py" common/goods common/buildings common/production_methods common/production_method_groups common/modifier_type_definitions gui/cwp_goods_texticons.gui localization/english/cwp/economy localization/english/replace/economy`: no errors.
- `python docs/economy-rebuild/tools/gen_agri.py --mod . --base <7a base> --dry`: "employment check: N combinations, min laborers ≥50, min farmers ≥50"; 1946 grain change within ±5%.
- `python docs/economy-rebuild/tools/chain.py --mod . --pristine 16f95f818`: step `agri` prints:
  - 333 farm entries before and after;
  - the remaps (about 24 rice and 27 millet entries);
  - about 16 dryland downgrades and 0 cultivation downgrades;
  - fertilizer world supply/demand about 1.05;
  - chemicals supply/demand within 5% of the pre-7a ratio;
  - new fertilizer entries at most 209;
  - industrial_minerals and coal demand changes printed.
- `grep -n "goods_input_chemicals_add" common/production_methods/02_agro.txt`: only in the no-till, GM and ranch PMs.
- `grep -rn "pm_early_mechanized_harvesting" common/history/buildings` on rice and millet farms: 0.

**Launch for the user** (1946, playing the USA, one month):
1. error.log: no new lines over the phase 6 baseline. Any line naming `fertilizer`, `cwp_agri`, `paddy`, `millet_mechanization`, `power_tillers`, `small_tractors` or `fertilizer_plant` is from 7a.
2. A Kansas wheat farm: groups Cultivation / Dryland Mechanization / Secondary / Transportation; Improved Varieties buys Fertilizer 3. A Bengal rice farm (as India) shows Paddy Mechanization.
3. Build menu: Fertilizer Plant with 4 PMs, Haber-Bosch greyed out with its tech.
4. Market after a month: fertilizer and chemicals within about ±30% of base, no farm with a fertilizer shortage icon in the USA, UK or India; grain price close to the phase 6 launch.
5. Screenshots of the farm panel and the fertilizer market line.

### 7. Risks and open questions

**For the user**
1. Keep the Secondary (orchards) PMG? FP 28.1 lists five groups without it; keeping it makes six by 7e. [default: keep]
2. Should 1946 chemical capacity be moved into fertilizer plants per country? The alternative is leaving fertilizer short at start, which collapses improved farms. [default: move]
3. Change chemicals' icon to `dye.dds`? [default: yes]

**Decided as [default]**: all numbers in section 2; gating early mechanization on `agricultural_mechanization`; halving the containers cut; the plantation splits; the fertilizer plant's techs.

**Risks**
- The `unwanted_modifier_types.txt` entries fail silently if they are not deleted.
- Per-market fertilizer shortages: the converter prints the top countries; colonies import.
- The industrial minerals supply was sized by `gen_mines` from pristine sulphur demand, and phosphate and potash caps were never added (PROGRESS line 113, still no source). Watch IM prices.
- Saves made in 7a carry wheat and rice HYV that 7b will invalidate (dev only).
- The engine's behaviour for a history PM the owner can't use is avoided by the converter, not tested.

### 8. Assumptions and what I could not confirm

- [VERIFY] Vanilla `gui/goods_texticons.gui` loads (the mod has no same-name file) and provides `@fertilizer!`.
- [VERIFY] Load order: `unwanted_modifier_types.txt` `TRY_REPLACE` wins over `cwp_goods_*` `REPLACE_OR_CREATE`. Removing the entries is safe either way.
- [VERIFY] What the engine does with a history `activate_production_methods` PM the owner lacks the tech for: fallback or log line.
- The 1946 counts (fertilizer demand about 14,800; about 470 chemical levels; about 16 dryland downgrades) come from a rough regex pass over the current history (nominal, full employment). The converter's own printout replaces them.
- `pm_manual_harvesting` in three PMGs, and a PM shared across groups in general, is [GAME by mod use]: `pm_no_secondary` and `pm_manual_transportation_agro` already are.
- `unlocking_production_methods` across PMGs (for 7b) is [GAME]: the mod uses it 19 times, for example aluminum.
- Era dates of the techs are assumed from their file order (era_1 is about 1946).
- The vanilla dormant `fertilizer` references were judged by reading single lines, not tested.
- The engine names used are all in spec 4.1 or the guide reference: `goods_input/output_<good>_add`, `building_employment_<pop>_add`, `building_throughput_add`, `state_pollution_generation_add`, `unlocking_production_methods`, `has_active_production_method`.

### Critical Files for Implementation
- common/production_methods/02_agro.txt
- common/production_methods/04_plantations.txt
- common/modifier_type_definitions/unwanted_modifier_types.txt
- docs/economy-rebuild/tools/gen_mines.py
- docs/economy-rebuild/tools/chain.py

---

## Amendments from the judge (take precedence)

1. **Shared-file hooks** (from another plan), each tagged `# cwp_agri hook`:
   - `common/laws/00_economic_system.txt` (`law_industry_banned` on_activate): also remove `building_fertilizer_plant`.
   - `common/scripted_effects/cwp_ai_effects.txt`: `cwp_ai_close_empty_building = { TYPE = building_fertilizer_plant }`, and `cwp_ai_plan_industry = { GOODS = fertilizer BUILDING = building_fertilizer_plant INPUT = natural_gas }` (natural gas is the main input from Haber-Bosch on) [default].
   - `common/ai_strategies/01_admin_strategies.txt`: `building_fertilizer_plant = wants_to_have` beside each `building_chemical_plants`.
   - `events/decree_events_02.txt`: beside `building_chemical_plants`.
   - `common/scripted_triggers/zz_vanilla_scripted_triggers.txt`: the heavy-industry triggers that name the chemical plant (main session only).
2. **Debug event** `cwp_agri_debug.1` (pattern of `cwp_econ_debug.1`): logs fertilizer and chemicals supply and demand as `CWP_AGRI` lines.
3. **Vanilla-reference inventory** for the revived `fertilizer` key (`00_victoria_scripted_triggers.txt:494`, `treaty_articles/13_goods_transfer.txt`, the chemical-weapons mobilization option, customizable loc): list in PROGRESS.
4. **Ranch grain from FP 32** [default]: `pm_slaughterhouses` 3, `pm_mechanized_slaughtering` (feedlots) 10, `pm_concentrated_animal_feeding_operations` 15 + pharmaceuticals 2, `pm_hormone_treatment` 15 (today 5/5/10/10).
5. **Crop factors:** keep this plan's FP-faithful profile, with the world grain +-5% assertion, and print the 1946 change per crop.
6. **Fertilizer plant productivity:** size `pm_coke_oven_ammonia` near the chemical plant's (about 0.54 per worker-week, not 0.39), so converted 1946 plants are not less profitable than the plants they replace [default].
7. **Phosphate and potash** (PROGRESS, phase 1 note "revisit in 7a"): still no source; add nothing, watch the industrial minerals price.
8. **Facts corrected by the judge:** chemical plants in 1946 are 215 entries and 1,425 levels (6 entries name no base PM and take the default: the converter must handle them); 6 countries hold `intensive_fertilizer` in 1946 (ARG, GBR, PEU, PRG, SWE, URU) and own all 7 HYV entries; plantations are 678 entries, 5,511 levels; the gate on `pm_early_mechanized_harvesting` (`agricultural_mechanization`) is new (the block is empty today) [default].
9. **Base commit:** the generator reads farm and plantation files from the 7a start commit (phase 1 changed `02_agro.txt`), while history still runs through the chain from `16f95f818`.

## User questions (none blocks 7a)
- Six farm PMGs after 7b and 7e (the mod's Secondary PMG) against the locked "five" [default: keep six].
- 1946 fertilizer supply by converting chemical-plant capacity per country [default: yes].
