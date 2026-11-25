# Phase 7b design: water, irrigation, drainage, multipurpose dams, drought, extra Secondary PMs

How this was chosen:
- Three `Plan` agents drafted independently from one brief (2026-11-25). The brief included the user's decisions: keep six farm PMGs, proceed with 7b, and add Secondary PMs "for the farm buildings in general".
- A judge agent that wrote none of the drafts scored them: 39.5 / 39 / 34. It picked the plan below and listed amendments, which overrule the plan's text where they disagree.
- The main session checked the judge's main correction itself: all 53 `pm_automated_irrigation_plantation` entries have owners with `agricultural_mechanization` at the pristine commit `16f95f818`.

## Amendments (judge, 2026-11-25): these win over the plan below

1. **Plantation technology gap: none.** All 53 entries are valid (MEX gets the technology through `effect_starting_production_technologies_tier_2`; the others have it in their history files). The PROGRESS note on the gap was wrong and is corrected. The chain step keeps a general check of plantation and ranch PMs against `techs_by_tag` and expects 0 fixes. It still reports the one ranch on `pm_refrigerated_storage_building_livestock_ranch`.
2. **Core list.** Add `STATE_LOWER_EGYPT`. That state-region file starts with a BOM, so the parser must strip it before matching `^STATE_`. The 1946 irrigated set is the union of the frozen TSV and every region with one of these map traits:
   nile_river, indus_river, indus_valley, tigris_river, euphrates_river, mesopotamian_floodplain, rio_grande_river, central_valley, murray_darling_basin, ganges_river, bengal_delta, cauvery_delta, yangtze_river, pearl_river, yellow_river, the_red_basin, po_river, kanto_plain, honam_plain, nara_basin, longitudinal_valley, mekong_delta, chao_phraya_delta, irrwaddy_delta.
3. **`bg_irrigation` stays a root group.** The reason is [GAME]: vanilla's `common/building_groups/00_building_groups.txt` header (lines 13-14) says an unset land_usage is inherited from the parent. Under `bg_agriculture` the works would take arable land. Under `bg_extraction` they would inherit extraction laws and penalties. Add `bg_irrigation` to `gen_econ_yearly.py` `SECTORS['agriculture']`.
4. **Gate Irrigated on water.** Add `required_input_goods = water` to the three Irrigated PMs. It is a vanilla field, used 30 times with the local good electricity; testing it with water is V21. Fallback: drop the line.
   - The AI bootstrap stays and is now necessary.
   - No `cwp_ai_close_empty_building` hook for the works: it could close bootstrap works before farms switch [default].
5. **No `ai_value` on the drainage PMs.** The law lock is enough.
6. **Drainage lock and the 1946 setting.** The lock uses both laws (`law_regulatory_bodies law_worker_protections`), as in `gen_mines.py` ENV. In 1946, Drainage Channels goes on every works entry. It is valid under every law, so no law parsing is needed [default]; the AI may drop it where No Drainage is allowed (V18).
7. **Drought share from day one.** Initialise `cwp_agri_irrigated_share` in `on_game_started` over every state region, then recompute it yearly. The share counts levels, as FP 29.4 states.
8. **Water good icon.** Use a goods-format icon, `gfx/interface/icons/goods_icons/fish.dds` (vanilla; no mod good uses it) [default].
9. **Text for `goods_output_grain_mult`** already exists (`cwp_goods_io_modifiers_l_english.yml:34-35`). Add only the `REPLACE_OR_CREATE` display block.
10. **`tradeable`.** Spec 5.1 says `local = yes, tradeable = no`. 7b follows the phase 2 default (no `tradeable = no`, like electricity). This deviation is recorded as a [default] row.
11. **New tests:**
    - V21: `required_input_goods` with a local good, including behaviour under a shortage.
    - V22: what happens to HYV when Irrigated is switched off.
    - V23: a positive `goods_output_<good>_mult` from a PM, and whether multipliers add (Irrigated +0.4 with Double Cropping +0.3).
    - V4 is the drought hook; the hook line goes in only once it passes.
12. **Q5:** 1946 multipurpose dams stay Power Only [default]. 193 dam entries.
13. **Dam water.** Multipurpose gives +40 water for −14 electricity: 600 against 420 at base prices. The AI picks it wherever water sells near base price. That is emergent; watch for a water glut in the observer run.

## Extra Secondary PMs (consolidated by the judge; these replace section 4 of the plan)

All of them take land through `unscaled goods_output_grain_mult`, so net grain can never go negative. Outputs are workforce-scaled. All numbers are [default].

| Key and name | Farms | Tech and gate | Effect per level | Jobs | Icon |
|---|---|---|---|---|---|
| `pm_double_cropping` "Double Cropping" | wheat, rice, maize | `intensive_fertilizer`; `unlocking_production_methods = { pm_irrigated_farm }` | grain mult +0.3; fertilizer 3, water 5 | +300 laborers | `agriculture/seed_development_farming_base.dds` (mod) |
| `pm_sugar_beet` "Sugar Beet" | rye, wheat | – | grain mult −0.3; sugar 8 | – | `sugar_beets.dds` (vanilla) |
| `pm_dairy_farming` "Dairy Farming" | rye, wheat | `refrigeration` | grain mult −0.4; meat 3, groceries 6 | +100 farmers | `agriculture/intensive_grazing.dds` (mod) |
| `pm_mixed_crop_livestock` "Mixed Crop-Livestock Farming" | maize, millet | – | grain mult −0.4; meat 5 | – | `simple_ranching.dds` (vanilla) |
| `pm_rice_fish_culture` "Rice-Fish Culture" | rice | – | grain mult −0.2; meat 4 | – | `simple_fishing.dds` (vanilla) |

