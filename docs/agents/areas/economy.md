# Economy area: production-method rules

These rules cover production methods (PMs) in general, not one ladder. Each one is a consistent rule from the economy audit of 3 Dec 2026 (`/mnt/project-files/reports/econ-audit-2026-12-03/SUMMARY.md`).

Writing rules for goods, buildings and production methods are in `.claude/rules/economy.md`; the historical ranges a run is judged against are in `economy-benchmarks.md`; the 1946 building history is in `start-situation.md`.

## Add-on production methods carry their own workers (P1-2, Dec 2026)

An add-on is any production method outside a building's first (base) group. An add-on that adds output value employs its own workers, so it makes nothing while the building is unstaffed and its output is paid for with wages like the base output.

**Rule.** All values at base goods prices.

- **Plant.** One PM from each of the building's groups: a base PM plus one PM of each other group (automation, other add-ons).
- **Window.** A rung of an add-on group is the newest rung from its unlock until the next rung unlocks. It meets every plant whose PMs unlock by one era after the next rung's era (the last rung meets every plant).
- **Workers per level** = the add-on's value added / (1.5 x the best value added per worker of the plants in its window, its own group left out), rounded down to 10, at least 10. The pop-type mix copies that plant's base PM.
- **Forward rungs.** Each rung's value added per worker is at least 1.1x the previous rung's, and on every plant in its window the plant's total value added per worker is higher with it than with the previous rung. If not, its workers are cut to reach both; a rung whose total value added is below the previous rung's needs more output instead (targeted biologic delivery: pharmaceuticals 65 -> 75).
- **Cap.** An add-on employs at most half the jobs of every base PM of the building.
- **Checker:** `python3 .claude/tools/check_addon_rungs.py` (`-v` prints each rung) checks all of this for every PM whose balance comment says "rule P1-2". Run it after changing any base, automation or add-on PM of these buildings.

Because each rung beats every base combination in its window, the AI's `most_productive` choice keeps the add-on there. A rung left running long after its window (beside base methods two or more eras newer) can lose that edge.

**Military add-ons** also follow vanilla's conversion pattern: they turn part of the base output or a civilian intermediate into the military good instead of adding output from nothing. Details and the 1946 sizing are in `military.md`.

Applied (branch `econ/military-conversion`): military aircraft and artillery (redesigned); electronic components' advanced components (replaces a 500-engineer for 500-machinist swap); food packaging (aseptic, barcode); home appliances (electronic, smart); plastics process controls (closed-loop, semiconductor-guided) and additives (all three); pharmaceutical delivery (all four); hotel transport (both). At the 1946 start these add about 36,000 jobs.

**Electric arc furnaces left P1-2** (branch `econ/steel-recipe`). The two arc rungs were add-ons on `econ/military-conversion`; the steel recipe moved them into `pmg_base_steelworks` as feedstock alternatives (early arc beside the open hearth, direct reduction and arc beside basic oxygen) with an iron input basis (P1-3) and their 1946 share set by the shares generator (P1-11). `pmg_steelworks_electric_arc` and `pm_no_electric_steelmaking` no longer exist, so P1-2 no longer applies to them; `check_addon_rungs.py` checks 29 rungs. The recipe is in `economy-ladders.md`.

Not changed, and why:

- **No value added at base prices** (the formula gives 0 workers): canned food, insulated packaging, basic home appliances, computerized polymer controls, solid-state battery propulsion.
- **Land-use conversions on farms and ranches** (orchards, potatoes, wool): they remove base output and add another crop, as vanilla's secondary crops do. Their value gain comes from crop base prices (P1-12).
- **Refinery process controls and hydrogen processing:** refinery yield (P1-3).
- **Railway rolling stock:** infrastructure rungs (P1-10).
- **Automation rungs that cut jobs and add output** (farm mechanization, logging, fishing and ranch packaging, urban public transport): the automation rule (v2).
- **Subsistence buildings:** the engine gives them no wage employment.

## State modifiers on production methods (P1-4, Dec 2026)

