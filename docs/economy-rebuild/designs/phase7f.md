# Phase 7f design: climate change and harvest conditions

How this was chosen: three `Plan` agents drafted independently from one brief (2026-11-26); a judge that wrote none of
them scored them and picked `plan_1.md` (the plan below), with amendments. **The judge's amendments win over the plan text
where they disagree.** The main session's build notes, where it departs from both, are in PROGRESS.md.

## Judge report (2026-11-26)

## Judge report, phase 7f: climate change and harvest conditions

I edited no repo files. Everything below was read from the working tree on 2026-11-26. The main session was editing `gen_agri.py` and `gen_agri_land.py` at the time (7c wiring), so line numbers in those two files are approximate.

### Scores (1-5)

| Criterion | plan_1.md | plan_2.md | plan_3.md |
|---|---|---|---|
| 1. Fidelity to FP 36, 26.2, 29.4, spec §4.2 and §384 | 4 | 4 | 3 |
| 2. Buildability with verified engine names | 4 | 3 | 4 |
| 3. Database keys and map facts | 4 | 3 | 4 |
| 4. Generators, one writer per file, idempotence | 4 | 3 | 5 |
| 5. Design rules: simulation decides, legibility, real choices, terms | 4 | 4 | 4 |
| 6. AI and performance | 4 | 3 | 3 |
| 7. Hooks, [VERIFY] items, fallbacks | 4 | 4 | 4 |
| **Total** | **28** | **24** | **27** |

**Winner: plan_1.md.**

- **Most robust warming path.** It is the only plan that puts warming on the engine-proven `global_var:` chance path for all four FP 36.3 types, drought included. The local factors (irrigation, soil, shelterbelts, polders) are kept in a separate region-variable line. If V4 fails, warming still works everywhere. plan_2.md folds warming into region variables for every type; plan_3.md does so for drought.
- **Best fallback design.** The fallback is an impact modifier for relief (`state_harvest_condition_drought_impact_mult`, which exists as a dynamic modifier type) plus script-started conditions for the extra risk. Both are legible.
- **Widest per-crop coverage** (FP 36.4 "each gets").
- **A dedicated Climate status item**, which carries FP 36.2's "+0.8 °C since 1946".
- **A diegetic event option** (government construction of Irrigation Works).
- **A plausible zone size**: about 15,000 arable units in the loss zone.

**plan_3.md** has the best generator discipline (text through `NEW_TEXT`, strip-and-reinsert `patch_shared`), the best first fallback (`has_variable` bands with literal multipliers), traits for both zones, and the most complete test pack. But its loss zone of 130-170 regions (a quarter of the map) goes well beyond the FP's six named areas.

**plan_2.md** has the only counted zone list, a dust-storm trigger on proven traits, the most diegetic event options (Irrigation Works, Shelterbelts), the AI shelterbelt rule, and the sharpest calibration point. Against it:
- it rebuilds the harvest file from a base commit;
- several 7c key names are wrong;
- it has a key that does not exist (STATE_NEW_SOUTH_WALES);
- warming depends on V4 for every type;
- it adds a JE with a bar, which is extra GUI work.

### Amendments to plan_1.md

#### A. The 7c and 7d keys 7f must call

Checked against `gen_agri_land.py` and `gen_agri_policy.py` as they stand. The built generator differs from the 7c design, and the generator is binding.