Also, the five existing Secondary PMs change: `pm_potatoes`, apple, citrus, fig (rice) and fig (millet) go from `goods_output_grain_add` −10 (rice −30) to `unscaled goods_output_grain_mult = -0.3`. On Traditional farms, 61 of the 167 history entries with one of them had negative net grain.

Rejected:
- Market Gardening: duplicates orchards and bypasses the food industry.
- Cotton Rotation: undercuts plantations.
- Oilseeds: no such good.
- Agroforestry: moved to 7c.

## The chosen plan

## Plan: water, Irrigation Works, the Water PMG, HYV irrigation, multipurpose dams, drought, drainage (plus extra farm Secondary PMs)

### 1. Summary

Phase 7b adds the local good `water` (cost 15). It comes from a new capped building, `building_irrigation_works`, in a new root group `bg_irrigation`, and from a new Reservoir Use PMG on the existing hydroelectric dam.

- **Farms and plantations.** Every grain farm, and the cotton and sugar plantations, get a Water PMG with two PMs. Rain-fed is the default. Irrigated buys 10 water a level and gives +40% of the building's main crop, written as `goods_output_<crop>_mult = 0.4`.
- **HYV.** Wheat and rice High-Yielding Varieties get `unlocking_production_methods = { pm_irrigated_farm }`.
- **Irrigation Works.** Two PMGs: Delivery (Gravity Canal Irrigation, Lift Irrigation, Sprinkler and Drip Irrigation) and Drainage (No Drainage, Drainage Channels, Tile Drainage).
- **Drainage lock (V18).** No Drainage is disallowed by law, using the same proxy laws as the mines' Environment and Safety PMG. It has no in-game consequence until 7c adds salinity.
- **Caps.** Irrigation potential is written into `capped_resources` of every farming state region by a new chain step, `agri_water`. The cap comes from arable land times a class factor read from the map's state traits, plus a frozen list of historically irrigated regions.
- **1946 history.** The same step puts farms (Improved Varieties or better) and every cotton and sugar plantation in the listed regions on Irrigated. It sizes government-owned Works on Gravity Canals and Drainage Channels for 1.05 times their water demand. It lowers the one wheat HYV entry (La Pampa, rain-fed) to Improved Varieties. It also fixes the 53 plantation entries on `pm_automated_irrigation_plantation` whose owner lacks the technology.
- **Drought.** A yearly state pass stores each region's irrigated share. Drought's `chance` is multiplied by (1 − 0.5 × share) if V4 passes; if it fails, the variable stays for 7f.
- **AI bootstrap.** A small yearly rule starts government construction of Works so that water can exist before farms ask for it.
- **Generator.** Everything database-side comes from `gen_agri.py` (`WATER_ENABLED = True`). New objects go in `cwp_agri_*` files; shared files get only tagged hook lines.
- **Secondary PMs.** Six new PMs (Double Cropping, Market Gardening, Dairy Farming, Sugar Beet, Mixed Crop-Livestock Farming, Cotton Rotation) and a fix to the existing orchards so they can no longer push a Traditional farm's grain output below zero.

### 2. Object list

Marks: [FP §x], [spec §x], [default] (chosen here, open to correction), [GAME], [VERIFY].

#### Goods

| Key | File | Fields |
|---|---|---|
| `water` (`# cwp_agri hook`) | `common/goods/00_goods.txt` | cost 15, category staple, `local = yes` [spec 5.1, FP 29.1]. No `tradeable = no`, following the mod's electricity and public-service pattern [default]. prestige_factor 1 [default] |

- **Icon:** no water icon exists. Reuse `gfx/interface/icons/production_method_icons/agriculture/advanced_irrigation_farming_base.dds` [default, VERIFY how it looks in the market panel; fallback `goods_icons/fish.dds`].
- **Text icon:** add `water` to `gui/cwp_goods_texticons.gui` (`# cwp_agri hook`).
- **Modifier types:** `goods_input_water_add`, `goods_output_water_add`, `goods_input_water_mult`, `goods_output_water_mult` as `REPLACE_OR_CREATE` in `common/modifier_type_definitions/cwp_goods_modifier_types.txt`, copying the fertilizer block (lines 1266-1300).
- **Display blocks:** also add `REPLACE_OR_CREATE:goods_output_grain_mult` (percent=yes). The type is generated by the engine for every good [GAME per the reference header] but has no display block yet. `goods_output_fabric_mult` and `goods_output_sugar_mult` already have blocks (lines 257, 1168).
- **Check:** `unwanted_modifier_types.txt` has no water or grain_mult entry (grep found none).
- **Loc:** no vanilla or mod key named `water` exists, so `water` and `water_desc` go in the new-key file.

#### Building group

`bg_irrigation` in `common/building_groups/00_building_groups.txt` (`# cwp_agri hook`):
- Root group, **no parent**: `category = rural`, `lens = agriculture`, `capped_by_resources = yes`, `urbanization = 500` [spec 5.2], `infrastructure_usage_per_level = 1` [default], `cash_reserves_max = 25000`, `should_auto_expand = { default_auto_expand_rule = yes }`, `construction_efficiency_modifier = yes`, no `economy_of_scale` [default].
- Why a root group: spec 5.2 warns that Works must not take arable land. `bg_agriculture` has `land_usage = rural`, and whether children inherit it is unverified. A root group like `bg_plantations` / `bg_extraction` avoids the question.
- Loc `bg_irrigation`: "Irrigation".

