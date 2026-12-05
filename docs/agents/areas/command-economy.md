# Command economy: the bureaucracy cost of planning

Long-term economy program, lever 4 (branch `econ/command-bureaucracy`). Design: the judged long-term plan's "Command economy" lever, plan B's form; Jack's scope was command economies only. The defaults were taken on Jack's behalf (decision D5 of the program) and the whole lever is one revert of the branch.

## The problem

Before this lever a government-owned level cost the engine's flat 1 bureaucracy (`NEconomy` `BUILDING_LEVEL_BUREAUCRACY_COST`, not overridden by the mod). An observer run had the USSR run about 35,000 state levels in 1980 on a bureaucracy two-thirds idle (used / produced 0.33-0.8 over 1955-85), so ownership never competed with institutions. Real planned economies paid for their plan in administration: Gosplan, the ministries and the reporting apparatus.

## The rule

| Piece | Where | What |
|---|---|---|
| Planning cost | `common/laws/00_economic_system.txt`, `law_command_economy` `modifier` | `building_level_bureaucracy_cost_add = 9`: every government-owned level costs 10 bureaucracy. The same modifier the technologies `electronic_data_processing` (-0.05) and `management_cybernetics` (-0.15) already use; under the law they take 10 down to 9.8 only (their tooltips round to 0: the modifier type has `decimals=0`). **This one line is the lever value**; the start provision reads it from there. |
| Offices first | `common/buildings/07_government.txt`, administration `ai_value` | +1000 while the owner has `law_command_economy` and `bureaucracy < 0`, on top of the general +500, inside the same can-afford-it gate (no default, no heavy debt). At most 3,500: ahead of most buildings, not of canals or monuments. |
| Planning institution | `common/ai_strategies/00_default_strategy.txt`, `institution_scores` | `institution_economic_system` +30 under a command economy while bureaucracy is not short (`bureaucracy >= 0`, `approaching_bureaucracy_shortage = no`): it raises government dividends efficiency, a planner's revenue, but must not compete with the offices in a deficit. |
| Planner pause | `common/scripted_effects/cwp_ai_effects.txt`, `cwp_ai_planned_economy` | The AI planner queues no new state levels while `bureaucracy < 0`, so construction goes to offices first. After 12 months in deficit (variable `cwp_plan_short_months`) it resumes, so offices that cannot be staffed never stop the plan for good. The threshold is 0 with no headroom, so the planner may switch on and off around it; watch it in runs. `cwp_ai_command_construction_backstop` keeps adding construction sectors (also government-owned) with no bureaucracy test; that capacity builds the offices. |
| Start provision | `tools/start_history/command_admin.py` (`python3 -m tools.start_history command-admin`) | See below. |

Every government-owned level pays, including army, administration and construction sectors: that is the apparatus. Countries without the law (Britain's 1945-51 nationalisations, India's public sector) are unaffected. Collective farms (branch `econ/collective-farms`) are government-owned, so under this lever every kolkhoz level costs 10 bureaucracy too; the start provision must be rerun on a start save of the combined history once both land.

### Arms and the step-down

The batch runs +9 only (coordinator). If any command economy defaults in 2 or more runs, the lever steps down to +5: change the one line in the law, then rerun the start provision (`command-admin --save <new start save> --write`), since its size follows the value.

## Start provision

Without it the USSR opens 1946 about a third short of bureaucracy (estimate below), and `administrative_overburden` (vanilla static modifier: up to 100% tax waste and government-dividend waste at 2x usage) would cut its revenue before its AI can build offices: in CWP2 runs it builds none at all (1,121-1,122 levels 1946-1950) and has ten construction sectors. Bankruptcy resets every institution to 1, which the guard must avoid. The rule, the same for every country (`python3 -m tools.start_history command-admin --save SAVE [--save-has-provision] [--write]`):

