# Infrastructure buildings: rung balance

Covers the production methods of `building_port`, `building_railway` and `building_airport` (`common/production_methods/11_private_infrastructure.txt`). Canals are government monuments with no output and are not covered.

## Why

Infrastructure is built for the infrastructure it gives, not for profit, so its output goods sit in surplus. Observer runs put the transport price at about 0.6 of base. At that price the old rungs could not pay wages: railway staffing fell from about 90% to 40%, and India's railways collapsed. Economy audit 2026-12-03, rule P1-10.

## The rule

Every infrastructure rung is balanced at the price it actually sells at. A building keeps its staff when its wage holds up against other jobs in the same market, so the test is relative: the rung's **break-even wage** is compared with what the rest of the economy can pay.

- **Break-even wage** = (output value at 0.6 of base - inputs at base `cost`) / weighted jobs. Weighted jobs = jobs x the pop type's `wage_weight` (laborers 1, machinists and clerks 1.5, engineers 3).
- **Market median:** 0.183. This is the median value added per weighted job across the default PMs of the 86 non-subsistence buildings, at base prices (`tools/mining/ladder_check.py` JSON, CWP2 `f346527`). p25 is 0.117 and p75 0.396. Farms and fishing sit near 0.09, food and textiles near 0.12.

1. **Breaks even at the bar.** At a 0.6 output price (transportation for railways and airports, merchant marine for ports), each ladder rung breaks even at a wage of at least **0.12 per weighted job**, about two-thirds of the market median (roughly p25). Railways are tested as the power rung plus the rolling stock it needs: steam + basic, electric or diesel + improved, high-speed + advanced, maglev + modern. Power rungs alone sit below the bar (steam 0.104); the pairs meet it.
2. **No backward rungs.** At a 0.6 price and a wage of 0.12, every rung earns more than the rung below it in its group. Ports, whose group selects `most_productive`, also need a break-even wage that rises rung by rung at prices of 0.5 and 0.6. Railway power and rolling stock are checked on their own as well as paired.
3. **Output and infrastructure keep their progression.** Transportation, merchant marine and `state_infrastructure_add` per rung are unchanged. The rule moves inputs, not supply.
4. **Port jobs step down by rung:** breakbulk 10,000, early container 7,500, intermodal 5,000, automated 3,500. `pm_anchorage` is the fallback for AI ports in a market area without an active world market hub (`scoring_override = world_market_hub_status`, as in vanilla; `low_pop_method` until 2 Jan 2027, [ai.md](ai.md) item 36), not a ladder rung. It has 1,500 laborers and turns 1 clipper into 7 merchant marine. That makes its value added per job 0.79x breakbulk's at prices of 0.5, 0.6 and base, so it never out-produces breakbulk. It breaks even at 0.100, below the bar, and accepts that as the fallback.

**The 0.12 bar is provisional.** It is relative to base-price value added, and other goods also trade below base: grain sits near 0.58. Replace it with a measured wage once `tools/econ_bench` reports building wages. The `wages` field in `save.py` exists but is not filled yet.

Every PM's `# balance:` comment states its break-even wage under this test.

## Current numbers (per level, output at 0.6)

| Ladder | Rung | Jobs | Infra | Break-even wage | at 0.5 | Profit at wage 0.12 |
|---|---|---|---|---|---|---|
| Port | anchorage (fallback) | 1,500 | 5 | 0.100 | 0.077 | -30 |
| | mechanized breakbulk | 10,000 | 10 | 0.126 | 0.097 | 60 |
| | early container | 7,500 | 15 | 0.146 | 0.099 | 220 |
| | intermodal hub | 5,000 | 20 | 0.203 | 0.103 | 500 |
| | automated terminal | 3,500 | 30 | 0.363 | 0.230 | 1,640 |
| Railway | steam + basic | 2,000 | 60 | 0.161 | 0.102 | 94 |
| | electric + improved | 1,500 | 70 | 0.250 | 0.142 | 234 |
| | diesel-electric + improved | 1,500 | 90 | 0.277 | 0.158 | 282 |
| | high-speed + advanced | 1,200 | 110 | 0.358 | 0.161 | 452 |
| | maglev + modern | 1,000 | 130 | 0.526 | 0.203 | 772 |
| Airport | regional | 5,000 | 90 | 0.163 | 0.097 | 310 |
| | international | 5,000 | 120 | 0.176 | 0.106 | 480 |

## Known gaps

- `pm_cargo_airport` shared `civilian_airlines` with the regional airport, a dead rung; `econ/p0-ladders` removed it (merged into the regional airport, the default). Regional and international airports still meet the bar (0.163, 0.176) and each beats the last at wage 0.12 (310, 480).
- High-speed rail cuts jobs and adds electronics, and the automated terminal adds computers: `ladder_check.py` lists both as machine rungs that beat the rung below at machine goods x1.75. This rule does not change that.
- With inputs at 1.25x base the order slips in two places: high-speed + advanced (break-even 0.151) falls below diesel + improved (0.168), and intermodal (0.104) below early container (0.112). The rule checks order at base input prices only.
- `building_airport`'s `ai_value` still has a `c:USA` term (audit P0-6, handled on its own branch).
