# Economy: automation (long-term economy lever 3)

Area: the automation rungs (`pmg_automation_*` in `common/production_methods/01_industry.txt`), the AI investor's workforce gate (`common/defines/cwp_ai.txt`), the idle-pool term of the AI construction target (`common/ai_strategies/00_default_strategy.txt`) and the AI research weight of automation technologies. Source: the 4 Dec 2026 long-term economy program (judged plan JUDGED-2, lever 3, plan A; decision D4) and the capitalist-growth judged fixes F2 and F5 (reports on Forge, outside the repo). Branch `econ/automation-wage`.

Goal: automation is a choice that pays where labour is dear. Rich, labour-scarce economies automate their 1950s+ industry; low-wage economies keep the workers. Before this branch every rung paid at zero wage (break-even 1.5 on machine prices), so adoption in run 1 was universal (US 98%, USSR 97%, PRC 99%).

## The rule

Rungs are generated, never edited by hand: `apply_rule.py` in the automation-rule generator (economy audit notes on Forge, outside the repo), with `CWP_ROOT=<worktree>`. It reads which rule the worktree has from the rungs' balance comments (`--rule v2|v3` overrides; pass `--rule v3` when regenerating from a base older than this branch: labour density's regeneration script checks out its own base first, so it needs `--rule v3` added once this branch lands), is idempotent, skips `pm_labour_intensive_*` (automation rung -1, see [labour-density.md](labour-density.md)), and leaves the four oil-refinery rungs (`pm_pneumatic_hydraulic_control_for_oil_refineries` and the three after it) as the file has them (the refinery owner's bundle). Labour density's regeneration runs it after its own apply step, so its rungs come out of the same rule.

Each rung has a level `a = 1 + 0.5 x (era - 1)` (at least the previous rung's a + 0.5). With T0 = 1.5 the reference base throughput and VA in goods `cost` units:

| Rungs | Throughput s | Job cut J | Machine bundle C (base prices) | Breaks even |
|---|---|---|---|---|
| Era 1-2 (v2, approved 3 Dec) | 0.10a | 0.10a x base headcount, to the floors | s x VA_ref / (1.5 x (T0 + s)) | at zero wage, when machine goods cost 1.5x the output's price ratio |
| Era 3+ (v3, this branch) | previous rung's s + 0.04 a level | 0.125a x base headcount (at least the previous rung's), to the floors | ((T0 + s_prev) C_prev + (s - s_prev) x VA0 + extra jobs' wages at w*) / (T0 + s) | the move up from the previous rung at a wage of w* = 4 / 5 / 6 x W0 for eras 3 / 4 / 5+ |

- **Priced against the rung below.** The PM AI compares a rung with the one the building runs, not with no automation, and in most ladders the first v3 rung follows a v2 era-2 rung that pays at zero wage. Each v3 rung is therefore priced on the move up from the rung before it (or from no automation if it is the first): below w* the building stays where it is, above w* it moves up. Throughput never falls up the ladder, so vanilla's `PRODUCTION_METHOD_STICKINESS_DOWNGRADE` (a PM producing less goods value) does not apply.
- W0 = 0.0179 a worker a week, labour density's 1946 world median wage. Saved wages count laborers at wage weight 1 and machinists at 1.5; laborers go first, never engineers, clerks or academics.
- VA0 is the most valuable base PM unlocked by the rung's era. With the cheapest base PM (v2's VA_ref) the throughput term outweighed the wage term on most base combinations of the rung's era.
- Output per worker at T0 1.5 (ignoring floors) is 1.48x / 1.82x / 3.2x at a = 2 / 3 / 5 against v2's 1.42x / 1.71x / 2.67x: the rungs cut more jobs and add less throughput. Throughput and productivity bonuses belong to the TFP thread.
- A rung that cuts no more jobs than the rung before it (both at the floors) has no wage term left; its bundle is the previous rung's plus its extra throughput at v2's break-even, so no later rung earns less (`check_ladders.py` BACK). There are 17 such rungs on the 11 Dec dry run (the generator prints each as `capped`): aircraft and consumer electronics advanced process control, the era-9 internet-of-things rungs of aircraft, cement, consumer electronics and the generic building, paper, tool and generic autonomous robotics, and the era-12 general-purpose-robots rungs of chemical plants, electronic components, furniture, munitions, paper, small arms, tools and the generic building.

Generator report (T0 1.5, base prices, VA0; per-rung table in the long-term economy reports, `automation/breakeven-per-rung.md`): era 3: 5 rungs at 3.99-4.01 W0; era 4: 1 at 5.04; era 5: 25 at 5.98-6.01; era 6: 21 at 5.93-6.64; era 9: 13 at 5.99-6.01; era 12: 2 at 6.01-6.05 (84 v3 rungs in all; the capped rungs have no wage term). The break-even scales with the building's throughput, because machine inputs scale with it and jobs do not: at T0 2.0 it is 1.3-3.5x w* (median 1.8x), at T0 1.25 median 0.6x, at T0 1.0 median 0.2x. Over every base combination of the rung's era (T0 1.5) the share of moves up that pay is 7% at 1.6 W0 (PRC 1955-80), 14% at 4.6 W0 (USSR 1955), 21% at 5.7 W0 (USSR 1965), 40% at 7.4 W0 (US 1955) and 75% at 12.8 W0 (US 1965). Low-throughput buildings in low-wage countries are therefore the main way the PRC target can fail.

## The AI around it

- **Investor workforce gate** (`cwp_ai.txt`): `PRODUCTION_BUILDING_NO_AVAILABLE_WORKFORCE_FACTOR` 0.25 -> 0.5 and `PRODUCTION_BUILDING_STATE_NO_AVAILABLE_WORKFORCE_FACTOR` 0.05 -> 0.2 (vanilla `00_ai.txt`, NAI). Where no workers are free the investor still builds at half weight, so new automated levels can outbid old ones for workers.
- **Idle-pool gate**: the pool-funded term of `wanted_construction_output` (pool above 26 weeks of inflow) applies only under `has_wasted_construction = no`, so an idle pool no longer buys construction sectors that sit idle.
- **Research**: `cwp_labour_scarce` (`cwp_ai_triggers.txt`: peasant pops under 5% of the population and `cwp_unemployment_share` under 0.01, about 2% of the workforce) triples `cwp_ai_tech_weight_labour_saving` (`cwp_ai_values.txt`), the `ai_weight` of the 18 production technologies that unlock automation rungs (set in `tools/tech_tree/tree.csv`). `cwp_unemployment_share` weights `state_unemployment_rate` by state population. The engine rate's base is undocumented; vanilla's `mon_unemployment_estimate` doubles it because it reads well below the real rate (per population rather than workforce), so the 2% line is `cwp_unemployment_share < 0.01`.

## Rounding (PM number rounding rule, Jack 7-8 Dec 2026)

`tools/round_pm.py` (docs/agents/areas/pm-number-rounding.md) re-rounds every PM's goods and jobs, so the generator's raw output is only a start. Regenerate in this order, on the current tree:

1. Era 1-2 (v2) rungs stay as origin/CWP2 has them (grid-fitted on the 0.1 grid by `grid_fit.py`). The generator prices the first v3 rung against that rung, so it must read the file's v2 bundle back, not recompute it: in the 10 Dec regeneration every era < 3 rung was added to `KEEP` at run time (a one-line change in the run's copy of the generator). With the generator's own v2 chain the v3 bundles would sit on a different bundle than the rung they move up from.
2. `CWP_ROOT=<worktree> python3 apply_rule.py --rule v3` (it ends with `tools/round_pm.py --write`). The generator reads the current rounded base PMs, so floors and base headcounts are the rounded ones (cement: machinists floor 700, not 750).
3. Job cuts are rounded by `round_pm.py` (toward zero, on the 5 grid or the 250 step) after the comment was written, and the tool does not refresh job counts in the comment: rewrite the `jobs ...` fragment of each v3 comment from the file's `building_employment_*_add` lines. Without it 39 comments disagree with their values. `fix_v3_jobs.py <worktree>` in the generator's `gen-v3-keep` notes directory does this rewrite (only the `jobs ...` fragment of each v3 comment, from the PM's real employment lines; `--check` only counts mismatches).
4. `round_pm.py --write` again changes nothing; `check_ladders.py` reports 0 findings and `check_headcount.py` stays clean.

Result of the 11 Dec regeneration (84 v3 rungs, 13 at era 9 and 2 at era 12, the oil-refinery rungs untouched): break-even of the move up, measured on the written files at T0 1.5, base prices and VA0, in W0 (target 4 / 5 / 6 for eras 3 / 4 / 5+): era 3 3.9-4.3 (median 4.05), era 4 5.7, era 5 5.6-7.3 (median 6.05), era 6 2.8-7.9 (median 5.7), era 9 5.2-6.3 (median 5.8), era 12 5.7-5.8 (the capped paper rung has no wage term and is left out). Rounding moves the break-even because a rung's wage term is small next to its machine bundle: 35 of 68 measured rungs are more than 5% off target and 17 more than 10%. The largest drops: paper programmable robotics 2.8 W0, textile robotic process 2.9, beverage automated sorting 3.9; the largest rises: cement advanced process control 7.9 (3.7 on the 10 Dec run), aluminium computerized furnace management 7.5, textile computer-aided design 7.3, furniture programmable robotics 7.2. Rungs under target adopt earlier than planned in low-wage countries; the PRC target (era >= 3 adoption <= 20% in 1980) is the one to watch. Re-fitting the bundle on the 0.1 grid against the measured break-even (as `grid_fit.py` does for v2) is the fix if the batch shows it.

## Targets (batch to 1991 against the P1+P2 control)

| Measure | Pass | Fail |
|---|---|---|
| US era >= 3 adoption (share of eligible levels on an era >= 3 rung) | >= 60% by 1975 | < 40% |
| US mean rung score | >= 0.55 by 1985 (run 1: 0.44) | <= 0.47 |
| PRC era >= 3 adoption 1980 | <= 20% | > 40% |
| India era >= 3 adoption 1980 | <= 15% | |
| US manufacturing output per worker | x >= 1.6 over 1955-85 | < x1.3 |
| US secondary employment share | falls >= 8 points over 1960-90 | falls < 3 points |
| US tertiary value added 1990 | >= 50% (run 1: 40-43%) | < 45% |
| US investment pool / GDP 1980 | <= 1.5 (run 1: 3.2) | > 2.5 |
| US unemployment | < 6% every sample | >= 8% in 2 or more samples (guard: revert) |
| US GDP 1991 | >= +5% vs P1+P2 | lower than P1+P2 |

One iteration per missed target, then hold the branch (long-term economy stop rule):
- US adoption short: `PRODUCTION_METHOD_EMPLOYMENT_CHANGE_NO_AVAILABLE_LABOR_MULT` 3 -> 6 (the scarce-labour PM score multiplier). **Fallback only: documented here, not built.**
- PRC over: w* + 1 x W0 (`WSTAR` in the generator), or a lower reference throughput T0 for v3 (low-throughput buildings automate early), or less v3 throughput (`V3_S`), which narrows the spread over base combinations at the cost of the rungs' throughput.
- Tertiary share short: the services arm below, then services weight +10 points at wealth >= 40.
- If US wages stay flat after 1965 (wages follow expected SoL at `BUILDING_WAGES_EXPECTED_SOL_TARGET_FACTOR` 0.85) and adoption stalls at full employment: `BUILDING_WAGES_AVERAGE_PRODUCTIVITY_FACTOR` 0.5 -> 1.0, a TFP-thread lever.

## Services arm (separate, lands only if needed)

Branch `econ/service-demand`, one commit on top of `econ/automation-wage`: a value-preserving reweight of `common/buy_packages/00_buy_packages.txt`. From wealth 25 up, `popneed_services` + `popneed_financial_services` + `popneed_communication` reach 30% of package weight at wealth 30, 40% at 40 and 50% from 50 (today 15%, 16% and 19%), keeping their mix. The weight comes from `popneed_luxury_items` down to half of it, the rest pro rata from the other needs except heating; every package keeps its total. It lands only if automation alone misses the US tertiary target and the two together meet it.

## Open

- The four oil-refinery rungs (two of them era 5-6; `pm_industrial_internet_of_things_for_oil_refineries` is not one of the four: it is on v3 and the generator writes it) and the mining rungs (`tools/mining`, break-even 1.5) are not on v3: they pay at zero wage, so the era >= 3 adoption metric must leave them out (or their owners move them to v3), or PRC and India adoption reads high.
- `cwp_labour_scarce` reads `state_unemployment_rate`, whose base is inferred from vanilla's comment, not measured.
- The mix follows the rung level (`ceil(a)`), so the 1950s continuous-flow rungs (food, beverages, a = 2.5) already buy computers and electronics.
- econ_bench needs `automation_adoption_era3plus` and the rung score before the batch (long-term economy P0 metrics).