#### Building

`building_irrigation_works` in new `common/buildings/cwp_agri_irrigation_works.txt` (generated):
- group `bg_irrigation`; icon `building_icons/kiel_canal.dds` (vanilla) [default, VERIFY look]; `city_type = farm`; `levels_per_mesh = 50`.
- No technology gate (gravity canals are old).
- `required_construction = construction_cost_high` [default]; `ownership_type = self` [default, like farms; 1946 entries are government-owned].
- PMGs: `pmg_irrigation_delivery`, `pmg_irrigation_drainage`.
- Background as the farms'.
- Jobs: 1,000 a level [spec 5.3].
- Loc: name, `_desc`, `_lens_option`; modifier type `building_irrigation_works_throughput_add` in `cwp_building_modifier_types.txt`, with loc.

#### PMGs and PMs

New files, all generated by `gen_agri.py`:
- `common/production_method_groups/cwp_agri_water.txt`
- `common/production_methods/cwp_agri_water.txt`

**Farm Water PMG** `pmg_farm_water` (shared by the 5 farms, like `pmg_agricultural_mechanization`) [FP 28.1, 28.3]:

| PM | Inputs | Effect | Notes |
|---|---|---|---|
| `pm_rain_fed` ("Rain-fed") | – | – | Default (first). Texture `agriculture/simple_farming_base.dds` |
| `pm_irrigated_farm` ("Irrigated") | water 10 (workforce_scaled) [FP] | `unscaled = { goods_output_grain_mult = 0.4 }` [FP +40%] | No jobs change [default]. Texture `agriculture/advanced_irrigation_farming_base.dds` |

- The `_mult` form follows V8b, which confirmed `goods_output_<good>_mult` in a PM's `building_modifiers.unscaled` in game. Throughput would also scale the fertilizer and water inputs, so it is not used.
- The Irrigated desc names the need: "Needs Water from Irrigation Works or a multipurpose dam in this state. Required for High-Yielding Varieties of wheat and rice."

**Plantation Water PMGs** [FP 26.3]:
- `pmg_water_cotton_plantation` = { `pm_rain_fed`, `pm_irrigated_cotton_plantation` }: water 10, `goods_output_fabric_mult = 0.4`.
- `pmg_water_sugar_plantation` = { `pm_rain_fed`, `pm_irrigated_sugar_plantation` }: water 10, `goods_output_sugar_mult = 0.4`.
- The water amount on plantations is [default]: the FP gives 10 for farms only.

**HYV requirement:** `pm_high_yielding_varieties_wheat_farm` and `_rice_farm` get `unlocking_production_methods = { pm_irrigated_farm }`. This uses 7a's `CROP[*].hyv_water` and `pm_block(unlock_pms=...)`.
- **The list is any-of, not all-of [GAME, by vanilla pattern].** Vanilla `pm_intensive_grazing_ranch` (`game/common/production_methods/02_agro.txt:490`) lists `pm_butchering_tools`, `pm_slaughterhouses` and `pm_mechanized_slaughtering`, which all sit in the one PMG `pmg_base_slaughtering...` (`production_method_groups/02_agro.txt:160-165`). Clothing PMs list `pm_sewing_machines` / `pm_electric_sewing_machines`, which also share one PMG (`01_industry.txt:43-44`). Only one PM of a PMG can be active, so the list must be any-of.
- Consequence: if 7c-7g ever add a second irrigated PM, list them all.
- Maize, millet and rye HYV stay unrestricted [FP 28.2].
- [VERIFY V21] What the engine does when a farm on HYV switches back to Rain-fed (the HYV PM becomes invalid).

**Irrigation Works, Delivery** `pmg_irrigation_delivery` [FP 29.2; techs and numbers default]:

| PM | Tech | Inputs | Water | Jobs (laborers / machinists / engineers / bureaucrats) |
|---|---|---|---|---|
| `pm_gravity_canal_irrigation` "Gravity Canal Irrigation" | – | cement 2, wood 1 | 40 | 800 / 0 / 150 / 50 |
| `pm_lift_irrigation` "Lift Irrigation" | `industrial_pneumatics_and_hydraulics` (era 1) | cement 2, electricity 5, engines 1 | 60 | 650 / 150 / 150 / 50 |
| `pm_sprinkler_and_drip_irrigation` "Sprinkler and Drip Irrigation" | `variety_plastics` (era 3) | cement 1, electricity 5, plastics 3 | 90 | 500 / 200 / 250 / 50 |

- Weekly productivity is about 0.52 / 0.68 / 1.0 a worker. The generator writes the balance comments.
- The Lift Irrigation desc must say river and canal pumping, **not tube wells**: "no tube wells in the first release" is locked in spec §1.

**Irrigation Works, Drainage** `pmg_irrigation_drainage` [FP 29.2, V18]:

| PM | Tech | Inputs | Jobs | Law |
|---|---|---|---|---|
| `pm_no_drainage` "No Drainage" | – | – | – | `disallowing_laws = { law_regulatory_bodies law_worker_protections }`: the mod's existing environmental proxy (PROGRESS [default], phase 1, mines) [default] |
| `pm_drainage_channels` "Drainage Channels" | – | cement 2 | +200 laborers | allowed everywhere, so every country has a valid PM |
| `pm_tile_drainage` "Tile Drainage" | `variety_plastics` | plastics 2 | +50 machinists | – |

