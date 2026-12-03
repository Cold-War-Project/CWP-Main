# Economy area notes

Goods, buildings and production methods. The house rules for writing them are in `.claude/rules/economy.md`; the historical ranges a run is judged against are in `economy-benchmarks.md`; the 1946 building history is in `start-situation.md`.

## Add-on production methods carry their own workers (rule P1-2, 2026-12-03)

An add-on is any production method outside a building's first (base) group. An add-on that adds output value must employ its own workers, so that it makes nothing while the building is unstaffed and its output is paid for with wages like the base output.

- **Workers per level** = the add-on's value added / (1.5 x the value added per worker of the building's best base PM of the same era). Value added is output value minus input value at base prices. "Same era" is the latest base PM whose unlock techs are in the add-on's era or earlier; of several, the one with the highest value added per worker. The pop-type mix copies that base PM. Totals round to 50, at least 100.
- **Why 1.5x:** the add-on stays more productive per worker than the base it sits on, also after the era's automation rung cuts base jobs, so the AI (`most_productive` or `most_profitable`) keeps choosing it. It is the same margin as the break-even anchor of the automation rule.
- **Balance comments** on these PMs state the value added, the worker count and the base PM it was sized from.
- **Military add-ons** also follow vanilla's conversion pattern: they turn part of the base output or a civilian intermediate (airframes, engines, automobiles, steel) into the military good instead of adding output from nothing. Details and the 1946 sizing are in `military.md`.

Applied to: military aircraft and artillery (redesigned, see `military.md`); electronic components' advanced components (replaces the 500-engineer for 500-machinist swap); food packaging (aseptic, barcode); home appliances (electronic, smart); plastics process controls (closed-loop, semiconductor-guided) and additives (all three); pharmaceutical delivery (all four); electric arc furnaces (replaces the 100-for-100 swap); hotel transport (both).

Not changed, and why:

- **No value added at base prices** (the formula gives 0 workers): canned food, insulated packaging, basic home appliances, computerized polymer controls, solid-state battery propulsion. They make no output from nothing at base prices.
- **Land-use conversions on farms and ranches** (orchards, potatoes, wool): they remove base output and add another crop, as vanilla's secondary crops do. Their value gain comes from crop base prices, which P1-12 (crop value per arable level) owns.
- **Refinery process controls and hydrogen processing:** owned by the refinery-yield work (P1-3).
- **Railway rolling stock:** owned by the infrastructure-rungs work (P1-10).
- **Automation rungs that cut jobs and add output** (farm mechanization, logging, fishing and ranch packaging, urban public transport): owned by the automation rule (v2).
- **Subsistence buildings:** the engine gives them no wage employment.

Start effect (1946 history, full staffing): about 545,000 more jobs, 336,000 of them at the 746 steelworks levels running early arc furnaces.
