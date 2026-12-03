# Infrastructure buildings: rung balance

Covers the production methods of `building_port`, `building_railway` and `building_airport` (`common/production_methods/11_private_infrastructure.txt`). Canals are government monuments with no output and are not covered.

## Why

Infrastructure is built for the infrastructure it gives, not for profit, so its output goods sit in surplus. Observer runs put the transport price at about 0.6 of base. At that price the old rungs could not pay wages: railway staffing fell from about 90% to 40%, and India's railways collapsed. Economy audit 2026-12-03, rule P1-10.

## The rule

Every infrastructure rung is balanced at the price it actually sells at:

1. **Profitable at 0.6 of base.** At an output price of 0.6 of base (transportation for railways and airports, merchant marine for ports), inputs at base `cost`, and a wage of 0.10 per weighted job per week, profit is at least about 15% of revenue. Railways are tested as the power rung plus the rolling-stock rung it needs (steam + basic, electric or diesel + improved, high-speed + advanced, maglev + modern).
2. **No backward rungs.** Under the same test, every rung earns more than the rung below it in its group. Railway power and rolling stock are checked separately as well as paired, so a building never does better by keeping an older power rung with newer rolling stock.
3. **Output and infrastructure keep their progression.** Transportation, merchant marine and `state_infrastructure_add` per rung are unchanged; the rule moves inputs, not supply.
4. **Port jobs step down by rung.** Breakbulk 10,000, early container 7,500, intermodal 5,000, automated 3,500. `pm_anchorage` is the low-population fallback (`scoring_override = low_pop_method`), not a ladder rung: 2,500 laborers, 1 clipper in and 13 merchant marine out, so its jobs are paid from output.

**Wage 0.10.** Weighted jobs = jobs x the pop type's `wage_weight` (laborers 1, machinists and clerks 1.5, engineers 3). 0.10 is `BUILDING_WAGES_EXPECTED_SOL_TARGET_FACTOR` (0.85) x a wealth-17 buy package (450 per 10,000 people, the audit's subsistence income) / 4,000 workers per 10,000 people (working-adult ratio 0.4). It is the wage that pulls a worker off subsistence. The stress cases are wage 0.15 and inputs x1.25.

Every PM's `# balance:` comment states its profit under this test.

## Current numbers (per level, transport or merchant marine at 0.6, wage 0.10)

| Ladder | Rung | Jobs | Infra | Profit | Margin |
|---|---|---|---|---|---|
| Port | anchorage | 2,500 | 5 | 80 | 21% |
| | mechanized breakbulk | 10,000 | 10 | 270 | 15% |
| | early container | 7,500 | 15 | 390 | 16% |
| | intermodal hub | 5,000 | 20 | 580 | 16% |
| | automated terminal | 3,500 | 30 | 1,775 | 33% |
| Railway | steam + basic | 2,000 | 60 | 140 | 17% |
| | electric + improved | 1,500 | 70 | 270 | 23% |
| | diesel-electric + improved | 1,500 | 90 | 318 | 25% |
| | high-speed + advanced | 1,200 | 110 | 490 | 22% |
| | maglev + modern | 1,000 | 130 | 810 | 22% |
| Airport | cargo | 5,000 | 60 | 335 | 16% |
| | regional | 5,000 | 90 | 455 | 16% |
| | international | 5,000 | 120 | 650 | 18% |

Every railway and airport rung stays positive at wage 0.15 and at inputs x1.25. Breakbulk (-255) and early container (-35) ports lose money at wage 0.15: labour-heavy ports stop paying in high-wage countries, which is when containerization arrives.

## Known gaps

- Cargo and regional airports share `civilian_airlines`, so with `most_profitable` selection the cargo airport is a dead rung (audit item "same tech, one rung dead"). Its gate is not changed here.
- High-speed rail cuts jobs and adds electronics, and the automated terminal adds computers: `ladder_check.py` lists both as machine rungs that beat the rung below at machine goods x1.75. This rule does not change that.
- `building_airport`'s `ai_value` still has a `c:USA` term (audit P0-6, handled on its own branch).
