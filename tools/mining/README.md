# tools/mining

## ladder_check.py

Static balance calculator for production methods. Standard library only; reads the script files, never the game.

```
python3 -I tools/mining/ladder_check.py --out snap.json --report snap.md          # working tree
python3 -I tools/mining/ladder_check.py --ref CWP2 --out cwp2.json                # any git ref (git archive)
python3 -I tools/mining/ladder_check.py --baseline cwp2.json --report diff.md     # diff, exit 1 on a flag
```

Options: `--root` (mod root, default the current folder), `--cap` (combinations per building, default 5000), `--machine-goods` (extra goods priced as machine goods), `--all-combos` (keep every combination's full detail in the JSON), `--threshold` (diff flag, default 0.05).

Reads `common/goods`, `common/buildings`, `common/building_groups`, `common/production_method_groups`, `common/production_methods` and `common/history/buildings`.

### What it computes

Per building level at full staffing, for every PM combination (one PM per group, unlock conditions ignored):

- inputs, outputs, employment by pop type, headcount; a combination where any pop type is negative is flagged;
- VA = output value - input value at the goods' base `cost` (wages are not deducted), with all input prices x1.25 and x1.5, and with machine goods at x1.75 (computers, electronics, and every machine good an `*automation*` group consumes);
- units of main output (highest-value output) per 1,000 workers and input value per unit of main output;
- `building_throughput_add` from the PMs multiplies inputs and outputs. Other modifiers (state, country, unscaled non-goods) are listed in the JSON but not modelled.

Each building reports a default (`is_default` or first PM per group), best (highest VA at base; exhaustive unless capped) and top (last PM in every group) combination.

**Labour-replacing and machine-bundle rungs:** a PM that adds machine goods over the PM before it in its group (labour-replacing when it also has fewer jobs). Break-even ratio = (extra output value - extra other inputs) / extra machine-goods value, against the PM before it: the machine/output price multiple at which the rung pays at zero wage. Jack's rule is checked as "at machine goods x1.75 the rung does not beat the best lower rung that uses less machine goods" (the fallback of a country short of computers). The report also lists, for information, every lower rung without machine goods that the rung beats at x1.75; a rung built on a better method rung always beats the methods below that one, so that list is not the rule.

**Start balance:** every `create_building` in `common/history/buildings` (levels summed over `add_ownership`, plus `level`; PMs from `activate_production_methods`, defaults for groups it does not name; buildings inside `if` blocks counted). World supply and industrial demand per good at full staffing. Pop consumption (`pop_needs`, `buy_packages`) and army upkeep are not modelled, so the ratio is supply over industrial demand only.

**Diff:** per building, VA per level at base prices for the default, best and top combinations, plus the largest change over every combination present in both snapshots. A non-mining building (group not under `bg_mining` or `bg_fossil_fuels`) that moves more than the threshold in the default, best or any shared combination is flagged and the run exits 1. Start supply/demand changes are listed too.

## gen_ladders.py

Writes the mining-rework extraction ladders (WP2) into the PM files, in place, from `ladders.json`: the mine template (r2-r8) for every metal and mineral mine, gold's half-gains ladder, the mining processes group, and the oil rig, gas well and oil platform ladders with their transport PMs. It patches inputs, outputs, employment and the balance comment of the PMs it owns, appends new PMs after their anchor PM, sets the order of the base PM groups, keeps a generated block of loc for new keys, and adds new PM/tech rows to `pm_tech_pairs.csv`. Existing PMs' `unlocking_technologies`, r0/r1 of every mine and the mine transport group are never written. Idempotent: re-run after a rebase.

```
python3 -I tools/mining/gen_ladders.py --check     # compute and verify, write nothing
python3 -I tools/mining/gen_ladders.py             # write the files and LADDERS.md
python3 -I tools/mining/gen_ladders.py --parts mines,process   # only some parts
python3 -I tools/mining/gen_ladders.py --keep-goods --parts mines,process   # keep file goods (jobs and grid_fit only)
```

`--keep-goods` takes the goods of every existing PM from the files instead of the generated values, so a change to the jobs index does not re-round the goods. A plain rerun re-rounds them: the PM rounding pass picks floor or ceiling against `origin/CWP2`, so its choices drift as CWP2 moves.

The machine rungs are the exception. Autonomous haulage, safe-mining explosives and computer-aided mine planning take their computers/electronics amounts, and the output where needed, from `grid_fit` in `ladders.json`. Those values are fitted on the rounding grid, so every machine rung breaks even within 1.5 ± 0.1 and none wins at machine goods x1.75; the rounding pass leaves them alone.

The checks run twice: on the generated goods, and on the goods that are written (break-even tolerance `grid_fit.tolerance`). Every failure is fatal, and the run writes nothing when one fails. Use `--parts mines,process` so the process-group rungs are written too.

`LADDERS.md` is its output: every rung with output, jobs, inputs, unit cost, VA, productivity, the CWP2 rung it is anchored to, and the step test, plus the derivation of every number. The run fails (exit 1) when a rung is dearer per unit than its CWP2 anchor, a method rung pays less than 1.5x its added inputs or carries machine goods, a labour-replacing rung misses its break-even (1.5) +- 0.05 or wins at machine goods x1.75, laborers fall below the transport floor, or a processes rung has VA < 0.
## gen_resources.py (map model)

Rewrites only `capped_resources` entries and `resource = { }` blocks of the mining families in `map_data/state_regions/*.txt` (never `traits`). Starts from `cwp2_resources.csv` (the CWP2 map before the rework; refresh with `--snapshot REF` only if CWP2's own resources change) plus `deposits.csv` and the 1946 history levels, so re-running it is idempotent.

```
python3 -I tools/mining/gen_resources.py                     # write the map
python3 -I tools/mining/gen_resources.py --check             # static check only
python3 -I tools/mining/gen_resources.py --report out.md     # per-state table, headroom, oil changes
```

- Iron, copper, bauxite, lead, gold, ferroalloy, lithium: discoverable, non-depletable blocks. Discovered = max(ceil(1.5 x 1946 levels), ceil(0.25 x CWP2 cap)) + known share of known-but-undeveloped deposits (of the deposit, not of the growth allowance), and at least the known share of the state's producing deposit rows where 1946 mines stand; the 0.25 cap floor applies only to producing/known states (a 1946 mine or a producing/known-undeveloped row), a CWP2 cap alone stays frontier; total = max(D, max(CWP2 cap, frontier F) x (1+g)); F = real 2020 share x L2046 (ferroalloy rows also x a metal value weight). `discover_chance_mult` is the undiscovered-weighted mean of the rows' findability (blind 0.08, remote 0.25, known 1.0; floor 0.05), and it is regenerated for every metal block with deposit rows, frozen families included (only their amounts are frozen). Platform blocks with a row unknown in 1946 get 0.01: the pulse's technology-gated offshore roll finds them (`SUPPLY.md`, "Discovery timing").
- L2046 = 1946 world levels x real output multiple / ladder multiple (4.5; gold 2.5 per REVIEW m8); lithium 150 (assumption, no 1946 base); oil 1946 rig levels x 9 / 3.3; gas 0.8 x oil. Ferroalloys: L2046 solved so the pool totals 1.5 x measured 1990 demand / 1990 output per level (R5, `SUPPLY.md`).
- Only `REGENERATED` families (ferroalloy, rare_earth_elements) are written; every other managed block is carried from the current map. Rare earths: every CWP2 block (`cwp2_resources.csv`) scaled by one factor to 2.5x the CWP2 pool (R1 growth covers demand beyond it); discovered amounts kept. `sizing_basis.csv` records the 1946 world levels each pool was sized on (rewritten for the regenerated families on every write).
- Platforms: one `building_oil_platform` block (group `bg_oil_platform`) per offshore row's state (naval exit required; Azerbaijan's Caspian has none, so Absheron stays in its rig block), total = share x L_oil x 1.5, split out of the rig block's undiscovered amount (at most half of it).
- Shale and oil sands add undiscovered amounts to the rig or gas-well block; the block's mult becomes the amount-weighted blend (0.1 shale, 0.3 oil sands), which keeps the expected discovery flow of the conventional part unchanged. `deplete_chance_mult` 2.0 on Appalachia (PA and OH; West Virginia has no rig block), Baku, Texas and Wallachia rig blocks; 0.5 on Nejd, Basra, Khuzestan, Abu Dhabi, Mosul.
- `deposits.csv` columns added here: `sizing_share_pct` (override for giants with no 2020 output: Simandou, Uyuni, Manono, Blackbird), `metal` (ferroalloy rows), `event` (named deposit: a greenfield find fires cwp_mining.1), `moved_from` (four rows moved to the state that holds the deposit on this map). `offshore_water` (platform rows: `shelf` opens with offshore_extraction, `deep` with semi_submersible_platforms).
- `--check`: start history more than 20% above a family's `sizing_basis.csv` levels (error; 20% below is a note), the map's regenerated blocks differ from the model, a ferroalloy or rare-earth pool below its demand target, every history mine within its cap or discovered amount, one block per type and per building group per region (the engine keys state resources by group: `building_oil_platform` has its own `bg_oil_platform` so it can sit beside a rig block), no family both capped and a block, the group flags, every block's `discover_chance_mult` against the model, no start discovery where a family's rows are all unknown in 1946 and no 1946 mine stands, and each frontier pool against its 2020 share (error below 80%, note above 120% when the CWP2 cap or 1946 mines dominate).

## gen_ferro_start.py

Writes the 1946 ferroalloy mines into `common/history/buildings` (idempotent; converts New Caledonia's copper stand-in). Table and sources: `START.md`. Its 52 levels were later scaled by the start-history balance pass (`tools/start_history`, 99 levels in Dec 2026), so its `--check` reports the history as pending; do not re-run it to write without re-balancing. The map is sized on the balanced levels (`sizing_basis.csv`).

## gen_pulse.py

Generates the yearly resource pulse (world demand/supply ratio R per good, discovery that follows R, R1 potential growth for full mines in shortage; `SUPPLY.md`) and its helpers (`common/script_values/cwp_mining_values.txt`, `common/scripted_triggers/cwp_mining_triggers.txt`, `common/scripted_effects/cwp_mining_effects.txt`, `common/on_actions/cwp_resource_discovery_on_actions.txt`). Family tech lists, roll tables and the offshore gate (`OFFSHORE_GATE`, `OFFSHORE_GATED_RATE`) are at the top of the script; named-deposit, laterite, brine, shale and offshore (water and findability) state lists come from `deposits.csv`, the lists of regions with discovered potential at the 1946 start (`cwp_mining_known_1946_<family>`, which decide whether a find fires `cwp_mining.1`) from the map. Run `gen_resources.py` and then `gen_pulse.py` after editing `deposits.csv` or the map. `python3 -I tools/mining/gen_pulse.py --check` regenerates in memory and diffs against the four files (exit 1 if any is stale).
