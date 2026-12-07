# Production-method number rounding (Jack, 2026-12-07)

Players read PM numbers in the building window, so they must look clean. Branch `econ/pm-rounding`, tool `tools/round_pm.py`.

## The rule

GUI-visible numbers (`goods_input_*_add`, `goods_output_*_add`, `building_employment_*_add`):

| value | grid |
|---|---|
| under 10 | whole numbers |
| 10 to 1,000 | multiples of 5 |
| 1,000 to 10,000 | multiples of 100 |
| above 10,000 | multiples of 1,000 |

Exempt: multipliers and percent-style values (`*_mult`, `building_throughput_add`, access values) and anything not shown in the GUI.
**Automation** (`pmg_automation_*`) **and subsistence** (`12_subsistence.txt`) goods use a clean 0.1 step below 10 instead of whole numbers.

## Profit-safe rounding (goods)

Per PM block the tool picks floor or ceiling for each value so that:

- profit (outputs minus inputs at goods cost, `common/goods/00_goods.txt`) changes by between -2% and +7% of the block's total goods value;
- no value moves more than 25%;
- the profit order of the PMs inside each PM group does not change (the ladder is preserved). PMs whose rounding would flip a ladder are left alone.

Buildings on the labour-density band edge may not lose profit at all (`NO_LOSS_BUILDINGS` in the tool).

## Employment lines

Each line goes onto the grid and the block sum is kept exactly where the grid allows it. A dynamic programme spreads the residual over grid steps, trying in order: exact sum with no rise in the wage-weighted bill (a rise pulls band-edge buildings under the labour-density band); exact sum; sum within 1%; else the block is left as it was. Laborer and machinist lines are never rounded down (automation cuts come off them; `check_headcount.py` must stay clean). The 25% cap is stated for goods only: the residual often lands on engineers (125 to 50 in 19 lines, e.g. thermal distillates, early steelmaking), which is how the exact sum and the unchanged wage bill are bought.

Negative lines (automation job cuts) round toward zero and keep no sum: 16 automation PMs change their cut by more than 1% (for example -1750 to -1700).

Ladders: the profit order check includes PMs with no goods lines (profit 0), so a PM can no longer round into a tie with a goods-free neighbour.

`# balance:` comments of PMs whose goods changed (inputs / outputs / machines totals, `good NxP` terms, `fuel per crude`) are rewritten from the actual values. Weekly productivity, value added and job-count figures in those comments are not refreshed.

## The tool

```
python3 tools/round_pm.py            # dry run, from the mod root
python3 tools/round_pm.py --write
```

Idempotent: the second run changes nothing. Keeps the BOM and per-line CRLF/LF. `OVERRIDES` in the tool holds the few hand-set values (paper-mill automation cuts capped at the base laborer headcount of 600; motor-industry pneumatic control at tools 0.5 / electricity 0.8 so machine cost stays within 5% of its automation target) and is applied last, without re-validation, so a rerun reproduces them.

## Generators that write PM numbers

Each must be followed by the tool, or the rule is lost on the next run:

- `python3 -m tools.labour_density apply --write` calls it at the end (`tools/round_pm_hook.py`).
- `tools/mining/gen_ladders.py` calls it after writing. **Caution:** its committed output is stale against CWP2 (the labour-density rescale came after it), so a rerun rewrites about 80 PM blocks; do not rerun it without a rebase of `ladders.json`.
- `apply_rule.py` (automation generator, out of tree in the economy audit notes) calls it at the end of `rewrite()`; the copy in the notes was patched on 7 Dec. The committed oil-refinery automation rungs already sat about 5x above their stated target before this work (VA_ref 100 against the real base VA; see `oil.md`), the rounding did not change that.
- `tools/mining/gen_recipes.py` only rewrites comments and checks `recipes.json` from/to values; it was already failing 136 "rebase changed it?" checks on CWP2 and still does.
- Subsistence PMs have no generator; edit by hand on the 0.1 grid.

## Exceptions (left unrounded)

About 180 goods values in 93 PMs on the final tree:

- **Cement plants** (8 PMs, 29 values): labour-density band edge, an agreed exception (Jack).
- **Values under 1 with no safe combination** (86 values): small ratios (electricity 0.73 style) where every floor/ceiling choice leaves the -2% to +7% band or moves a value over 25%.
- **Ladder-flip PMs**: the tool leaves a PM alone when rounding it would flip the profit order inside its group (propulsion, aluminium recycling, laser systems, coal and gas plants, some explosives).
- **Other values with no safe combination**: mostly mine-family PMs (haulage, blasting) and a few consumer-goods PMs.
- Employment: 17 lines in 10 PMs stay off the grid because no grid combination keeps the block sum within 1% (peasant blocks, missile guidance, a few aircraft and vehicle PMs); 15 more blocks move their sum by up to 1%.
- The motor-industry pneumatic control override (tools 0.5, electricity 0.8) loses 0.9% profit although motor industry is a no-loss building; the alternative leaves machine cost 6% under target.

One ladder exception was added to `check_ladders.py`: thermal distillates VA 550 to catalytic conversion VA 1,150 (x2.09); a lower catalytic rung would pull the refinery under the labour-density band.
