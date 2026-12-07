# Mined-good supply: discovery and growth that follow demand

Jack, 7 Dec 2026: "ferroalloys and rare earth elements are frequently in shortage. Let's make sure that the greenfield and brownfield discovery pulses are properly keeping up with demand so that they never end up in shortages." One general rule for every mined family, no per-state patches.

The diagnosis behind this (two CWP2 observer runs to 1991) found three causes: the ferroalloy pool was too small for the demand the economy produces, the greenfield pulse never fired, and the brownfield pulse did not respond to price. Rare earths also suffer from AI build and staffing lag, which this change does not touch (see "AI build priority" below).

What changed:

| Part | Where | What |
|---|---|---|
| R1 demand-driven growth | `gen_pulse.py` | Full, staffed mines of a good in world shortage discover their remaining pool every year, then grow their potential with `change_resource_potential`, up to a Tier-dependent ceiling per state region |
| R2 pulse fix | `gen_pulse.py` | The `sg:<good> state_goods_pricier` price gate and the weighted `random_list` are gone; greenfield and brownfield use the world demand/supply ratio and `random = { chance = <value> }` |
| R5 pool sizes | `gen_resources.py`, `sizing_basis.csv` | Ferroalloy and rare-earth pools sized from measured demand; `--check` fails when the start history drifts above what a pool was sized on |

## The demand signal R

Once a year, `on_yearly_pulse` (no scope) runs `cwp_mining_world_ratios`, which stores per mined good

```
R(good) = sum over every_market of mg:<good>.market_goods_consumption
        / max(1, sum over every_market of mg:<good>.market_goods_production)      clamped to at most 3
```

in the global variable `cwp_mining_ratio_<good>`. State-scope code reads it through `cwp_mining_r_<good>` (0 before the first yearly pulse). `cwp_mining_steps_<good>` = floor((R - 1) / 0.05), from 0 to 15.

Why the world total and not each state's own market: a mining state's market exports the good, so its own consumption/production (and its buy/sell orders, which count exports as buy orders and imports as sell orders) reads as oversupply exactly where the mines are, even in a world shortage. The world ratio is the shortage the diagnosis measured (its D/S column), and it is one number per good, so the yearly cost is about 13 goods x the number of markets.

| Name | Kind, scope | Verified in |
|---|---|---|
| `every_market` | iterator, global list of markets | `Claude-Vic3-Modding-Guide/reference/iterators.md` (1.15 script docs); vanilla `any_market` in `journal_entries/00_opium.txt` |
| `mg:<good>` with `?=` | link market -> market_goods | `reference/event_targets.md`; vanilla `script_values/ip5_je_values.txt` (`market ?= { mg:transportation ?= { add = market_goods_buy_orders } }`) |
| `market_goods_consumption`, `market_goods_production` | market_goods triggers used as values | `reference/triggers.md`; vanilla `treaty_articles/13_goods_transfer.txt` (`add = market_goods_consumption`, `value = market_goods_production`) |
| list iteration with `add` inside a script value | script value | vanilla `script_values/ip5_je_values.txt` (`revolutionary_bloc_gdp`: `every_country = { add = gdp }`) |
| `on_yearly_pulse` chained with `on_actions` | on_action, no scope | the mod already does it (`cwp_figure_pool_on_actions.txt`, `cwp_mena_cartel_on_actions.txt`) |
| `set_global_variable`, `has_global_variable`, `global_var:` | | `reference/effects.md`, `triggers.md`; the mod's `cwp_io_*` globals |

## R1: growth while the world is short (every family)

Each year, `on_yearly_pulse_state` runs `cwp_mining_pulse_<family>` for every family (pool families with resource blocks, and the capped coal and sulfur).

**Brownfield**: the state has a mine of the family that is at least 75% staffed (`occupancy >= 0.75`) and cannot queue another level (`NOT = { can_queue_building_levels = 1 }`).

