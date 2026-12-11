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

**0.1 grid for sub-1 values (Jack, 7 Dec 2026):** a value under 10 that no whole number reaches within the 50% cap (0.55, 0.4828, 0.625...) may take the 0.1 grid, through the same tiers and rules. Values that can be whole stay whole.

Exempt: multipliers and percent-style values (`*_mult`, `building_throughput_add`, access values) and anything not shown in the GUI.
**Automation** (`pmg_automation_*`) **and subsistence** (`12_subsistence.txt`) goods use a clean 0.1 step below 10 instead of whole numbers.

## Profit-safe rounding (goods)

Per PM block the tool picks floor or ceiling for each value so that:

- profit (outputs minus inputs at goods cost, `common/goods/00_goods.txt`) changes by between -2% and +7% of the block's total goods value;
- no value moves more than 25%;
- the profit order against every other PM in the same PM group is unchanged (no flips, no new ties, no broken ties). The ladder is preserved.

**Escalation (Jack, 7 Dec 2026).** A PM with no combination in that band takes the narrowest wider tier that has one (profit change low/high as a share of gross, cap on one value's move): -5%/+10%, -10%/+15%, -15%/+25% (all cap 25%), then -15%/+25%, -25%/+40% and -40%/+60% with the cap raised to 50%. Ladder order is still enforced in every tier, against the current profits of the peers. Cement plants are rounded like every other building and are "rounding: exempt" in the labour-density band check (`ROUNDING_EXEMPT` in `tools/labour_density/check.py`, like the calibrated steelworks); after rounding they read 844 a worker against the 840 ceiling (inside the check's 0.5% tolerance, so the row shows ok; the exemption covers further drift). Buildings on the labour-density band edge (`NO_LOSS_BUILDINGS`) never lose profit, in any tier. The tool runs to a fixpoint because peers' profits move between passes.

`python3 tools/round_pm.py --report DIR [--prev REF]` (REF: the commit the ladder-bump table is diffed against, default HEAD) writes `profit-changes.md` and `.tsv` there: every changed PM with profit before (origin/CWP2) and after, the change as a share of gross goods value, the band used, a histogram, the per-rung profits of every ladder holding a change above 7%, and the remaining exceptions. The 7 Dec report is in `~/forge/reports/pm-rounding/`.

## Employment lines

Each line ends on a round number: the rule's grid, or (Jack, 8 Dec 2026) a multiple of 250 between 1,000 and 10,000 where the 100 grid cannot hold the block (so 1750, 2250 and 1250 stay). Blocks whose lines are all on that grid are left alone. Otherwise the tool tries, narrowest first: exact block sum on the plain grid; exact sum with 250s; then the sum may drift by 1%, 3%, 10%, 50%, with a dynamic programme minimising total movement and a rise in the wage-weighted bill as the second choice (a rise pulls band-edge buildings under the labour-density band). Laborer and machinist lines never go down (automation cuts come off them; `check_headcount.py` must stay clean). The 25% cap is for goods only.

Negative lines (automation job cuts) round toward zero (plain grid or 250) and keep no sum: 9 automation PMs change their cut by more than 1% (for example -1050 to -1000). Positive blocks that drift more than 1%: none after the 250 step; the largest drifts are in the report.

Ladders: the profit order check includes PMs with no goods lines (profit 0), so a PM can no longer round into a tie with a goods-free neighbour.

`# balance:` comments of PMs whose goods changed (inputs / outputs / machines totals, `good NxP` terms, `fuel per crude`) are rewritten from the actual values. Weekly productivity, value added and job-count figures in those comments are not refreshed.

## Ladder bump (Jack, 8 Dec 2026)

A PM whose values no combination could round without breaking the group's profit order (or ties) is rounded to the nearest grid value, trying floor and ceiling combinations (and one to three steps either side) in order of the smallest profit change. The PMs it then conflicts with are re-rounded one notch at a time, nearest rung first, breadth first, until every pair in every group has the same strict order and ties as in CWP2. A goods-free PM cannot move, so a rounding that would tie with it is rejected. The bump respects the no-loss rule and the 50% cap on any one value, both measured against CWP2 (read with `git show origin/CWP2:`), so it never reintroduces what the main pass guards. An attempt that cannot be completed is rolled back. It applies to subsistence ties too: the seven PMs at grain 0.625 all become 0.6. The step runs inside `tools/round_pm.py`, so it is repeatable and idempotent; the report lists every PM it moved with profit before and after.

## The tool