- 7b gives drainage no effect beyond cost. 7c reads these keys with `has_active_production_method` to count salinity years.
- The desc should say what is true now and later: "Carries surplus water away from irrigated fields; without it, irrigated land slowly salinizes."
- [default, see section 8] An optional `ai_value` on the drainage PMs to bias the AI where no law applies; its effect is [VERIFY].

**Dam Reservoir Use** `pmg_hydro_reservoir_use` [FP 29.3, spec 3.1]:
- `pm_reservoir_power_only` "Power Only" (default, no effect).
- `pm_reservoir_multipurpose` "Multipurpose Reservoir": workforce_scaled `goods_output_water_add = 40`, `goods_output_electricity_add = -14` (10% of the 140 base); no tech (the dam already needs `mass_electrification`) [default].

**Plantation harvesting rename:** see section 3.

#### Secondary PMs

See section 4. They go in the generated `02_agro.txt` Secondary section and are added to the `pmg_secondary_building_<crop>_farm` lists.

#### Script values

New `common/script_values/cwp_agri_parameters.txt`. This is the first scripted Module A system, so 7b creates the file [spec 6.1]:
- `cwp_agri_param_drought_irrigation_relief = 0.5` [FP 29.4]
- `cwp_agri_param_ai_works_min_farm_levels = 5` [default]
- `cwp_agri_param_ai_works_reserve_weeks = 26` [default]
- `cwp_agri_param_ai_works_chance = 50` [default]

New `common/script_values/cwp_agri_water_values.txt`:
- `cwp_agri_state_irrigated_levels` (state): `every_scope_building`, limited to the 5 farms plus cotton and sugar plantations with `has_active_production_method = pm_irrigated_farm / _cotton_ / _sugar_`, `add = level`.
- `cwp_agri_state_farm_levels` (state): the same buildings, all levels.
- `cwp_agri_region_irrigated_share` (state_region): sums of both over `every_scope_state` [GAME: `scope_state` from state_region, `iterators.md` line 141]; 0 when there are no farm levels.
- `cwp_agri_drought_irrigation_factor` (state_region): 1 − param × `var:cwp_agri_irrigated_share`, at least 0.
- [VERIFY] `level` as a value in a building scope. Fallback: count entries instead of levels.

Debug: add `water` to `DEBUG_GOODS` (the `cwp_agri_debug.1` CWP_AGRI lines).

#### Scripted effects, triggers, on_actions