- R > 1.10 (shortage):
  - pool families: `force_resource_discovery` every year (the map's deposit geography is used first). If the mine still cannot queue a level afterwards, the undiscovered pool is exhausted and the state grows (`cwp_mining_grow_<family>`).
  - capped families (coal, sulfur): they have no pool to discover, so they grow at once.
- R <= 1.10: pool families keep a background discovery roll, `random = { chance = cwp_mining_bf_chance_<family> }`, chance 100 x W / (W + N) with W = 5 x (Tier + steps) and N = max(25, 100 - 5 x steps); about 17% a year at Tier 4. Nothing grows. This is the old brownfield weight, now actually applied.

**Growth** (`cwp_mining_grow_<family>`):

- step = max(1, ceil(0.25 x levels x min(R - 1, 1))), at most 31, where levels is the state's mine level (`b:<mine>.level`): a 20-level mine at R 1.5 gains 3 levels a year, at R >= 2 it gains 5.
- Ceiling per state region: room = k x base - added, where base is the sum of the levels each state of the region had when it first grew (region variable `cwp_rg_<family>_base`, a state joins once through `cwp_rg_<family>_in`), added is the region's cumulative growth (`cwp_rg_<family>`), and k = 0.5 x (1 + min(Tier, 5)): 1.0 at Tier 1, 3.0 at Tier 5 and above. The abundant families (iron, bauxite, coal, sulfur) get the generous ceiling k = 1.0 x (1 + min(Tier, 5)), up to 6. This is the coal and sulfur ceiling of the first pulse, moved from the state to the region. Since growth only starts once the region's discovered pool is built out, base is close to the region's map total.
- The step is cut to the room left (`cwp_mining_step_<family>` = min(step, room), floored) and applied with `change_resource_potential = { type = <mine> amount = n }` in binary parts (16, 8, 4, 2, 1), because the effect is only known to take a literal amount.
- It switches itself off: with R <= 1.10 nothing grows. In the diagnosis runs iron (D/S 0.6-0.7) and bauxite (0.6-1.2) would barely have grown; ferroalloys (1.4-2.5) and rare earths (1.4-2.3 from 1970) would have grown every year.

`change_resource_potential` (state or state_region scope; "only for building types capped by resources", and every mine inherits `capped_by_resources = yes` from `bg_extraction`) is verified on discoverable blocks: in the pre-rework CWP2 run 52e52c349 (1975 save), 69 oil-rig blocks without a map `amount` carry `amount` 1-7, and 46 of them have more levels built than discovered minus depleted. The pool families used to call only `force_resource_discovery`, which moves undiscovered potential to discovered and cannot raise the total.

**Greenfield**: the state has a pool of the family (`has_potential_resource`), no mine, an owner at Tier >= 2, and R > 1.10. Chance 100 x G / (G + 100) with G = Tier + 2 x steps: about 7% a year at Tier 4 just above R 1.10, 25% at R >= 1.75. A find in a named deposit (deposits.csv `event`) fires `cwp_mining.1` for the owner when the state had nothing discovered before the roll (`num_potential_resources` read before and after). States that already have discovered but unbuilt potential now also roll; the old "nothing discovered" condition is gone.

Tier is unchanged: the number of the family's extraction technologies the owner holds (`cwp_mining_tier_<family>`, tables at the top of `gen_pulse.py`). The technology discovery rolls are unchanged.

Every family in `gen_pulse.py` `FAMILIES` follows the rule, including oil rigs, gas wells and platforms (their blocks are depletable; growth there acts as reserve growth). Removing a family from the rule means taking it out of that table's pulse.

## R2: why the old pulse was inert

The diagnosis found that no `cwp_mining_find_*` variable was ever set (greenfield never fired) and that brownfield discovery was the same for ferroalloys at +40-60% price as for iron below base. The old code had two weak points; both are replaced, so the fix does not depend on which one it was.

1. **Hypothesis A (the one I think is the bug): weighted `random_list` with a base weight of 0.** Every option was written `0 = { modifier = { add = <value> } ... }`. The 1.15 script docs and every vanilla use put the weight change inside `modifier = { if = { limit = { } add = N } }` and give a non-zero base. If the engine drops or zeroes options whose base weight is 0, greenfield (0 against 100) can never fire, and brownfield (0 against 0) falls back to a flat pick that responds to neither price nor Tier. That matches both observations: greenfield finds exactly at the engine rate, brownfield a flat 0.13-0.15 a year on top of it for every good.
2. **Hypothesis B: the price gate.** `sg:<good> = { state_goods_pricier > 0.10 }` reads the price in the state itself. A mining state is a surplus state, and a state with no local trade in the good may have no state goods entry at all (the trigger is then false). The run's world price says nothing about either. The tech rolls prove that `has_potential_resource` is true on undiscovered-only states, and `NOT num_potential_resources > 0` is what the docs say it is (0 with nothing discovered), so the third suspect is unlikely.

The new code uses `random = { chance = <script value> }` (vanilla: `common/on_actions/ip5_on_actions.txt`, `chance = chartering_the_stanitsas_chance`) and the world ratio R. `cwp_mining.1` stays reachable through the greenfield branch.

### Probe

Branch `probe/mining-supply` (fix/mining-supply plus one test-only on_action file, never land) logs every check to `debug.log` with the prefix `CWPMS`. The booking script is `~/forge/notes/mining-rework/shortage/probe-mining-supply.sh`; copying it into `~/forge/gui-checks/book/` runs it in the next GUI batch (it starts a game). What it logs, on the first monthly pulse for USA:

| Check | Expected if the new code works | What it says about the old bug |
|---|---|---|
| `random_list` with base 0: options `add = 90` and `add = 10`, 40 draws | A (if modifiers work on base 0) about 36 of 40 | A about 20 / 20: modifiers ignored (hypothesis A); a greenfield-shaped list (`0 + add 100` against `100`) with 0 wins confirms A |
| `sg:ferroalloys` in Ontario (producer) and Montana (undiscovered only): exists, `state_goods_pricier > 0.05 / 0.10 / 0.25`, `state_goods_cheaper > 0` | | Missing or never pricier: hypothesis B |
| Montana: `has_potential_resource`, `num_potential_resources > 0`, Tier >= 2 | yes, no | |
| World demand, supply and R thresholds for ferroalloys, rare earths, iron, copper (live script values) | demand > 0 and supply > 1 for iron and ferroalloys; R near 1 at start | |
| Manitoba (CAN, named nickel deposit, nothing discovered) with R forced to 2: ten greenfield pulses | a find, `cwp_mining_find_ferroalloy` set, `cwp_mining.1` for CAN | |
| Ontario with R forced to 2: `cwp_mining_grow_ferroalloy` | `num_potential_resources` up by the step (4 at 15 levels), region base and added set | |
| Each month: `cwp_mining_ratio_ferroalloys` stored yet | yes after the first yearly pulse | |

Console checks for a short probe launch by hand (debug mode, 1946 start):

1. `event cwp_mining.1 CAN` - the event still resolves (it needs `scope:cwp_mining_state`, so its trigger fails and nothing shows; no error.log line means the key is valid).
2. `explorer` - open the object explorer, then the global variables: after 1 January 1947 `cwp_mining_ratio_<good>` exists for 13 goods. Compare ferroalloys with the market panel (buy / sell orders).
3. `debugmarkets` - writes per-market goods data to the logs folder; sum consumption and production of ferroalloys and compare with the stored ratio.
4. In the explorer, Ontario's state region: `cwp_rg_ferroalloy_base` / `cwp_rg_ferroalloy` after the probe's growth call; the state's ferroalloy potential in the state panel up by the step.
5. `observe` and run to 1950 at speed 5, then `grep CWPMS debug.log` and `grep cwp_mining error.log` (no lines expected in error.log).

## R5: pool sizes from measured demand

`gen_resources.py` now (re)generates only the families in `REGENERATED` (ferroalloy, rare_earth_elements). Every other managed block (iron, copper, bauxite, lead, gold, lithium, oil, gas, platforms) is carried from the current map unchanged, because the shortage tables show no shortage for them.

| Family | Before (levels, 1946 discovered) | After | Rule |
|---|---|---|---|
| ferroalloys | 658 (128 discovered) | 1,632 (259 discovered), 2.48x | pool at 1990 rungs = 1.5 x measured 1990 demand: 1.5 x 69,491 / 64.1 per staffed level = 1,628; L2046 solved to 533 and spread over the deposit rows as before |
| rare earths | 571 (9) | 5,316 (9), 9.3x, every CWP2 block x the same factor | the pool covers 2046 demand at the measured 1980s growth: 28,128 x 1.064^56 / 169.6 per level (r8 + top process rung) = 5,226 |
| others | unchanged | unchanged | `sizing_basis.csv` records what they were sized on (a31fc3ae6) |

The rare-earth figure follows the instruction literally and is large: at the measured 6.4% a year, 2046 demand is about 32x 1990. If that is too much, lower `REE_GROWTH` or `REE_HORIZON` in `gen_resources.py` and re-run; R1 growth then covers the rest. Blocks grow from a median of 3 to about 28 levels, which also helps the AI's economy of scale (`bg_mining` `economy_of_scale_ai_factor = 3`).

`sizing_basis.csv` holds, per family, the world 1946 start levels its pool was sized on and the pool total. `--check` now also fails when:

- the start history of a family is more than 20% above its basis (ferroalloys at 99 against 52 would have failed); 20% below is a note;
- the map's ferroalloy or rare-earth blocks differ from what the generator computes (a stale map after a history change);
- the ferroalloy or rare-earth pool is below its demand target;

and, as before, when any 1946 mine has more levels than its state's discovered amount (all 1946 ferroalloy mines are covered: 99 built against 259 discovered).

## AI build priority (recommendation only, not built)

The diagnosis found 262-317 discovered rare-earth levels left unbuilt in able states in 1990 (China, Australia, the USA), with half the mines below 60% staffing while selling at 1.3-1.75x. More potential does not fix that. Recommended next step, as an A/B run, not in this branch: an `ai_value` block on `building_rare_earth_elements_mine` (and, if it helps, every pool-family mine) that adds weight while the good's world ratio is above 1.10, for example base 1000 plus 1000 x min(`cwp_mining_r_<good>` - 1, 2), reading the same global variable. Vanilla gives mines `ai_value` blocks (`03_mines.txt`: coal 1000 plus conditional adds, gold 5000); how strongly the AI responds is not documented, so measure H and staffing in the decade table before landing it. If staffing stays at 55-70%, look at the pops and qualifications of the states that hold the deposits instead.

## Measuring it

Re-run the diagnosis decade table (`~/forge/notes/mining-rework/shortage/scripts/tables.py`) on an observer run of this branch. Target through 1991: D/S <= 1.1 and H >= 0.5 for ferroalloys and rare earths, iron and bauxite pools unchanged (no growth while their R stays below 1.1).
