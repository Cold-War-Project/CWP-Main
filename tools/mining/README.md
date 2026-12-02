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

**Labour-replacing rungs:** a PM with fewer jobs than the PM before it in its group and more machine goods. Break-even ratio = (extra output value - extra other inputs) / extra machine-goods value: the machine/output price multiple at which the rung pays at zero wage. The report also lists lower rungs without machine goods that the rung still beats with machine goods at x1.75.

**Start balance:** every `create_building` in `common/history/buildings` (levels summed over `add_ownership`, plus `level`; PMs from `activate_production_methods`, defaults for groups it does not name; buildings inside `if` blocks counted). World supply and industrial demand per good at full staffing. Pop consumption (`pop_needs`, `buy_packages`) and army upkeep are not modelled, so the ratio is supply over industrial demand only.

**Diff:** per building, VA per level at base prices for the default, best and top combinations, plus the largest change over every combination present in both snapshots. A non-mining building (group not under `bg_mining` or `bg_fossil_fuels`) that moves more than the threshold in the default, best or any shared combination is flagged and the run exits 1. Start supply/demand changes are listed too.
