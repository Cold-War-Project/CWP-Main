# L2 draft 1 (independent planner; brief `designs/phase12_L2_brief.md`)

Saved from the planner's report, 2026-11-28 (tables and figures as reported). Not approved; the judge's verdict and the
design put to the user are in `designs/phase12_L2.md`.

**Title: output per worker through mechanization under labour scarcity, plus a method-ladder throughput from the 1960s tier.**

All numbers come from read-only Python runs importing `gdp-calibration/gdp.py` with `GDP_MODEL=docs/economy-rebuild/tools/out/model_gdp_levels.json` (the chain's model of the working history before L3), the planner's `model()` and `scaled_levels()` rebuilt inline, money unit K = 1,205. Figures marked (est.) are judgement on top of those runs.

## 1. Mechanism

### What the data rule out
- **Method tier does not separate rich from poor in 1946.** Job-weighted mean era of active methods: USA 0.63, Brazil 0.64, Argentina 0.90, USSR 0.46, Japan 0.40, France 0.58. Share of manufacturing on an automation method: USA 74%, USSR 80%, Brazil 100%, Switzerland 51%. Technology counts in 1946: USA 60, GBR 64, FRA 62, RUS 58, JAP 56. So "one multiplier per tier" fails (GDP doc 6.2).
- **What separates them is capital per worker, and the history already holds it.** The L2 class is the set whose 1946 buildings offer more jobs than workers (USA 1.35, Switzerland 1.53, Argentina 2.13). The model, like the game, leaves that capital idle (staffed at workforce / jobs). A building level is a unit of capital with about the same output everywhere; so output per worker should rise where there is more capital per worker, by needing fewer workers per level: the labour-saving response to scarce, dear labour (mechanization, capital deepening, the "high-wage economy" argument, the Lewis turning point).

### Component A: Mechanization (the main lever and the whole 1946 effect)
- One country modifier `cwp_econ_mechanization`; each step carries `building_group_<bg>_employee_mult = -0.05` on the groups that can mechanize; applied with `add_modifier = { name = cwp_econ_mechanization multiplier = var:cwp_econ_mech_step }` (`add_modifier` with `multiplier` already used: `cwp_agri_food_effects.txt:306`; pattern in vanilla `01_building_modifier_types.txt:619,691`; vanilla event modifiers use `building_group_bg_oil_extraction_employee_mult`).
- Covered: manufacturing, urban facilities (service sectors, offices, finance), power, extraction (mines), fossil fuels, plantations, and the commercial farm and ranch child groups (listed one by one, because subsistence sits under `bg_agriculture` and `bg_ranching`). Not covered: subsistence, informal sector, irrigation and grain reserve; the Urban Center (keeps its 5 clerks, V20); public services (Baumol's cost disease), government, military, infrastructure including construction.
- The step is recomputed yearly in the existing yearly country pass (`gen_econ_yearly`), no new monthly loop (FP 43). Labour reserve = (subsistence + informal + unemployed workforce) / workforce. Vacancy proxy = share of eligible levels in buildings below 90% occupancy (one yearly building loop, `occupancy`). Step +1 when the reserve is below `r_low`, or below `r_high` with vacancies above `v_high`; step -1 when the reserve is above `r_high` and vacancies below `v_low`; otherwise hold; capped by a technology ceiling.
- Safe and legible: it never changes output per level, only workers per level, so it cannot cause a supply shock by itself; the dead band keeps it from making unemployment; in a labour-abundant economy (India, the USSR, Brazil, France in 1946) it does nothing until the reserve is absorbed (the Lewis turning point, reached through play, never a date). Tooltip: "Mechanization -54% workers per level: labour reserve 2% (scarce), vacancies 12%; ceiling -55% with Conveyor Belt." A country modifier, not a scripted PM, so the AI cannot undo it (V18).

### Component B: Method-ladder throughput (the long run)
Higher-tier base methods get `unscaled building_throughput_add` by tier from the 1960s tier on (phase 8's `gen_manufacturing.tier()`); the first two tiers get 0, so the 1946 history and L3 are untouched. Scope: manufacturing, urban facility and power methods; not farms (7a), mines (phase 1, 12c) or providers. Throughput scales inputs and outputs together, so phase 8's service shares and the equal-value mining inputs keep their ratios. A carries 1946; B carries 1950-2020 growth without the number of levels exploding.

### Rejected
| Alternative | Why rejected |
|---|---|
| Throughput by technology era or tier alone | Tiers the same across USA, USSR, Brazil in 1946; L3 would cut everyone else and the L2 class stays poor |
| Throughput by standard of living or wealth tier | Separates well (very_high: USA, CAN, AST, NZL, SWI, LUX; medium: RUS, JAP, ITA, MEX) but the cause runs backwards, positive feedback, exploitable by welfare spending |
| Throughput by literacy | USA, FRA, GBR, JAP all "universal" |
| Economy of scale (raise the cap) | Level-weighted mean manufacturing size USA 65, JAP 30, GBR 38, but CAN 15, AST 11, NZL 14, SWI 16: raises Japan, not the small rich countries |
| Scripted PMs per country in the history | V18, every country has the technologies, decided by tag |
| Fewer workers per level written into the PMs | Cuts employment (stage shares, providers) in every economy, labour-abundant ones included |
| Raising the L3 up-cap alone | No workers to staff the extra levels |

## 2. Numbers

| Parameter | Value [default] |
|---|---|
| Step | 0.05 of employment per level; at most +-1 step a year; 2-year warm-up hold |
| `r_low` / `r_high` | 0.03 / 0.08 |
| `v_high` / `v_low` | 0.10 / 0.03 |
| Ceiling (steps) by technology | none of the below: 4 (-20%); `production_assembly_line` (era_1): 10 (-50%); `conveyor_belt` (era_2): 11 (-55%); `articulated_industrial_robot` (era_3): 12 (-60%, the floor) |
| Component B throughput by tier | 1960s +0.20, 1970s +0.40, 1980s +0.65, 1990s +0.90, 2000s +1.15, 2010s +1.40, later +1.60 |

The ceiling of 0.45-0.50 is the employment factor the 1946 L2 economies need; B is sized so the leader's output per worker grows about x3 from 1950 to 2020 (from memory).

### Model check
Planner rerun with mechanization: the start factor (lambda) set so jobs equal 95% of the workforce, bounded by the country's 1946 ceiling; L3 may then scale L2 tags up only while the mechanized jobs fit the workforce.

| tag | ceiling | ratio now | mechanization alone (m = 1) | with L3 rerun: m, ratio, lambda | construction left out | construction's share of the gap |
|---|---|---|---|---|---|---|
| USA | 0.45 | 0.53 | 0.72 | 1.55, 1.00, 0.46 | 1.00 | 6% |
| GBR | 0.45 | 0.71 | 0.93 | 1.12, 1.00, 0.61 | 1.00 | 4% |
| ARG | 0.45 | 0.41 | 0.74 | 0.99, 0.74, 0.45 | m 0.79, 1.00 | 37% |
| CAN | 0.50 | 0.59 | 0.99 | 1.06, 1.00, 0.50 | 1.00 | 18% |
| BEL | 0.50 | 0.70 | 0.96 | 1.07, 0.99 | 1.00 | 8% |
| AST | 0.45 | 0.56 | 0.81 | 1.50, 0.98 | 1.00 | 20% |
| SWE | 0.50 | 0.58 | 0.73 | 1.52, 1.06 | 0.97 | 15% |
| CHL | 0.45 | 1.03 | 1.32 | 0.45 (cut), 1.00 | 1.00 | 0% |
| SWI | 0.45 | 0.44 | 0.67 | 1.34, 0.80 (staffing limit) | 0.84 | 5% |
| DEN | 0.50 | 0.58 | 0.72 | 1.52, 1.06 | 0.95 | 12% |
| FIN | 0.50 | 0.91 | 0.95 | 1.14, 1.00 | 1.00 | 0% |
| NOR | 0.45 | 0.89 | 1.52 | 0.47 (cut), 1.00 | 1.00 | 28% |
| NEJ | 0.50 | 0.83 | 1.28 | 0.20 (floor), 1.13 | 1.34 | all |
| NZL | 0.50 | 0.62 | 1.10 | 0.75 (cut), 1.00 | 1.02 | 3% |
| LUX | 0.45 | 0.59 | 1.15 | 0.30 (cut), 1.00 | 1.00 | 3% |
| ICL | 0.50 | 0.56 | 0.60 | 1.52, 0.82 | 0.82 | 0% |
| KUW | 0.80 (no assembly line) | 0.54 | 0.62 | floor, 0.62 | 0.99 | 72% |

15 of 17 within x1.25. Argentina only with its construction resized; Kuwait only with construction resized and history-limited; Switzerland 0.80 at its limit; BHN, MLD, GRN, QAT broken history. The ARG, KUW and NEJ plans should wait for the construction proposal, so L3 does not double Argentina's levels to make up for construction.

Non-L2 in 1946: RUS (m 0.50), JAP (0.58), BRZ (0.34), FRA (1.06), ITA (0.62), HND (additions), MEX (floor) have a labour reserve, so lambda = 1 and they are unchanged. The rule is general: France (model reserve about 24%), Japan and later China mechanize at about 5% a year once their reserve falls under 8%; Japan at -50% about 10 years after its turning point matches its 1960s productivity growth (est.). India stays labour-intensive while subsistence is large; B still raises its output per worker as it adopts later methods. In 2020 the US sits at lambda 0.40 plus about +140% throughput. After L2 every L2 economy except SWI is staffed at about 0.95.

## 3. Interactions
- **L3:** rerun inside the chain from the pristine history; `plan_levels.py` gets lambda in `model()`, the per-tag ceiling from `owner_techs_1946.json`, the `FULL` test on mechanized jobs, columns `lambda_1946` and `mech_step`. The L2 tags scale up (USA scalable levels x1.55, AST, SWE, DEN about x1.5, SWI x1.34) or down (CHL, NOR, NZL, LUX, NEJ were over-built). Non-L2 factors and K barely move. Rounding risk: single-level entries jump 1 -> 2 at m = 1.5.
- **B2B services:** A leaves inputs per level unchanged; B uses the same tier function and exempts the first two tiers.
- **Mining inputs, farm ladder, providers, Urban Center:** untouched or excluded.
- **AI methods:** A is not a PM (V18 n/a); B favours later methods under `most_profitable` (C4).
- **Prices and employment** (staffing modelled, current L3 plan against the new): A does not make jobs fewer; extra output from idle 1946 capacity being staffed and new L3 levels. World output value x1.32 at base prices; manufactured goods supply x1.5-1.75 (steel x1.55, automobiles x1.53, plastics x1.71); intermediate demand rises with it. Mined goods: demand x1.34-1.52 against supply x1.13-1.20, which corrects the post-L3 surpluses (ferroalloys 1.25 -> about 1.05, coal 1.19 -> about 0.95, non-ferrous 1.29 -> about 0.98; steel 0.79 -> about 0.84). Consumer goods (clothes, groceries x1.37 supply) need richer L2 pops; expect manufactured consumer goods -5 to -15% worldwide in the first years, more in the US (est.).
- **Urbanization:** A leaves it unchanged; new L3 levels raise it in the L2 economies: re-measure Urban Centers, service demand, providers.
- **Economy of scale:** not modelled; US GDP in game may sit above the model.

## 4. Files and order of work
1. Prerequisites: V52 and the construction decision.
2. V54 on a scratch branch (section 5).
3. `gdp-calibration/gdp.py`, `plan_levels.py`: lambda, ceilings, the mechanized `FULL` test, columns; parameters imported from the generator's table.
4. New `tools/gen_econ_productivity.py`: `common/script_values/cwp_econ_productivity_values.txt` (parameters, unemployed workforce value), `common/static_modifiers/cwp_econ_productivity_modifiers.txt` (`cwp_econ_mechanization`, group list derived from `00_building_groups.txt`), `common/scripted_effects/cwp_econ_productivity_effects.txt` (`cwp_econ_mechanization_update` yearly; `cwp_econ_mechanization_start` generated from `plan_levels.csv`'s `mech_step`, called from `on_game_started` as `gen_start_literacy` does), `REPLACE_OR_CREATE` entries in `cwp_building_modifier_types.txt` for employee_mult types not yet defined, localization with custom loc for reserve, vacancies, ceiling, step. New keys `cwp_econ_mechanization`, `cwp_econ_mech_step`, `cwp_econ_param_mech_*`, `cwp_econ_sector_unemployed`.
5. `gen_econ_yearly.py`: one hook line calling the update after the shares are set.
6. `gen_informal.py`: a `# cwp_informal hook` adding informal workforce to the reserve.
7. Component B: `gen_manufacturing.py` `TIER_THROUGHPUT` for `01_industry.txt`; `gen_econ_productivity.py` for urban and power methods; original throughput read from the pristine commit (idempotent) [VERIFY whether duplicate `building_throughput_add` lines sum].
8. Chain rerun; `fit_services.py`, `gen_providers.py`; `check_mod.py`.
9. Docs.

## 5. Tests
- **V54 (scratch):** USA `building_group_bg_manufacturing_employee_mult = -0.5` and `building_group_bg_wheat_farms_employee_mult = -0.5`; after a month a steel mill's maximum jobs halve, it fills, and goods output per level is unchanged; child-group types exist and display; `multiplier` with a variable works.
- **Launch:** error.log clean; start steps applied; tooltip screenshot.
- **Observer runs** 1946-1956, three per arm: GDP per head against Maddison (1946 week 1 = V52, 1950, 1955) for the L2 tags and RUS, JAP, HND, BRZ, FRA; step, reserve and vacancies by country (a CWP_CAL line); unemployment; world and US prices of clothes, groceries, steel, automobiles, tools, electricity; mined goods balance; US, Canadian and Swiss Urban Centers and SoL; downsizing; `rss_mb` and speed.
- **Fallbacks:** if output falls with employee_mult, drive `building_group_<bg>_throughput_add = 1/lambda - 1` with the same controller and let L3 cut levels until jobs fit the workforce; if child-group modifiers are missing, drop farms from A; if `multiplier` with a variable fails, 12 static step modifiers; the warm-up hold covers a misread reserve in year 1.

## 6. The reverse for the USSR and Japan
Not in L2. L2 already gives the right relative labour productivity (Soviet and Japanese factories at lambda 1, US at 0.46: a Soviet level needs about 2.2x the workers). What L3's cut stands in for is low capital productivity (output per level); restoring the levels at the same GDP needs about -50 to -60% throughput on their industry, so every level pays full wages for half the output (losses, AI downsizing, command-economy subsidies), with military output per level halved. Benefit: employment and urbanization closer to history. The truer lever is war damage and reconstruction: a 1946 state modifier (western USSR, Japan, Germany, Poland) removed by construction in the state, not by a date; its own design note after 12c or 13.

## 7. Risks and open questions
1. L2 waits on V52.
2. employee_mult semantics unconfirmed (V54); the fallback changes the supply picture.
3. A large supply shift (world output x1.32 by value; US manufacturing levels x1.55); if US prices collapse, cap the L2 up-scaling at m <= 1.3 (USA about 0.87, est.).
4. The start step per country is a generated per-tag list (the 1946 state derived by rule): acceptable, or a slower in-game warm-up (wrong GDP in year 1)?
5. Switzerland reaches only 0.80: researched additions (finance, watchmaking, chemicals)?
6. Argentina, Kuwait and NEJ depend on the construction proposal.
7. The L2 economies must be re-measured (Urban Centers, providers, urbanization).
8. Norway, Chile, New Zealand, Luxembourg and NEJ are cut by L3 once their idle capacity is counted: accepted?
9. The controller pushes rich economies to the ceiling; Western Europe may reach the floor by the 1960s.

## Assumptions and unconfirmed points
- [VERIFY] `building_group_<bg>_employee_mult` lowers maximum employment per level while workforce-scaled output per level at full occupancy stays the same, exists for the mod's child groups and applies to children of a parent group.
- [VERIFY] `add_modifier` `multiplier` accepts a variable on a country.
- [VERIFY] `is_employed`, pop `workforce`, `occupancy` inside an `every_scope_building` limit, `level` as a value in building scope.
- [VERIFY] Two `building_throughput_add` lines in one block sum (avoided by design); modifier-type definitions needed only for display.
- Assumed: the game's GDP treats construction as the model does (V52); the model's workforce ratios (USA 55%) and uniform staffing describe the game.
- Technology markers `production_assembly_line` (era_1), `conveyor_belt` (era_2), `articulated_industrial_robot` (era_3) confirmed in `10_production.txt`.
- From memory, unchecked: US/UK manufacturing productivity about 2.2x (Rostas); US output per worker about x3 1950-2020; Soviet industrial productivity about 40% of the US; Japan's 1960s turning point.
- Price changes and world output figures are estimates at base prices with full staffing; the pre-L3 model with K = 1,205; construction share from `building_construction_sector` rows only.
- Not read in full: spec 4.1 and FP Part I.
