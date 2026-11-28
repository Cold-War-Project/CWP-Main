# Phase 7c design: land potential, standard land projects, soil health and land loss

How this was chosen: three `Plan` agents drafted independently from one brief (2026-11-26); a judge that wrote none of
them scored them and picked `plan_2.md` (the plan below), with amendments. **The judge's amendments win over the plan text
where they disagree.** The main session's build notes, where it departs from both, are in PROGRESS.md.

## Judge report (2026-11-26)

I judged the three phase 7c plans. **plan_2.md wins**, with the amendments listed below. I edited nothing.

### Scores (1-5)

| Criterion | plan_1.md | plan_2.md | plan_3.md |
|---|---|---|---|
| 1. Fidelity to FP 30.1-30.3, 31 and spec (C1-C16, R8-R10) | 4 | 4 | 4 |
| 2. Buildability with verified engine names | 3 | 4 | 3 |
| 3. Database keys and history facts | 4 | 4 | 3 |
| 4. Generators and chain discipline (one writer per file) | 4 | 5 | 4 |
| 5. Design rules (simulation decides, legibility, real choices, terms, V18) | 4 | 3 | 5 |
| 6. AI behaviour, risk, performance | 3 | 4 | 4 |
| 7. Hooks for 7d-7g and phase 10, [VERIFY] items and fallbacks | 4 | 5 | 4 |
| **Total** | **26** | **29** | **27** |

**Why plan_2.md wins:**
- **Easiest for 7f and 7g to build on.** It has a real land API with a cause argument (`cwp_agri_add_land`, `cwp_agri_lose_land`, `cwp_agri_restore_land`), plus a works-cap delta. The `climate` cause is already capped at 0.10. 7g adds its costs through an `UPKEEP_TERMS` table. The shelterbelt finish effect can be reused by the Great Plan. It also plans a setup for regions with no 1946 arable land, which the desert megaprojects (Great Man-Made River, Qattara) will need.
- **Cleanest generator discipline.** `gen_agri.py` merges `gen_agri_land.PARAMS` into the parameters file and writes the land on_actions behind a `LAND_ENABLED` switch, so each file keeps one writer. It reuses `conv_agri_water.load_regions` / `classify` (both exist, `conv_agri_water.py:47,66`) and reads the map from the pristine commit 16f95f818.
- **It does not depend on an untested engine behaviour for land changes.** `add_arable_land` is applied in literal ±512…±1 steps. Vanilla only ever passes integer literals.
- **It reads two mod facts correctly that the others get wrong.** Logging camps take arable land and have no cap: `bg_logging` sits under `bg_agriculture` (`land_usage = rural`) and `building_logging_camp` appears only in `arable_resources`. The soil traits stay off logging and ranches.

**Its weak points:**
- It has the AI switch drainage on with `activate_production_method`, which V18 rules out.
- It sets the devastation threshold on the wrong scale.
- It has no popup events.

**plan_3.md** has the best design work: real-choice warning events, an AI order that follows FP 39 to the letter, and 1946 soil chosen so the new Fertile trait does not stack. But it has two engine errors and a weaker loss API. **plan_1.md** has two strong points worth taking over: a ceiling on Traditional drift and a test pack run first. Its virgin-land penalty never fires, though, and its terrain-only forest rule spreads potential across Europe.

### Amendments to plan_2.md

**Errors to correct**

