# Oil chain: crude and refined fuel

Rules for the crude-to-fuel chain: oil rigs and platforms (`bg_oil_rig`, `bg_oil_platform`) and oil refineries (`building_oil_refineries`). Economy audit 2026-12-03, rule P1-3 (oil part), approved by Jack ("seems fine"). Branch `econ/refinery-yield`.

## The rule

**Refinery yield.** A refinery's fuel output stays near the real yield of the crude it runs: one unit of `refined_fuel` from about one unit of `oil`. Crude is the refinery's main input, so the price of crude reaches the price of fuel.

- Base methods (`pmg_base_oil_refineries`) make 1.00 to 1.25 fuel per crude: thermal distillates 1.00 (straight-run), catalytic conversion 1.14, high-octane blending 1.20, full-conversion refining 1.25. The steps stand for processing gain and for the heavier fractions that cracking turns into light products, counted in one fuel good.
- Add-ons (`pmg_refinery_process_controls`, `pmg_refinery_hydrogen_processing`) raise yield only while running more crude: every add-on that adds fuel also adds crude, at a marginal 1.17 to 1.50 fuel per crude. Hydrogen units also take natural gas (hydrogen feed) and give sulfur.
- No combination of the four groups makes more than 1.40 fuel per crude (highest: thermal distillates with both top add-ons, 1.37; the top combination is 1.35). Automation throughput scales crude and fuel together, so it does not change the ratio.
- Fuel output per level of each base method is unchanged (10, 20, 30, 50), so the 1946 fuel supply is unchanged. Crude is 53-80% of refinery revenue (was 7-16%). Value added per level falls: thermal 300 -> 100, catalytic 550 -> 200, high-octane 850 -> 350, full conversion 1,210 -> 470 (the 1946 industry median default is ~230 per 1,000 workers). Base methods carry less steel (catalytic 5 -> 2, high-octane 5 -> 3, full conversion 5 -> 3), because the old steel input no longer fits inside a real refining margin.
- Refinery automation (`pmg_automation_heavy_industry_oil_refineries`) follows automation rule v2 with VA_ref = the default base method's VA, now 100 instead of 300, so the machine bundles are a third of what they were. Throughput and job cuts are unchanged.

**Crude output scale.** Every crude output of the oil rig and oil platform ladders is multiplied by `crude_output_scale` = 2.5 (`tools/mining/ladders.json`, applied by `tools/mining/gen_ladders.py`): rotary drilling 55 -> 137.5, through pad drilling 195 -> 487.5 and subsea production 220 -> 550. Inputs and jobs per level are unchanged. The labour-replacing rungs' machine bundles scale with the added crude, so their break-even stays 1.5. Re-run `gen_ladders.py` after a rebase; edit the scale there, never by hand in the PM file.

Why 2.5: with the new recipes the 1946 refineries need ~30k crude a week instead of ~9.6k. At 2.5 the 1946 crude supply at full staffing is 37.5k against 36.1k industrial demand (1.04; was 15.0k / 15.4k = 0.97). Cross-check: the US ratio in [start-situation.md](start-situation.md) (2.5 Mt of crude a rig level, 0.4 Mt of runs a refinery level) gives 2.2.

Other crude users (`pm_crude_oil_fired_plant` 30, chemical plants 5-12, `pm_canal_improved` 10) keep their recipes.

## Effects to know

- **Oil shocks reach fuel.** A catalytic refinery pays 70% of its revenue for crude, so a 50% rise in crude costs it 350 a level against 200 of value added; fuel has to rise about a third for it to keep running at the same margin. Cartel quotas and embargoes (`je_cwp_mena_cartel`, throughput cut on `bg_oil_rig`) and the consumer-side `je_cwp_energy_crisis` now act through prices.
- **Value moves from refining to extraction.** 1946 oil rigs add ~3,300 of value added per level, refineries lose 100-740 per level. Producers (USA, VNZ, RUS, the German zones, PER) gain; refining centres without crude (GBR, ITA, NET, FRA, JAP) lose. World value added in the chain rises ~8% (mostly the steel refineries no longer buy).
- The phantom rigs in the German zones, Italy and Britain ([start-situation.md](start-situation.md), `defer` rows) now carry 2.5x the value.

## Checks

- `python3 -I tools/mining/ladder_check.py` (start balance: oil, refined_fuel, steel) and `python3 -I tools/mining/gen_ladders.py --check`.
- Fuel per crude of every refinery combination: from `ladder_check.py --all-combos`, `outputs.refined_fuel / inputs.oil` over `buildings.building_oil_refineries.combos`; must be 1.00-1.40.