**Rule.** Only monuments give a production method a state-wide throughput modifier. Government and administration PMs raise only their own building's throughput, and so does every other PM that raises output: `building_modifiers` → `unscaled` → `building_throughput_add`. A `workforce_scaled` multiplier in `state_modifiers` counts once per staffed level, so it grows without bound as the building expands. Do not add one to any expandable building.

A PM may still carry `state_modifiers` for its building's own vanilla-style function, or for a negative externality:

| Building | Allowed state modifiers |
|---|---|
| Government administration, universities | tax capacity, education access, qualifications |
| Public hospitals | `state_cwp_hl_served_add`, script-only; coverage stops at 100% ([public-health.md](public-health.md)) |
| Railways, ports, airports, urban-center public transport | `state_infrastructure_add` |
| Trade centers | trade capacity, weekly trades, trade quantity; migration pull pending (see below) |
| Naval bases and fortifications | blockade resistance, naval fortification |
| Construction sector | `state_construction_mult` (sized in `13_construction.txt`; per level and uncapped, so revisit with P1-6) |
| Manor houses | aristocrat investment-pool efficiency |
| Any building | negative externalities: `state_pollution_generation_add` (per level), `state_turmoil_effects_mult` (`unscaled`, once per building) |

Monuments cannot be expanded, so each has one level and a `workforce_scaled` state modifier on one is at most 1×. They keep their state modifiers as in vanilla: building-group throughput (tourism, and the White House's government administration) and Big Ben's +1% throughput. A PM holds only one block per modifier scope. A repeated `state_modifiers` key is not reliably merged.

Applied (branch `econ/state-modifiers`):

| PM | Before | After |
|---|---|---|
| `pm_internet_servers` (telecommunications, switching) | +5% throughput to every building in the state per staffed level | +10% own throughput, `unscaled` |
| `pm_satellite_internet_constellations` | the same state modifier, plus +15% own throughput | +25% own throughput, `unscaled` |
| `pm_international_airport` | +25% tourism throughput in the state | removed; the PM still beats `pm_regional_airport` on net goods value (3,900 vs 3,100 a level, 5,000 jobs each) |
| `pm_hotel_casinos` | turmoil effects +5% in the state per staffed level | +5% once per building (`unscaled`) |
| `pm_trade_center` | two `state_modifiers` blocks | merged into one block, values unchanged |
| `pm_default_building_interstate_highway_system` | two `state_modifiers` blocks | merged into one block, values unchanged |

Sizing: each switching rung beats the one before it at every base rung where they meet. Internet servers beat digital switchboards on inputs (690 vs 720) and jobs (250 vs 1,500) even before their throughput bonus. Satellite internet (1 missile in, after the merge with `econ/p0-ladders`) nets 5,913 a level against 5,401 for internet servers at 3G broadband, and 7,288 against 6,611 at 5G. With 2 missiles it would still beat servers at those base rungs, but `check_ladders.py` (throughput valued on the cheapest base PM, copper lines) would score it below servers (-600 vs -510), a backward rung; with 1 it scores -420.

## Trade centers (P2-7, Dec 2026): merge only

`pm_trade_center` had two `state_modifiers` blocks. They are merged and the values are unchanged: trade capacity +10 and weekly trades +1 per staffed level (weekly trades since changed for speed, [performance-trade.md](performance-trade.md)), and migration pull +25% (`unscaled`). Trade capacity did not follow trade demand in the runs of December 2026: it was full almost everywhere ([economy-overhaul-trade.md](economy-overhaul-trade.md), section D). No capacity number was rebalanced.

The engine may have read only one of the two blocks, so the merge may switch the +25% migration pull on for the first time. Migration pull is not part of the trade function; whether trade centers keep it is Jack's call.

## Planned-economy planner (fix/ai-command-economy-exit)

The planner (`cwp_ai_planned_economy`) now builds through a short treasury dip while `scaled_debt < 0.1` and the state is affordable (`cwp_ai_plan_borrow_knob`, default 1). `cwp_ai_plan_idle_glut_knob` (default 1) widens the planner's glut after a year of idle treasury, and `cwp_ai_plan_queue_knob` (default 1) scales the planner's project caps with the excess treasury and queues consumer goods first. Knobs live in `common/script_values/cwp_ai_plan_values.txt`; details in ai.md item 23.
