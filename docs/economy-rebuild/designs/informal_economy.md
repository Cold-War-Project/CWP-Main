# Optional module: Informal Economy (phase 11, design note)

FP 41.4; build spec O3, R10-2; `docs/economy-rebuild/CLAUDE.md` section 3. Written 2026-11-28; revised after an independent review the same day. One building, so a note and no planners. Everything not marked [FP] or [GAME] is `[default]`. Prefix `cwp_informal_`; all keys in the module's own files, plus one tagged hook line (section 4).

## 1. What FP 41.4 asks and what the engine allows

| FP 41.4 | Engine | Built |
|---|---|---|
| "Informal Sector", auto-placed like subsistence but in urban states | `auto_place_buildings` fills only the state region's `subsistence_building`, sized by arable land ([GAME] vanilla `00_building_groups.txt` field docs; one subsistence building per state). An urban building cannot be engine-placed | Sized by script once a year (section 3) |
| `hires_unemployed_only = yes` | A building-group field: "buildings in this group may only hire from the unemployment pool" [GAME]; vanilla uses it on the two subsistence groups only | On the module's group [VERIFY V50: works outside subsistence] |
| Output `services` at low productivity, untaxed | `pays_taxes = no` on a group [GAME, vanilla `bg_gold_fields`] | 2 services per level of 1,000 workers: 60 a week at base price, 0.06 per worker (retail's open-air markets 0.104); `pays_taxes = no` [VERIFY V50]. Minimum-wage laws apply to it as to any building, and with no cash reserves it may run at a loss |
| Jobs: Laborers, Shopkeepers | – | 800 laborers, 200 shopkeepers per level; self-owned, `can_switch_owner = no` (as vanilla's script-placed `building_cossack_host` and the mod's subsistence buildings); no ownership shares |
| Low urbanization value | The group's `urbanization` only moves Y, and the monthly re-pin normalises Y to X, so it barely matters; what counts is the pass's job score X | The group field is 100 (×100 scale); the hook in section 4 makes informal workers weigh in X as the unemployed do, so the sector does not raise a city's size or reach |
| Shrinks as formal jobs grow | Formal buildings hire its workers away; the yearly sizing then lowers its level | Section 3 |

The established term is "informal sector" (ILO Kenya mission 1972; Hart 1973), used as the building name.

## 2. Objects

| Key | File | Notes |
|---|---|---|
| `bg_cwp_informal_sector` | `common/building_groups/cwp_informal_building_groups.txt` | `category = urban`, `land_usage = urban`, `always_possible`, `hires_unemployed_only`, `ignores_productivity_when_hiring`, `fired_pops_become_radical = no`, `pays_taxes = no`, `cash_reserves_max = 0`, `urbanization = 100`, `infrastructure_usage_per_level = 0`, `is_shown_in_outliner = no`; `max_hiring_rate = 1` so a rebuilt level refills within a week |
| `building_cwp_informal_sector` | `common/buildings/cwp_informal_buildings.txt` | `buildable = no`, `expandable = no`, `downsizeable = no`, `ownership_type = self`, `can_switch_owner = no`, `city_type = city`, `levels_per_mesh = 100` |
| `pmg_cwp_informal_sector`, `pm_cwp_informal_street_trade` | `common/production_method_groups/`, `common/production_methods/cwp_informal_*.txt` | The one method: outputs and jobs above |
| Script values, effects, on_action | `cwp_informal_*` files | Section 3 |

## 3. Sizing (yearly, `on_yearly_pulse_state`)

A state qualifies (`cwp_informal_state_qualifies`) when it is incorporated, has an Urban Center, its reach is at least 0.2 (an existing sector stays down to 0.15, so a state at the line does not flip each year), its owner is outside the 25 richest countries by GDP per head (`gdp_per_capita_ranking`; FP 41.4's "poor cities"), its `state_urbanization_rate` is at least 0.25 (an existing sector stays down to 0.2), and every subsistence building in it is at least 80% full (otherwise the unemployed go to subsistence, which also hires only them). Changed 2026-11-28 (user, Q12) after the second observer run, where the old 95% rule blocked every benchmark state but Kanto: the urbanization gate keeps the sector to towns, the lower occupancy rule lets it form in crowded poor cities; 0.25 is a [default] from that run's rates (Bombay and West Bengal 0.27-0.32, rural Awadh, Punjab and Jiangsu 0.02-0.12).

1. The pool: workforce of lower-strata pops and shopkeepers that are unemployed or already work in the sector (unemployed clerks, engineers and the like are left out: hired as laborers they would lose their trade). One `every_scope_pop` loop a year in qualifying states (`CLAUDE.md` 5.7 keeps pop loops out of the monthly passes).
2. Target levels = pool × `cwp_informal_param_absorb_share` (0.5) ÷ 1,000 jobs, written as a generated ladder of literal levels (1, 2, 3, 4, 5, 6, 8, 10, 13, 16, 20, 25, 32, 40, 50, 64, 80, 100, 128, 160, 200, 250, 320, 400, 500) because `create_building` takes an integer level [DOCS]; the highest rung not above the target is used.
3. Grow: `create_building` with that level (it keeps the higher of the two).
4. Shrink: when the building is more than 1.25 times the target and more than two levels above it (`cwp_informal_param_shrink_slack`; compared with the target, not the rung): `remove_building`, then `create_building` at the rung. The workers are fired for a moment and rehired from the unemployment pool within the week (`max_hiring_rate = 1`) [VERIFY V51: that removal takes effect before the new building is created in the same effect]. Below the lowest rung (pool too small): removed.
5. A state that stops qualifying loses the building.

Because the pool includes the sector's own workers, the level does not swing as it fills: it falls only when formal jobs (or migration) take people out of the pool.

The 1946 history places none; the first yearly pass creates them. Phase 12 may place 1946 levels from the measured unemployment if the first year's jump shows in observer runs.

## 4. Hooks and removability

One hook line in a core file, tagged `# cwp_informal hook`: `cwp_econ_pop_urban_score` (`gen_econ_passes.py` → `common/script_values/cwp_econ_pass_values.txt`) weighs pops working in the Informal Sector as unemployed. Without it, 1,000 unemployed laborers hired by the sector would roughly triple their share of the state's urbanization score, raising its Urban Center and reach, and through reach keep the sector itself qualifying.

The yearly economic-stage pass (`gen_econ_yearly.py`) counts employment by root building groups read from `00_building_groups.txt` and does not see `bg_cwp_informal_sector`, so informal workers sit outside the sector shares [default]; a development economist would count them under services. The urbanization fit (`fit_urbanization.py`) does not count the group's Y either; its residuals in informal states will grow (phase 12).

Removing the module: delete the `cwp_informal_*` files and the hook line (rerun `gen_econ_passes.py` without it). Saves that hold the building would then log a missing building type, as any removed building does.

## 5. Laws, AI, alerts, text

- No law changes its size: FP 41.4 names none. Labor laws and minimum wages reach it through the engine like any building [default].
- AI: nothing to decide; the script places it for every country.
- No alert: it is a condition of poor cities, not a decision. The building's description says what it is.
- Text: building, group, method, their descriptions and the throughput modifier keys; no facts about real places.

## 6. Tests (Launches 23)

| # | Question | How |
|---|---|---|
| V50 | Do `hires_unemployed_only`, `pays_taxes = no` and `ignores_productivity_when_hiring` work on a non-subsistence group? | After 1 January 1947: a city state with unemployment and full subsistence (India, Egypt): the building exists, its workers came from the unemployed, no tax line in its panel, the subsistence farms keep their workers |
| V51 | Does it shrink as formal jobs grow, and does remove-then-create in one effect leave a building at the new level (not none, and not the old level)? | Observer run: `CWP_INFORMAL` debug lines (state, pool, level before and after) each year; the building the day after a shrink |
