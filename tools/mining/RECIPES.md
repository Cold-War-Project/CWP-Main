# Mining rework: downstream recipes

The goods inputs and outputs of consumer (non-extraction) production methods that the mining rework changes: JUDGE 2.2 "Downstream PM changes", Rule 1 (material intensity) and Rule 2 (1946 start balance), REVIEW m10 (later demand), and Jack's two asks: no PM balance broken, and every non-fuel mined good feeds at least 7 consumer buildings (bauxite excepted).

- **Spec:** `tools/mining/recipes.json`, one entry per PM: building, file, and `"side:good": [from, to]` per level, with the reason.
- **Generator:** `python3 -I tools/mining/gen_recipes.py` patches the values in place and rewrites each changed PM's `# balance:` comment. It is re-runnable: a value already at `to` is skipped, a value that is neither `from` nor `to` stops the run (a rebase touched the line). `--check` only reports. It never touches `unlocking_technologies`, employment, extraction buildings or the oil and gas PMs.
- **Report:** `python3 -I tools/mining/recipes_report.py --md tools/mining/RECIPES.md` regenerates everything below the marker. "Before" is the working tree with every spec value set back to `from`, so the comparison isolates these changes.
- **Steelworks superseded.** Branch `econ/steel-recipe` replaced the whole steel recipe (64 steel per 1,000 jobs; the arc furnaces moved from the deleted add-on group `pmg_steelworks_electric_arc` into `pmg_base_steelworks` with an iron input; `pm_oxygen_concentrators_steelmaking` was merged into bottom-blown converters by `econ/p0-ladders`). Its steelworks entries were removed from `recipes.json`; the steelworks rows below are the mining rework's record, not the current recipe. See `docs/agents/areas/economy-ladders.md`.
- **ladder_check:** `python3 -I tools/mining/ladder_check.py --baseline <audit-fixes snapshot> --threshold 0.05` (the option takes a fraction: 0.05 is 5%).
- **Later passes:** an entry may carry `"pass": "<name>"` and change a value an earlier entry already set (its `from` is the earlier `to`). `gen_recipes.py` applies the entries in order. `recipes_report.py` reverts them newest first, so "before" is still the tree before every recipe change; `--pass <name>` reverts only that pass.

## Sizing rules used

1. **New inputs are small:** 1-5 per level.
2. **VA held within 5% at base prices.** Where an addition would move a PM's VA by more than 5%, an existing input of the same role was trimmed by the same value, or (cement) the output was raised. Examples:
   - galvanised panels replace part of the plain steel (autos, construction);
   - alloy steel replaces plain steel (small arms, shipyards, cordless tools);
   - hot-section superalloys replace part of the aluminium (aircraft);
   - printed traces replace copper wiring (electronic components);
   - brass cases split the case metal between copper and zinc (munitions);
   - gypsum is ground into the clinker, so cement output rises by the gypsum (+3 per level).
   Where Rule 1 removed input value (bauxite, glass lead, plastics rare earths), the value moved to the honest input:
   - aluminium: carbon-anode coal and electricity;
   - glass: soda ash, furnace fuel and electric melting;
   - plastics: chemicals and naphtha feedstock;
   - refinery hydrotreaters: hydrogen (natural gas) against the sulfur by-product.
3. **No new 1946 demand for a good with no 1946 supply.** Rare earths and lithium have none, so:
   - FCC rare earths sit on `pm_full_conversion_refining`, not on `pm_catalytic_conversion` (1,256 refinery levels at start);
   - colour-TV phosphors start at `pm_home_media_devices`, not on 1946 televisions.
4. **No new 1946 demand for copper** (ratio 0.94 must not fall). Copper goes only on post-1946 rungs:
   - motor industry from transverse engines;
   - railway on high-speed and maglev, not `pm_electric_rail` (100 levels at start);
   - munitions from polymer coatings;
   - construction on prefabrication;
   - shipyards from container ships.
5. **Ferroalloy 1946 demand sized to about 60-90 mechanized mine levels.** It falls on:
   - every steelworks level (early rung +1);
   - transonic military jets, battle and assault rifles, bulk carriers.
   Power tools get ferroalloys from the cordless (NiCd) rung, not from `pm_power_tools`: 815 start levels would have pushed demand to about 98 mine levels.

## Construction re-sized after the vanilla construction rescale

`econ/construction-vanilla` (merged before mining) moved the three construction PMs to vanilla 1.15.3 construction points and goods per point: inputs per level went from 2,100/4,080/5,000 to 3,600/5,390/7,880, and 1946 construction goods demand rose by about 46%. It also rewrote the AI comment, so the spec's text edit to that comment ("steel framing 1360" to "1353") was dropped. The recipe was re-based on the new values:

| PM | Before the rescale | Now | VA at base |
|---|---|---|---|
| `pm_brick_wood_construction` | lead 1, iron 25 -> 24 | lead 1, iron 43 -> 42 | 0.0% |
| `pm_steel_framed_construction` | lead 2, steel 40 -> 38 | lead 2, steel 53 -> 51 | +0.4% |
| `pm_prefabricated_construction` | copper 3, lead 2, steel 30 -> 26 | copper 5, lead 3, steel 47 -> 41 | -0.3% |

The two 1946 rungs keep their absolute lead (1 and 2), so the mined share of their inputs falls and 1946 lead demand stays at 8,347 (ratio 1.26, as before the merge) instead of rising with the goods volume. Prefabrication is a post-1946 rung (rule 4), so its copper and lead grow roughly with its goods (2.5% and 1.5% of input value, against 2.4% and 1.6% before).

Later construction changes (not regenerated into `recipes.json`): the tools pass (economy audit P1-9, 3 Dec) scaled these rows down to make room for tools, so `gen_recipes.py --check` already reported the construction rows as changed on CWP2 c953c7a76. `econ/construction-cost` (Jack, 7 Dec) then tripled every construction input and rounded them to the PM rounding rule: brick wood 250, iron 110, lead 3, tools 30; steel framing cement 75, glass 95, steel 130, electricity 35, lead 5, tools 60; prefabricated cement 195, steel 100, glass 115, aluminum 40, electricity 40, copper 10, lead 8, tools 105. The construction entries of `recipes.json` were re-based on these values by `tools/mining-regen` (next section).
## Re-based on later passes (branch tools/mining-regen, on econ/construction-cost 2b649b8c3)

Passes that landed after the mining rework edited these PMs directly, so `gen_recipes.py --check` stopped matching. `recipes.json` now takes every current file value as `to`, and every `from` is the old `from` times the same factor (the good's own ratio, or the PM's factor for a good the rework removed). No game file changed. The generated section below is still the recipes pass's record at the pre-labour-density scale; regenerate it with `recipes_report.py --md` to see today's numbers.

