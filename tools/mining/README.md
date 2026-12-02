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
```

`LADDERS.md` is its output: every rung with output, jobs, inputs, unit cost, VA, productivity, the CWP2 rung it is anchored to, and the step test, plus the derivation of every number. The run fails (exit 1) when a rung is dearer per unit than its CWP2 anchor, a method rung pays less than 1.5x its added inputs or carries machine goods, a labour-replacing rung misses break-even 1.25 +- 0.05 or wins at machine goods x1.75, laborers fall below the transport floor, or a processes rung has VA < 0.