- every country holding `law_command_economy` in a 1946 start save gets N = ceil(C x G / (B - 1 - C)) more government administration levels: C the lever value, G its government-owned levels in the save, B the 150 bureaucracy one level of `pm_filing_systems` makes (the new offices are government-owned too and pay the engine's 1 plus C, so B - 1 - C is their net yield). B ignores bureaucracy multipliers and the other administration PMs, so N is a slight over-estimate where those apply;
- capped so the new offices cost no more than the country's weekly budget surplus in the save (income less expenses), at the save's cost per office (the median of all countries where it has none). A country already in deficit gets none and builds offices as revenue allows. This follows the start's "administration they can pay for" rule (commits 486cb3771, ed40e3bd5);
- spread over the country's administration blocks in the current history, in proportion to their size; a country without one gets a new block in its largest region_state block. Locks in `tools/start_history/locks.tsv` hold (tag, state and commit-scoped), except the blanket administration lock, which keeps the slice generators off these blocks.

Each touched block's `# start_history` comment carries `command-admin +K`, so the tool is rerunnable: a rerun takes those levels off first and recomputes (checked: applying two different saves in turn gives the same files as the second alone). It warns when the save's administration differs from the history (a save of another build). Use `--save-has-provision` with a save made from a history that already has the provision.

**Result in this branch** (input: the 1946.2.1 first autosave of build c0f7cfbca, whose RUS administration matches CWP2's 1,121 levels; no save of the exact CWP2 history existed): RUS +251 (1,121 -> 1,372; the surplus cap of 233,731 a week at 930 an office cut 489 to 251), YUG, ALB and MGL +0 (YUG and ALB run budget deficits, MGL's surplus of 472 a week is below one office). Only RUS, YUG, ALB and MGL start under the law (`effect_starting_laws_1946_soviet_socialist_republic`); the PRC and the people's democracies adopt it in play and pay through the AI guard. With the cap binding, the USSR still opens about 9% short (estimate: used 194k + 9 x 7,847 vs produced 207k + 251 x 150 once staffed). Rerun the tool on this branch's own start save (`--save-has-provision`) when one exists; the Feb 1946 surplus is noisy (another CWP2-era save gave 654k), so the result moves with it.

### Start estimate (+9, before the provision)

From CWP2-era 1946.2.1 first autosaves (scratch script, econ_bench's bureaucracy readings):

| Tag | Gov levels | Produced | Used | Ratio | Used +9 | Ratio +9 | Ratio +5 |
|---|---|---|---|---|---|---|---|
| RUS | 7,319-7,940 | 187-206k | 194k | 0.94-1.04 | 260-266k | 1.29-1.39 | 1.12-1.22 |
| YUG | 360-437 | 3.1-3.5k | 11.8k | 3.4-3.8 | 15.0-15.8k | 4.6-5.1 | |
| ALB | 19-20 | 0.48-0.52k | 0.51-0.54k | 1.0-1.1 | 0.69k | 1.3-1.5 | |
| MGL | 7 | 0.32-0.35k | 0.30k | 0.85-0.93 | 0.36k | 1.0-1.1 | |

YUG's deficit is CWP2's own (offices still staffing in early 1946; 0.65 by 1948 without the lever). Without any AI response, +9 would hold the USSR at 1.14-1.32 through 1950-65 in the CWP2 run (static estimate: its used bureaucracy plus 9 per government level of that save), so the target needs the AI to keep building offices.

## Interactions

- **Institutions are state capacity** (Jack): no cost discounts, capacity grows through funding. A command economy short of bureaucracy either builds offices (labour and money) or its AI cuts institutions (`cwp_ai_institution_austerity`, only while in debt, and the engine's own cuts).
- **Depeasantization** (branch `econ/depeasantization`, decision D3): peasant mobility rises with Schools and Administration levels. A planner that cuts institutions to pay for its plan slows its own peasants' move into wage work. This coupling is intended: it is the program's loop (ownership drains bureaucracy, institutions fall, promotion slows, growth slows) and what a skilled player manages by building administration ahead of nationalisation.
- **Health-system capacity** (branch `econ/health-capacity-mortality`, [health-capacity.md](health-capacity.md)): health capacity is funded only while the 12-month average of bureaucracy used / produced stays below 0.90 and decays toward none at 1.00. A planner held at 0.85-1.05 by this lever therefore loses part of its Health System's effect year on year (USSR capacity about 0.4-0.75 of its level by 1980 is the target), which is the intended route from planning cost to Soviet mortality. Offices restore it; the health AI guard stops raising the health level in a deficit below 60% capacity.
- **Not built, by Jack's instruction:** institution level caps and any productivity penalty for command economies. That is the reserve fallback (decision D-reserve), only after the 1991 calibration runs show the levers cannot reach history.

## Targets (batch to 1991)

- USSR bureaucracy used / produced, median of 1955-85 samples: 0.85-1.05 (fail below 0.7).
- Guard: no command economy in default in 2 or more runs; else step down to +5.
- Also from the judged plan: USSR administration employment 1980 at least 1.5x the control, USSR institution levels 1980 sum at least 55, USSR GDP 1950-80 at least x3.0, USA/GBR/FRA bureaucracy balance within 5 points of the control.

## Open

- The provision was computed on a near-CWP2 start save; rerun it on this branch's start save, and on the combined start once collective farms and the politics thread's command-economy adoption fix land.
- YUG starts deep in bureaucracy deficit and debt in CWP2 regardless of this lever.
- New offices staff over the first year like all 1946 administration, so the opening months still run short.
