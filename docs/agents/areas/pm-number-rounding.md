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

`python3 tools/round_pm.py --report DIR` writes `profit-changes.md` and `.tsv` there: every changed PM with profit before (origin/CWP2) and after, the change as a share of gross goods value, the band used, a histogram, the per-rung profits of every ladder holding a change above 7%, and the remaining exceptions. The 7 Dec report is in `~/forge/reports/pm-rounding/`.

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

## Where the fractional values come from

The rescale of goods by labour-density factors (`# labour density: ... goods xF` comments: automobiles x0.55, propulsion x0.55, military aircraft x1.42, refineries x5.18), the mining generator (battery-electric mining engines 0.5), subsistence recipes (grain 0.625 per level) and the automation rule v2 steps (0.05 units). Small vanilla quantities times a factor under 1 land below 1. Most are now on the 0.1 grid.

## Exceptions (left as they were)

15 PMs, 16 goods values (list with reasons in the report):

- no whole or 0.1 combination keeps ladder order and ties in the widest tier: natural gas propulsion 11, aluminium recycling 32.5 / 42.5 / -32.5 / -52.5, ferroalloy bulk explosives 12, urban autonomous transit 16, flash freezing 19, stealth jets military aircraft 3.4648;
- subsistence PMs tied at 12.5 profit (grain 0.625): moving them needs all tied PMs together (grain 0.6).

Large profit moves from the widest tiers: supersonic jets +25.5%, pre-war artillery +19.3%, post-war artillery +16.2%, fly-by-wire jets +15.5% (aircraft and artillery quantities were fractions from the labour-density rescale; see the report).

- Employment: 16 lines in 9 PMs stay off the grid because no grid combination keeps the block sum within 1% (peasant blocks, missile guidance, a few aircraft and vehicle PMs); 15 more blocks move their sum by up to 1%.
- The motor-industry pneumatic control override (tools 0.5, electricity 0.8) loses 0.9% profit although motor industry is a no-loss building; the alternative leaves machine cost 6% under target.

One ladder exception was added to `check_ladders.py`: thermal distillates VA 550 to catalytic conversion VA 1,150 (x2.09); a lower catalytic rung would pull the refinery under the labour-density band.
