# Optional module: Informal Economy (phase 11, design note)

FP 41.4; build spec O3, R10-2; `docs/economy-rebuild/CLAUDE.md` section 3. Written 2026-11-28. One building, so a note and no planners. Everything not marked [FP] or [GAME] is `[default]`. Prefix `cwp_informal_`; all keys in the module's own files.

## 1. What FP 41.4 asks and what the engine allows

| FP 41.4 | Engine | Built |
|---|---|---|
| "Informal Sector", auto-placed like subsistence but in urban states | `auto_place_buildings` fills only the state region's `subsistence_building`, sized by arable land ([GAME] vanilla `00_building_groups.txt` field docs; one subsistence building per state). An urban building cannot be engine-placed | Sized by script once a year (section 3) |
| `hires_unemployed_only = yes` | A building-group field: "buildings in this group may only hire from the unemployment pool" [GAME]; vanilla uses it on the two subsistence groups only | On the module's group [VERIFY V50: works outside subsistence] |
| Output `services` at low productivity, untaxed | `pays_taxes = no` on a group [GAME, vanilla `bg_gold_fields`] | 2 services per level of 1,000 workers: 60 a week at base price, 0.06 per worker (retail's open-air markets 0.104); `pays_taxes = no` [VERIFY V50] |
| Jobs: Laborers, Shopkeepers | – | 800 laborers, 200 shopkeepers per level; self-owned (shopkeepers hold the shares, as the subsistence farm's `ownership_type = self`) |
| Low urbanization value | Group `urbanization` (×100 scale, C13) | 100 per level: a fortieth of the urban facilities (3,900), half the lowest formal values (200). Its workers still count through their job values in the urbanization pass |
| Shrinks as formal jobs grow | Formal buildings hire its workers away (it pays little); the yearly sizing then lowers its level | Section 3 |

The established term is "informal sector" (ILO; Hart 1973), used as the building name.

## 2. Objects

| Key | File | Notes |
|---|---|---|
| `bg_cwp_informal_sector` | `common/building_groups/cwp_informal_building_groups.txt` | `category = urban`, `land_usage = urban`, `always_possible`, `hires_unemployed_only`, `ignores_productivity_when_hiring`, `fired_pops_become_radical = no`, `pays_taxes = no`, `cash_reserves_max = 0`, `urbanization = 100`, `infrastructure_usage_per_level = 0`, `is_shown_in_outliner = no`; `max_hiring_rate = 1` so a rebuilt level refills within a week |
| `building_cwp_informal_sector` | `common/buildings/cwp_informal_buildings.txt` | `buildable = no`, `expandable = no`, `downsizeable = no`, `ownership_type = self`, `city_type = city`, `levels_per_mesh = 100` |
| `pmg_cwp_informal_sector`, `pm_cwp_informal_street_trade` | `common/production_method_groups/`, `common/production_methods/cwp_informal_*.txt` | The one method: outputs and jobs above |
| Script values, effects, on_action | `cwp_informal_*` files | Section 3 |

## 3. Sizing (yearly, `on_yearly_pulse_state`)

In an incorporated state with an Urban Center and reach at least `cwp_informal_param_min_reach` (0.2, so towns, not villages):

1. The pool: workforce of unemployed pops plus workforce of pops already working in the Informal Sector (one `every_scope_pop` loop a year in these states only; FP 43 forbids monthly pop loops, not yearly ones).
2. Target levels = pool × `cwp_informal_param_absorb_share` (0.5: about half of the people without a formal job make a living in it) ÷ 1,000 jobs, written as a generated ladder of literal levels (1, 2, 3, 4, 5, 6, 8, 10, 13, 16, 20, 25, 32, 40, 50, 64, 80, 100, 128, 160, 200, 250, 320, 400, 500) because `create_building` takes an integer level [DOCS]; the highest rung not above the target is used.
3. Grow: `create_building` with that level (it keeps the higher of the two).
4. Shrink: when the building is more than `cwp_informal_param_shrink_slack` (1.25) times the target and at least two levels above it: `remove_building`, then `create_building` at the target. The workers are fired for a moment and rehired from the unemployment pool within the week (`max_hiring_rate = 1`). Below the target rung (pool too small): the building is removed.
5. Outside qualifying states (a state that loses its Urban Center or its reach): removed.

Because the pool includes the sector's own workers, the level does not swing from year to year as it fills: it falls only when formal jobs (or migration) take people out of the pool.

The 1946 history places none; the first yearly pass creates them. Phase 12 may place 1946 levels from the measured unemployment if the first year's jump shows in observer runs.

## 4. Hooks and removability

No hook lines in core files: the group, building, method, values, effects, on_action and text are all `cwp_informal_*` files. The yearly economic-stage pass (`gen_econ_yearly.py`) counts employment by root building groups and does not list `bg_cwp_informal_sector`, so informal workers sit outside the sector shares [default]: a development economist would count them under services; adding them is one line there, tagged `# cwp_informal hook`, if wanted.

Removing the module: delete the `cwp_informal_*` files. Saves that hold the building would then log a missing building type, as any removed building does.

## 5. Laws, AI, alerts, text

- No law changes its size: FP 41.4 names none. Labour laws and minimum wages reach it through the engine like any building [default].
- AI: nothing to decide; the script places it for every country.
- No alert: it is a condition of poor cities, not a decision. The building's description says what it is.
- Text: building, group, method and their descriptions; no facts about real places.

## 6. Tests (Launches 23)

| # | Question | How |
|---|---|---|
| V50 | Do `hires_unemployed_only`, `pays_taxes = no` and `ignores_productivity_when_hiring` work on a non-subsistence group? | After 1 January 1947: a state with unemployment (India, Egypt): the building exists, its workers came from the unemployed (state unemployment fell by about its employment), no tax line in its panel |
| V51 | Does it shrink as formal jobs grow? | Observer run: `CWP_INFORMAL` debug lines (state, pool, level before and after) each year; a state where industry grows should show the level fall |
| – | Remove and recreate: do the workers come back within the week? | The building's employment a week after a shrink |
