# Oil chain: crude and refined fuel

Rules for the crude-to-fuel chain: oil rigs and platforms (`bg_oil_rig`, `bg_oil_platform`) and oil refineries (`building_oil_refineries`). Economy audit 2026-12-03, rule P1-3 (oil part), approved by Jack ("seems fine"). Branch `econ/refinery-yield`.

## The rule

**Refinery yield.** A refinery's fuel output stays near the real yield of the crude it runs: one unit of `refined_fuel` from about one unit of `oil`. Crude is the refinery's main input, so a crude shortage cuts fuel output and a crude price rise squeezes refinery margins.

- Base methods (`pmg_base_oil_refineries`) make 1.00 to 1.25 fuel per crude: thermal distillates 1.00 (straight-run), catalytic conversion 1.14, high-octane blending 1.20, full-conversion refining 1.25. The steps stand for processing gain and for the heavier fractions that cracking turns into light products, counted in one fuel good. Read them as a value-equivalent yield: real volumetric gain is only about 1.03-1.07, and the rest is more light product per barrel. The resulting margin (catalytic VA 20% of revenue) is in the range of 1950s US census figures for refining, about 20-25%.
- Add-ons (`pmg_refinery_process_controls`, `pmg_refinery_hydrogen_processing`) raise yield only while running more crude: every add-on that adds fuel also adds crude, at a marginal 1.17 to 1.50 fuel per crude (add-on marginals are capped at 1.50). Hydrogen units also take natural gas (hydrogen feed) and give sulfur.
- No combination of the four groups makes more than 1.40 fuel per crude (highest: thermal distillates with both top add-ons, 1.37; the top combination is 1.35). Automation throughput scales crude and fuel together, so it does not change the ratio.
- Fuel output per level of each base method is unchanged (10, 20, 30, 50), so the 1946 fuel supply is unchanged. Crude is 53-80% of refinery revenue (was 7-16%). Value added per level falls: thermal 300 -> 100, catalytic 550 -> 200, high-octane 850 -> 350, full conversion 1,210 -> 470 (median default-PM VA per 1,000 workers: ~230 over the industry buildings, groups `bg_light_industry`, `bg_heavy_industry`, `bg_motor_industry`; ~160 over all buildings. Thermal is 0.43x or 0.63x of these). Base methods carry less steel (catalytic 5 -> 2, high-octane 5 -> 3, full conversion 5 -> 3), because the old steel input no longer fits inside a real refining margin.
- Refinery automation (`pmg_automation_heavy_industry_oil_refineries`) follows automation rule v2 with VA_ref = the default base method's VA, now 100 instead of 300, so the machine bundles are a third of what they were. Throughput and job cuts are unchanged. The bundles are the automation generator's own output (`apply_rule.py`, automation notes; rerun on `econ/refinery-shares-fix`): its 0.05-unit goods steps round these small bundles, so the era-5 rung carries tools, electricity and electronics but no computers. Rerun the generator rather than scaling these PMs by hand.

**Crude output scale.** Every crude output of the oil rig and oil platform ladders is multiplied by `crude_output_scale` = 2.5 (`tools/mining/ladders.json`, applied by `tools/mining/gen_ladders.py`): rotary drilling 55 -> 137.5, through pad drilling 195 -> 487.5 and subsea production 220 -> 550. Inputs and jobs per level are unchanged. The labour-replacing rungs' machine bundles scale with the added crude, so their break-even stays 1.5. Re-run `gen_ladders.py` after a rebase; edit the scale there, never by hand in the PM file.

Why 2.5: with the new recipes the 1946 refineries need ~30k crude a week instead of ~9.6k. At 2.5 the 1946 crude supply at full staffing is 37.5k against 36.1k industrial demand (1.04; was 15.0k / 15.4k = 0.97). Cross-check: the US ratio in [start-situation.md](start-situation.md) (2.5 Mt of crude a rig level, 0.4 Mt of runs a refinery level) gives 2.2.

**Crude inputs outside the refineries** (branch `econ/refinery-shares-fix`). The crude output scale changes the unit: one unit of `oil` is now 1/2.5 of the old unit. Every crude input outside the refineries is therefore written as old value x `crude_output_scale`, so physical crude per unit of output (energy for a plant, feedstock for a chemical plant) is unchanged. The refineries are excluded, because their crude-to-fuel ratio is the yield rule above. `tools/mining/gen_crude_inputs.py` applies the rule. It finds the lines by rule, with no hand list: every `goods_input_oil_add` in `common/production_methods`, `common/ship_types` and `common/ship_modifications`. It excludes every PM of a building that has a crude-to-`refined_fuel` method and every crude producer. Values are rounded half up to 3 decimals. Each scaled line carries its old-unit value in a marker (`# crude 30 x2.5 (gen_crude_inputs)`), so the tool is idempotent and a new scale rescales from the old units. Run it after `gen_ladders.py` and `gen_recipes.py`, and never scale these lines by hand. `gen_recipes.py` treats a non-refinery `input:oil` at `to` x scale as already applied.

| PM | crude per level, old -> new | VA per level at base prices |
|---|---|---|
| `pm_crude_oil_fired_plant` (power plant) | 30 -> 75 | 1,450 -> **-350** |
| `pm_inorganic_synthesis` (chemical plants, default) | 5 -> 12.5 | 550 -> 250 |
| `pm_bulk_petrochemical_production` | 5 -> 12.5 | 680 -> 380 |
| `pm_advanced_catalytic_synthesis` | 7 -> 17.5 | 950 -> 530 |
| `pm_integrated_specialty_production` | 12 -> 30 | 1,250 -> 530 |
| `pm_biomanufacturing` | 10 -> 25 | 1,600 -> 1,000 |
| `pm_canal_improved` (no output) | 10 -> 25 | -1,500 -> -2,100 |
| ship types: `materiel_goods` (upkeep), 27 hulls | 0.675-3.1 -> 1.688-7.75 | - |
| ship modifications: `construction_goods` and `materiel_goods` | 475 lines, each x2.5 | - |