New `common/scripted_effects/cwp_agri_water_effects.txt`:
- `cwp_agri_water_yearly_state`: sets state variables `cwp_agri_irrigated_levels` and `cwp_agri_farm_levels`, and the region variable `cwp_agri_irrigated_share` (recomputed by each state of the region; regions hold few states).
- `cwp_agri_ai_irrigation_works` (country, AI only, yearly). With `random` at the chance parameter:
  - among incorporated states with at least the minimum levels of wheat, rice, cotton or sugar, a free Works cap (`num_potential_resources(building_irrigation_works)` above the state's Works levels [GAME trigger, spec 4.1]) and either no Works or `sg:water.state_goods_consumption` above production,
  - while the owner has `chemical_synthesis` and reserves cover the parameter,
  - pick the one with most such levels and `start_building_construction = building_irrigation_works` [GAME].
  - **Why it is needed (bootstrap):** at Improved Varieties, Irrigated is about break-even at base water price (+160 against 150). Without a seed supply the AI may never irrigate, and so never unlock wheat or rice HYV. Works built ahead of demand glut water, the price falls, and farms switch. This is construction, not a PM choice, so V18 does not apply. [default; FP 39 farm rule partly]

New `common/on_actions/cwp_agri_on_actions.txt`:
- `on_yearly_pulse_state = { on_actions = { cwp_agri_on_yearly_state } }`
- `on_yearly_pulse_country = { on_actions = { cwp_agri_on_yearly_country } }`
- This is a new file; it does not touch `00_code_on_actions.txt`, following `cwp_econ_rural_on_actions.txt`. Main session only.

Drought hook, `common/harvest_condition_types/00_harvest_condition_types.txt` (the mod's same-name overwrite; edit in place, `# cwp_agri hook`):
- In `drought.chance`: `multiply = cwp_agri_drought_irrigation_factor`, guarded by `if = { limit = { has_variable = cwp_agri_irrigated_share } }`.
- **Only if V4 passes** (V4: the harvest-condition `chance` can read state-region variables).
- If V4 fails: leave the file alone; the variable stays for 7f's fallback (`start_harvest_condition_with_params`).

#### Laws, techs, IG

- Laws: only `disallowing_laws` on `pm_no_drainage`. No new law.
- Technologies: none new. Used: `industrial_pneumatics_and_hydraulics`, `variety_plastics`, `intensive_fertilizer`, `refrigeration`, `chemical_synthesis` (all confirmed in `common/technology/technologies/`).
- No static modifiers, no state buttons, no journal entries.

#### Shared-file hooks (each line tagged `# cwp_agri hook`)

- `common/goods/00_goods.txt` (water).
- `gui/cwp_goods_texticons.gui`.
- `cwp_goods_modifier_types.txt`; `cwp_building_modifier_types.txt`.
- `00_building_groups.txt` (`bg_irrigation`).
- `common/buildings/06_urban.txt`: one line `pmg_hydro_reservoir_use` in the dam's PMG list.
- `tools/gen_econ_passes.py`: `'water': (2, 4)` [spec 6.2, FP App. B], then rerun.
- `tools/gen_econ_yearly.py`: `'bg_irrigation'` in `SECTORS['agriculture']` [FP 4.3, line 138: irrigation works in the agriculture sector], then rerun.
- `common/scripted_effects/cwp_ai_effects.txt`: `cwp_ai_close_empty_building = { TYPE = building_irrigation_works }`.
- `00_harvest_condition_types.txt` (if V4 passes).

### 3. Changes to existing objects and the 1946 history

#### Database (all through `gen_agri.py`, base `446fc0027`)

**Farm buildings** (`common/buildings/02_agro.txt`), in this order: Cultivation, `pmg_farm_water`, Mechanization (dryland, paddy or millet), *(Farm Organisation slot, 7e)*, Secondary, Transportation.
- That is five PMGs now and six after 7e (user decision).
- Farms cross the four-group line, so they use the scroll strip / wrap from phase 1 (`gui/production_methods.gui`, `building_browser_panel.gui`, `building_details_panel.gui`). Screenshot check.

**Plantation buildings** (`common/buildings/04_plantations.txt`): cotton and sugar get their Water PMG after Cultivation. `gen_agri` does not write this file today; add it, rebuilt from base like the others.

**`pm_automated_irrigation_plantation`** (keep the key: 53 history entries):
- Display "Automated Irrigation" becomes **"Tractor Cultivation"** [default], and the seven `_for_<building>` keys become "Tractor Cultivation". Changed in place by `RENAMES` in `cwp/production_methods/cwp_production_methods_plantations_l_english.yml`; add a desc.
- Texture stays (cosmetic) [default]. The PM's values are unchanged.

**Hydro dam:** the PMG line is added; its PMs are unchanged. History needs nothing: Power Only is the default, and the converter asserts it.

**Secondary PMs:** the existing five (potatoes, apple, citrus, fig rice, fig millet) change from `goods_output_grain_add = -10` (rice −30) to `unscaled goods_output_grain_mult = -0.3` [default].
- Why: 7a set Traditional grain at 4-6.5 a level, so the flat −10 gives *negative* net grain output on 61 of the 167 history entries with an orchard (counted).
- Their fruit, sugar and liquor outputs are unchanged. The generator's ±5% world-grain assertion covers the change.

**CROP table:** `WATER_ENABLED = True`; `water_pmg` used. The employment check is extended to plantations, the Works and the new Secondary PMs. Water adds no jobs; Double Cropping adds +300 laborers.

#### History: new chain step 7 `agri_water` (`tools/conv_agri_water.py`, after `agri`)

The step imports `gen_agri` tables and reads its inputs frozen: traits, arable land and resources from the pristine state regions; technologies from pristine (`conv_agri.techs_by_tag`); PM effects from `gen_agri.build`. Phases:

**1. Irrigation potential**, `map_data/state_regions` (LF), written into `capped_resources` as `building_irrigation_works = N`:
- Applies to regions with `arable_land > 0` and a farm, cotton or sugar building among their `arable_resources`.
- N = ceil(arable × p × 10 / 40), where p is the share of arable that can be irrigated, 10 the water per farm level and 40 the water per Gravity Canal level:
  - p = 0.5 for regions in the frozen core list;
  - p = 0.25 for a river, delta, floodplain, valley, basin or plain trait, excluding mining and lake traits (`zonguldak_basin`, `kuznetsk_basin`, `khouribga_basin`, `riotinto_basin`, `south_wales_valleys`, `somorrostro_valley`, `lake_maracaibo`, `great_lakes`, `yukon_river_salmon_run`; the list is checked by reading each trait's modifiers);
  - p = 0.05 for desert traits without a river;
  - p = 0.10 otherwise. [default; FP 29.2 "river basins, groundwater, from map data"]
- Floor: at least 1.25 × the region's 1946 Works levels.
- Expected (dry estimate made now): 620 regions, about 5,640 Works levels of cap (core 79, river 152, desert 7, other 382). Drip irrigation's higher output per level is what makes the same cap water more land later.

**2. Core list**, frozen `tools/data/cwp_agri_irrigation_1946.tsv` (region and note; general knowledge, unchecked; section 9). Candidates, all 79 keys checked to exist:
- Nile and Sudan: UPPER_EGYPT, MIDDLE_EGYPT, DONGOLA, BLUE_NILE.
- Mesopotamia and Iran: BAGHDAD, BASRA, MOSUL, KHUZESTAN.
- Central Asia and Caucasus: UZBEKIA, TAJIKISTAN, TURKMENIA, KHIVA, FERGANA, SYRDARYA, SEMIRECHE, AZERBAIJAN, ARMENIA.
- South Asia: PUNJAB, HILL_PUNJAB, SINDH, DELHI, AGRA, AWADH, MADRAS, MYSORE, CEYLON.
- US West and Mexico: CALIFORNIA, ARIZONA, IDAHO, UTAH, COLORADO, NEW_MEXICO, WASHINGTON, NEVADA, BAJA_CALIFORNIA, SONORA, SINALOA, CHIHUAHUA.
- Andes and Argentina: LIMA, AREQUIPA, SANTIAGO, TUCUMAN.
- Spain: VALENCIA, MURCIA, ARAGON, LOWER_ANDALUSIA, UPPER_ANDALUSIA.
- Northern Italy: LOMBARDY, PIEDMONT, VENETIA, EMILIA.
- Japan: KANTO, TOKAI, KANSAI, KYUSHU, CHUGOKU, SHIKOKU, TOHOKU.
- Korea and Taiwan: SEOUL, BUSAN, PYONGYANG, FORMOSA.
- Java: WEST_JAVA, CENTRAL_JAVA, EAST_JAVA.
- China and Indochina: TONKIN, SICHUAN, JIANGSU, ZHEJIANG, GUANGDONG, NINGXIA, GANSU, HUNAN.
- Levant and Afghanistan: PALESTINE, SYRIA, ALEPPO, HERAT, BALKH.
- Others: MARRAKECH, VICTORIA (Australia), BANGKOK, MANDALAY.

**3. Which entries get Irrigated:**
- In core regions: every cotton and sugar plantation entry, and every farm entry at Improved Varieties or above.
- Farm entries on Traditional Varieties stay Rain-fed: at 4-6.5 grain a level, 150 a week of water makes them lose money. That is the "package works whole" rule [default; question Q2].
- Expected: farms 14 entries, 144 levels (wheat 8 / 119, rice 6 / 25); plantations 44 entries, 398 levels (cotton 29 / 238, sugar 15 / 160). Water demand about 5,420 a week. Traditional farms left Rain-fed in core regions: about 225 levels.

**4. HYV without water:**
- `pm_high_yielding_varieties_wheat_farm` in STATE_LA_PAMPA (ARG, 12 levels; the only wheat or rice HYV entry) goes to `pm_early_chemical_agriculture_wheat_farm`, and its owner keeps its other PMs. The rule is general: any wheat or rice HYV entry not set Irrigated is lowered.
- Rye and maize HYV (about 30 levels) are unchanged.

**5. Plantation validation** (the gap PROGRESS lists for 7a): `pm_automated_irrigation_plantation` on the 53 entries whose owner lacks `agricultural_mechanization` becomes `pm_manual_harvesting_plantation`. The laborer jobs added are printed. The same check runs on every plantation and ranch PM tech.

**6. Works entries:**
- One `create_building` per state that has Irrigated demand: owner `country="c:<TAG>"` (government) [default; FP "mostly state-built"], `reserves=1`, `activate_production_methods={ "pm_gravity_canal_irrigation" "pm_drainage_channels" }`.
- Drainage Channels everywhere: it is valid under every law, so the step needs no law parsing [default].
- Levels = ceil(1.05 × water demand / 40).
- Expected: about 50 entries, about 145-150 levels, about 147k jobs, +50 ownership entries; cement about +300 a week, wood about +150.
- The step asserts Works levels ≤ cap and water supply/demand between 1.0 and 1.2 per state.

**7. Prints** (before and after): farm and plantation entries and levels by water PM; Works entries, levels, jobs; ownership entries; cap total and regions; world nominal supply and demand of water, grain, fabric, sugar, cement and wood; grain change per crop (assert world farm grain within ±5%; hand estimate about +1.5%); fabric (about +9%) and sugar (about +6%) printed.

**8. Strip-and-compare:** with the Works blocks, the `capped_resources` lines, water PM strings and the lowered PMs removed, the diff is empty.

### 4. Additional Secondary PMs (farms in general, as corrected)

All use existing goods only. Each takes its land through `goods_output_grain_mult` (no negative grain). Outputs are workforce_scaled; all numbers [default].

| PM key, name | Farms | Tech | Effect per level | Why |
|---|---|---|---|---|
| `pm_double_cropping` "Double Cropping" | wheat, rice, maize | `intensive_fertilizer`; `unlocking_production_methods = { pm_irrigated_farm }` | grain mult +0.3; fertilizer 3, water 5; +300 laborers | Short-season HYVs and assured water made a second crop a year possible: the core gain of the Green Revolution in Punjab, the Ganges plain and the Asian rice belt. It deepens the water dependence and adds jobs, against mechanization's job cuts. **Recommended** |
| `pm_market_gardening` "Market Gardening" | all five | `refrigeration` | grain mult −0.3; groceries 8 | Vegetables grown for nearby cities. Gives farms near urban demand a reason to differ |
| `pm_dairy_farming` "Dairy Farming" | wheat, rye, maize | `refrigeration` | grain mult −0.4; meat 3, groceries 6 | Mixed dairy farming of northwest Europe, the US Midwest and New Zealand. Milk products sit in groceries (the mod has no dairy good) |
| `pm_sugar_beet` "Sugar Beet" | rye, wheat | – | grain mult −0.3; sugar 8 | The temperate sugar crop of Europe and the USSR in 1946-2046. Gives cold-climate farms a sugar option beside cane plantations |
| `pm_mixed_crop_livestock` "Mixed Crop-Livestock Farming" | maize, millet | – | grain mult −0.4; meat 5 | The US corn-hog system and the African and Indian crop-livestock systems. Feeding grain to animals on the farm is the farm-side counterpart of FP 32's ranch feed |
| `pm_cotton_rotation` "Cotton Rotation" | wheat, millet | – | grain mult −0.3; fabric 6 | The wheat-cotton rotation of Punjab and Central Asia and the Gezira cotton rotation (sorghum). Ties farms to the irrigated cotton story |

Not proposed:
- **Oilseeds and soybeans**: no edible-oil or feed good (`oil` is petroleum).
- **Agroforestry** (wood): a better fit for 7c's soil system; leave it to 7c.
- **Rice-fish farming**: no fish good on farms.

Employment check: Double Cropping's +300 laborers is checked against every mechanization combination.

### 5. Generators and order of work

1. **Merge and record.** Merge `origin/CWP2`; record the 7b start commit. If history changed, move the pristine and rerun the chain.
   - Check: clean tree; `chain.py --dry` writes nothing.
2. **V4 test** on scratch branch `econ/arch-tests`: a drought `chance` multiplied by a state-region variable set to 0 in one region (`chance = 0` there). Run in a debug launch, or by the user (Windows). Record the result in PROGRESS.
   - Check: a result line with the fallback taken.
3. **Good and types.** Goods entry, modifier types (water, `goods_output_grain_mult`), texticon, `building_irrigation_works_throughput_add`, `bg_irrigation`.
   - Check: `check_mod.py common/goods common/modifier_type_definitions common/building_groups gui/cwp_goods_texticons.gui` gives 0 findings.
4. **`gen_agri.py` extension.**
   - Tables: `WATER`, `WORKS_DELIVERY`, `WORKS_DRAINAGE`, `DAM_RESERVOIR`, `SECONDARY_NEW`, `SECONDARY_MULT`; the plantation-buildings writer; the dam PMG-list line patch (idempotent, `# cwp_agri hook`); the `cwp_agri_water` PM/PMG files; the Works building file; loc; employment check over farms, plantations and Works; HYV `unlock_pms`.
   - `--dry`, then write.
   - Check: "employment check: N combinations ... min ≥ 50"; 1946 grain within ±5%; diff limited to the agro and plantation files, the new `cwp_agri_*` files, the loc files and one line in `06_urban.txt`; a second run changes nothing.
5. **Scripted part.** `cwp_agri_parameters.txt`, water values and effects, on_actions; the drought hook only if V4 passed.
   - Check: `check_mod.py common/script_values common/scripted_effects common/on_actions common/harvest_condition_types` gives 0.
6. **Core generators.** Edit `gen_econ_passes.py` (water row) and `gen_econ_yearly.py` (`bg_irrigation`), then rerun both.
   - Check: the diff adds only water reads and the group in the agriculture sector sums.
7. **Chain step.** Write `tools/conv_agri_water.py` and `tools/data/cwp_agri_irrigation_1946.tsv`; register `('agri_water', conv_agri_water.run)` in `chain.py` with `PRISTINE` set. Run `chain.py --mod . --pristine 16f95f818 --dry`, then a real run.
   - Check: printouts as in section 3 pasted into PROGRESS; strip-and-compare empty; rerun `--dry` writes nothing.
8. **AI hook and text check.** `cwp_ai_effects.txt` hook line. Every new `pm_`, `pmg_`, `building_`, `bg_`, `cwp_agri_` key has loc; every referenced key exists (goods, techs, laws, icons).
   - Check: a grep script lists 0 missing.
9. **Docs.** PROGRESS ([default] rows, chain step 7, shared files, launches, unchecked facts); `.claude/rules/economy.md` (goods list: `water` local; the 7b generator files); `check_doc_facts.py`.
   - Check: passes.
10. **Review.** Independent review sub-agent on the diff from 7b start to HEAD; fix or answer every finding. Then the user's launch (section 7). Status `launched`, then `checkpoint pending` (observer run with agriculture against phase 6, per CLAUDE.md §6).

### 6. Hooks for 7c-7g, and what 7b must not create

| Phase | 7b leaves | 7b must NOT create |
|---|---|---|
| 7c | Stable drainage PM keys; `capped_resources` Works caps that projects can raise with `change_resource_potential` ("Irrigate the Desert" needs Works in the state); `cwp_agri_parameters.txt`; `cwp_agri_irrigated_share`; cultivation `soil_drift` untouched | `cwp_agri_salinity_years`, the Rising Salinity trait, land potential, projects, soil traits, land loss |
| 7d | Water as an input that food-security tooltips can name | Agricultural Policy laws, Grain Reserve, food stages |
| 7e | Farm PMG order with the slot after Mechanization; the employment check covers the Water and Secondary PMGs | Farm Organisation PMG and land-law locks |
| 7f | `cwp_agri_irrigated_share` (state region, yearly), `cwp_agri_drought_irrigation_factor`; drought hook (or none if V4 fails); `has_building = building_irrigation_works` for the climate adaptation discount | Per-crop harvest modifiers, the other condition reworks, dust storms, warming |
| 7g | Works and dam water as the means megaprojects add | Megaprojects |
| Phase 10 | – | FP 39 farm AI beyond the bootstrap; state-panel irrigation line; irrigation map mode (V16) |
| Never (locked) | – | Tube wells or groundwater depletion (spec §1) |

### 7. Acceptance checks

**Commands**
- `python ".claude/tools/check_mod.py" common/goods common/buildings common/building_groups common/production_methods common/production_method_groups common/modifier_type_definitions common/script_values common/scripted_effects common/on_actions common/harvest_condition_types gui/cwp_goods_texticons.gui localization/english/cwp localization/english/replace` gives 0 findings.
- `python docs/economy-rebuild/tools/gen_agri.py --mod . --dry`: employment-check line; world grain change within ±5%; the HYV wheat and rice blocks contain `unlocking_production_methods`.
- `python docs/economy-rebuild/tools/chain.py --mod . --pristine 16f95f818`: step `agri_water` prints:
  - caps in about 620 regions (about 5,600 levels);
  - Irrigated: farms about 14 entries / 144 levels, plantations about 44 / 398;
  - Works about 50 entries / about 150 levels; water supply/demand 1.0-1.2;
  - HYV lowered: 12 levels (La Pampa);
  - plantation tech fixes: 53 entries.
- `grep -rc "pm_high_yielding_varieties_wheat_farm\|pm_high_yielding_varieties_rice_farm" common/history/buildings` gives 0 outside Irrigated entries.
- `grep -rn "building_irrigation_works = " map_data/state_regions | wc -l` gives about 620.
- `grep -rln "\bwater\b\|bg_irrigation\|building_irrigation_works" common` lists only `cwp_agri_*` files plus the tagged hook lines.

**Launch for the user** (1946, USA, then India and Egypt; one month):
1. `error.log`: no new lines over the 7a baseline. Lines naming `water`, `irrigat`, `drainage`, `reservoir`, `rain_fed`, `double_cropping`, `bg_irrigation` or `cwp_agri` come from 7b.
2. A California wheat farm: five groups (Cultivation, Water, Dryland Mechanization, Secondary, Transportation), on Irrigated, buying water with no shortage. HYV shows as needing Irrigated.
3. A Kansas wheat farm on Rain-fed: HYV is greyed out with the Irrigated requirement.
4. The California Works: Gravity Canal Irrigation and Drainage Channels; No Drainage disallowed under the USA's law if it has Regulatory Bodies, otherwise selectable.
5. A US dam shows Reservoir Use with Power Only.
6. As Egypt or Sudan: an irrigated cotton plantation.
7. The water price in an irrigated state stays within about 30% of 15.
8. Market and state screenshots; `event cwp_agri_debug.1` sends CWP_AGRI lines with water.
9. Switch a California HYV farm to Rain-fed and report what happens to HYV (V21).
10. After a year (or with the console), `cwp_agri_irrigated_share` is set on STATE_CALIFORNIA's region (debug tooltip or variable list).

**Observer run** (with the 7a/7b checkpoint):
- Irrigated farm levels in states with no water supply (count them);
- Works built by the AI;
- AI drainage choices under each law;
- whether wheat and rice HYV appears in the 1960s anywhere.

### 8. Risks and open questions

**For the user**
- **Q1. 1946 irrigation source.** The core list and the trait classes are general knowledge, not data. Is there an irrigation dataset to use (for example FAO AQUASTAT irrigated area by country around 1950)? [default: the list and the trait rule]
- **Q2. Traditional farms in irrigated regions stay Rain-fed** at 10 water a level (they would lose money). Alternatives: (a) keep that [default]; (b) lower water to 5 a level, so traditional irrigation pays; (c) add a third Water PM, "Traditional Irrigation" (water 3, +20%; the HYV `unlocking_production_methods` would list both).
- **Q3. Drainage lock** through the mines' environmental proxy laws (Regulatory Bodies, Worker Protections) [default]. Alternative: leave drainage unlocked until a proper environmental law group exists, accepting that the AI drains nowhere once 7c's salinity arrives.
- **Q4. The new Secondary PMs**: all six, or only Double Cropping and Sugar Beet? And the orchards' change from −10 grain to −30% grain (fixes negative output) [default: yes].
- **Q5. 1946 multipurpose dams** (Hoover, Grand Coulee, Mettur, Sennar): set them Multipurpose and shrink the Works? [default: no, all Power Only]

**Decided as [default]:** every number in section 2; root `bg_irrigation`; Works government-owned in 1946; Gravity Canals and Drainage Channels in 1946; the dam's electricity cost 14; plantation water 10; the AI bootstrap rule; the "Tractor Cultivation" rename; the icons.

**Risks**
- **No per-state gate on Irrigated** (spec 4.1: no per-state PM unlocking). The AI or player may irrigate where no Works can exist. FP 28.3 expects the shortage collapse; watch for it in the observer run.
- **Plantations:** the +40% on cotton (+9% world fabric) and sugar (+6%) moves those markets. Calibration in phase 12.
- **Bootstrap:** Works built ahead of demand may sit idle (AI cleanup closes empty ones).
- **Unknown engine behaviour:** a dependent PM losing its required PM (V21); a history PM disallowed by law (avoided: Drainage Channels is never disallowed).
- **Panel:** five PMGs on farms; depends on the phase 1 GUI overwrites (screenshot).
- **Performance:** the yearly pass loops over the buildings of each state once a year (cheap, FP 43). +50 history entries.

### 9. Assumed or not confirmed

- [VERIFY] `goods_output_grain_mult` in a PM's `unscaled` block. Analogue: V8b (precious_metals −1, confirmed). Its display block is new.
- [VERIFY] V4: a harvest condition's `chance` reads a state-region variable or script value.
- [VERIFY] `level` usable as a value inside `every_scope_building`.
- [VERIFY] V21: HYV on a farm whose Water PM is switched off.
- [VERIFY] The engine accepts a root building group with `capped_by_resources` and a `capped_resources` entry (pattern of `bg_extraction`).
- [VERIFY] Reused icon textures look acceptable (water good, building, PMs).
- [VERIFY] The `ai_value` effect on drainage PMs (if used).
- [GAME] `unlocking_production_methods` is any-of (vanilla evidence above); `scope_state` from state_region; `num_potential_resources`; `start_building_construction`; `has_active_production_method`.
- **Unchecked facts** (general knowledge, to list in PROGRESS):
  - the 79 core irrigated regions of 1946;
  - "drip irrigation spread from the 1960s-70s";
  - "plastic drainage tubing from the late 1960s";
  - lift irrigation by river and canal pumps before the 1960s;
  - double cropping with short-season HYVs (IR8 era);
  - Gezira and Punjab cotton rotations;
  - European sugar beet;
  - corn-hog farming;
  - the multipurpose roles of the dams named in Q5.
- **Expected counts** come from a regex pass over the current history and state regions. The converter's printout replaces them.
- The era placement of techs is read from the `era_N` fields (era 1 is 1946-era).
