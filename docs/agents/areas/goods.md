# Goods and their consumers

## Rule P1-8: every good has a consumer in the era it is first produced

Approved in the economy audit of 3 Dec 2026. A good that some building can produce must have a recurring consumer (a PM input, a pop need, unit upkeep or ship materiel) in the same era. One-off ship construction goods do not count. Fix by giving the good a consumer that fits the history of that decade, or by gating production until a consumer exists. Eras 1 and 2 count together as the 1946 start, since the start tier effects grant most era-1 techs.

## Computers (branch econ/orphan-goods)

The 1946 history has 36 levels of `building_computer_manufactories` on `pm_mechanical_computers` (USA 33, GBR 3), about 3,300 computers a week at full staffing. Before this change the only consumer before the 1950s was the construction cost of tier-1 ship control mods. The 1940s machine is the punched-card tabulator and accounting machine, leased mostly to offices (insurers, banks, railways, utilities), so offices are the consumer:

| skyscraper rung (`pmg_base_skyscraper`) | era | computers per level |
|---|---|---|
| `pm_typewriters_paper` ("Typewriters & Tabulators") | start | 1 (new) |
| `pm_electric_word_processors` (`electronic_data_processing`) | 3 | 2 (new) |
| `pm_workplace_terminals` | 5 | 5 |
| `pm_digital_word_processors` | 6 | 10 |
| `pm_modern_workstations` | 7 | 20 |

Start industrial demand for computers is 0 before, about 2,470 after (2,391 history levels of the first rung), so start supply over demand is about 1.3 before ship construction. The input is under 3% of the rung's output value. Government administration was not used: a shortage of a government building's input cuts bureaucracy, and the Soviet and Chinese administrations alone hold 1,090 levels of `pm_filing_systems`, which would leave most of the world short. Banks were not used because the deposits branch is reworking `pmg_banking_services`.

## Uranium

Uranium mines stand in the 1946 history (USA, USSR, Belgian Congo; about 6 levels). The first consumers are the 1950s ones: the civil nuclear plant (`civil_nuclear_power`, era 3, 15-20 uranium per level on branch econ/civil-nuclear) and nuclear attack submarines (era 3). The real 1940s consumer is the weapons programmes, and nuclear weapons mechanics are on hold (Jack), so no 1940s consumer is added. The gap is one decade and the mining pulse only expands uranium mines when uranium is dear.

## Known gaps (scan of 3 Dec 2026)

Scan: every `goods_output_*_add` on a PM attached to a building, against PM inputs, `pop_needs`, unit upkeep, mobilization options and ship types and mods, each at the era of its unlocking technology.

- `rare_earth_elements`: mines buildable from the start (`industrial_revolution`), first consumer era 4 (`pm_planar_integrated_circuits`, catalysts). No 1946 mines; with no demand the price sits at the floor and nobody builds. Not fixed.
- `lithium`: same pattern, first consumer era 4 (`pm_anxiolytic_drugs`, a pharmaceutical PM). No 1946 mines. Not fixed.
- `gold` and `deposits`: `tradeable = no`, `fixed_price = yes`, no consumer by design (vanilla's gold pattern; deposits belong to the deposits branch).
- `pharmaceuticals`: deferred by Jack.