- **Crude-fired power plant runs at a loss at base prices.** Electricity 125 x 30 = 3,750 against inputs 4,100. Before the yield rule a unit of crude carried 2.5x the energy at the same base price of 40, so the old VA of 1,450 rested on the old, cheaper energy unit. The refined-fuel plant (`pm_oil_fired_plant`) keeps VA 1,650. About 60 history rows use the crude plant. Whether its engines or copper should come down (or its electricity output go up), or the plant should stay a loss-maker that pays only when crude is cheap, is a decision for the power owner. This branch does not change it.
- **Chemical plants:** default VA falls from 550 to 250. The chemical-plant automation rungs (VA_ref 510 -> 250) were regenerated with `apply_rule.py` in a separate commit (generator output, halved bundles).
- **1946 static crude balance** (`ladder_check.py`, industrial demand at full staffing, current CWP2 history): supply 47,988 against demand 36,238 -> 45,142, so the ratio goes from 1.32 to 1.06. Ships are not in that model. The 1946 fleets' hull upkeep (694 ships, without modifications) rises from ~590 to ~1,480 crude a week.
- **Shares rule 3 is unaffected:** it reads crude outputs. Shares from B0 give the same buildings tree before and after.

## Effects to know

- **Oil shocks reach fuel through quantities, not cost pricing.** The game does not set the fuel price from refinery costs. Fuel rises when fuel supply falls: through the input-shortage output penalty, much stronger now that crude is 87.5% of a catalytic refinery's input value (was 44%), and more slowly through refineries losing staff and being downsized. A crude price rise squeezes margins first. At base fuel price, crude +25% leaves VA per level at 0 (thermal), 25 (catalytic), 100 (high-octane) and 70 (full conversion); at the cartel's +50% trigger every base method runs negative VA until fuel rises (as in the 1973-74 refiner squeeze). Cartel quotas and embargoes (`je_cwp_mena_cartel`, throughput cut on `bg_oil_rig`) and the consumer-side `je_cwp_energy_crisis` act through these channels.
- **Probe targets:** crude near base price in 1946-48; refinery staffing and output at crude +25% and at the cartel's +50%; how fast fuel reaches the energy-crisis trigger (+75%) after a cartel cut.
- **Value moves from refining to extraction.** 1946 oil rigs add ~3,300 of value added per level, refineries lose 100-740 per level. Producers (USA, VNZ, RUS, the German zones, PER) gain; refining centres without crude (GBR, ITA, NET, FRA, JAP) lose. World value added in the chain rises ~8% (mostly the steel refineries no longer buy).
- **Oil rent: an exception to P1-14.** Rigs and platforms are exempt from the value-added-per-worker band (0.5-1.5x the sector median). Default VA per 1,000 workers against a mining median of ~185: oil rig 250 -> 1,075 (5.8x), oil platform 400 -> 1,800 (9.7x), pad drilling ~3,700 -> ~11,500. Extraction earned rent in the period (US oil extraction VA per worker roughly 3x the economy average; Venezuela and the Gulf an order of magnitude more). A later P1-14 pass must not level it. Pending Jack's confirmation.
- The phantom rigs in the German zones, Italy and Britain ([start-situation.md](start-situation.md), `defer` rows) now carry 2.5x the value.

## For other threads

- **Start situation: per-market crude balance.** The 1.04 is a world figure. Static crude surplus on each country's own buildings, before -> after: BOZ +1,050 -> +2,577, GBR -771 -> -2,355, RUS +388 -> -402 (supply/demand 1.28 -> 0.92), DDR +341 -> +808, JAP -182 -> -635. The British market balances only on the 20 BOZ `defer` rig levels (real British-zone output in 1946 was well under 1 Mt), and RUS depends on DDR and ROM in its market. Cutting the BOZ, AOZ, ITA and GBR `defer` rigs now opens a crude gap about 2.5x larger than before. The 1946 rigs in VNZ, PER, IRQ, KUW, NEJ and others are owned by each country's own financial district, so the larger rent goes to local capitalists, not to the real foreign concessions (Creole, AIOC, IPC, KOC, Aramco).
- **Gas: wells stay at the old scale.** A gas well earns 1,480 VA a level (327 per 1,000 workers) against 4,800 (1,075) for a rotary rig at the same base price of 40, and the hydrogen units now take gas 2/4/6 instead of 8/15/21. Both lower the push and pull for gas, against P1-11 (gas seeded from real fuel shares). This is for the gas thread; this branch leaves gas alone.
- **MENA (pre-existing):** cartel quotas cut only `bg_oil_rig`, so platforms escape them. **Energy crisis (pre-existing):** the energy-independence mission asks for 3 refinery levels, which at a yield near 1 add crude demand rather than independence.

## Checks

- `python3 -I tools/mining/ladder_check.py` (start balance: oil, refined_fuel, steel), `python3 -I tools/mining/gen_ladders.py --check`, `python3 -I tools/mining/gen_crude_inputs.py --check` (exit 1 if a crude input is not at old x scale) and `python3 -I tools/mining/gen_recipes.py --check` (`recipes.json` holds the hydrogen-unit values set here).
- Fuel per crude of every refinery combination: from `ladder_check.py --all-combos`, `outputs.refined_fuel / inputs.oil` over `buildings.building_oil_refineries.combos`; must be 1.00-1.40.