```
python3 tools/round_pm.py            # dry run, from the mod root
python3 tools/round_pm.py --write
```

Idempotent: the second run changes nothing. Keeps the BOM and per-line CRLF/LF. `OVERRIDES` in the tool holds the few hand-set values (paper-mill automation cuts capped at the base laborer headcount of 600; motor-industry pneumatic control at tools 0.5 / electricity 0.8 so machine cost stays within 5% of its automation target) and is applied last, without re-validation, so a rerun reproduces them.

## Generators that write PM numbers

Each must be followed by the tool, or the rule is lost on the next run:

- `python3 -m tools.labour_density apply --write` calls it at the end (`tools/round_pm_hook.py`).
- `tools/mining/gen_ladders.py` calls it after writing. **Caution:** its committed output is stale against CWP2 (the labour-density rescale came after it), so a rerun rewrites about 80 PM blocks; do not rerun it without a rebase of `ladders.json`. For a jobs-only change, use `--keep-goods --parts mines,process` (fix/mining-balance-2). Existing PMs keep their file goods, except the machine rungs listed in `grid_fit`, whose bundles are fitted on this grid. The run is idempotent, and this tool leaves its output unchanged.
- `apply_rule.py` (automation generator, out of tree in the economy audit notes) calls it at the end of `rewrite()`; the copy in the notes was patched on 7 Dec. The committed oil-refinery automation rungs already sat about 5x above their stated target before this work (VA_ref 100 against the real base VA; see `oil.md`), the rounding did not change that.
- **Automation grid fit (10 Dec 2026, branch `fix/automation-grid-fit`).** The rounding put the v2 automation bundles on the 0.1 grid, and the labour-density and rounding passes moved several buildings' cheapest base PM (VA_ref) after the bundles were sized, so 23 of the 107 v2 rungs had left the break-even band 1.5 ± 0.1 (aircraft, munitions, small arms, shipyards, tool manufactories, beverage packaging) and aircraft centralized analog control won at machine goods x1.75. `grid_fit.py` (next to `apply_rule.py`, which runs it after this tool) moves only the electricity, electronics and computers amounts, in 0.1 steps, so every v2 rung breaks even within 1.5 ± 0.1 (tools included in the bundle, zero wage, T0 1.5, VA_ref of the cheapest base PM as the files now have it), none wins at x1.75 against no automation, and none wins at x1.75 against the rung before it while the move up still pays at base prices. 49 rungs changed; range 1.43-1.56, median 1.50. The fitted values are on this tool's grid, so `round_pm.py --write` leaves them (checked). The oil-refinery ladder is fitted the same way (its tools, throughput and jobs stay the refinery owner's): it sat at 1.61-1.72 with two moves up that won at x1.75 (1.93, 1.97), now 1.43-1.53 with every move up at 1.40-1.64. The telecom ladder is not a pm_no_automation ladder (switchboards with their own balance) and is not fitted. Rerun `python3 grid_fit.py --root <tree> --write` after any change to a building's base PMs, and on any branch that adds automation rungs, after its generator: the fit covers every pm_no_automation ladder on the tree it is given.
- `tools/mining/gen_recipes.py` only rewrites comments and checks `recipes.json` from/to values; it was already failing 136 "rebase changed it?" checks on CWP2 and still does.
- Subsistence PMs have no generator; edit by hand on the 0.1 grid.

## Where the fractional values come from

The rescale of goods by labour-density factors (`# labour density: ... goods xF` comments: automobiles x0.55, propulsion x0.55, military aircraft x1.42, refineries x5.18), the mining generator (battery-electric mining engines 0.5), subsistence recipes (grain 0.625 per level) and the automation rule v2 steps (0.05 units). Small vanilla quantities times a factor under 1 land below 1. Most are now on the 0.1 grid.

## Exceptions (left as they were)

None for goods: every goods value is on the grid (0.1 grid where no whole number reaches). Employment lines are all on the grid.

Large profit moves from the widest tiers and the ladder bump are in `profit-changes.md`: pre-war artillery +19.3%, flash freezing -10.3%, fly-by-wire jets -12.4%, ferroalloy bulk explosives +13.6%, supersonic jets and others.

- The motor-industry pneumatic control override (tools 0.5, electricity 0.8) loses 0.9% profit although motor industry is a no-loss building; the alternative leaves machine cost 6% under target.

One ladder exception was added to `check_ladders.py`: thermal distillates VA 550 to catalytic conversion VA 1,150 (x2.09); a lower catalytic rung would pull the refinery under the labour-density band.