1. **The climate cause does not exist yet, and loss is per-cause with no cause argument.** The generator builds `cwp_agri_lose_land_<c>` and `cwp_agri_restore_land_<c>` only for soil, salinity, sprawl and war (cause loops at gen_agri_land.py ~394, ~486, ~532; message list ~805).
   - Each `cwp_agri_lose_land_<c>` works out its own amount from the value `cwp_agri_land_loss_<c>`: 1946 land × rate + `cwp_agri_land_carry_<c>`, capped at what is left of the cause cap, at most `cwp_agri_land_free`, floored. The caller passes nothing.
   - None of the plans can "pass an amount × mitigation". Each assumed a generic `cwp_agri_lose_land` with a cause argument.
   - **Fix:** make the four cause tuples a module-level `CAUSES` list in `gen_agri_land.py`, tagged `# cwp_agri hook (phase 7f)` (the 7d `HARVEST_SHOCK` pattern). `gen_agri_climate` appends `('climate', 'loss_rate', 'climate_cap')` with one extra line in `cwp_agri_land_loss_climate`: `max = cwp_agri_climate_loss_room`.
   - Climate stays **out of the `cause()` warning machine** (gen_agri_land.py ~688-699). That machine runs one counter per cause, so a second +0.25 °C step during a running loss would apply with no fresh 5-year warning. 7f keeps its own per-step announced, countdown and active counters (plan_3.md's queue), and writes `cwp_agri_warn_climate` (years left) only for display.
   - **Keys 7f then calls or reads:**
     - `cwp_agri_lose_land_climate`, `cwp_agri_restore_land_climate` (needs `local_var:cwp_agri_land_delta` set first);
     - `cwp_agri_land_loss_climate`, `cwp_agri_land_lost_climate`, `cwp_agri_land_lost_climate_value`, `cwp_agri_land_carry_climate`;
     - the messages `cwp_agri_land_lost_climate` and `cwp_agri_warn_climate`, which go in 7c's `common/messages/cwp_agri_land_messages.txt` through the same list;
     - `cwp_agri_ui_warn_climate`;
     - a climate term added to `cwp_agri_ui_land_lost` (~479) and to the `CWP_AGRI_UI_LAND_TT` warnings line.
   - **Parameters:** `climate_cap` 0.10 (spec §1). Rate: reuse `loss_rate` 0.01 or add `climate_rate`.
2. **Gains need no hook.** `cwp_agri_add_land` (gen_agri_land.py ~510) takes `local_var:cwp_agri_land_delta` and `local_var:cwp_agri_land_new_soil` (set it to `cwp_agri_soil`). It consumes no potential, because project effects subtract potential themselves. Drop plan_1.md's "add_land type climate" hook. Two consequences:
   - It posts `cwp_agri_land_gained` to every owner on each call (~527). Apply a gain as one lump when a step's warning ends, not 1% a year, so a step gives one notice [default].
   - It keeps no record per cause, so 7f keeps `cwp_agri_land_gained_climate` itself.
3. **The harvest factor values are missing.** `cwp_agri_soil_harvest_factor` and `cwp_agri_shelterbelt_harvest_factor` are promised by 7c (designs/phase7c.md:264, :343) but absent from gen_agri_land.py (grep finds nothing). Add them to `gen_agri_land.py`'s values while 7c is being wired, or define them in 7f's values file under the same names:
   - `cwp_agri_soil_harvest_factor` = `cwp_agri_param_soil_harvest_mult` (1.25) when `cwp_agri_soil_band <= 2`, else 1;
   - `cwp_agri_shelterbelt_harvest_factor` = `cwp_agri_param_shelterbelt_harvest_mult` (0.7) when `has_variable = cwp_agri_shelterbelts`, else 1.
4. **Exact 7c region keys to read:**
   - `cwp_agri_arable_1946` (`cwp_agri_land_1946`), `cwp_agri_arable_now` (`cwp_agri_land_now`);
   - `cwp_agri_soil_health` (read it through the value `cwp_agri_soil`), `cwp_agri_soil_band`;
   - `cwp_agri_virgin_land` (a timed variable, `years =`), `cwp_agri_polder_land`, `cwp_agri_desert_land`;
   - `cwp_agri_shelterbelts` (a region **variable**; the trait is `state_trait_cwp_agri_shelterbelts`; plan_2.md and plan_3.md call it "trait cwp_agri_shelterbelts");
   - `cwp_agri_type_steppe`, `cwp_agri_type_desert`;
   - `cwp_agri_land_region_works_levels`, `cwp_agri_land_region_undrained_levels`. plan_2.md's `cwp_agri_state_drained_levels` is the design name and is not generated.
   - From 7b (gen_agri.py ~521-530): `cwp_agri_irrigated_share` and `cwp_agri_drought_irrigation_factor`.
5. **The dust-storm soil wear hooks into 7c's drift.** Add a term to `cwp_agri_land_drift_other` (~344), or a fourth part `cwp_agri_land_drift_weather`, that reads 7f's region flag `cwp_agri_dust_storm_recent`. Tag the line, and show the part in the CWP_AGRI_LAND debug line.
6. **Trait keys use the 7c prefix.**
   - The keys are `state_trait_cwp_agri_climate_stress` and `state_trait_cwp_agri_longer_growing_season`. Use region traits (plan_3.md), not plan_1.md's state static modifiers: FP 36.3 wants a state-region carrier, and a trait follows ownership changes.
   - Write them in their own `common/state_traits/cwp_agri_climate_traits.txt`.
   - Copy 7c's empty-modifier placeholder exactly: `modifier = { state_infrastructure_add = 0 }` (gen_agri_land.py ~245).
   - Icons: `dry_climate.dds` and `good_soils.dds`, both present in vanilla `state_trait_icons`.
7. **7d interface:**
   - Extend `cwp_agri_state_harvest_shock` (gen_agri_policy.py ~542) through a module-level `HARVEST_SHOCK` list with heatwave, locust_swarm and `cwp_agri_dust_storm` [default].
   - Rewrite the "a drought or flood" text at gen_agri_policy.py:382 (`cwp_agri_food_crisis_desc`), :1046 (the panel lore) and the :542 comment. plan_3.md cites lines 336 and 1025, which are wrong.
8. **Messages do not collide.** 7c writes `cwp_agri_land_messages.txt` (~807) and 7d writes `cwp_agri_messages.txt`, so the collision all three plans describe no longer exists. 7f's own `cwp_agri_climate_messages.txt` (the step and gain toasts) is fine.

#### B. Engine and file corrections

9. **Child groups inherit parent-group modifiers (already proven in vanilla).**
   - Vanilla farms sit in `bg_staple_crops`, whose `parent_group = bg_agriculture` (vanilla 00_building_groups.txt:111). They are hit by drought only through `building_group_bg_agriculture_throughput_add` (vanilla harvest file :33).
   - The mod's `bg_<crop>_farms` have `parent_group = bg_agriculture` (mod 00_building_groups.txt:105ff).
   - So per-crop lines are deltas on top of the parent line. Drop plan_3.md's `CROP_MODE` switch and test (e).
   - `bg_plantations` has no parent, so it takes only its own line. `bg_ranching` is a child (:141), so ranches take both lines, as before.
10. **`graphics = extreme_winds` is valid.** Vanilla extreme_winds uses it (vanilla harvest file ~663), although the shipped .md lists only none/drought/flood/frost/wildfire. Mark it [GAME] and keep it for the dust storm.
11. **Appending to a code on_action from a mod file is proven.** The mod already does it for `on_yearly_pulse` (`cwp_econ_offices_on_actions.txt:4`).
    - For `on_harvest_condition_started_in_country` (root country; `scope:state`, `scope:intensity`), detect the type as vanilla does for earthquakes: `scope:state.state_region = { has_harvest_condition = cwp_agri_dust_storm }` (mod 00_code_on_actions.txt:4071-4077).
    - It fires only for owned regions. Keep the yearly `has_harvest_condition` check as well.
12. **V4 is not "close to settled".** Vanilla chance blocks read only `global_var:`, a constant script value and `has_harvest_condition`. No region `has_variable` or `var:` read appears in them, contrary to plan_3.md's claim. The krakatoa lines are at vanilla :204-224 and :361-384.
    - The mod's zero-error pass stripped those lines because the krakatoa variable is never set. 7f sets its globals at game start, so the checker has nothing to report. The launch must still confirm this.
13. **Drop frost cooling** (plan_1.md Q3): it is not in the FP, and the parameter should not exist.
14. **Restrict the dust-storm trigger to FP 36.4's steppe.**
    - Trigger: `any_scope_state = { OR = { has_state_trait = <five traits> } }`, where the five are western_steppe, eastern_steppe, the_great_plains, canadian_prairies and pampas. That is plan_2.md's form, and it follows vanilla's wildfire pattern (00_geography_triggers.txt:157). Counted on the map: 31 regions (15/5/4/2/5).
    - Optionally OR in `has_variable = cwp_agri_type_steppe` (7c's flag; a trigger reading a region variable is [VERIFY], with the bands test).
    - Drop plan_1.md's `state_trait_sahel` and `state_trait_the_loess_plateau` (8 and 2 regions) [default].
    - Soil and virgin land act in `chance` through `cwp_agri_hc_dust`, not in the trigger, so the type stays on the proven trigger path.
15. **Fix the loss-zone keys.**
    - Use plan_2.md's counted list as the starting TSV, but STATE_NEW_SOUTH_WALES does not exist (checked in the scratchpad's sr_pristine.txt).
    - Spain is LOWER_ANDALUSIA / UPPER_ANDALUSIA / MURCIA / VALENCIA; there is no ANDALUSIA.
    - Drop QUEENSLAND and coastal New South Wales as "interior" [default]. STATE_VICTORIA exists.
    - Keep the generator's existence assertion.
    - The world arable figure differs between sources (102,425 from the 7c judge; 100,654 from my count of sr_pristine.txt): let the generator print it.
16. **Per-step gain lump and spam.** The gain zone (24 regions, about 2,583 units in plan_2.md's count) gets +2% of 1946 land when each step's warning matures, up to `climate_gain_cap` 0.10. That is one notification per region per step.
17. **Mitigation acts on the target, not the yearly chunk** (plan_3.md):
    - `cwp_agri_climate_loss_room` = steps_active × `climate_step_share` × 1946 land × max(0, 1 − 0.25 × `cwp_agri_climate_adaptations`) − `cwp_agri_land_lost_climate_value`.
    - Where room < 0 (an adaptation added later), restore at `climate_restore_rate` through `cwp_agri_restore_land_climate`.
    - This meets fairness rule 4 for a cause that never ends.
18. **Adaptation count** (region, 0-4), one point each for:
    - Irrigation Works: `any_scope_state = { has_building = building_irrigation_works }` or works share ≥ `adapt_irrigated_share`;
    - drought-tolerant majority: millet plus `pm_early_genetic_modification_<crop>_farm` levels at least half the grain farm levels (GM PMs exist for all five crops, 02_agro.txt:436-802; spec §384 "majority");
    - `has_variable = cwp_agri_shelterbelts`;
    - `has_variable = cwp_agri_great_green_wall` (reserved for 7g).

#### C. Strong points to fold in

19. **From plan_3.md: `CHANCE_MODE = var | bands | script`.**
    - `bands`: yearly `has_variable` flags (for example `cwp_agri_hc_drought_b3`) with literal `multiply` lines. This is the first fallback if `var:` reads fail in `chance`, because triggers on the root state_region already work there (`has_harvest_condition`).
    - `script` (plan_1.md's fallback, spec §4.2) stays last.
    - The build need not wait for V4: all reads are guarded.
20. **From plan_3.md: the harvest-file hook pattern.** Strip-and-reinsert tagged lines in `patch_shared` (the 7d `rw` pattern). Do not rebuild from a base commit as plan_2.md does. All text goes through gen_agri `NEW_TEXT`: `cwp_agri_dust_storm` and `_desc`, following the vanilla key pattern in `harvest_conditions_l_english.yml:28-29`. No separate climate yml.
21. **Emissions weights.** plan_2.md and plan_3.md: crude oil mostly feeds refineries, so counting it in full double-counts `refined_fuel`.
    - Default `emis_w_oil` 0.25, the other three goods 1 [default]. FP 36.2 sums all four, so record this as a deviation. It is a parameter, so reversible.
    - Normalize to the first-year burn B, frozen (plan_1.md and plan_3.md agree), with `climate_base_burn_override`.
    - Sum as Σ weight × `sg:<fuel>.state_goods_consumption` over every_country → every_scope_state, yearly. That form is used unguarded in `cwp_econ_pass_values.txt:102`, and V2 passed.
22. **Calibration** (plan_2.md Q1, as a [default]). Fit k to the 1990 and 2020 points (k ≈ 0.0024 per base-year: E/B ≈ 128 / 320) and let 2046 fall where the simulation puts it.
    - A linear W cannot hit +0.3 / +0.8 / +1.1 unless emissions level off.
    - Keep plan_3.md's `warming_exponent` 1.0 for phase 12.
23. **From plan_2.md: the event options.**
    - (a) government construction of `building_irrigation_works` in our largest state of the region (`can_construct_building` gate);
    - (b) `cwp_agri_start_project_plant_shelterbelts` on the region's lead state, shown only under `cwp_agri_proj_can_start_plant_shelterbelts` (both keys generated per PROJECTS);
    - (c) "Leave it to the farmers".
    - plan_1.md's drought-tolerant crop programme modifier becomes the replacement for (b) where shelterbelts cannot start.
    - Players only, as with the 7c warning events (`cwp_agri_land_warning_event`). Event video `africa_desert_expedition`, which exists (assets.md).
24. **From plan_2.md: an AI rule.** In 7c's `ai_block` order (gen_agri_land.py ~1070), put Shelterbelts first in steppe or desert regions that carry `state_trait_cwp_agri_climate_stress`. Tag the hook. It is a project start, not a PM change, so V18 is not touched.
25. **Display.**
    - plan_1.md's Climate status item is the extra `ITEMS` row (gen_state_overview.py:12-18 pattern).
    - Format "+[GetGlobalVariable('cwp_agri_warming').GetValue|2] °C". This is vanilla's own Krakatoa form (`content_104_l_english.yml:1191`), so the `|2` and "°" questions are settled [GAME].
    - Show "arable land falls by about N from N years from now". An absolute year in a trait desc is [VERIFY], so put the year or countdown in the item tooltip and the notification.
    - No JE in 7f. The climate JE (plan_2.md's native `current_value`, pattern 11) and an alert go to phase 10.
26. **Debug.** Use its own namespace on the 7c model (`cwp_agri_land.90`): `cwp_agri_climate.90` logs CWP_AGRI_CLIMATE lines, and `.91` adds +0.25 to `cwp_agri_warming_debug_add` (spec §454 "set the global warming variable") and starts a dust storm on STATE_AKMOLINSK.

#### D. Out of scope, to record

27. `building_urban_center_throughput_add = -0.05` sits in disease_outbreak and earthquake (mod harvest file :528, :1005), as plan_2.md found.
    - With providers since phase 2 this cuts Urban Center funding during epidemics.
    - It is not 7f's subject: record it in PROGRESS open notes for phase 12. Do not change it here.

### New launch tests (named; the main session numbers them)

- **harvest-type-own-file**: `cwp_agri_dust_storm` from `cwp_agri_harvest_condition_types.txt` loads. Check its name, desc, icon, map pattern and `graphics = extreme_winds` animation (console `start_harvest_condition` on STATE_AKMOLINSK). Fallback: append it to `00_`.
- **harvest-chance-bands**: `has_variable` flags plus literal `multiply` in `chance` change frequency (10 regions flagged ×80, 10 ×0). This runs beside V4 (`var:`) and the global-variable control, with error.log clean of "variable used but never set".
- **harvest-trigger-region-var**: a type whose `trigger` reads `has_variable` on the state_region.
- **harvest-started-on-action-dust**: the appended `on_harvest_condition_started_in_country` sets `cwp_agri_dust_storm_recent` when a dust storm starts in an owned region.
- **climate-fuel-sum**: the yearly world coal, gas, refined fuel and oil sum against the market panel totals. The debug line shows B > 0 on 1947.1.1.
- **climate-land-api**: after console W ≥ 0.25 and 5 years:
  - `cwp_agri_lose_land_climate` takes at most 1% of 1946 land a year, stops at the room, and stops at 10%;
  - Irrigation Works plus shelterbelts halve the target;
  - a later adaptation restores at 0.5% a year;
  - a gain region gets one lump and one notice.
- **per-crop-breakdown**: a rice farm in a drought shows the bg_agriculture −5% line and the bg_rice_farms −3% line per point. This depends on 7c's modifier-type display test (V26 family).
- **fallback-impact-modifier** (only if V4 and bands both fail): `add_modifier` with `multiplier` for `state_harvest_condition_drought_impact_mult`.
- Screenshots of the Climate item, the traits, the event and the toasts against `docs/agents/loc-style.md`.

### Questions for the user

None of these changes the architecture or cannot be undone: all are parameters or frozen data. Each is a [default], listed for the user's review:
- the zone lists (general knowledge, frozen TSV);
- oil weight 0.25;
- the calibration fit (1990 and 2020, 2046 free);
- gain cap 10%;
- no climate game rule (R8-3: Module A has no off switch);
- dust storms steppe-only;
- gains applied in one lump per step;
- no JE until phase 10.

### Claims not confirmed

- V4: a `var:` read on a state_region inside `chance`. Also whether `has_variable` works in a harvest `trigger` and in `chance` (bands).
- That a new harvest type in a second file of a non-replaced folder shows correctly (vanilla does load `01_sea_...`, but that file holds sea types).
- Display of the `building_group_bg_<crop>_farms_throughput_add` types: 7c defines them in `cwp_agri_modifier_types.txt`, and they are untested.
- Empty or placeholder modifiers on runtime traits (V26).
- That `on_yearly_pulse` order across the 7b, 7c and 7f files leaves factors at most one year stale. Harmless, but not checked.
- That a trait desc can show an absolute year.
- World 1946 arable: 100,654 (my count of the scratchpad's sr_pristine.txt) against 102,425 (7c judge) and 102,395 (plans).
- The 7c generator was being edited while I read it, so cited line numbers may shift. Re-grep the key names; they were current at the time.
- Historical inputs, not player text: cumulative fossil CO2 since 1946 (about 570 Gt by 1990, about 1,450 Gt by 2020); zone membership; crop weather sensitivities beyond FP 26.1; the Dust Bowl and Virgin Lands references in descriptions.

## The chosen plan

### Phase 7f plan: climate change and harvest conditions (Module A, part f)

Mod root: ``. Unless marked as absolute, every path below is relative to it. I edited nothing.

#### 1. Summary

Phase 7f adds two connected pieces.

1. **One global climate pass a year.**
   - It sums the world's consumption of `coal`, `oil`, `natural_gas` and `refined_fuel`, using state reads (V2 passed for these).
   - It expresses that as a multiple of the first year's rate ("1946-years") and adds it to the cumulative global `cwp_agri_emissions`.
   - It sets `cwp_agri_warming` W = k × emissions, with k calibrated for FP 45.2.
   - From W it does two things. It sets a global harvest-chance factor of (1 + 0.5W) for drought, heatwave, torrential rains and wildfire. It also announces arable-land steps at every +0.25 °C in frozen gain and loss zones. Each step comes with a five-year warning (`cwp_agri_climate_stress` / `cwp_agri_climate_longer_season`), notices and a three-option event. The land moves through 7c's land API (cause `climate`, at most 1% a year, capped at 10% of 1946 land), and each adaptation cuts the loss by a quarter.
2. **A rework of the harvest conditions.**
   - The 15 vanilla types in the mod's same-name overwrite get tagged hook lines: per-crop throughput lines on the `bg_<crop>_farms` groups (FP 26.2), and chance multipliers.
   - The global warming factor sits on a path vanilla itself uses (krakatoa `global_var:` in `chance`).
   - The per-region factor is a region variable recomputed yearly: drought × (1 − 0.5 × irrigated share) × shelterbelts 0.7 × Degraded Soils 1.25; flood × 2 on undrained polders; frost reduced by warming [default].
   - A new type, `cwp_agri_dust_storm`, goes in its own file. It is tied to steppe-type regions with low soil health or recent virgin-land ploughing, and it wears the soil down further.
   - 7d's `cwp_agri_state_harvest_shock` is extended.

V4 is still untested, so the build starts with a test pack. A generator switch picks the chance path, or the fallback: impact modifiers for relief, and script-started conditions for the extra risk. No goods, buildings, laws or history change; the chain gets no step and history entries added = 0.

#### 2. Object list

Marks: [FP §], [spec §], [default], [GAME] (reference or vanilla or mod use), [VERIFY].

**Goods, buildings, PMGs, PMs, laws, game rules:** none new. No game rule for climate: R8-3 says Module A has no off-switch [default].

**Technologies used:** none gate 7f [default]. The climate line shows from 1946.

**Harvest condition types**

- **Edited in place (hook lines, `# cwp_agri hook (phase 7f)`)** in `common/harvest_condition_types/00_harvest_condition_types.txt`. This is the mod's same-name overwrite, and the folder is not in replace_paths. Every vanilla key stays.
- **New file** `common/harvest_condition_types/cwp_agri_harvest_condition_types.txt` [default]: a separate file in the same folder, as vanilla does with `01_sea_harvest_condition_types.txt`. This keeps one writer and the prefix rule. Spec 9 "add at the end" was written for a single file.

**Per-crop lines, added to each `modifier` block** (per intensity point, on top of the existing `building_group_bg_agriculture_throughput_add`, which already reaches the crop groups because they are children of bg_agriculture). Values live in a `PER_CROP` table in the generator, because modifier blocks need literals.

| Type | rye | wheat | rice | maize | millet | Source |
|---|---|---|---|---|---|---|
| drought | 0 | 0 | −0.03 (total −0.08) | −0.01 | +0.03 (total −0.02) | [FP 26.1, 26.2 example] |
| flood | 0 | 0 | +0.035 (flood tolerant) | 0 | 0 | [FP 26.1] |
| frost | +0.025 (halved) | +0.015 (low frost) | −0.02 | −0.02 | 0 | [FP 26.1]; rice/maize [default] |
| heatwave | 0 | 0 | 0 | −0.03 (heat sensitive) | +0.02 | [FP 26.1]; millet [default] |
| torrential_rains | 0 | −0.01 | +0.02 | 0 | 0 | [default] |
| optimal_sunlight | 0 | 0 | 0 | +0.02 | 0 | [default] |
| moderate_rainfall | 0 | 0 | 0 | 0 | +0.02 | [default] |
| tsunami | 0 | 0 | −0.03 (salt in paddies) | 0 | 0 | [default] |
| wildfire, hailstorm, locust_swarm, extreme_winds, disease_outbreak, pollinator_surge, earthquake | no per-crop line: these hit every crop alike | | | | | [default]; FP 36.4 "each gets", recorded as a deviation |

**Chance hooks**, inserted after the `value =` line in each `chance` block. They come in two forms.

Global form [GAME: vanilla uses `global_var` in `chance`]:
```
if = { limit = { has_global_variable = cwp_agri_hc_warm } multiply = global_var:cwp_agri_hc_warm }  # cwp_agri hook (phase 7f)
```
This goes on drought, heatwave, torrential_rains and wildfire. Frost gets the same line with `cwp_agri_hc_cool`.

Region form [VERIFY V4]:
```
if = { limit = { has_variable = cwp_agri_hc_<type> } multiply = var:cwp_agri_hc_<type> }
```
This goes on drought and flood. It replaces 7b's planned drought line, so 7b's factor is folded in.

**`cwp_agri_dust_storm`** [FP 36.4; default numbers]
- **Eligibility (`trigger`):** the region has 7c's `cwp_agri_type_steppe` flag or the trait `state_trait_sahel` / `state_trait_the_loess_plateau` (via `any_scope_state`, as vanilla's vulnerability triggers do), and either `var:cwp_agri_soil_health < 60` or `has_variable = cwp_agri_virgin_land`.
- **`incompatible_with`:** flood, torrential_rains, moderate_rainfall, frost.
- **Range, duration, intensity:** range 1–2; duration 24–52 weeks; intensity 2–5.
- **`chance`:**
  - base 0.002;
  - × `var:cwp_agri_hc_dust`, the yearly product of:
    - soil band: ≥60 → 1, 40–60 → 2, 20–40 → 4, <20 → 6;
    - Degraded or Exhausted ×1.25 [FP 31.3];
    - virgin land ×2;
    - shelterbelts ×0.7 [FP 30.3];
  - × 3 while the region has a drought [default];
  - × the warming factor [default].
- **Modifier:**
  - `building_group_bg_agriculture_throughput_add −0.03`;
  - wheat and maize −0.03, rye and millet −0.02 (on their `bg_<crop>_farms` groups);
  - `building_group_bg_ranching_throughput_add −0.02`;
  - `state_infrastructure_mult −0.02`.
- **Display:** `graphics = extreme_winds` [VERIFY: a key that vanilla uses] with fallback `none`; icon `gfx/interface/icons/harvest_condition_icons/extreme_winds.dds` and the vanilla bad map texture; `has_animation` left at its default [VERIFY]; brown color.
- **Text:** `cwp_agri_dust_storm` "Dust Storms", `_desc` (plain: wind strips dry, ploughed topsoil).

**Static modifiers** (`common/static_modifiers/cwp_agri_climate_modifiers.txt`)

| Key | Scope | Content | Mark |
|---|---|---|---|
| `cwp_agri_climate_stress` | state | Label: "Climate Stress". Shown during the warning and while loss is under way. The description names the cause (world emissions), the fix (the four adaptations) and points to the state-panel line for the year and size. Empty block [VERIFY, 7c's test], fallback farms +0.1% | [spec 5.6, FP 36.3] |
| `cwp_agri_climate_longer_season` | state | Label: "Longer Growing Season", for gain zones | [default] |
| `cwp_agri_drought_tolerant_programme` | state | 10 years: `building_group_bg_millet_farms_throughput_add = 0.1` (event option) | [default] |
| `cwp_agri_climate_programme_cost` | country | `country_expenses_add = 1`, applied with a cost multiplier [GAME, 7c pattern] | [default] |
| Fallback only: `cwp_agri_drought_resilience` | state | `state_harvest_condition_drought_impact_mult = -1` [GAME dynamic type], applied with multiplier = 1 − region factor | [default] |

**Variables** [spec 5.7]
- **Global:** `cwp_agri_emissions` (cumulative, in 1946-years), `cwp_agri_warming` (W), `cwp_agri_emissions_rate` (this year's weekly world sum), `cwp_agri_emissions_ref`, `cwp_agri_hc_warm`, `cwp_agri_hc_cool`, `cwp_agri_climate_year` (counter, 1946 at start), `cwp_agri_climate_steps_announced`, `cwp_agri_climate_steps_matured`, `cwp_agri_climate_step_<k>_year` (k = 1..8, generated), `cwp_agri_top_emitter` (country).
- **Country:** `cwp_agri_country_emissions`, `cwp_agri_country_emissions_share`, `cwp_agri_climate_event_cd`.
- **Region:**
  - `cwp_agri_climate_zone` (+1 gain, −1 loss, set at start);
  - `cwp_agri_hc_drought`, `cwp_agri_hc_flood`, `cwp_agri_hc_dust`;
  - `cwp_agri_climate_adapt` (0–4);
  - `cwp_agri_climate_gained`;
  - 7c's `cwp_agri_land_lost_climate` and `cwp_agri_warn_climate`;
  - `cwp_agri_dust_storm_recent` (timed, 400 days).
- **Reserved for 7g:** `cwp_agri_great_green_wall` (an adaptation) and `cwp_agri_dust_storm_boost` (a multiplier).

**Parameters** (`cwp_agri_param_*`, merged into gen_agri PARAMS, which is the one writer)
- Emissions: `emis_w_{coal,oil,natural_gas,refined_fuel}` 1.0 [FP]; `emis_ref_override` 0 [default].
- Warming: `warming_per_emission_year` 0.0024 [default].
  - Derivation: a historical CO₂ path gives about 128 / 313 / 506 1946-years by 1990 / 2020 / 2046, so W ≈ 0.31 / 0.75 / 1.21 against the targets 0.3 / 0.8 / 1.1 (general knowledge, not player text).
  - Phase 12 sets k from the observer run [FP 45.2(6)].
- Harvest risk: `hc_warming_mult` 0.5 [FP 36.3]; `hc_frost_cooling` 0.25 and `hc_frost_floor` 0.5 [default]; `hc_factor_max` 4 [default]; `polder_flood_mult` 2 [default].
- Land steps: `climate_step` 0.25, `climate_warn_years` 5, `climate_step_share` 0.02, `climate_cap` 0.10 [FP, spec 1]; `climate_gain_cap` 0.10 [default]; `climate_rate` 0.01 [FP 31.4]; `climate_restore_rate` 0.005 [default]; `climate_adapt_cut` 0.25 [FP].
- Adaptations: `adapt_irrigated_share` 0.25 [default; "Irrigation Works" read as at least a quarter of farm levels irrigated, using 7b's variable]; `adapt_millet_share` 0.5 [spec 6.3 "majority"].
- Dust storms: `dust_*` band values; `dust_soil_loss` 1.0 a year [default].
- Event: `climate_event_cd_years` 10, `programme_years` 10, `programme_cost` [default].
- Reused from 7c: the shelterbelt factor 0.7 and the soil factor 1.25.

**Script values** (`common/script_values/cwp_agri_climate_values.txt`)
- `cwp_agri_state_fuel_use` (state): Σ weight × `sg:<fuel>.state_goods_consumption` [GAME V2].
- The region factor values `cwp_agri_region_hc_{drought,flood,dust}`: products of 7b's `cwp_agri_drought_irrigation_factor` and 7c's `cwp_agri_shelterbelt_harvest_factor` / `cwp_agri_soil_harvest_factor`, bounded by `hc_factor_max`.
- `cwp_agri_region_adapt_count`.
- `cwp_agri_region_climate_target_units`.
- The `cwp_agri_ui_*` values (W, the region's factors, the next step's year and size, adaptations, land lost or gained).

**Scripted effects** (`common/scripted_effects/cwp_agri_climate_effects.txt`)
- `cwp_agri_climate_set_zones`: generated, `s:STATE_X = { set_variable cwp_agri_climate_zone }`, run at game start.
- `cwp_agri_climate_yearly`, in global scope, does in order:
  1. a country sum through `every_country`, then `every_scope_state`;
  2. the world rate, ref, emissions and W;
  3. `hc_warm` and `hc_cool`;
  4. top emitter through `ordered_country`;
  5. steps;
  6. `every_state_region` with `limit` (regions with farms or a zone): set the `hc_*` region variables;
  7. for zone regions, run `cwp_agri_climate_region`;
  8. a `debug_log` "CWP_AGRI_CLIMATE;…" line.
- `cwp_agri_climate_region` moves land toward the target:
  - loss: `cwp_agri_lose_land` (cause `climate`);
  - restore after a new adaptation: `cwp_agri_restore_land`;
  - gain: `cwp_agri_add_land` with type none (see the 7c hook).
  It also sets or clears the modifiers and posts notices.
- Event-option effects; `cwp_agri_climate_on_hc_started` (sets `cwp_agri_dust_storm_recent`).

**Scripted triggers** (`cwp_agri_climate_triggers.txt`): `cwp_agri_climate_adapt_{irrigation,drought_crops,shelterbelts,green_wall}`, each with a `custom_tooltip`; `cwp_agri_dust_storm_eligible`.

**Messages** (`common/messages/cwp_agri_climate_messages.txt`, own file, because 7c and 7d both claim `cwp_agri_messages.txt`)
- `cwp_agri_climate_step` (feed to all players): "Global warming has reached +0.5 °C since 1946", naming the top emitter.
- `cwp_agri_climate_warning` (toast to owners).
- `cwp_agri_climate_land_change` (feed).
- Text keys `notification_<key>_name/_desc` [mod pattern].

**Event** (`events/cwp_agri_climate_events.txt`, namespace `cwp_agri_climate`): `cwp_agri_climate.1` "Climate Stress" fires on a country's first warning (10-year cooldown). It uses image `africa_desert_expedition` [GAME] and has three options:
- **a) Promote drought-tolerant crops:** the programme modifier plus its cost.
- **b) Expand irrigation:** `start_building_construction = building_irrigation_works` in the country's most farmed state of the region, with the option's trigger `can_construct_building`.
- **c) Take no action.**

AI weights are set with `ai_chance`.

**On_actions** (`common/on_actions/cwp_agri_climate_on_actions.txt`, own file, 7d pattern)
- `on_yearly_pulse = { on_actions = { cwp_agri_on_yearly_climate } }` [GAME, mod use].
- `on_game_started` → zones and the counter.
- `on_harvest_condition_started_in_country` (root country, `scope:state` [GAME 00_code_on_actions]) → the dust-storm soil flag. Appending to a code on_action from our own file is [VERIFY]; the fallback is a yearly `has_harvest_condition` check.

**Interface:** a "Climate" status item (`CWP_AGRI_UI_CLIMATE` "Climate +0.4 °C", tooltip `_TT`). It is added to `gen_state_overview.py` ITEMS next to 7c's Land and Soil item. The tooltip shows W, the region's drought chance factor and its parts, the zone, "arable land will fall by about 2% from 1998 unless…", the four adaptations ticked or not, and climate land lost or gained. It uses `GetGlobalVariable('cwp_agri_warming').GetValue` [GAME, mod use]; the `|1` format and the "°" glyph are [VERIFY].

#### 3. Changes to existing objects; history

- `00_harvest_condition_types.txt`: tagged lines only (about 25 per-crop lines and 7 chance lines). There are still 15 vanilla keys.
- `gen_agri.py`:
  - `CLIMATE_ENABLED`, calling `gen_agri_climate.build(out, NEW_TEXT, PARAMS)` and `patch_shared`;
  - the debug-event fields `W`, `emissions`, `climate_lost`.
- `gen_agri_policy.py` (7d): refactor the trigger to a `HARVEST_SHOCKS` list. 7f appends heatwave, locust_swarm and `cwp_agri_dust_storm` [default]. The two text lines that say "a drought or flood" become "a drought, flood, heatwave, locust swarm or dust storm".
- `gen_agri_land.py` (7c), tagged hooks:
  - a soil drift part `dust` (−`dust_soil_loss` where `cwp_agri_dust_storm_recent`);
  - `cwp_agri_add_land` must accept a type that consumes no potential (`climate`);
  - the reserved `cwp_agri_warn_climate` and `cwp_agri_land_lost_climate`.
- `gen_state_overview.py`: one ITEMS row. Rerun it against vanilla.
- **History and state regions:** none, so no chain step. `chain.py --dry` writes nothing. History entries added: 0.
- **Zones:** the frozen `tools/data/cwp_agri_climate_zones.tsv` is built once by `gen_agri_climate.py --build-zones` and then committed.
  - Sources: candidates from vanilla `common/geographic_regions` (06_old) and pristine traits, plus a hand list; existence of every key is asserted.
  - Gain candidates:
    - Prairies: SASKATCHEWAN, MANITOBA, ALBERTA;
    - southern Siberia: TOMSK, TOBOLSK, ALTAI, KRASNOYARSK, IRKUTSK, BURYATIA;
    - Scandinavia and Finland: about 20 regions;
    - northern China: NORTHERN_MANCHURIA, SOUTHERN_MANCHURIA, SHENGJING, HINGGAN.
    - That is about 2,000 to 2,500 arable units.
  - Loss candidates:
    - the 8 Sahel-trait regions;
    - the Mediterranean: southern Iberia, southern Italy, Greece, the Maghreb, Anatolia, Cyprus, the Levant;
    - the Middle East: arabic_old and western Persia;
    - the South Asian plains: PUNJAB, DELHI, RAJPUTANA, AGRA, AWADH, SINDH;
    - the Australian interior: SOUTH_AUSTRALIA, WESTERN_AUSTRALIA, NORTHERN_TERRITORY;
    - the US south-west: CALIFORNIA, NEVADA, ARIZONA, NEW_MEXICO, UTAH.
    - That is about 15,000 arable units, out of a world total of 102,395.
  - Expected by 2046 at W ≈ 1.1 (4 steps): about −8% before adaptation, under the 10% cap.

#### 4. Generators and order of work

0. **Preconditions.** 7c is built: the land API, `cwp_agri_soil_harvest_factor`, `cwp_agri_shelterbelt_harvest_factor`, `cwp_agri_type_steppe`, and the `building_group_bg_<crop>_farms_throughput_add` definitions and their text. 7d is built. Merge `origin/CWP2` and record the 7f start commit. Check: a clean tree, and `chain.py --dry` writes nothing.
1. **Test pack on `econ/arch-tests`** (not this branch), described in §6. The user launches it. Record the results and set `V4_MODE = 'chance' | 'fallback'` in the generator. Check: a PROGRESS line for every test.
2. **Zones.** Write `gen_agri_climate.py` (`--mod`, `--pristine 16f95f818`, `--game`, `--build-zones`, `--dry`) and the TSV. Check: the dry run prints regions and arable per zone and sub-zone, and asserts that every key exists and that no region sits in both zones.
3. **Harvest hooks (`patch_shared`).** It strips the tagged lines, then reinserts them, so a second run changes nothing. Check: the `--dry` diff shows only tagged lines; there are still 15 keys; each insertion is asserted.
4. **Dust storm file and text.** Check: `check_mod.py common/harvest_condition_types` gives 0.
5. **Script, database and the gen_agri switch:** values, effects, triggers, modifiers, messages, event, on_actions and text. Check: `check_mod` gives 0 on those folders, and the key/text check shows 0 missing.
6. **Hooks in gen_agri_policy and gen_agri_land; rerun gen_agri.** Check: the diffs touch only the shock list, the text and the dust drift part.
7. **Interface.** Rerun `gen_state_overview.py`. Check: the `gui/states_panel.gui` diff is the one item.
8. **Separation greps and docs.** Update PROGRESS ([default] rows, shared files, the launch list, untested items, unchecked facts), `.claude/rules/map.md` (the second harvest file, per-crop lines, the hook) and `economy.md`; run `check_doc_facts.py`.
9. **Independent review** of `<7f start>..HEAD`, then the user's launch. Status: `launched`, then `checkpoint pending`.

**Fallback mode** (V4 fails for region variables or script values):
- The chance hooks keep only the global lines.
- Drought relief from irrigation and shelterbelts becomes `cwp_agri_drought_resilience` (an impact modifier, applied yearly per state). It is legible as a state modifier.
- Extra risk (Degraded ×1.25, polders ×2) and all dust storms are started by script with `start_harvest_condition_with_params` [GAME]. A quarterly pass (month counter) runs over the flagged regions only (about 100), with literal banded chances, because `random` with a script-value `chance` is unconfirmed (7b note). The dust storm type then has `chance = { value = 0 }`.

#### 5. Hooks left; what 7f must not create

| For | 7f leaves | 7f must not create |
|---|---|---|
| 7g | `cwp_agri_great_green_wall` (counted as an adaptation; its restoring uses 7c's `restore_land` for climate and soil); `cwp_agri_dust_storm_boost` (the Virgin Lands "dust-storm decade"); the climate step data, for the water megaprojects | Megaproject decisions, bars, the game rule |
| 7e | Nothing; the per-crop table is independent | – |
| Phase 10 | Messages and the panel item | Alerts ("climate stress announced", FP 40), a climate map mode, a climate journal entry or emissions ledger, Intelligentsia or environmental IG reactions, an AI that prioritizes adaptations in stressed regions, any treaty |
| Never | – | Sea-level or coast change (spec 2); a date-triggered warming |

#### 6. Acceptance checks

**Commands**
- `python docs/economy-rebuild/tools/gen_agri.py --mod . --dry`: prints the per-crop matrix, the chance-hook count (7 lines), zones and arable, and the parameters; a second write gives an empty `git diff`.
- `python ".claude/tools/check_mod.py" common/harvest_condition_types common/static_modifiers common/script_values common/scripted_effects common/scripted_triggers common/messages common/on_actions events gui/states_panel.gui localization/english/cwp`: 0 findings.
- `git diff <start> -- common/harvest_condition_types/00_harvest_condition_types.txt | grep '^[+-][^+-]' | grep -vc 'cwp_agri hook'`: 0.
- `grep -c '^[a-z_]* = {' common/harvest_condition_types/00_harvest_condition_types.txt`: 15.
- `chain.py --mod . --pristine 16f95f818 --dry`: writes nothing.
- `grep -rln cwp_agri_ common gui | grep -v cwp_agri`: only tagged hook files.
- No date trigger: `grep -n "game_date\|year >" ` on the new files finds nothing.

**Test pack (before the build)**
- **V4.** In `drought.chance`:
  ```
  if = { limit = { has_variable = cwp_v4 } multiply = var:cwp_v4 }
  ```
  and the same through a script value. Set `cwp_v4 = 79` on two regions (effective chance about 0.2, the define's ceiling) and 0 on two drought-prone regions. Run one year. Expected: drought in both 79-regions within about 6 months, and never in the 0-regions.
- **Global variables in chance:** a control line already proven by vanilla.
- **The new type in a second file:** name, icon, map color and particles; `console start_harvest_condition = cwp_agri_dust_storm` on STATE_AKMOLINSK.
- **Per-crop lines:** they show in a wheat farm's and a rice farm's throughput breakdown during a drought.
- **The code on_action** appended from our file fires.
- **Fuel sum:** world coal from `every_state` sums against a market panel.
- **Display:** `GetGlobalVariable … |1` and "°".
- **Fallback effects:** `start_harvest_condition_with_params` and `state_harvest_condition_drought_impact_mult` through `add_modifier` with `multiplier`.

**Launches for the user (after the build)**
1. `error.log` shows no new lines over the 7d baseline.
2. On 1947.1.1 the game log has a `CWP_AGRI_CLIMATE` line: rate > 0, ref set, W about 0.002.
3. Console: set `cwp_agri_emissions` to 210 and step one year. Expected: W ≈ 0.5, two steps announced, the Climate Stress / Longer Growing Season modifiers on zone states, the notice, the event for the player, and the panel line. Step five years: loss at 1% a year, shown in the tooltip; building Irrigation Works in the region cuts the target and starts the restore.
4. A dust storm on a ploughed steppe region: the soil part −1 in the next yearly pass.
5. 7d: a heatwave under Food Stress gives a Food Crisis.
6. Screenshots for `loc-style.md` lengths.

**Observer run (with the phase 7 checkpoint)**
- W and the emission rate in 1960, 1970 and 1990, against +0.3 in 1990;
- drought, heatwave and dust-storm counts per decade;
- dust storms in the Kazakh and Great Plains regions against soil;
- climate land lost and gained by zone, and adaptation counts;
- famines in drought years;
- events and AI option choices;
- `rss_mb` and speed.

#### 7. Risks and open questions

**Ask the user** (each one is reversible, so [default] until answered)
- **Q1. Zones.** The FP names areas; the lists in §3 come from general knowledge. Central Asia and the US Great Plains are not in the FP's loss list and are left out.
- **Q2. Emission weights.** Counting both oil and refined fuel double-counts refinery feedstock. The default keeps FP's four goods at weight 1, and the single calibration constant absorbs it.
- **Q3. Frost.** Frost chance falls with warming (×max(0.5, 1 − 0.25W)). This is not in the FP; drop it if FP's four types only are wanted.

**[default] decisions**
- All numbers.
- The reference rate is the first in-game year's (override parameter available).
- Linear W in cumulative emissions.
- Region factors precomputed yearly.
- Dust storms as a new type in their own file.
- No per-crop lines for non-weather types.
- Gains capped at 10%, at the same 1% a year.
- The three new shock types for 7d.
- One event, no journal entry.

**Risks**
- **V4 fails:** the fallback is ready (§4).
- **The engine caps the effective chance at 0.2 per check** (`HARVEST_CONDITION_CHANCE_THRESHOLD`), so multipliers above about 80× do nothing.
- **Conditions spread to neighbours** (`range`), while our factors act only at the epicentre.
- **Per-crop lines stack** with the generic bg_agriculture line and with ranching's double line (vanilla).
- **A distorted 1947 snapshot** (shortages at start) skews W. Use the override parameter in phase 12.
- **7c dependencies:** the API signature, the empty modifier block, the type for climate gains. 7c must be built first.
- **Notice spam:** notices post only on step changes.

#### 8. Assumed or not confirmed

**[GAME]**
- Effects: `start_harvest_condition`, `start_harvest_condition_with_params`, `finish_harvest_condition` (state_region); `set_global_variable` / `change_global_variable`; `post_notification`; `start_building_construction`; `add_modifier` with `multiplier`.
- Triggers: `has_harvest_condition` (state_region), `has_global_variable`, `can_construct_building`, `has_state_trait`.
- Iterators: `every_country`, `every_state`, `every_state_region`, `ordered_country`, `every_scope_state`.
- On_actions: `on_yearly_pulse` (mod use); `on_harvest_condition_started_in_country` (root country, `scope:state`).
- Modifier types: `state_harvest_condition_drought_impact_mult` (dynamic); `country_expenses_add`.
- Defines: `NHarvestConditions` (threshold 0.2, period 3).
- Content checks: `global_var:` in `chance` and `intensity` (vanilla); the 15 types and the vulnerability triggers in vanilla `00_geography_triggers.txt` (state_region root, folder not overridden); the event videos `africa_desert_expedition` and `asia_dead_cattle_poor_harvest`.

**[VERIFY]**
- V4: region variables and script values in `chance`.
- `graphics = extreme_winds` and `has_animation` on a new type.
- Appending to a code on_action from a mod file.
- `|1` formatting and the "°" glyph.
- Empty static modifier blocks.
- That `on_yearly_pulse` fires once a year near 1 January.
- That 7c's per-crop modifier types display.

**Facts not checked against a source**
- The historical CO₂ path behind k (not player text).
- The dust-storm description's examples: the 1930s Great Plains and the 1960s Kazakh steppe.
- The zone membership.
- The per-crop sensitivities beyond FP 26.1.
