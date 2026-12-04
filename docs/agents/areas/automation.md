# Economy: automation (long-term economy lever 3)

Area: the automation rungs (`pmg_automation_*` in `common/production_methods/01_industry.txt`), the AI investor's workforce gate (`common/defines/cwp_ai.txt`), the idle-pool term of the AI construction target (`common/ai_strategies/00_default_strategy.txt`) and the AI research weight of automation technologies. Source: the 4 Dec 2026 long-term economy program (judged plan JUDGED-2, lever 3, plan A; decision D4) and the capitalist-growth judged fixes F2 and F5 (reports on Forge, outside the repo). Branch `econ/automation-wage`.

Goal: automation is a choice that pays where labour is dear. Rich, labour-scarce economies automate their 1950s+ industry; low-wage economies keep the workers. Before this branch every rung paid at zero wage (break-even 1.5 on machine prices), so adoption in run 1 was universal (US 98%, USSR 97%, PRC 99%).

## The rule

Rungs are generated, never edited by hand: `apply_rule.py` in the automation-rule generator (economy audit notes on Forge, outside the repo), with `CWP_ROOT=<worktree>`. It reads which rule the worktree has from the rungs' balance comments (`--rule v2|v3` overrides), is idempotent, and leaves the four oil-refinery rungs (`pm_pneumatic_hydraulic_control_for_oil_refineries` and the three after it) as the file has them (the refinery owner's bundle). Labour density's regeneration runs it after its own apply step, so its rungs come out of the same rule.

Each rung has a level `a = 1 + 0.5 x (era - 1)` (at least the previous rung's a + 0.5). With T0 = 1.5 the reference base throughput and VA in goods `cost` units:

| Rungs | Throughput s | Job cut J | Machine bundle C (base prices) | Breaks even |
|---|---|---|---|---|
| Era 1-2 (v2, approved 3 Dec) | 0.10a | 0.10a x base headcount, to the floors | s x VA_ref / (1.5 x (T0 + s)) | at zero wage, when machine goods cost 1.5x the output's price ratio |
| Era 3+ (v3, this branch) | 0.04a | 0.125a x base headcount, to the floors | (s x VA0 + saved wages at w*) / (T0 + s) | at a wage of w* = 4 / 5 / 6 x W0 for eras 3 / 4 / 5+ |

- W0 = 0.0179 a worker a week, labour density's 1946 world median wage. Saved wages count laborers at wage weight 1 and machinists at 1.5; laborers go first, never engineers, clerks or academics.
- VA0 is the most valuable base PM unlocked by the rung's era. The cheapest base PM (v2's VA_ref) let the throughput term outweigh the wage term: on the base combinations available in each rung's era, 46% of them paid at the PRC's wage of 1.6 W0, against 10% with VA0.
- Output per worker at T0 1.5 stays near v2's (1.73x / 2.21x / 3.0x at a = 2 / 3 / 5, v2 1.71x / 2.11x / 2.67x), so the rule moves the adoption decision without raising productivity. Throughput and productivity bonuses belong to the TFP thread.
- A rung that cuts no more jobs than the rung before it (both at the floors) has no wage term left; its bundle is the previous rung's plus its extra throughput at v2's break-even, so no later rung earns less (`check_ladders.py` BACK). There are 7 such rungs; they break even at 1.7-4.2 W0 at VA0 (one, computer manufactories' autonomous robotics, pays at any wage on its era-9 base).

Break-even at T0 1.5, base prices, VA0 (generator report): era 3: 4 rungs at 4.00 W0; era 4: 1 at 5.00; era 5: 25 at 5.99-6.01; era 6: 20 at 5.99-6.01; era 9: 7 at 6.00. The break-even scales with the building's throughput: at T0 2.0 it is 1.4-4x w* (median 1.9x), at T0 1.0 lower than w* (median 0.13x). On every base combination of the rung's era (T0 1.5) the share of cases that pay is 11% at 1.6 W0 (PRC 1955-80), 19% at 4.6 W0 (USSR 1955), 26% at 5.7 W0 (USSR 1965), 43% at 7.4 W0 (US 1955) and 74% at 12.8 W0 (US 1965).

## The AI around it

- **Investor workforce gate** (`cwp_ai.txt`): `PRODUCTION_BUILDING_NO_AVAILABLE_WORKFORCE_FACTOR` 0.25 -> 0.5 and `PRODUCTION_BUILDING_STATE_NO_AVAILABLE_WORKFORCE_FACTOR` 0.05 -> 0.2 (vanilla `00_ai.txt`, NAI). Where no workers are free the investor still builds at half weight, so new automated levels can outbid old ones for workers.
- **Idle-pool gate**: the pool-funded term of `wanted_construction_output` (pool above 26 weeks of inflow) applies only under `has_wasted_construction = no`, so an idle pool no longer buys construction sectors that sit idle.
- **Research**: `cwp_labour_scarce` (`cwp_ai_triggers.txt`: peasant pops under 5% of the population and `cwp_unemployment_share` under 2%) triples `cwp_ai_tech_weight_labour_saving` (`cwp_ai_values.txt`), the `ai_weight` of the 16 production technologies that unlock automation rungs (set in `tools/tech_tree/tree.csv`). `cwp_unemployment_share` weights `state_unemployment_rate` by state population; whether the engine rate is against workforce or population is not documented, so the 2% line may be looser than intended.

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
- PRC over: w* + 1 x W0 (`WSTAR` in the generator), or v3 throughput to 0 (`V3_S`), which makes the break-even exact on every base combination (0% of cases pay at 1.6 W0, 100% from 7.4 W0) at the cost of the rungs' throughput.
- Tertiary share short: the services arm below, then services weight +10 points at wealth >= 40.
- If US wages stay flat after 1965 (wages follow expected SoL at `BUILDING_WAGES_EXPECTED_SOL_TARGET_FACTOR` 0.85) and adoption stalls at full employment: `BUILDING_WAGES_AVERAGE_PRODUCTIVITY_FACTOR` 0.5 -> 1.0, a TFP-thread lever.

## Services arm (separate, lands only if needed)

Branch `econ/service-demand`, one commit on top of `econ/automation-wage`: a value-preserving reweight of `common/buy_packages/00_buy_packages.txt`. From wealth 25 up, `popneed_services` + `popneed_financial_services` + `popneed_communication` reach 30% of package weight at wealth 30, 40% at 40 and 50% from 50 (today 15%, 16% and 19%), keeping their mix. The weight comes from `popneed_luxury_items` down to half of it, the rest pro rata from the other needs except heating; every package keeps its total. It lands only if automation alone misses the US tertiary target and the two together meet it.

## Open

- The four oil-refinery rungs and the mining rungs (`tools/mining`, break-even 1.5) are not on v3.
- `cwp_labour_scarce` reads `state_unemployment_rate`, whose base is undocumented (see above).
- econ_bench needs `automation_adoption_era3plus` and the rung score before the batch (long-term economy P0 metrics).