| Pass | PMs | Factor on goods |
|---|---|---|
| Labour density (`tools/labour_density/factors.tsv`, goods x f) | aluminium 2.5, chemicals 2.5, oil refineries 5.18 (after the refinery yield rule), plastics 0.81, cement 1.07, automobiles and shipyards 0.55 (shared `pm_electric_propulsion` too), munitions 1.47, motor industry 0.72, electronic components 1.68, food 2.0, consumer electronics 0.4, aircraft 1.42, tanks 0.5, tools 2.25, small arms 1.15, synthetics 5.25, solar 1.9, pharmaceuticals 0.53, computers 0.46 | as listed |
| Construction tools (5d2af3040: tools 10/20/35 a level, other inputs scaled down, rounded to 0.1) | the three construction PMs | lead 1/2/3 -> 0.9/1.7/2.5, prefab copper 5 -> 4.1, iron 42 -> 37.3, steel 51 -> 43.4 and 41 -> 33.7 |
| PM rounding (`econ/pm-rounding` 0fb72d30b, `tools/round_pm.py`, docs/agents/areas/pm-number-rounding.md: whole numbers below 10 with a 0.1 grid under 1, 5s to 1,000) | nearly every entry | each value moved to the grid, so the per-good factor is no longer uniform within a PM (e.g. Hoopes bauxite 37.5 -> 40, sulfur 12.5 -> 15, coal 12.5 -> 10; glass sulfur 12 -> 10; lithium 0.53 -> 0.6); `from` follows each good's own ratio |
| Construction cost (`econ/construction-cost` cd442e360: goods per point 3x vanilla, rounded) | the three construction PMs | lead 0.9/1.7/2.5 -> 3/5/8, prefab copper 4.1 -> 10, iron 37.3 -> 110, steel 43.4 -> 130 and 33.7 -> 100 |

Only the railway entries (high-speed rail, maglev) and float glass needed no change. `gen_recipes.py` now rewrites a `# balance:` comment only on a PM it actually changes, because these passes own the comments of PMs already at `to`.

### Overridden by later passes (not re-added)

- **Bauxite Rule 1 on the Hoopes rung.** PM rounding moved `pm_hoopes_process` bauxite 37.5 -> 40 a level (output 100), so bauxite per unit now rises from Hall-Heroult (25/65 = 0.385) to Hoopes (0.400) before falling again (0.360, 0.351). Kept as rounded; restoring the fall needs a rounding-rule call, not a silent edit.
- **1946 lead after the construction cost pass.** Construction lead 3/5/8 (from 0.9/1.7/2.5) takes the static 1946 lead ratio from 1.41 without the recipes to 0.96 with them (`recipes_report.py`), against 1.26 when the recipes were sized. Rule 3 kept the 1946 rungs' lead small; the construction cost pass scaled it with the goods. Left for the economy owner.
- **Military jet ferroalloys** (`pm_transonic_jet_aircraft`, `pm_supersonic_jet_aircraft`, `pm_fly_by_wire_jet_aircraft`, `pm_stealth_capable_jets`: ferroalloys +2, aluminium 10 -> 8). `econ/military-conversion` (5e278837c, P1-2) turned these PMs into vanilla-style conversion add-ons: they take commercial aircraft (which carry the civil-jet ferroalloys) plus engines and electronics, and no longer have aluminium or ferroalloy inputs. Their four entries were dropped from `recipes.json`. Aircraft manufactories still count as a ferroalloy consumer through the civil jets, so the consumer floor is unaffected; the transonic rung's share of the 1946 ferroalloy demand in sizing rule 5 is gone (the start balance resized the ferroalloy mines anyway, see `START.md`).

## Transport aluminium pass (branch fix/mining-balance-2, DIAG2 Q1)

In the December observer runs, cars, engines and civil aircraft took 68-69% of world aluminium in 1990, against about 25% in real end use. As a result, aluminium output reached 48-56x its 1950 level, against about 13x in history (diagnosis: `~/forge/notes/mining-rework/outcomes/DIAG2.md`, tables T1-T5). This pass cuts aluminium in those recipes and keeps each PM's VA at base prices within 5%:

- **Cars:** the removed value is split between steel and engines (review follow-up: steel alone made car steel about 14% of output value, against about 5-6% in real cars). Steel per car is now non-increasing along the ladder.
- **Engines (motor industry):** the removed value goes to steel.
- **Civil aircraft:** the removed value goes to engines.

The entries carry `"pass": "mining-balance-2"` in `recipes.json` and chain onto the earlier entries of the same PMs. `gen_recipes.py` accepts a value that a later entry of the same PM and good wrote. `recipes_report.py --pass mining-balance-2` reverts only these entries, so its tables isolate this pass.

DIAG2 sized the cuts at the pre-labour-density scale (cars x0.55, engines x0.72). The targets below are the same ratios on today's values, on the PM rounding grid.

| PM | Aluminium | Moved to | VA at base | Aluminium per unit |
|---|---|---|---|---|
| `pm_muscle_cars` | 15 -> 3 (DIAG2 25 -> 6) | steel 9 -> 10, engines 20 -> 30 | 3,540 -> 3,490 (-1.4%) | 0.250 -> 0.050 |
| `pm_compact_cars` | 25 -> 4 (DIAG2 40 -> 8) | steel 6 -> 15, engines 40 -> 50 | 4,965 -> 4,965 (0%) | 0.278 -> 0.044 |
| `pm_modern_sedans` | 20 -> 4 | steel 9 -> 15, engines 45 -> 55 | 5,165 -> 5,065 (-1.9%) | 0.200 -> 0.040 |
| `pm_autonomous_vehicles` | 25 -> 4 | steel 10 -> 15, engines 35 -> 50 | 6,380 -> 6,280 (-1.6%) | 0.208 -> 0.033 |
| `pm_transverse_engines_motors` | 7 -> 4 (DIAG2 10 -> 5) | steel 8 -> 10 | 2,860 -> 2,910 (+1.7%) | 0.108 -> 0.062 |
| `pm_variable_valve_engines` | 8 -> 4 | steel 10 -> 15 | 3,910 -> 3,860 (-1.3%) | 0.089 -> 0.044 |
| `pm_passenger_jets` | 20 -> 10 | engines 8 -> 15 | 3,140 -> 3,220 (+2.5%) | 0.667 -> 0.333 |
| `pm_supersonic_jets` | 25 -> 15 | engines 15 -> 25 | 4,620 -> 4,520 (-2.2%) | 0.556 -> 0.333 |
| `pm_wide_body_passenger_jets` | 55 -> 20 | engines 15 -> 45 | 8,670 -> 8,620 (-0.6%) | 0.786 -> 0.286 |

Notes on the table:

- **Rule 1 holds for aluminium.** Aluminium per unit is now non-increasing along all three ladders: cars 0.067 / 0.050 / 0.044 / 0.040 / 0.033, engines 0.089 / 0.062 / 0.044, aircraft 1.333 / 0.333 / 0.333 / 0.286. That is why the cut also covers modern sedans, autonomous vehicles and variable-valve engines; left as they were, they would jump back to 0.20 and 0.09. Wide-body jets go to 20, not 25, because 25/70 would rise over supersonic's 15/45.
- **Car metal.** Steel per car is 0.20 (post-war vehicles), then 0.167 / 0.167 / 0.150 / 0.125, so it no longer rises from post-war to muscle cars (it fell 0.20 -> 0.15 before this pass; 12 would have kept it flat, but it is off the rounding grid). Steel is 6-8% of a car's output value from muscle cars on (real ≈5-6%), and aluminium:steel by value is 0.27-0.30 (real ≈0.1-0.25, DIAG2 T4; it had been 1.7-4.2).
- **Aircraft.** Aluminium is now 7-8% of a jet's output value, down from 14-20% (DIAG2's target was about 9%).
- **Electronics stay flat.** Electronics stay at 8 on every jet rung. Adding them would turn supersonic and wide-body jets into machine-bundle rungs that beat the rung below at machine goods x1.75 (ladder_check's automation rule). With engines alone, no rung's result under that rule changes.
- **`pm_pre_war_aircraft` is left at 20.** It is the 1946 rung, and its roughly 215 start levels make up 2,150 of the 4,554 aluminium of 1946 industrial demand. Halving it would take the static 1946 aluminium ratio from 1.43 to 2.70. Moving its value to electronics would take electronics from 1.31 to 1.04.
- **Other aluminium uses are untouched:** post-war vehicles, high-compression engines, construction, packaging, tools, telecom, missiles and rail.

**1946 start (static, industrial demand at full staffing).** The pass changes no 1946 demand:

| Good | 1946 ratio |
|---|---|
| aluminium | 1.43 (supply 6,500, demand 4,554) |
| bauxite | 1.85 |
| steel | 1.32 |
| engines | 1.05 |
| electronics | 1.31 |

The static projections at 1946 levels change as follows:

| Good | One rung up ("1970") | Two rungs up ("2000") |
|---|---|---|
| aluminium | 30,740 -> 28,439 (-7%) | 61,838 -> 44,555 (-28%) |
| steel | +0.1% | +4.8% |
| engines | +2.0% | +7.3% |

**Projected on the 1990 observer saves.** Each run's 1990 PM levels in cars, motors and aircraft are weighted so that every building's aluminium matches its DIAG2 T1 share.

| | Run a | Run b |
|---|---|---|
| Aluminium bought | 683k -> 392k (-43%) | 714k -> 466k (-35%) |
| Aluminium output vs 1950 | 56x -> ≈32x | 48x -> ≈31x |
| Steel bought | +12% (898k -> 1,009k) | +6% (1,028k -> 1,090k) |
| Engines | +12.5% | +14.5% |
| Electronics | 0 | 0 |

- **Bauxite and the refinery's industrial minerals** fall in step with aluminium, since bauxite only follows aluminium (DIAG2 T3).
- **What is left of the excess is volume.** Cars grow 12-20x by 1990, against ≈4.6x in history. That belongs to the economy owner (DIAG2 Q1) and is not trimmed here.

**Watch: steel and engines.** Putting all the car value into steel (the first version of this pass) added 16-25% to 1990 steel demand, in runs where world steel already grows 5.0-5.5x against ≈4.1x in history. With half of it in engines, the direct steel rise is 6-12%. Engine demand rises 12-15% instead. Engines were in surplus in 1990: output was 1.26M against 1.16M bought in run a, and 1.30M against 1.05M in run b. Engines carry some steel themselves, so part of the steel comes back one step up. Check the steel and engine prices in the next shared run.

## Deviations from JUDGE 2.2, and why

| JUDGE | Built | Why |
|---|---|---|
| bauxite 15/22/28 | 15/18/26 | 22/50 and 28/75 raise bauxite per unit over 15/40 (Rule 1); 18 and 26 keep it falling (0.375, 0.360, 0.347). |
| steel iron 12/17/21/25 | 12/18/21/24 | Non-increasing from BOF on, every rung within 0.36-0.40. The 1946 rung keeps iron 10 (0.357) so 1946 iron demand does not rise. Its step to BOF's 0.400 stays inside the band, and total iron plus coal per unit falls (0.68 to 0.57). |
| chemicals fertiliser sulfur +5 | +2/+3/+3, post-1946 rungs only | +5 on the two 1946 rungs (1,257 levels) would add 6,285 sulfur demand and drop the 1946 ratio to 0.76. The sizes keep VA and sulfur per unit at or below the 1946 rung's 0.156. |
| plastics REE 3/2/2/2 | 2/2/2/2 | `designer_polymers` 3/175 would raise REE per unit over 2/150. |
| autos EV: lithium 6, ferroalloys 3, REE 3, copper +5 | lithium 4, ferroalloys 1, REE 1, copper 2, electronics 5 -> 2 | `pm_electric_propulsion` is shared with `building_shipyard`. The JUDGE sizes would make it dearer than oil propulsion and cut the best shipyard combination by 19%. As built it costs 790 against 800 (gas) and 1,000 (oil). |
| aircraft jet engines ferroalloys 3 | civil 2/3/3, military 2 | 3 on `pm_passenger_jets` cut its VA 7%; per unit stays flat (0.10) across civil jets. |
| tools: power-tool era and later | cordless (NiCd) rung, plus lithium 1 on the li-ion rung | 1946 ferroalloy sizing, see above. |
| electric vehicles PMs (`electric_vehicles`, e9) | `pm_electric_propulsion` (tech `lithium_ion_batteries`) | No `electric_vehicles` tech or PM exists on CWP2. |
| refinery `pm_catalytic_conversion` REE +1 | on `pm_full_conversion_refining` | 1946 has no REE supply. |
| advanced solar storage lithium 6 | 5 | 6/165 would raise lithium per unit over 4/115. |
| lithium consumers: CE, autos, solar, glass | + tools (li-ion rung), computers (workstations: laptop cells), pharmaceuticals (`pm_anxiolytic_drugs`: lithium carbonate), shipyards (shared EV PM) | The brief's list gives 4 buildings, below the floor of 7. |

## Rule 1 exceptions (see the Rule 1 table below)

| Ladder | What rises | Why it stays |
|---|---|---|
| steelworks, ferroalloys | 1/2/2/3/4 per 28-65 steel | JUDGE's alloy ladder: the share of alloy and stainless steel rises with the process. |
| steelworks, iron | 0.357 (1946 rung) to 0.400 (BOF) | Inside JUDGE's 0.36-0.40 band, then falls. Explained above. |
| chemicals, sulfur | 0.123 to 0.144 (advanced to integrated) | Already rose on CWP2 (0.077 to 0.111). Every rung stays at or below the 1946 rung's 0.156. |
| electronic components, copper | 0.075 (PCB) to 0.13 | Already rose on CWP2 (0.125 to 0.154), and each rung now carries 2 less copper. |

## ladder_check flags (threshold 5%) and justification

`ladder_check.py --baseline audit-fixes-03fb4e5f2.json --threshold 0.05` flags four non-mining buildings. The default, best and top combinations of every changed building stay within 5%, except where they use the shared electric propulsion PM. The flags:

| Building | Flagged combination | Why it is acceptable |
|---|---|---|
| automobile_manufactories | `pm_post_war_vehicles + pm_electric_propulsion + advanced automation`: 744 -> 492 | The only listed exception, `pm_electric_propulsion` (battery materials, see above). Without it no combination with \|VA\| >= 1,000 moves more than 3.3%. |
| shipyard | `pm_general_cargo_ships + pm_electric_propulsion + computer-aided design`: 80 -> -138. Best combination (panamax + electric) 4,100 -> 3,880 (-5.4%) | Same shared PM. Without it the largest change is -1.9%. |
| chemical_plants | `pm_bulk_petrochemical_production + autonomous automation`: 238 -> 212 | Near-zero base: the PM alone moves -2.9% (+20 per level input value: fertiliser sulfur +2, iron -2). |
| steelworks | `pm_oxygen_concentrators_steelmaking + early EAF + automated furnace control`: 55 -> 77 | Near-zero base: the PM alone moves +2.5% (+20 VA after the coal trim that fixes coal per unit). |

The full per-combination table is below ("VA per level over every PM combination").

## Watch items for the integration owner

- **Sulfur after 1946.** Projected demand at 1946 building levels rises by about 11,500 (1970) and 15,300 (2000), mostly glass soda ash, fertiliser and aluminium fluorspar. The refinery Claus by-product supplies roughly 5,300 and 7,300 when hydrogen processing is on (sulfur 3/4/5 a level since the refinery yield rule P1-3, docs/agents/areas/oil.md; it was 4/5/6 and about 7,000 and 9,200; scaled by hand, not re-projected). Sulfur mines are capped, so the mine ladder and the brownfield pulse must cover the rest.
- **Base metals (lead) after 1946.** With glass lead gone, projected demand is flat at about 9,700-9,900. CWP2 projected 21,000-28,000, about twice the 1946 supply. Supply growth from the new mine ladder may now outrun it.
- **Bauxite after 1946.** The Rule 1 cut plus recycling leaves little later demand at fixed levels. Bauxite has only one consumer (exempt from the floor), so new aluminium refineries must carry it.
- **Natural gas.** Refinery hydrogen processing takes gas 2/4/6 a level (hydrotreating, hydrocracking, deep hydroconversion) as hydrogen feed, set by the refinery yield rule P1-3 (docs/agents/areas/oil.md); the recipes pass had set 8/15/21.
- **Refinery rows below** were re-spliced from a `recipes_report.py` run after P1-3 (the rest of the generated section is from the recipes pass, with the vanilla column). Their "before" side is the P1-3 recipe with the recipes-pass goods reverted, not a state that ever existed; the >5% flags there are the P1-3 change. Glass and steel take no new gas.
- **Coal.** Float glass (coal 5 -> 15 for furnace fuel) and aluminium carbon anodes add later coal demand: about +8,000 at 1970 in the projection, against 108,000 in 1946. Steel coal per unit now falls along the ladder.

<!-- everything below is generated by tools/mining/recipes_report.py --md -->

## Consumer buildings per mined good

Non-extraction buildings with at least one PM that takes the good as a positive input. Floor: 7 (bauxite excepted).

| Good | vanilla 1.15.3 | origin/CWP2 (f2afb2733) | before recipes | now | Floor |
|---|---|---|---|---|---|
| iron | 11 | 9 | 9 | 9 | ok |
| copper | 15 | 8 | 8 | 14 | ok |
| lead | 2 | 7 | 7 | 10 | ok |
| sulfur | 4 | 4 | 4 | 8 | ok |
| ferroalloys | 0 | 0 | 0 | 10 | ok |
| rare_earth_elements | 0 | 9 | 9 | 12 | ok |
| lithium | 0 | 0 | 0 | 8 | ok |
| bauxite | 0 | 1 | 1 | 1 | n/a |

- **iron** (9): chemical_plants, construction_sector, food_industry, glassworks, livestock_ranch, naval_fortification, railway, steelworks, tool_manufactories
- **copper** (14): aluminum_refinery, automobile_manufactories, combustion_plant, construction_sector, electronic_components_manufactories, hydroelectric_power_plant, motor_industry, munitions_plants, nuclear_power_plant, railway, shipyard, solar_farm, telecommunications, wind_farm; added automobile_manufactories, construction_sector, motor_industry, munitions_plants, railway, shipyard
- **lead** (10): automobile_manufactories, construction_sector, electronic_components_manufactories, food_industry, glassworks, hydroelectric_power_plant, munitions_plants, solar_farm, synthetics_plant, wind_farm; added automobile_manufactories, construction_sector, electronic_components_manufactories, food_industry; removed aluminum_refinery
- **sulfur** (8): aluminum_refinery, cement_plants, chemical_plants, explosives_industry, glassworks, paper_manufactories, pharmaceutical_industry, steelworks; added aluminum_refinery, cement_plants, glassworks, steelworks
- **ferroalloys** (10): aircraft_manufactories, automobile_manufactories, chemical_plants, consumer_electronics_manufactories, oil_refineries, shipyard, small_arms_manufactories, steelworks, tank_factory, tool_manufactories; added aircraft_manufactories, automobile_manufactories, chemical_plants, consumer_electronics_manufactories, oil_refineries, shipyard, small_arms_manufactories, steelworks, tank_factory, tool_manufactories
- **rare_earth_elements** (12): automobile_manufactories, chemical_plants, consumer_electronics_manufactories, electronic_components_manufactories, hydroelectric_power_plant, oil_refineries, plastic_refineries, semiconductor_fabs, shipyard, solar_farm, tank_factory, wind_farm; added automobile_manufactories, consumer_electronics_manufactories, shipyard
- **lithium** (8): automobile_manufactories, computer_manufactories, consumer_electronics_manufactories, glassworks, pharmaceutical_industry, shipyard, solar_farm, tool_manufactories; added automobile_manufactories, computer_manufactories, consumer_electronics_manufactories, glassworks, pharmaceutical_industry, shipyard, solar_farm, tool_manufactories
- **bauxite** (1): aluminum_refinery

## VA per level of each changed PM (base prices, PM alone)

| Building | PM | Inputs before -> after | Outputs before -> after | VA before -> after | Change |
|---|---|---|---|---|---|
| steelworks | pm_early_steelmaking | 700 -> 720 | 1,400 -> 1,400 | 700 -> 680 | -2.9% |
| steelworks | pm_basic_oxygen_steelmaking | 900 -> 900 | 1,500 -> 1,500 | 600 -> 600 | +0.0% |
| steelworks | pm_oxygen_concentrators_steelmaking | 1,450 -> 1,430 | 2,250 -> 2,250 | 800 -> 820 | +2.5% |
| steelworks | pm_bottom_blown_converters | 1,800 -> 1,780 | 2,750 -> 2,750 | 950 -> 970 | +2.1% |
| steelworks | pm_vacuum_arc_remelting | 1,900 -> 1,890 | 3,250 -> 3,250 | 1,350 -> 1,360 | +0.7% |
| steelworks | pm_advanced_electric_arc_furnaces | 2,080 -> 2,100 | 5,000 -> 5,000 | 2,920 -> 2,900 | -0.7% |
| aluminum_refinery | pm_hoopes_process | 1,350 -> 1,350 | 2,000 -> 2,000 | 650 -> 650 | +0.0% |
| aluminum_refinery | pm_prebaked_carbon_anodes | 1,750 -> 1,740 | 2,500 -> 2,500 | 750 -> 760 | +1.3% |
| aluminum_refinery | pm_high_amperage_cells | 2,450 -> 2,450 | 3,750 -> 3,750 | 1,300 -> 1,300 | +0.0% |
| glassworks | pm_float_glass_process | 1,050 -> 1,050 | 3,400 -> 3,400 | 2,350 -> 2,350 | +0.0% |
| glassworks | pm_bottom_blown_converters_glass | 1,550 -> 1,550 | 4,600 -> 4,600 | 3,050 -> 3,050 | +0.0% |
| glassworks | pm_oxygen_concentrators_glass | 2,350 -> 2,350 | 6,400 -> 6,400 | 4,050 -> 4,050 | +0.0% |
| glassworks | pm_composite_glass | 3,650 -> 3,660 | 8,000 -> 8,000 | 4,350 -> 4,340 | -0.2% |
| plastic_refineries | pm_ziegler_natta_catalysts | 2,950 -> 2,960 | 5,250 -> 5,250 | 2,300 -> 2,290 | -0.4% |
| plastic_refineries | pm_engineering_plastics | 4,700 -> 4,680 | 7,500 -> 7,500 | 2,800 -> 2,820 | +0.7% |
| plastic_refineries | pm_designer_polymers | 5,700 -> 5,690 | 8,750 -> 8,750 | 3,050 -> 3,060 | +0.3% |
| plastic_refineries | pm_specialty_polymer_compounds | 1,450 -> 1,460 | 1,750 -> 1,750 | 300 -> 290 | -3.3% |
| oil_refineries | pm_full_conversion_refining | 1,990 -> 2,030 | 2,500 -> 2,500 | 510 -> 470 | -7.8% **>5%** |
| oil_refineries | pm_hydrotreating_units | 590 -> 405 | 350 -> 500 | -240 -> 95 | +139.6% **>5%** |
| oil_refineries | pm_integrated_hydrocracking | 890 -> 700 | 700 -> 900 | -190 -> 200 | +205.3% **>5%** |
| oil_refineries | pm_deep_hydroconversion | 1,360 -> 1,050 | 1,050 -> 1,300 | -310 -> 250 | +180.6% **>5%** |
| chemical_plants | pm_bulk_petrochemical_production | 800 -> 820 | 1,500 -> 1,500 | 700 -> 680 | -2.9% |
| chemical_plants | pm_advanced_catalytic_synthesis | 1,000 -> 1,000 | 1,950 -> 1,950 | 950 -> 950 | +0.0% |
| chemical_plants | pm_integrated_specialty_production | 1,450 -> 1,450 | 2,700 -> 2,700 | 1,250 -> 1,250 | +0.0% |
| cement_plants | pm_wet_process_kilns | 650 -> 750 | 1,800 -> 1,890 | 1,150 -> 1,140 | -0.9% |
| cement_plants | pm_rotary_cement_kilns | 950 -> 1,050 | 3,000 -> 3,090 | 2,050 -> 2,040 | -0.5% |
| cement_plants | pm_dry_process_kilns | 1,480 -> 1,580 | 3,300 -> 3,390 | 1,820 -> 1,810 | -0.5% |
| cement_plants | pm_precalciner_cement_kilns | 1,900 -> 2,000 | 4,800 -> 4,890 | 2,900 -> 2,890 | -0.3% |
| automobile_manufactories | pm_pre_war_automobiles | 2,700 -> 2,730 | 6,000 -> 6,000 | 3,300 -> 3,270 | -0.9% |
| automobile_manufactories | pm_post_war_vehicles | 3,650 -> 3,670 | 8,500 -> 8,500 | 4,850 -> 4,830 | -0.4% |
| automobile_manufactories | pm_muscle_cars | 4,950 -> 4,970 | 11,500 -> 11,500 | 6,550 -> 6,530 | -0.3% |
| automobile_manufactories | pm_compact_cars | 6,950 -> 6,970 | 16,000 -> 16,000 | 9,050 -> 9,030 | -0.2% |
| automobile_manufactories | pm_modern_sedans | 9,550 -> 9,570 | 19,000 -> 19,000 | 9,450 -> 9,430 | -0.2% |
| automobile_manufactories | pm_electric_propulsion | 600 -> 790 | 0 -> 0 | -600 -> -790 | -31.7% **>5%** |
| munitions_plants | pm_polymer_coatings | 2,050 -> 2,050 | 3,250 -> 3,250 | 1,200 -> 1,200 | +0.0% |
| munitions_plants | pm_depleted_uranium_projectiles | 2,500 -> 2,500 | 10,000 -> 10,000 | 7,500 -> 7,500 | +0.0% |
| construction_sector | pm_brick_wood_construction | 3,600 -> 3,600 | 0 -> 0 | -3,600 -> -3,600 | +0.0% |
| construction_sector | pm_steel_framed_construction | 5,390 -> 5,370 | 0 -> 0 | -5,390 -> -5,370 | +0.4% |
| construction_sector | pm_prefabricated_construction | 7,880 -> 7,900 | 0 -> 0 | -7,880 -> -7,900 | -0.3% |
| motor_industry | pm_transverse_engines_motors | 1,350 -> 1,430 | 5,400 -> 5,400 | 4,050 -> 3,970 | -2.0% |
| motor_industry | pm_variable_valve_engines | 2,000 -> 2,080 | 7,500 -> 7,500 | 5,500 -> 5,420 | -1.5% |
| railway | pm_high_speed_rail | 1,350 -> 1,390 | 2,850 -> 2,850 | 1,500 -> 1,460 | -2.7% |
| railway | pm_maglev_trains | 1,950 -> 1,990 | 4,350 -> 4,350 | 2,400 -> 2,360 | -1.7% |
| shipyard | pm_bulk_carriers | 3,150 -> 3,150 | 7,200 -> 7,200 | 4,050 -> 4,050 | +0.0% |
| shipyard | pm_container_ships | 4,700 -> 4,730 | 9,300 -> 9,300 | 4,600 -> 4,570 | -0.7% |
| shipyard | pm_panamax | 7,300 -> 7,330 | 12,000 -> 12,000 | 4,700 -> 4,670 | -0.6% |
| electronic_components_manufactories | pm_printed_circuit_boards | 600 -> 600 | 2,400 -> 2,400 | 1,800 -> 1,800 | +0.0% |
| electronic_components_manufactories | pm_solid_state_components | 1,550 -> 1,550 | 3,900 -> 3,900 | 2,350 -> 2,350 | +0.0% |
| electronic_components_manufactories | pm_integrated_electronic_modules | 2,750 -> 2,750 | 6,000 -> 6,000 | 3,250 -> 3,250 | +0.0% |
| electronic_components_manufactories | pm_high_density_electronic_assemblies | 4,350 -> 4,350 | 8,700 -> 8,700 | 4,350 -> 4,350 | +0.0% |
| food_industry | pm_canned_food | 330 -> 330 | 150 -> 150 | -180 -> -180 | +0.0% |
| consumer_electronics_manufactories | pm_home_media_devices | 2,450 -> 2,490 | 9,750 -> 9,750 | 7,300 -> 7,260 | -0.5% |
| consumer_electronics_manufactories | pm_video_games | 4,750 -> 4,790 | 13,875 -> 13,875 | 9,125 -> 9,085 | -0.4% |
| consumer_electronics_manufactories | pm_smartphones | 7,900 -> 8,090 | 19,500 -> 19,500 | 11,600 -> 11,410 | -1.6% |
| aircraft_manufactories | pm_passenger_jets | 1,850 -> 1,850 | 4,000 -> 4,000 | 2,150 -> 2,150 | +0.0% |
| aircraft_manufactories | pm_supersonic_jets | 2,900 -> 2,900 | 6,000 -> 6,000 | 3,100 -> 3,100 | +0.0% |
| aircraft_manufactories | pm_wide_body_passenger_jets | 3,900 -> 3,900 | 10,000 -> 10,000 | 6,100 -> 6,100 | +0.0% |
| aircraft_manufactories | pm_transonic_jet_aircraft | 1,350 -> 1,350 | 4,500 -> 4,500 | 3,150 -> 3,150 | +0.0% |
| aircraft_manufactories | pm_supersonic_jet_aircraft | 2,100 -> 2,100 | 6,300 -> 6,300 | 4,200 -> 4,200 | +0.0% |
| aircraft_manufactories | pm_fly_by_wire_jet_aircraft | 1,950 -> 1,950 | 9,900 -> 9,900 | 7,950 -> 7,950 | +0.0% |
| aircraft_manufactories | pm_stealth_capable_jets | 3,070 -> 3,070 | 15,300 -> 15,300 | 12,230 -> 12,230 | +0.0% |
| tank_factory | pm_3rd_gen_mbt | 5,800 -> 5,900 | 24,000 -> 24,000 | 18,200 -> 18,100 | -0.5% |
| tank_factory | pm_advanced_3rd_gen_mbt | 6,600 -> 6,700 | 36,000 -> 36,000 | 29,400 -> 29,300 | -0.3% |
| tool_manufactories | pm_cordless_power_tools | 900 -> 900 | 1,600 -> 1,600 | 700 -> 700 | +0.0% |
| tool_manufactories | pm_miniaturized_power_tools | 950 -> 950 | 1,800 -> 1,800 | 850 -> 850 | +0.0% |
| small_arms_manufactories | pm_battle_rifles | 800 -> 800 | 2,400 -> 2,400 | 1,600 -> 1,600 | +0.0% |
| small_arms_manufactories | pm_assault_rifles | 1,450 -> 1,450 | 4,800 -> 4,800 | 3,350 -> 3,350 | +0.0% |
| small_arms_manufactories | pm_carbine_assault_rifles | 1,900 -> 1,900 | 7,200 -> 7,200 | 5,300 -> 5,300 | +0.0% |
| synthetics_plant | pm_polyester | 600 -> 580 | 1,000 -> 1,000 | 400 -> 420 | +5.0% |
| solar_farm | pm_solar_battery_storage | 1,900 -> 1,900 | 3,450 -> 3,450 | 1,550 -> 1,550 | +0.0% |
| solar_farm | pm_advanced_solar_storage | 3,000 -> 2,930 | 4,950 -> 4,950 | 1,950 -> 2,020 | +3.6% |
| pharmaceutical_industry | pm_anxiolytic_drugs | 4,950 -> 5,000 | 10,500 -> 10,500 | 5,550 -> 5,500 | -0.9% |
| computer_manufactories | pm_high_performance_workstations | 10,450 -> 10,500 | 36,000 -> 36,000 | 25,550 -> 25,500 | -0.2% |

## VA per level over every PM combination of the changed buildings

ladder_check flags a building when any combination moves more than 5%; combinations whose VA is near zero or negative (heavy automation on a low rung) turn a small absolute change into a large percentage. This table gives the largest absolute change and the largest percentage change among combinations with |VA| >= 1000 before (both without the exception PMs below).

Exceptions (combinations containing these PMs are counted in the last column only):

- `pm_electric_propulsion`: Battery-electric propulsion gains real battery and motor materials (lithium, cobalt/nickel, magnets, copper). Shared by automobiles and shipyards. At base prices it costs 790 per level against 800 for natural-gas and 1,000 for oil propulsion, so it stays the cheapest propulsion; combinations that use it lose 190 x throughput of VA.

| Building | Combos | Largest absolute change | Largest % change, |VA| >= 1000, no exception PM | Combos > 5% (|VA| >= 1000): without / with exception PMs |
|---|---|---|---|---|
| aircraft_manufactories | 120 | 0 () | +0.0% () | 0 / 0 |
| aluminum_refinery | 80 | 12 (pm_prebaked_carbon_anodes + pm_no_aluminum_recycling + pm_computerized_furnace_management_for_aluminum_refinery) | +0.0% () | 0 / 0 |
| automobile_manufactories | 75 | -36 (pm_pre_war_automobiles + pm_refined_oil_propulsion + pm_advanced_process_control_for_automobile_manufactories) | -3.3% (pm_pre_war_automobiles + pm_hybrid_propulsion + pm_distributed_control_systems_for_automobile_manufactories) | 0 / 9 |
| cement_plants | 20 | -12 (pm_wet_process_kilns + pm_advanced_process_control_for_cement_plants) | -0.9% (pm_wet_process_kilns + pm_no_automation) | 0 / 0 |
| chemical_plants | 30 | -25 (pm_bulk_petrochemical_production + pm_autonomous_robotic_automation_for_chemical_plants) | +0.0% () | 0 / 0 |
| computer_manufactories | 36 | -62 (pm_high_performance_workstations + pm_autonomous_robotic_automation) | -0.2% (pm_high_performance_workstations + pm_autonomous_robotic_automation) | 0 / 0 |
| construction_sector | 3 | 20 (pm_steel_framed_construction) | +0.4% (pm_steel_framed_construction) | 0 / 0 |
| consumer_electronics_manufactories | 20 | -228 (pm_smartphones + pm_advanced_process_control_for_consumer_electronics_manufactories) | -2.1% (pm_smartphones + pm_advanced_process_control_for_consumer_electronics_manufactories) | 0 / 0 |
| electronic_components_manufactories | 120 | 0 () | +0.0% () | 0 / 0 |
| food_industry | 100 | 0 () | +0.0% () | 0 / 0 |
| glassworks | 30 | -12 (pm_composite_glass + pm_autonomous_robotic_automation_for_glassworks) | -0.5% (pm_composite_glass + pm_autonomous_robotic_automation_for_glassworks) | 0 / 0 |
| motor_industry | 80 | -96 (pm_transverse_engines_motors + pm_no_electronics_motors + pm_advanced_process_control_for_motor_industry) | -4.3% (pm_transverse_engines_motors + pm_no_electronics_motors + pm_advanced_process_control_for_motor_industry) | 0 / 0 |
| munitions_plants | 144 | 0 () | +0.0% () | 0 / 0 |
| oil_refineries | 320 | 756 (pm_thermal_distillates + pm_no_refinery_process_controls + pm_deep_hydroconversion + pm_advanced_process_control_for_oil_refineries) | +0.0% () | 0 / 0 |
| pharmaceutical_industry | 100 | -60 (pm_anxiolytic_drugs + pm_no_drug_delivery_systems + pm_advanced_process_control) | -1.6% (pm_anxiolytic_drugs + pm_no_drug_delivery_systems + pm_advanced_process_control) | 0 / 0 |
| plastic_refineries | 64 | -20 (pm_ziegler_natta_catalysts + pm_no_polymer_process_controls + pm_specialty_polymer_compounds) | -0.8% (pm_ziegler_natta_catalysts + pm_no_polymer_process_controls + pm_specialty_polymer_compounds) | 0 / 0 |
| railway | 20 | -40 (pm_high_speed_rail + pm_basic_rolling_stock) | -2.4% (pm_high_speed_rail + pm_basic_rolling_stock) | 0 / 0 |
| shipyard | 48 | -34 (pm_container_ships + pm_refined_oil_propulsion + pm_computer_aided_ship_design) | -1.9% (pm_container_ships + pm_refined_oil_propulsion + pm_computer_aided_ship_design) | 0 / 14 |
| small_arms_manufactories | 120 | 0 () | +0.0% () | 0 / 0 |
| solar_farm | 3 | 70 (pm_advanced_solar_storage) | +3.6% (pm_advanced_solar_storage) | 0 / 0 |
| steelworks | 60 | -46 (pm_early_steelmaking + pm_advanced_electric_arc_furnaces + pm_computerized_furnace_management) | -2.5% (pm_early_steelmaking + pm_advanced_electric_arc_furnaces + pm_computerized_furnace_management) | 0 / 0 |
| synthetics_plant | 20 | 24 (pm_polyester + pm_advanced_process_control_for_synthetics_plant) | +0.0% () | 0 / 0 |
| tank_factory | 30 | -120 (pm_3rd_gen_mbt + pm_advanced_process_control_for_tank_factory) | -0.7% (pm_3rd_gen_mbt + pm_advanced_process_control_for_tank_factory) | 0 / 0 |
| tool_manufactories | 150 | 0 () | +0.0% () | 0 / 0 |

## Rule 1: mined input per unit of the base output, along each changed PMG

| PMG | Good | Per unit along the ladder (PM: input/output) |
|---|---|---|
| pmg_base_steelworks | coal | early_steelmaking 9/28=0.321, basic_oxygen_steelmaking 5/30=0.167, oxygen_concentrators_steelmaking 7/45=0.156, bottom_blown_converters 8/55=0.145 |
| pmg_base_steelworks | ferroalloys | early_steelmaking 1/28=0.036, basic_oxygen_steelmaking 2/30=0.067, oxygen_concentrators_steelmaking 2/45=0.044, bottom_blown_converters 3/55=0.055, vacuum_arc_remelting 4/65=0.062 (**rises**) |
| pmg_base_steelworks | iron | early_steelmaking 10/28=0.357, basic_oxygen_steelmaking 12/30=0.400, oxygen_concentrators_steelmaking 18/45=0.400, bottom_blown_converters 21/55=0.382, vacuum_arc_remelting 24/65=0.369 (**rises**) |
| pmg_base_steelworks | sulfur | basic_oxygen_steelmaking 1/30=0.033, oxygen_concentrators_steelmaking 1/45=0.022, bottom_blown_converters 1/55=0.018, vacuum_arc_remelting 1/65=0.015 |
| pmg_steelworks_electric_arc | coal | early_electric_arc_furnaces 10/45=0.222 |
| pmg_steelworks_electric_arc | ferroalloys | advanced_electric_arc_furnaces 4/100=0.040 |
| pmg_base_aluminum_refining | bauxite | hall_heroult_process 10/26=0.385, hoopes_process 15/40=0.375, prebaked_carbon_anodes 18/50=0.360, high_amperage_cells 26/75=0.347 |
| pmg_base_aluminum_refining | coal | hall_heroult_process 5/26=0.192, hoopes_process 5/40=0.125, prebaked_carbon_anodes 6/50=0.120, high_amperage_cells 8/75=0.107 |
| pmg_base_aluminum_refining | copper | hoopes_process 5/40=0.125, prebaked_carbon_anodes 5/50=0.100, high_amperage_cells 5/75=0.067 |
| pmg_base_aluminum_refining | sulfur | hoopes_process 5/40=0.125, prebaked_carbon_anodes 5/50=0.100, high_amperage_cells 5/75=0.067 |
| pmg_base_glassworks | coal | pre_war_glassworking 20/70=0.286, float_glass_process 15/85=0.176 |
| pmg_base_glassworks | iron | bottom_blown_converters_glass 5/115=0.043, oxygen_concentrators_glass 5/160=0.031 |
| pmg_base_glassworks | lead | oxygen_concentrators_glass 5/160=0.031 |
| pmg_base_glassworks | lithium | composite_glass 1/200=0.005 |
| pmg_base_glassworks | sulfur | float_glass_process 10/85=0.118, bottom_blown_converters_glass 12/115=0.104, oxygen_concentrators_glass 12/160=0.075, composite_glass 12/200=0.060 |
| pmg_base_plastic_refineries | coal | early_polymers 5/65=0.077 |
| pmg_base_plastic_refineries | rare_earth_elements | ziegler_natta_catalysts 2/105=0.019, engineering_plastics 2/150=0.013, designer_polymers 2/175=0.011 |
| pmg_polymer_additives | rare_earth_elements | engineered_additive_packages 5/15=0.333, specialty_polymer_compounds 2/35=0.057 |
| pmg_base_oil_refineries | rare_earth_elements | full_conversion_refining 1/50=0.020 |
| pmg_refinery_hydrogen_processing | ferroalloys | hydrotreating_units 1/10=0.100, integrated_hydrocracking 1/20=0.050, deep_hydroconversion 1/35=0.029 |
| pmg_refinery_hydrogen_processing | rare_earth_elements | deep_hydroconversion 5/35=0.143 |
| pmg_base_fertilizer | ferroalloys | advanced_catalytic_synthesis 1/65=0.015, integrated_specialty_production 1/90=0.011 |
| pmg_base_fertilizer | iron | pre_war_chemicals 5/32=0.156, inorganic_synthesis 5/40=0.125, bulk_petrochemical_production 3/50=0.060 |
| pmg_base_fertilizer | rare_earth_elements | advanced_catalytic_synthesis 3/65=0.046, integrated_specialty_production 3/90=0.033 |
| pmg_base_fertilizer | sulfur | pre_war_chemicals 5/32=0.156, inorganic_synthesis 5/40=0.125, bulk_petrochemical_production 7/50=0.140, advanced_catalytic_synthesis 8/65=0.123, integrated_specialty_production 13/90=0.144 (**rises**) |
| pmg_base_cement | coal | wet_process_kilns 10/63=0.159, rotary_cement_kilns 15/103=0.146, dry_process_kilns 10/113=0.088, precalciner_cement_kilns 5/163=0.031 |
| pmg_base_cement | sulfur | wet_process_kilns 2/63=0.032, rotary_cement_kilns 2/103=0.019, dry_process_kilns 2/113=0.018, precalciner_cement_kilns 2/163=0.012 |
| pmg_base_automobiles | copper | post_war_vehicles 1/85=0.012, muscle_cars 1/115=0.009, compact_cars 1/160=0.006, modern_sedans 1/190=0.005 |
| pmg_base_automobiles | ferroalloys | compact_cars 1/160=0.006, modern_sedans 1/190=0.005 |
| pmg_base_automobiles | lead | pre_war_automobiles 2/60=0.033, post_war_vehicles 2/85=0.024, muscle_cars 2/115=0.017, compact_cars 2/160=0.013, modern_sedans 2/190=0.011 |
| pmg_base_munitions | copper | polymer_coatings 2/65=0.031, depleted_uranium_projectiles 2/200=0.010 |
| pmg_base_munitions | lead | pre_war_ammunition 10/20=0.500, standardized_cartridges 15/40=0.375, polymer_coatings 18/65=0.277, depleted_uranium_projectiles 18/200=0.090 |
| pmg_base_motors | copper | transverse_engines_motors 2/90=0.022, variable_valve_engines 2/125=0.016 |
| pmg_railway_power | coal | steam_trains 8/30=0.267 |
| pmg_railway_power | copper | high_speed_rail 1/95=0.011, maglev_trains 1/145=0.007 |
| pmg_base_shipyard | copper | container_ships 2/155=0.013, panamax 2/200=0.010 |
| pmg_base_shipyard | ferroalloys | bulk_carriers 1/120=0.008, container_ships 1/155=0.006, panamax 1/200=0.005 |
| pmg_base_electronics | copper | vacuum_tube_assemblies 5/30=0.167, printed_circuit_boards 3/40=0.075, solid_state_components 8/65=0.123, integrated_electronic_modules 13/100=0.130, high_density_electronic_assemblies 18/145=0.124 (**rises**) |
| pmg_base_electronics | lead | printed_circuit_boards 2/40=0.050, solid_state_components 2/65=0.031, integrated_electronic_modules 2/100=0.020, high_density_electronic_assemblies 2/145=0.014 |
| pmg_base_electronics | rare_earth_elements | high_density_electronic_assemblies 5/145=0.034 |
| pmg_food_packing | iron | canned_food 1/5=0.200 |
| pmg_food_packing | lead | canned_food 1/5=0.200 |
| pmg_advanced_electronics | ferroalloys | smartphones 1/260=0.004 |
| pmg_advanced_electronics | lithium | smartphones 2/260=0.008 |
| pmg_advanced_electronics | rare_earth_elements | home_media_devices 1/130=0.008, video_games 1/185=0.005, smartphones 1/260=0.004 |
| pmg_base_aircraft_manufactories | ferroalloys | passenger_jets 2/20=0.100, supersonic_jets 3/30=0.100, wide_body_passenger_jets 3/50=0.060 |
| pmg_military_aircraft | ferroalloys | transonic_jet_aircraft 2/25=0.080, supersonic_jet_aircraft 2/35=0.057, fly_by_wire_jet_aircraft 2/55=0.036, stealth_capable_jets 2/85=0.024 |
| pmg_base_tanks | ferroalloys | 3rd_gen_mbt 2/120=0.017, advanced_3rd_gen_mbt 2/180=0.011 |
| pmg_base_tanks | rare_earth_elements | 3rd_gen_mbt 5/120=0.042, advanced_3rd_gen_mbt 5/180=0.028 |
| pmg_base_tools | ferroalloys | cordless_power_tools 1/40=0.025 |
| pmg_base_tools | iron | basic_tools 5/20=0.250 |
| pmg_base_tools | lithium | miniaturized_power_tools 1/45=0.022 |
| pmg_base_small_arms | ferroalloys | battle_rifles 1/40=0.025, assault_rifles 1/80=0.013, carbine_assault_rifles 1/120=0.008 |
| pmg_synthetic_fabrics | lead | polyester 2/50=0.040 |
| pmg_base_solar_farms | copper | utility_scale_solar 5/100=0.050, solar_battery_storage 5/115=0.043, advanced_solar_storage 7/165=0.042 |
| pmg_base_solar_farms | lead | utility_scale_solar 5/100=0.050, solar_battery_storage 5/115=0.043, advanced_solar_storage 5/165=0.030 |
| pmg_base_solar_farms | lithium | solar_battery_storage 4/115=0.035, advanced_solar_storage 5/165=0.030 |
| pmg_base_solar_farms | rare_earth_elements | utility_scale_solar 5/100=0.050 |
| pmg_base_pharmaceuticals | lithium | anxiolytic_drugs 1/175=0.006 |
| pmg_base_pharmaceuticals | sulfur | antibiotics 5/55=0.091, painkillers 5/115=0.043, anxiolytic_drugs 5/175=0.029, antiviral_drugs 5/225=0.022 |
| pmg_base_computers | lithium | high_performance_workstations 1/400=0.003 |

## 1946 supply / industrial demand and projections

Industrial demand only (pop needs not modelled), full staffing. Projections keep 1946 building levels and move every PMG one ("1970") or two ("2000") rungs up, optional groups that start at their "none" option stay off; supply is shown for 1946 only because mine ladders and levels are being reworked separately.

| Good | 1946 supply | 1946 demand before -> after | ratio before -> after | 1970 demand before -> after | 2000 demand before -> after |
|---|---|---|---|---|---|
| iron | 37,139 | 57,462 -> 56,271 | 0.65 -> 0.66 | 33,739 -> 28,610 | 35,292 -> 31,275 |
| copper | 13,312 | 15,900 -> 15,900 | 0.84 -> 0.84 | 21,509 -> 22,958 | 27,582 -> 36,410 |
| lead | 10,494 | 5,985 -> 8,347 | 1.75 -> 1.26 | 21,334 -> 10,131 | 27,830 -> 10,627 |
| sulfur | 15,372 | 16,660 -> 17,556 | 0.92 -> 0.88 | 26,025 -> 37,560 | 29,889 -> 45,191 |
| ferroalloys | 1,437 | 0 -> 1,421 | - -> 1.01 | 0 -> 8,348 | 0 -> 10,630 |
| rare_earth_elements | 0 | 0 -> 0 | - -> - | 3,390 -> 2,709 | 10,750 -> 8,670 |
| lithium | 0 | 0 -> 0 | - -> - | 0 -> 0 | 0 -> 3,627 |
| bauxite | 5,294 | 2,745 -> 2,745 | 1.93 -> 1.93 | 3,985 -> 1,860 | 5,225 -> 125 |
| coal | 86,956 | 108,610 -> 107,353 | 0.80 -> 0.81 | 17,909 -> 25,897 | 15,211 -> 13,985 |
| steel | 68,788 | 81,568 -> 80,568 | 0.84 -> 0.85 | 141,758 -> 136,801 | 152,544 -> 144,335 |
| chemicals | 51,549 | 47,516 -> 47,516 | 1.08 -> 1.08 | 113,430 -> 109,792 | 191,806 -> 189,427 |
| natural_gas | 0 | 0 -> 0 | - -> - | 15,099 -> 15,099 | 17,038 -> 17,038 |
| plastics | 9,100 | 3,360 -> 3,360 | 2.71 -> 2.71 | 36,425 -> 36,633 | 64,805 -> 64,805 |
| refined_fuel | 34,620 | 27,781 -> 27,781 | 1.25 -> 1.25 | 49,089 -> 49,509 | 114,896 -> 116,156 |
| electricity | 251,530 | 128,885 -> 128,885 | 1.95 -> 1.95 | 270,148 -> 268,890 | 379,349 -> 394,963 |

By-product supply from non-extraction buildings, 1970, if optional groups also move up (e.g. refinery hydrogen processing on every 1946 refinery level): sulfur 7,004.
By-product supply from non-extraction buildings, 2000, if optional groups also move up (e.g. refinery hydrogen processing on every 1946 refinery level): sulfur 9,154.

Ferroalloys: 1946 demand 1,421 = 59 mine levels at the mechanized rung (24 per level, `pm_mechanized_extraction_ferroalloy`).
- 2 create_building inside if/else blocks counted as if true