1. **Drop `cwp_agri_ai_drainage`.** Setting a PM with `activate_production_method` for the AI is what V18 forbids (`PROGRESS.md:62`; [default] row at `PROGRESS.md:121`: "never by `activate_production_method` alone"). Leave AI salinity as an accepted risk: drainage is locked only under `law_regulatory_bodies` and `law_worker_protections` (7b Q3, `designs/phase7b.md:388`). Hand the AI rule to phase 10 and have the observer run watch it.
2. **Devastation scale.** Use 0.2 to 0.3, not 50. Vanilla compares `devastation > 0.2` (`common/decrees/00_decree.txt:211`) and `> 0.1` (`00_acw_entries.txt:586`), even though `DEVASTATION_MAX = 100` (`00_defines.txt:2080`). Keep it [VERIFY], with a 50 fallback.
3. **Per-crop throughput modifiers need definitions and text.** The mod defines building-group modifier types itself (`REPLACE_OR_CREATE:building_group_bg_tourism_throughput_add`, `common/modifier_type_definitions/cwp_building_modifier_types.txt:1300`) and gives them text in `localization/english/cwp/interface/cwp_missing_modifier_loc_l_english.yml:52`. Phase 5 also had a raw-key display line to fix (`PROGRESS.md:357`). 7c must define `building_group_bg_{rye,wheat,rice,maize,millet}_farms_throughput_add`, through the gen_agri writer or a `cwp_agri_` modifier-types file. 7a had assigned this to 7f (`designs/phase7a.md:194`); record that it moves forward to 7c.
4. **Vanilla arable sources are both dead.** `lowlands_land_reclamation` is disabled (`common/decisions/zz_vanilla_decisions.txt:268`, `possible = { always = no }`). `events/land_reclamation.txt` contains no `add_arable_land`. The Hokkaido button's journal entry `je_taming_the_north` is disabled (`zz_unwanted_vanilla_journal_entries.txt:4123`). So the plan's own land tracking is complete, and no Japan hook line is needed (this also applies to plan_1.md's step 7). Say so in the [default] row.
5. **Clarify or move `cwp_agri_unwatered_desert_land`.** As written it is "farms −1" times (desert share − irrigated share), which is unclear and possibly heavy. FP 30.3's "if water supply fails, its farms collapse" is a 7f water-failure story. Either keep only `cwp_agri_desert_land` for 7f to read, or define the penalty as a small throughput loss with the formula shown in the tooltip.
6. **Use the trigger vanilla already uses for "largest owner".** Use `is_largest_state_in_region` (state trigger; vanilla `00_canada_australia.txt:124`, `01_trade_policy.txt:178`). Keep the `num_provinces` ordering (`event_targets.md:350`: value link on state and state_region) only as the fallback after the test. Keep running the region pass from the global `on_yearly_pulse` + `every_state_region`, as planned. That is better than plan_3.md's state-pass gate, which can double-run or skip a region on ties.
7. **Clear Forest outcry tech.** Use `urban_ecology` (era_4, 1960-70; `30_society.txt:944`), not `climate_sciences` (era_3). The FP's "1980s tech" has no counterpart because the tree stops at era_5, and the only era_5 techs are digital and military. This is plan_1.md's reasoning.

**Strong points to fold in**

8. **From plan_1.md: Traditional Varieties' +0.5 drift only below about 80.** Without it, the world's 1946 peasant farms rise from 72 to Fertile (>85) in about 26 years. plan_2.md caps only the projects. Record it as a deviation from FP 31.2, as plan_1.md's Q5 does.
9. **From plan_1.md: run the test pack first** on `econ/arch-tests`, before the land-loss path is trusted (step 2), with each fallback switch decided by the result. plan_3.md adds `LOSS_MODE` / `FREE_SHARE_MODE` generator switches; take those too.
10. **From plan_1.md: spare commercial land until the negative-arable test settles it.** Never cut arable below the farm, plantation and ranch levels in use, so subsistence shrinks first. This replaces the "Overworked Land" fallback as the default.
11. **From plan_1.md: a debug event.** Add `cwp_agri_debug.2` with one CWP_AGRI_LAND line per region (soil, drift parts, traits, salinity years, arable 1946/now, losses, potentials). Put it in its own `events/cwp_agri_land_debug_events.txt` written by gen_agri_land, or merge it through gen_agri. gen_agri owns `events/cwp_agri_debug_events.txt` and appends to it (`gen_agri.py:535-541`).
12. **From plan_3.md: two or three warning events with real choices**, posted to the player when a warning stage starts:
    - Soils wearing out: start a soil project, fund an agricultural extension service (cost, +0.5 drift for 10 years), or do nothing.
    - Rising salinity: drain our works in the region (player only, so V18 does not apply), or accept the risk.
    - Urban sprawl: a green belt, or let the cities grow.
    
    These meet AGENTS.md's real-choice rule, and the terms are established ones. plan_2.md has no events at all.
13. **From plan_3.md: AI order per FP 39** (FP line "prefers low-risk projects when soil health is falling"): Reclaim first; then Shelterbelts or Terraces where soil is Worn or worse and drift is negative; then land-gain projects when free arable land is under 10% and reserves are at least 2× the cost; Polders only with 5× reserves.
14. **From plan_3.md: 1946 soil.** Start soil-trait regions at about 80, so the new Fertile trait does not stack with vanilla `state_trait_good_soils` (+10% `bg_agriculture`) in 1946. This also settles plan_2.md's Q4 as a [default].
15. **Virgin-land penalty.** Keep plan_2.md's rule (mechanized, non-No-Till levels) or plan_3.md's (the Improved, HYV and GM share). Both see that 7b made HYV wheat need Irrigated (`gen_agri.py` CROP `wheat hyv_water=True`), so FP's "under HYV" never fires on rain-fed steppe. plan_1.md misses this.
    - Note for phase 12: FP 31.5's own Kazakh example (−3 a year for about 26 years) does not follow from the 31.2 table, since the extra −2 lasts only 10 years.
16. **Land-potential source.** Use plan_3.md's evidence that terrain alone is noisy (forest potential for Svealand and Picardy). Keep terrain as a checked column, with the traits and the frozen TSV deciding eligibility, as plan_2.md mostly does already.
    - The trait counts check out: steppe/prairie/pampas/Great Plains 31 regions, good/black/volcanic/scanian/pannonian 40.
    - Pick a world total between plan_3.md's 3-5% and plans 1/2's 15-19% of arable. The steppe share should be large enough for 7g's Virgin Lands Campaign to draw on the same `potential_steppe`.
17. **Keys and figures.** The pristine map has 677 land regions with 102,425 arable (plan_2.md is exact; plan_3.md's "765" counts seas). Of the TSV candidates I checked, these exist: AKMOLINSK 114, URALSK 115, TOMSK 235, HINGGAN 167, HOLLAND 29, FRIESLAND 25, YANGHO 48, EAST_BENGAL 710, MINSK 152, VOLHYNIA 93, EQUATORIA 218, FLORIDA 174, PALESTINE 34, RAJPUTANA 551, UPPER_EGYPT 44, MIDDLE_EGYPT 135, TARAPACA 10, ANTOFAGASTA 8, YUNNAN 186, AMHARA 288, WEST_JAVA 422, CENTRAL_JAVA 217, SCHLESWIG_HOLSTEIN 51. Not present as named: SHAANXI, SIND, LOWER_EGYPT (from plan_3.md). Keep the generator's assertion that every TSV key exists.
18. **Small fixes.**
    - Agroforestry: add a separate `SOIL_SECONDARY` table rather than a new tuple field. The `SECONDARY_NEW` unpacking at `gen_agri.py:443` stays as it is (plan_1.md would break it).
    - Icon `PMI + 'simple_forestry.dds'` exists.
    - Trait icons good_soils, poor_soils, dry_climate, disaster_zone, resources_lumber, mountain and swamp all exist in vanilla.
    - "FP 31.6", named in the brief and in FP 30.3, does not exist; war land loss is in 31.5 (plan_3.md's catch). Note it in PROGRESS.
19. **Scarred Land: trait or modifier.** FP 40 lists Scarred Land among "Traits shown on the map" (FP line 1990), while spec 5.6 lists it among the modifiers. Make it a trait as plans 1 and 3 do, or keep plan_2.md's modifier and say why. Either way, record it as [default].

**Points I checked and confirmed:**
- All tech gates exist with the stated eras: `agricultural_mechanization` era_1, `industrial_pneumatics_and_hydraulics` era_1, `no_tillage_agriculture` era_3, `managed_sustainable_forestry` era_4.
- `ig_intelligentsia` exists (`common/interest_groups/cwp_intelligentsia.txt`).
- These keys exist: `pm_no_drainage`, `pm_drainage_channels`, `pm_reservoir_multipurpose`, `building_irrigation_works`, `building_urban_center`.
- Fishing wharf caps exist in about 400 region entries.
- No region carries a malaria trait.
- The money-upkeep pattern uses `country_expenses_add = 1` (`cwp_decolonization_africa_modifiers.txt`). Phase 6's campaign upkeep is bureaucracy, not money, so plan_1.md's "same mechanics as phase 6" is inexact.

### New launch tests (named descriptively; the main session numbers them)

- **Negative arable below land in use:** `add_arable_land = -N` where farms fill the region. What happens to the farm levels, subsistence and `free_arable_land`; then save, reload and unpause with no crash (the V20 lesson).
- **Split-region arable sharing** (V7's open part): +10 on a split region, each state's arable before and after.
- **Largest state in a region:** what `is_largest_state_in_region` measures on a split region and on a tie; the `num_provinces` fallback.
- **Land values as script values:** `arable_land`, `free_arable_land` and `devastation` read in a script value and shown in loc; the devastation scale (0-1 or 0-100); whether free land counts subsistence.
- **Runtime soil traits:** trait keys without the `state_trait_` prefix, added at runtime; they show in the panel and on the map; an empty modifier block is accepted; the new per-crop throughput types display (not raw keys).
- **Negative fishing cap cut:** negative `change_resource_potential` on the capped `building_fishing_wharf`, including below built levels.
- **Project upkeep line:** `country_expenses_add` upkeep shows under Government Expenses with the right sign.
- **Scope names in notifications:** `SCOPE.sState` in notification text (also open from phase 1's deposit toasts).
- **Variables survive the lobby:** `on_game_started` region variables (soil, potentials) are still there after the lobby.
- **If amendment 12 is taken:** the warning events fire once per stage; the player drainage option holds.
- **V4 regression:** carried forward; 7c only stores the factor values.

### Questions for the user

- **War warning time.** FP 31.5 gives 2 years of devastation; the locked fairness rule (spec §1 "warned ≥5 years ahead", FP 31.4.2) gives 5. Because §1 is locked, a 2-year exemption needs the user's word. [default proposed: 2 years for war only, since the land is out of use rather than lost and comes back by itself.]

Everything else is [default] and reversible: the land-potential source (terrain, traits and a frozen TSV; no resource design source is in the repo), the potential scale, soil traits on subsistence (default no), the Traditional ceiling, the virgin-land rule, sparing commercial land, Agroforestry as a Secondary PM, and all numbers. The main session tells the user about each one.

### Claims I could not confirm

- Whether `add_arable_land` accepts a variable or script value. It doesn't matter for plan_2.md's literal ladder.
- What "largest" means in `is_largest_state_in_region`.
- Whether `ordered_scope_state` with `order_by = num_provinces` works as plan_2.md uses it.
- Whether `arable_land`, `free_arable_land` and `devastation` can be read as script values. They are documented as state-scope comparison triggers only, not as value links.
- The devastation scale.
- Whether empty or zero-line static modifiers and trait modifier blocks are accepted.
- Whether a state trait key without the `state_trait_` prefix works. The mod's own traits use the prefix (`state_trait_cwp_econ_beaches`).
- Whether `SCOPE.sState` resolves in message text.
- Whether two event files may declare the same namespace (`cwp_agri_debug`).
- Each plan's potential and soil-band estimates. I did not rerun them; only the region count, the world arable total and the trait counts above were checked.
- Every historical fact the plans give for player text: Virgin Lands scale, Zuiderzee, Saemangeum, Pripet, Pontine, Dazhai, the Soviet (1949-53) and Three-North (1978) shelterbelts, Transmigrasi, green belt (1955), agroforestry dates. All of it is general knowledge.

The pristine state regions I concatenated for these counts are in (scratchpad)

## The chosen plan

## Phase 7c plan: land potential, standard land projects, soil health, land loss (Module A, part c)

Mod root: `` (paths below are relative to it).

### 1. Summary

Phase 7c adds no good, building or law, and it changes no 1946 history or state-region file, so the chain gets no new step. It adds four things:

1. **A data generator, `docs/economy-rebuild/tools/gen_agri_land.py`.** It reads the pristine map at `16f95f818` and writes one game-start effect. That effect sets, on every state region:
   - its 1946 arable land, as a bookkeeping base;
   - its starting soil health;
   - its hidden land potential by type.

   The inputs are `map_data/province_terrains.txt` (terrain share per region), the region's traits, 7b's irrigation classes, and a small frozen override table, `tools/data/cwp_agri_land_1946.tsv`.
2. **A yearly region pass on the global `on_yearly_pulse`.** For each region it:
   - moves soil health using the `soil_drift` column already in `gen_agri.py` LADDER, a new Agroforestry Secondary PM, project bonuses, natural recovery and a virgin-land penalty;
   - sets four soil traits with ±2 hysteresis;
   - runs the four land-loss causes (soil, salinity, urban sprawl, war). Each cause has a visible warning timer, a loss of at most 1% a year, a cap, a way back, and a notice to every owner of a split region.
3. **Nine standard projects (FP 30.3) as state-panel buttons.** They are scripted GUIs in a "Land Projects" row added by `gen_state_overview.py`, the phase 6 campaign pattern. They are offered only to the largest owner of a region. Each has a one-off cost, upkeep while it runs (a `country_expenses_add` modifier), a duration, a per-state cooldown and side effects listed in the tooltip. The AI uses a yearly scripted pass, because vanilla never uses `ai_chance` on scripted GUIs.
4. **Shared building blocks for 7f and 7g.** Land is changed only through integer `add_arable_land` steps (binary decomposition: [GAME] literals only). On top of that sits one land API: add land, lose land by cause, restore land, change the irrigation cap.

Agroforestry belongs here and is specified: a farm Secondary PM with soil drift +0.5.

### 2. Object list

Marks: [FP §], [spec §], [default], [GAME], [VERIFY].

#### Goods, buildings, building groups, laws, technologies
- No new goods, buildings, building groups, laws or law groups.
- Technologies used, all confirmed in `common/technology/technologies/`:
  - `agricultural_mechanization` (era 1): gates Plough the Steppe [FP 30.3 "mechanisation tech"].
  - `climate_sciences` (era 3): from this technology, Clear Forest costs Intelligentsia approval [default; FP "1980s tech, environmentalism"; alternative `urban_ecology`, era 4; check what years era 3 covers].
  - `no_tillage_agriculture` (era 3): gates Agroforestry [default].
- No other project has a technology requirement (the FP names none).

#### Production methods (in `gen_agri.py`, not the new generator)
- `pm_agroforestry` "Agroforestry", added as a new row of `SECONDARY_NEW`, on all five farms:
  - unlocked from Improved Varieties up (the `'improved'` rule; the 7b review found that fixed outputs on Traditional farms beat the main crop);
  - tech `no_tillage_agriculture`;
  - `unscaled goods_output_grain_mult = -0.15`; wood 3, workforce-scaled (about the grain it takes at Improved: 20 × 0.15 = 3 grain, and grain and wood both cost 20; grain 22 since phase 12 G1);
  - no jobs; icon `PMI + 'simple_forestry.dds'` (vanilla).
  - Text: "Rows of trees among the fields shelter the soil and give timber and fuel."
- New table `SOIL_SECONDARY = {'pm_agroforestry': +0.5}`. The soil pass adds this to the cultivation drift.
- The other Secondary PMs have drift 0 [default].
- `secondary_values` and the employment check cover the new PM.

#### State traits: new file `common/state_traits/cwp_agri_traits.txt`
Keys as spec 5.6 names them (the mod's other traits use a `state_trait_` prefix; the spec key wins). The farm modifiers go on `building_group_bg_{wheat,rye,rice,maize,millet}_farms_throughput_add` and `bg_plantations`, not on `bg_agriculture`, which in this mod also holds logging, ranches and subsistence.

| Key | Band | Modifier | Icon | Mark |
|---|---|---|---|---|
| `cwp_agri_soil_fertile` | soil > 85 | farms +5% | `state_trait_icons/good_soils.dds` | [FP 31.3] |
| `cwp_agri_soil_worn` | 40–70 | farms −5% | `poor_soils.dds` | [FP 31.3] |
| `cwp_agri_soil_degraded` | 20–40 | farms −15% | `poor_soils.dds` | [FP 31.3]; harvest +25% in 7f |
| `cwp_agri_soil_exhausted` | < 20 | farms −25% | `poor_soils.dds` | [FP 31.3]; land loss |
| `cwp_agri_rising_salinity` | salinity years ≥ 10 | farms −5%, plantations −5% | `dry_climate.dds` | [spec 5.6, FP 31.5]; modifier [default] |
| `cwp_agri_shelterbelts` | project finished | none (record) | `resources_lumber.dds` | [default] |
| `cwp_agri_terraces` | project finished | none (record) | `mountain.dds` | [default] |
| `cwp_agri_polders` | project finished | none (record) | `swamp.dds` | [default] |

- An empty `modifier` block is [VERIFY]. Fallback: farms +1%.
- The trait descriptions state only the effects that are built. The drought and dust-storm lines are added by 7f.

#### Static modifiers: new file `common/static_modifiers/cwp_agri_land_modifiers.txt`

| Key | Scope | Content |
|---|---|---|
| `cwp_agri_scarred_land` [spec 5.6] | state | farms −10% while it lasts [default]; the description names war devastation |
| `cwp_agri_suburban_pressure` [spec 5.6] | state | label only (no effect, or `state_infrastructure_add` 0); the description names the warning |
| `cwp_agri_project_<type>` × 9 | state | label of a running project, applied for its duration; no effect |
| `cwp_agri_project_upkeep` | country | `country_expenses_add = 1` [GAME, used in `cwp_decolonization_*_modifiers`], applied with multiplier = weekly upkeep summed (the phase 6 upkeep pattern) |
| `cwp_agri_frontier_settlement` | state | `state_migration_pull_mult = 0.25`, 10 years, decaying |
| `cwp_agri_settler_tension` | state | `state_radicals_and_loyalists_from_sol_change_mult = 0.25`, `state_turmoil_effects_mult = 0.1`, 10 years. Applied only where the state is not `is_homeland_of_country_cultures` of its owner [GAME trigger] |
| `cwp_agri_forest_clearing_disapproval` | interest group | `interest_group_approval_add = -1`, multiplier 2, 5 years, on `ig:ig_intelligentsia` |
| `cwp_agri_unwatered_desert_land` | state | farms −1, applied with multiplier = (share of the region's arable that is desert land − irrigated share), when that is above 0 [default] |

#### Script values: parameters
These go into `cwp_agri_param_*` in `common/script_values/cwp_agri_parameters.txt`. That file keeps one writer: `gen_agri.py` merges `gen_agri_land.PARAMS` into its PARAMS (a lazy import inside its writer). All values are [FP 31] where the FP gives them, otherwise [default].

- **Soil drift and recovery:**
  - `soil_recovery` 0.25 below `soil_recovery_below` 50 [FP 31.2];
  - `soil_shelterbelt_drift` 1.0, `soil_terrace_drift` 0.5 [FP], applied only up to `soil_project_ceiling` 80 [default, so traits don't make a region Fertile forever];
  - `soil_virgin_drift` −2.0 and `soil_virgin_years` 10 [FP];
  - `soil_hysteresis` 2;
  - trait bounds 85 / 70 / 40 / 20.
- **New land and starting soil:**
  - soil of new land: steppe 90, polder 90, wetland 80, desert 60, hill = the region's soil + 5, tropical forest = the region's soil − 10, temperate forest = the region's soil;
  - terrace one-off +5;
  - start values: base 72, good soils +14, Sahel −25, Loess Plateau −20, desert-without-river −10.
- **Land loss and warnings:**
  - `warn_years` 5 (spec 6.3);
  - `loss_rate` 0.01; `sprawl_loss_rate` 0.005 [FP];
  - `cause_cap` 0.20; `sprawl_cap` 0.10 [FP, spec 1];
  - `salinity_trait_years` 10, `salinity_loss_years` 20, `salinity_restore_rate` 0.005 [FP];
  - `soil_restore_rate` 0.01;
  - `sprawl_uc_growth` 0.01, `sprawl_free_share` 0.10 [FP];
  - `war_devastation_high` 50 [VERIFY the scale: `DEVASTATION_MAX = 100`, but vanilla triggers compare `> 0.2`], `war_years` 2 [FP; see Q2], `war_restore_years` 5, `reclaim_years` 3 [FP].
- **Projects:** `proj_<type>_{share, years, cooldown_days, cost_per_unit, min_gain}`; `proj_upkeep_share` 0.5 (total upkeep over the duration = 0.5 × the one-off cost).
- **AI:** `ai_proj_chance` 25, `ai_proj_max_running` 2, `ai_proj_cost_cover` 2, `ai_proj_free_share` 0.10 [FP 39].
- **Frontier Settlement:** `settlement_core_pop` 3,000,000.

#### Projects [FP 30.3; every number default]
Gain = max(min 2, round(region arable now × share)), limited by the potential left. Cost = gain × cost per unit.

| Key | Needs | Years / cooldown | Share | Cost per unit | New-land soil, side effects |
|---|---|---|---|---|---|
| `plough_steppe` | steppe potential; `agricultural_mechanization` | 3 / 10 | 0.15 | 10,000 | Soil 90. Sets `cwp_agri_virgin_land` on the region for 10 years (fast drain; 7f reads it for dust storms) |
| `clear_forest` | forest potential | 3 / 10 | 0.10 | 12,000 | Soil −10 on tropical land (jungle share ≥ 0.3). Intelligentsia disapproval with `climate_sciences`. The FP's logging-cap line does not apply: logging camps use arable land here (`bg_logging` is under `bg_agriculture`) |
| `drain_wetlands` | wetland potential | 5 / 10 | 0.10 | 20,000 | Removes `state_trait_malaria` and `state_trait_severe_malaria` from the region. Fishing cap −2 where it is ≥ 4 (`change_resource_potential` with a negative amount [VERIFY]) |
| `build_polders` | coast potential | 10 / 15 | 0.08 | 50,000 | Soil 90, trait Polders. Flood risk without maintained drainage: 7f (stored as `cwp_agri_polder_land`) |
| `irrigate_desert` | desert potential; `has_building = building_irrigation_works` | 5 / 10 | 0.10 | 25,000 | Soil 60. Irrigation Works cap + ceil(gain × 10 / 40) (7b's cap formula). `cwp_agri_desert_land` feeds `cwp_agri_unwatered_desert_land` |
| `terrace_hills` | hill potential | 8 / 10 | 0.05 | 30,000 | Soil +5 once; trait Terraces (+0.5 a year) |
| `plant_shelterbelts` | steppe or desert type (flag kept even when the potential is spent); not already planted | 10 / – | 0 | 500 × region arable | Trait Shelterbelts (+1 a year up to 80). Harvest effects: 7f |
| `frontier_settlement` | forest or steppe potential; owner has another incorporated state with ≥ 3M people | 5 / 15 | 0.10 | 12,000 | Draws on the larger potential. Settlement modifier 10 years; tension where the land is not a homeland of the owner's cultures |
| `reclaim_scarred_land` | war land lost > 0; no state of the region still highly devastated | 3 / – | – | 5,000 per lost unit | On completion returns all remaining war land |

#### Region and state variables [spec 5.7]
- **Region (`state_region`):**
  - `cwp_agri_arable_1946`, `cwp_agri_arable_now` (bookkeeping: script changes only), `cwp_agri_soil_health`;
  - `cwp_agri_potential_{steppe,forest,wetland,coast,desert,hill}`, `cwp_agri_type_{steppe,desert}` (flags);
  - `cwp_agri_salinity_years`;
  - `cwp_agri_land_lost_{soil,salinity,sprawl,war}`, `cwp_agri_land_carry_<cause>` (fractions kept between years);
  - `cwp_agri_warn_{soil,sprawl,war}`;
  - `cwp_agri_soil_drift_{farms,projects,recovery,virgin}` (last year's parts, for the tooltip);
  - `cwp_agri_virgin_land` (timed), `cwp_agri_desert_land`, `cwp_agri_polder_land`, `cwp_agri_war_restore`.
- **State:**
  - `cwp_agri_lead_state` (largest share of the region, by `num_provinces` [GAME value link]);
  - `cwp_agri_uc_levels_last`, `cwp_agri_devastated_years`;
  - `cwp_agri_proj_<type>` (running), `cwp_agri_proj_<type>_timer` (days), `cwp_agri_proj_<type>_cd` (days), `cwp_agri_proj_upkeep`.
- **Country:** `cwp_agri_projects_running`.

#### Script values (generated, `common/script_values/cwp_agri_land_values.txt`)
- **State scope:**
  - `cwp_agri_state_grain_farm_levels` (five farms);
  - `cwp_agri_state_soil_drift_sum`: Σ level × drift over 5 crops × 5 ladder PMs plus Agroforestry, built from `gen_agri.LADDER` / `CROP` keys `f'{prefix}_{crop}_farm'`;
  - `cwp_agri_state_virgin_levels`: levels on a non-manual mechanization PM (the first PM of each `gen_agri.MECH` group counts as manual) that are not on No-Till;
  - `cwp_agri_state_undrained_levels`: Works levels on `pm_no_drainage` + dam levels on `pm_reservoir_multipurpose`;
  - `cwp_agri_state_drained_levels`;
  - `cwp_agri_proj_gain_<type>`, `cwp_agri_proj_cost_<type>`, `cwp_agri_proj_upkeep_<type>`;
  - the `cwp_agri_ui_*` values for tooltips.
- **Region scope:**
  - `cwp_agri_region_soil_drift` (the farms part ÷ farm levels, minimum 1);
  - for 7f to hook: `cwp_agri_soil_harvest_factor` (1.25 for Degraded or Exhausted) and `cwp_agri_shelterbelt_harvest_factor` (0.7).

#### Scripted effects (`common/scripted_effects/cwp_agri_land_effects.txt`)
- `cwp_agri_set_land_start`: generated, one block per region, `s:STATE_X = { set_variable ... }` [GAME `s:` link]; then the start traits.
- `cwp_agri_apply_arable_delta` (region scope): reads the signed integer `local_var:cwp_agri_land_delta` and applies `add_arable_land` in bits of 512 down to 1 (literals only, so script-value support is not needed). `cwp_agri_apply_works_cap_delta` does the same for `change_resource_potential`.
- The land API, for 7f and 7g (region scope, local variables as parameters):
  - `cwp_agri_add_land`: amount, type (consumes potential), new-land soil (soil mixed by arable weight), bookkeeping, notice to every owner;
  - `cwp_agri_lose_land`: cause; checks the cap; keeps the fraction; names the driving owner;
  - `cwp_agri_restore_land`: cause and rate.
- `cwp_agri_soil_yearly_region`, `cwp_agri_soil_update_traits`, `cwp_agri_loss_yearly_region`.
- Project effects: `cwp_agri_start_project_<type>` (state; pays, sets timers, modifier, upkeep) and `cwp_agri_finish_project_<type>`.
- `cwp_agri_update_project_upkeep` (country).
- `cwp_agri_ai_land_projects` (country, yearly).
- `cwp_agri_ai_drainage` (country, yearly): `activate_production_method = pm_drainage_channels` on Works in AI regions with salinity years ≥ 5. V18 says it may be undone; the observer run measures it.

#### Scripted triggers (`common/scripted_triggers/cwp_agri_land_triggers.txt`)
- `cwp_agri_proj_shown_<type>`: owner is a player, the state is the lead state, the type is relevant.
- `cwp_agri_proj_can_start_<type>`: one `custom_tooltip` line per condition (lead state, potential, technology, no project running in the state, cooldown, reserves, the special requirements).
- `cwp_agri_proj_ai_wants_<type>`.

#### Scripted GUIs, interface, messages
- **Scripted GUIs** (`common/scripted_guis/cwp_agri_land_sguis.txt`): `cwp_agri_proj_<type>_sgui` × 9, state scope, `is_shown` / `is_valid` / `effect`.
- **GUI** (`gen_state_overview.py` hook, regenerates `gui/states_panel.gui`), two new rows in the existing box:
  - a "Land and Soil" status item. Its text is "Soil health N". Its tooltip shows the trait, last year's change by driver, salinity years, the warning timers with "land will be lost in about N years unless…", land lost by cause, potential by type and the running project.
  - a "Land Projects" row of round buttons (`visible` = IsShown, `enabled` = IsValid), on the local player's states only.
- **Messages** (`common/messages/cwp_agri_messages.txt`): `cwp_agri_warn_<cause>`, `cwp_agri_land_lost_<cause>`, `cwp_agri_land_restored_<cause>`, `cwp_agri_project_done`, `cwp_agri_split_region_project` (other owners). Toasts or feed. Their text uses saved scopes (`SCOPE.sState('cwp_agri_driver_state')`, the mine pattern).

#### Events, journal entries, decisions, on_actions, game rules
- No popup event, journal entry or decision in 7c [default]. Warnings are carried by traits, modifiers, notifications and the state-panel line; a soil journal entry or alert is phase 10.
- On_actions: one writer, `gen_agri.py` (new switch `LAND_ENABLED`) rewrites `common/on_actions/cwp_agri_on_actions.txt` to add:
  - `on_yearly_pulse = { on_actions = { cwp_agri_on_yearly_land } }` ([GAME]; the mod already uses it in `cwp_econ_offices_on_actions.txt`): `every_state_region = { limit = { has_variable = cwp_agri_arable_1946 } ... }`;
  - the yearly country pulse also calls the AI projects and AI drainage effects;
  - `on_monthly_pulse_country`, with the trigger `has_variable = cwp_agri_projects_running`: finishes due projects and refreshes the upkeep;
  - `on_game_started`: `cwp_agri_set_land_start`, then the lead-state pass.
- No game rules.

### 3. Changes to existing objects and to the 1946 history

- `gen_agri.py`: the Agroforestry row and its text; `SOIL_SECONDARY`; `LAND_ENABLED` (on_action lines); the PARAMS merge. Rerun: it regenerates `02_agro.txt` PMG lists, `cwp_agri_secondary.txt`, `cwp_agri_parameters.txt` and `cwp_agri_on_actions.txt`.
- `gen_state_overview.py`: `LAND_ITEM` and `PROJECTS` lists, tagged `# cwp_agri hook`; rerun it against vanilla.
- **No history or state-region change, so no chain step.** The game-start effect writes about 677 × 2 + about 250 `set_variable` lines (about 1,600) and about 60 start traits. History entries added: 0. The chain stays at 7 steps; `chain.py --dry` must write nothing.
- **Land potential source.** No resource design source exists in the repo. `docs/agents/areas/arable-land.md` covers present cropland only. The FP's "set at game start by one scripted effect" is built from:
  1. Terrain counts per region from `map_data/province_terrains.txt`, joined to `provinces` (pristine). A province is about 4,000 km², about 32 arable units at 80 units per million hectares.
  2. Eligibility by trait:
     - steppe: `western_steppe`, `eastern_steppe`, `pampas`, `the_great_plains`, `canadian_prairies`, `gran_chaco`, `siberian_terrain`;
     - forest: `amazon_rainforest`, `congo_forest`, `borneo_rainforest`, `indochinese_forest`, `russian_forest`, or a jungle share ≥ 0.3;
     - wetland: a wetland share ≥ 0.2 or a delta or wetland trait;
     - hill: a hills share ≥ 0.25;
     - desert: a desert share ≥ 0.3 and 7b class `core` or `river` (`conv_agri_water.classify` on pristine);
     - coast: the frozen list only.
  3. Size: min(eligible provinces × 32 × usable share − 0.5 × arable, multiplier × arable). Usable shares: plains or savanna 0.6, forest or jungle 0.3, wetland 0.3, hills 0.3, desert 0.03. Multipliers: steppe 2.0, forest 1.0, wetland 0.3, hill 0.2, desert 0.3, coast 0.15.
  4. Overrides in `tools/data/cwp_agri_land_1946.tsv` (region, type, value or multiplier, note; key existence asserted). Candidates:
     - Virgin Lands: STATE_AKMOLINSK, URALSK, ALTAI, TOMSK, TOBOLSK; HINGGAN; Cerrado: GOIAS, MATO_GROSSO;
     - wetlands: Pripet (MINSK, VOLHYNIA), the Sudd (EQUATORIA, or the region that holds it), FLORIDA;
     - coast: HOLLAND, FRIESLAND, EAST_ANGLIA, EAST_BENGAL, KYUSHU, TOHOKU and the region with `honam_plain`;
     - desert: PALESTINE (Negev), RAJPUTANA, UPPER_EGYPT, TARAPACA and ANTOFAGASTA;
     - hill: YUNNAN, AMHARA, WEST_JAVA, CENTRAL_JAVA.

  A dry estimate made read-only for this plan: steppe about 41 regions / 9,600 units, forest about 46 / 4,100, wetland about 15 / 400, hill about 58 / 900, desert about 9 / 150, coast about 10 / 100 from the TSV. That is about 15,000 units, about 15% of the world's 102,425. Rerun before building: the Kazakh regions came out small without overrides.
- **Starting soil.** Same source: 677 regions. Expected: Fertile about 35 (good, black, volcanic or Scanian soils), Worn about 25 (Sahel, Loess Plateau, dry desert), Degraded about 3, Exhausted 0.

### 4. Generators and order of work

1. **Baseline.** Merge `origin/CWP2` and record the 7c start commit. Check: clean tree; `chain.py --mod . --pristine 16f95f818 --dry` writes nothing.
2. **Land tables and estimate.** Write `gen_agri_land.py` with `--mod`, `--pristine`, `--dry`, and its TSV. It imports `gen_agri` (LADDER, CROP, MECH, DRAINAGE, RESERVOIR) and `conv_agri_water` (`load_regions`, `classify`), and reads the pristine files with `git show`. Check: `--dry` prints the potential per type (regions and units), the soil classes, and the project table with example gains for Akmolinsk, Kansas, Pará, Minsk, Holland and Upper Egypt.
3. **Agroforestry and parameters in `gen_agri.py`.** Run `--dry`, then write. Check: the employment-check line (minimum ≥ 50); the Agroforestry value line from `secondary_values`; world grain within ±5%; a second run changes nothing.
4. **Database and script.** `gen_agri_land.py` writes the traits, static modifiers, values, effects, triggers, scripted GUIs, messages and `localization/english/cwp/economy/cwp_agri_land_l_english.yml`. It asserts that `cwp_agri_parameters.txt` holds its parameter keys (the dam-hook assertion pattern). Check: `check_mod.py` on those folders gives 0 findings; the key/loc script lists 0 missing.
5. **On_actions.** `LAND_ENABLED` in `gen_agri.py`; rerun. Check: the diff adds only the land lines.
6. **Interface.** `gen_state_overview.py --mod . --game "F:/SteamLibrary/steamapps/common/Victoria 3/game"`. Check: the diff of `gui/states_panel.gui` is only the two rows; `check_mod.py gui`.
7. **Separation grep.** `cwp_agri_` keys appear only in `cwp_agri_*` files and in tagged hook lines; no date in any trigger.
8. **Docs.** PROGRESS ([default] rows, shared files, Launches 19, untested items, unchecked facts, V24-V29); `.claude/rules/economy.md` and `map.md` (state traits added by script; the land generator); `check_doc_facts.py`.
9. **Review.** An independent review sub-agent on `<7c start>..HEAD`; then the user's launch. Status `launched`, then `checkpoint pending`.

### 5. Hooks left for later sub-phases, and what 7c must not create

| Phase | 7c leaves | 7c must not create |
|---|---|---|
| 7d | Soil traits and land-lost variables that food-security tooltips can name | Agricultural Policy laws, Grain Reserve, food stages |
| 7e | `SOIL_*` drift tables keyed by PM, so Farm Organisation PMs (collective farms and so on) can carry drift | The Farm Organisation PMG, land-law locks |
| 7f | The land API with a `climate` cause (cap 0.10); `cwp_agri_soil_harvest_factor`, `cwp_agri_shelterbelt_harvest_factor`, `cwp_agri_virgin_land`, `cwp_agri_polder_land`; the shelterbelt trait counts as an adaptation | Warming, dust-storm type, harvest-chance hooks (still waiting on V4) |
| 7g | `cwp_agri_add_land` / `lose_land` / `restore_land`, the works-cap delta, the potential variables, the upkeep sum (7g adds its term to `gen_agri_land` UPKEEP_TERMS), `cwp_agri_finish_project_plant_shelterbelts` (reused by the Great Plan), and a region initializer for regions with no 1946 arable | Megaproject decisions, stage bars, the `cwp_agri_rule_extreme_megaprojects` game rule |
| Phase 10 | Notifications | Alerts, soil and irrigation map modes (V16), IG reactions beyond the Intelligentsia line, AI tuning, AI drainage that holds |
| Never (locked) | – | Tube wells and groundwater depletion (spec 1); anything that changes the map at runtime |

### 6. Acceptance checks

**Commands** (from the mod root)
- `python docs/economy-rebuild/tools/gen_agri.py --mod . --dry`: employment check passes; the Agroforestry value line; grain within ±5%.
- `python docs/economy-rebuild/tools/gen_agri_land.py --mod . --pristine 16f95f818 --dry`: about 677 soil regions; potential per type as in section 3; about 1,600 `set_variable` lines; asserts that the TSV keys exist and that no potential is negative.
- `python ".claude/tools/check_mod.py" common/state_traits common/static_modifiers common/script_values common/scripted_effects common/scripted_triggers common/scripted_guis common/messages common/on_actions common/production_methods common/production_method_groups gui/states_panel.gui localization/english/cwp`: 0 findings.
- `python docs/economy-rebuild/tools/chain.py --mod . --pristine 16f95f818 --dry`: writes nothing.
- `grep -rn "add_arable_land" common --include=cwp_agri*` hits only the bit-ladder effect.
- `grep -rln "cwp_agri_" common gui | grep -v cwp_agri` lists only tagged hook files (`states_panel.gui`).

**Launches for the user (Launches 19)**
1. `error.log`: no new lines over the 7b baseline. Lines naming `cwp_agri_soil`, `land`, `proj`, `potential` or `salinity` come from 7c.
2. Before and after unpausing, the debug tooltip or console shows `cwp_agri_soil_health` and `cwp_agri_potential_steppe` on STATE_AKMOLINSK. If they are lost after the lobby, move the call to `on_game_started_after_lobby`.
3. Sahel states show Worn Soils; good-soil states show Fertile Soils; the farm throughput line appears in a farm's breakdown (V26).
4. As the USSR, Akmolinsk shows the Land Projects row with Plough the Steppe. The tooltip shows the gain, cost, upkeep, years and cooldown. Start it: the treasury falls by the cost, the upkeep appears under Government Expenses, and the cooldown greys the button.
5. Console: give a region −30 arable where it is full (V24). Report what happens to farms above the new arable (stay, shrink, or error) and to subsistence levels.
6. Find a split region and read each state's arable before and after +10 (V25, closing V7's open part).
7. Run the console a few years ahead: the soil line's yearly change matches its parts; a war-devastated state gets Scarred Land.
8. Take screenshots of the state panel rows (length per `docs/agents/loc-style.md`).

**Observer run** (with the 7a/7b checkpoint):
- soil trajectories in the benchmark regions (Kazakh steppe, Punjab, Bihar, a Sahel region);
- count of Degraded and Exhausted regions in 1960, 1980 and 1990;
- land lost by cause;
- AI projects started by type, and their cost against revenue;
- salinity years in Central Asia, the Indus and Mesopotamia under countries without Regulatory Bodies;
- whether AI drainage holds (V18);
- yearly pass time (`rss_mb`, speed).

### 7. Risks and open questions

**Ask the user**
- **Q1. Land potential source.** No resource design source exists. Accept terrain + traits + frozen TSV (general knowledge), or supply data (for example FAO land-suitability shares)?
- **Q2. War warning.** FP 31.5 gives Scarred Land after 2 years of high devastation. The locked fairness rule (spec 1, spec 6.3) says every cause is warned at least 5 years ahead. Default: 2 years for war only, because the land is out of use rather than lost, it comes back by itself, and the devastation is itself visible. The alternative is 5 years.
- **Q3.** Do the soil traits also hit subsistence farms? Default: no. Subsistence output is a lever of the phase 12 GDP calibration, and the FP says "farm throughput".
- **Q4.** Fertile Soils (+5%) stacks with the vanilla `state_trait_good_soils` (+10% `bg_agriculture`) in about 35 regions. Default: stack.
- **Q5.** Agroforestry as a Secondary PM in 7c, from Improved Varieties up. Default: yes.

**[default] decisions** (recorded, reversible): every number in section 2; trait keys as the spec names them; drift for farms only (plantations get the traits and salinity); the virgin-land penalty tied to mechanized, non-No-Till levels, because rain-fed wheat cannot run HYV after 7b and the FP example would otherwise never happen; region arable kept as bookkeeping; one project per state at a time; no popup events in 7c; the vanilla-derived `lowlands_land_reclamation` decision and Hokkaido button (+2 / +4 / +20 arable) left alone and outside the bookkeeping.

**Risks**
- **Buildings above a lowered arable limit (V24).** If they stay forever, loss bites only growth and subsistence. Fallback: a state modifier, "Overworked Land", that lowers throughput by the share above the limit.
- **Split regions (V25).** Per-state `arable_land` may be a share of the region. Gains, losses and caps therefore use region bookkeeping; the urban-sprawl "free arable < 10%" test compares state free land with the region's arable, which leans toward pressure.
- **AI drainage (V18).** Salinity may run unchecked for AI countries outside the two laws.
- **Load-bearing engine guesses:**
  - `ordered_scope_state` with `order_by = num_provinces`;
  - saved scopes in notification text;
  - empty trait modifiers;
  - `arable_land`, `free_arable_land` and `devastation` as values (the analogy is `state_population`, confirmed in Launches 15);
  - negative `change_resource_potential`.
- **Clutter and noise.** The state panel gets two more rows, and notifications could spam; they post only on stage changes.
- **Cost scale.** Projects may be trivially cheap or out of reach until phase 12.

### 8. Assumed or not confirmed

**[GAME], checked in the reference or vanilla:**
- effects: `add_arable_land` (state_region; vanilla uses integer literals only), `add_state_trait` / `remove_state_trait` (state_region), `change_resource_potential` (state, state_region), `start_harvest_condition_with_params`, `post_notification`, `save_scope_as`;
- triggers: `has_state_trait` (state), `arable_land`, `free_arable_land`, `devastation`, `is_split_state`, `is_homeland_of_country_cultures`, `has_active_production_method`;
- links and pulses: `num_provinces` (state, state_region value link), `s:` link, `every_state_region`, `on_yearly_pulse` (none scope);
- modifier types: `country_expenses_add`, `interest_group_approval_add`, `state_migration_pull_mult`, `state_radicals_and_loyalists_from_sol_change_mult`, `state_turmoil_effects_mult`; `building_group_bg_<x>_throughput_add` (dynamic).

**[VERIFY], new tests:**

| Test | What | Fallback |
|---|---|---|
| V24 | Negative `add_arable_land` with buildings above the new arable | "Overworked Land" modifier |
| V25 | Split-region arable per state | Region bookkeeping only (built anyway) |
| V26 | Traits added at runtime show and reach building groups; empty modifier blocks | +1% placeholder |
| V27 | `arable_land` / `free_arable_land` / `devastation` as values, and the devastation scale | Bookkeeping; thresholds 0.5 or 50 |
| V28 | Negative `change_resource_potential` | Skip the fishing cut |
| V29 | `order_by = num_provinces` and a scope variable compared with `this` | `num_provinces` comparisons in the trigger |

V4 is still open; 7c does not depend on it. Also unverified: `on_game_started` variables surviving the lobby (7b's Launches 18 checks the same).

**Facts in player text not checked against a source** (general knowledge): Virgin Lands scale and erosion; Pripet and Pontine drainage; the Zuiderzee, Flevoland and Saemangeum polders; the Negev and Rajasthan Canal; Dazhai terracing; Soviet (1949-53) and Three-North (1978) shelterbelts; Transmigrasi; agroforestry practice; malaria falling where wetlands are drained; and every region in the TSV.
