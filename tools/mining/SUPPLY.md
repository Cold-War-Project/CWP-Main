# Mined-good supply: discovery and growth that follow demand

Jack, 7 Dec 2026: "ferroalloys and rare earth elements are frequently in shortage. Let's make sure that the greenfield and brownfield discovery pulses are properly keeping up with demand so that they never end up in shortages." One general rule for every mined family, no per-state patches.

The diagnosis behind this (two CWP2 observer runs to 1991) found three causes: the ferroalloy pool was too small for the demand the economy produces, the greenfield pulse never fired, and the brownfield pulse did not respond to price. Rare earths also suffer from AI build and staffing lag, which this change does not touch (see "AI build priority" below).

What changed:

| Part | Where | What |
|---|---|---|
| R1 demand-driven growth | `gen_pulse.py` | Full, staffed mines of a good in world shortage discover their remaining pool every year, then grow their potential with `change_resource_potential`, up to a Tier-dependent ceiling per state region |
| R2 pulse fix | `gen_pulse.py` | The `sg:<good> state_goods_pricier` price gate and the weighted `random_list` are gone; greenfield and brownfield use the world demand/supply ratio and `random = { chance = <value> }` |
| R5 pool sizes | `gen_resources.py`, `sizing_basis.csv` | Ferroalloy pool sized from measured 1990 demand, rare earths 2.5x their CWP2 pool; `--check` fails when the start history drifts above what a pool was sized on |

## The demand signal R

Once a year, `on_yearly_pulse` (no scope) runs `cwp_mining_world_ratios`, which stores per mined good

```
R_orders(good)      = sum over every_market of mg:<good>.market_goods_buy_orders
                    / max(1, sum over every_market of mg:<good>.market_goods_sell_orders)    at most 3
R_consumption(good) = sum over every_market of mg:<good>.market_goods_consumption
                    / max(1, sum over every_market of mg:<good>.market_goods_production)     at most 3
R(good)             = max(R_orders, R_consumption)                                           at most 3
                      but 0 while world buy orders <= 100                                    (volume floor)
```

in the global variable `cwp_mining_ratio_<good>`. State-scope code reads it through `cwp_mining_r_<good>` (0 before the first yearly pulse). `cwp_mining_steps_<good>` = floor((R - 1) / 0.05), from 0 to 15.

**Volume floor** (`R_FLOOR = 100` in `gen_pulse.py`): R counts only while the world's summed buy orders for the good exceed 100. Below that it is 0, so nothing reads as a shortage. Without the floor, a good with a few buy orders and no supply reads R at the cap: in the January 1946 probe, rare earths read R(orders) > 2 with no mine built. For scale, 1946 ferroalloy demand is about 3,100 and iron over 100,000, so the floor only mutes goods with almost no market at all. Rare earths already pass it in January 1946 (probe 3: buy orders above 100, R above 2 with no mine built); that is intended, since a good with demand and no supply should open greenfield deposits. Lithium is muted until its consumers appear.

Why the larger of two ratios: each is diluted in its own way, so taking the larger keeps either from hiding a shortage (coordinator, 7 Dec 2026).

- Consumption is probably capped by what is actually supplied, so in a shortage R_consumption may hardly rise above 1, while buy orders keep the unmet demand.
- A market's buy orders include its exports and its sell orders its imports (`market_exports_reliance` in the script docs). World trade volume X therefore sits on both sides and R_orders reads (C + X) / (P + X), damped towards 1 when much of the good is traded.
- The probe of 7 Dec 2026 (`~/forge/gui-checks/done/20261207-0420-mining-supply/probe.txt`, January 1946) shows both effects. For ferroalloys, iron and copper, R_orders was below R_consumption: ferroalloys read 1.0-1.1 from orders and above 1.1 from consumption. For rare earths it was the other way round.

Why the world total and not each state's own market: a mining state's market exports the good, so its own ratio reads as oversupply exactly where the mines are, even in a world shortage. The world ratio follows the shortage the diagnosis measured (its D/S column), and it is one number per good, so the yearly cost is about 13 goods x the number of markets.

| Name | Kind, scope | Verified in |
|---|---|---|
| `min = <script value>` as a running clamp (gives the max of two values) | script value | vanilla `script_values/negotiation_values.txt` (`max = movement_max_factor`), `tsarpoints_values.txt` |
| `every_market` | iterator, global list of markets | `Claude-Vic3-Modding-Guide/reference/iterators.md` (1.15 script docs); vanilla `any_market` in `journal_entries/00_opium.txt` |
| `mg:<good>` with `?=` | link market -> market_goods | `reference/event_targets.md`; vanilla `script_values/ip5_je_values.txt` (`market ?= { mg:transportation ?= { add = market_goods_buy_orders } }`) |
| `market_goods_buy_orders`, `market_goods_sell_orders`, `market_goods_consumption`, `market_goods_production` | market_goods triggers used as values | `reference/triggers.md`; vanilla `script_values/ip5_je_values.txt` (`mg:transportation ?= { add = market_goods_buy_orders }`) and `script_values/00_gfx_route_graphics_values.txt` (`mg:small_arms = { add = market_goods_sell_orders }`), `treaty_articles/13_goods_transfer.txt` (`add = market_goods_consumption`, `value = market_goods_production`) |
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

**Greenfield**: the state has a pool of the family (`has_potential_resource`), no mine, an owner at Tier >= 2, and R > 1.10. Chance 100 x G / (G + 100) with G = Tier + 2 x steps: about 7% a year at Tier 4 just above R 1.10, 25% at R >= 1.75. States that already have discovered but unbuilt potential also roll; the old "nothing discovered" condition is gone.

**Named-deposit event**: a greenfield success in a named deposit (deposits.csv `event`) fires `cwp_mining.1` for the owner when the state region had no discovered potential of the family at the 1946 start (`cwp_mining_known_1946_<family>`, a list generated from the map that `gen_resources.py` writes) and has not had the event yet (region variable `cwp_mining_find_<family>`, so a split region fires once). `num_potential_resources` cannot make this test: it counts undiscovered potential too (probe, 7 Dec 2026: Manitoba and Montana, with only undiscovered ferroalloys on the map, read > 0 in January 1946). A region whose deposit the engine found first still gets the event on its first greenfield success.

Tier is unchanged: the number of the family's extraction technologies the owner holds (`cwp_mining_tier_<family>`, tables at the top of `gen_pulse.py`). The technology discovery rolls are unchanged.

Every family in `gen_pulse.py` `FAMILIES` follows the rule, including oil rigs, gas wells and platforms (their blocks are depletable; growth there acts as reserve growth). Removing a family from the rule means taking it out of that table's pulse.

## R2: why the old pulse was inert

The diagnosis found that no `cwp_mining_find_*` variable was ever set (greenfield never fired) and that brownfield discovery was the same for ferroalloys at +40-60% price as for iron below base. Two probes (7 Dec 2026, `~/forge/gui-checks/done/20261207-0420-mining-supply/` and `20261207-0520-mining-supply-2/`) and the review of the second one settled the causes:

1. **Greenfield was killed by the "nothing discovered" condition, not by the price gate.** The old greenfield limit held `NOT = { "num_potential_resources(bt:<mine>)" > 0 }`. `num_potential_resources` counts undiscovered potential too: Manitoba and Montana, with only undiscovered ferroalloys on the map, read > 0 in January 1946. So the condition was false in every state that had a pool, and the branch never ran. The price gate was open there: Montana read `state_goods_pricier > 0.25` for ferroalloys.
2. **The flat brownfield rate comes from the price gate.** The price steps read `sg:<good> state_goods_pricier`, the price in the state itself. A mining state is a surplus state: Ontario, the largest 1946 ferroalloy producer, reads `state_goods_cheaper`. In the states that hold mines the steps stayed at 0, and brownfield ran at its Tier-only weight whatever the world price.
3. **Ruled out: the weighted `random_list` with base weight 0.** An option written `0 = { modifier = { add = 90 } }` won at least 30 of 40 draws against `add = 10`, so the modifier works on a zero base.

The new code drops both conditions:
- Greenfield is gated by the world ratio R and Tier only.
- The named-deposit test uses a list of the regions known in 1946 (see "Named-deposit event" above).
- Brownfield steps come from R.
- Rolls use `random = { chance = <script value> }` (vanilla: `common/on_actions/ip5_on_actions.txt`, `chance = chartering_the_stanitsas_chance`).

### Probe

Branch `probe/mining-supply` (fix/mining-supply plus test-only files, never land) logs to `debug.log` with the prefix `CWPMS`, and ends every run with 50 filler lines so that the real lines are written out before the game stops. The booking script is `~/forge/notes/mining-rework/shortage/probe-mining-supply.sh`. Copying it into `~/forge/gui-checks/book/` runs it in the next GUI batch, which starts a game.

| Check | Expected |
|---|---|
| USA granted `industrial_shaft_mining` and `tunnel_boring` (it starts with `bucket_wheel_excavators`): ferroalloy Tier, then ten greenfield pulses at forced R 2 in Montana (named deposit, undiscovered only, not on the 1946 list) | Tier >= 2; chance >= 20; a find; region variable `cwp_mining_find_ferroalloy` set; `cwp_mining.1` logs from its own `immediate` |
| Ontario with R forced to 2: `cwp_mining_grow_ferroalloy` | potential up by the step (4 at 15 levels); region base and added set (confirmed in probe 2) |
| Stored R after calling `cwp_mining_world_ratios` directly, with R(orders), R(consumption) and the volume floor | stored R >= both ratios; the floor mutes only goods with world buy orders of 100 or less (rare earths already pass it in 1946) |
| First pulse after 1 January 1947 (the real yearly pulse): stored R for coal, iron, oil and natural gas | thresholds 0.9 / 1.0 / 1.1 / 1.3 / 1.5; coal or iron above 1.1 means growth starts there (see review section 2) |

Console checks for a short probe launch by hand (debug mode, 1946 start):

1. `event cwp_mining.1 CAN` - the event still resolves (it needs `scope:cwp_mining_state`, so its trigger fails and nothing shows; no error.log line means the key is valid).
2. `explorer` - open the object explorer, then the global variables: after 1 January 1947 `cwp_mining_ratio_<good>` exists for 13 goods. Compare ferroalloys with the market panel (buy / sell orders).
3. `debugmarkets` - writes per-market goods data to the logs folder; sum buy and sell orders of ferroalloys and compare with the stored ratio.
4. In the explorer, Ontario's state region: `cwp_rg_ferroalloy_base` / `cwp_rg_ferroalloy` after the probe's growth call; the state's ferroalloy potential in the state panel up by the step.
5. `observe` and run to 1950 at speed 5, then `grep CWPMS debug.log` and `grep cwp_mining error.log` (no lines expected in error.log).

## R5: pool sizes from measured demand

`gen_resources.py` now (re)generates only the families in `REGENERATED` (ferroalloy, rare_earth_elements). Every other managed block (iron, copper, bauxite, lead, gold, lithium, oil, gas, platforms) is carried from the current map unchanged, because the shortage tables show no shortage for them.

| Family | Before (levels, 1946 discovered) | After | Rule |
|---|---|---|---|
| ferroalloys | 658 (128 discovered) | 1,632 (259 discovered), 2.48x | pool at 1990 rungs = 1.5 x measured 1990 demand: 1.5 x 69,491 / 64.1 per staffed level = 1,628; L2046 solved to 533 and spread over the deposit rows as before |
| rare earths | 571 (9) | 1,465 (9), 2.57x, every CWP2 block x the same factor (2.44, rounded, at least 1 level) | 2.5x the CWP2 pool (target 1,428), the same multiple as ferroalloys |
| others | unchanged | unchanged | `sizing_basis.csv` records what they were sized on (a31fc3ae6) |

The map pool does not have to cover 2046 by itself: R1 grows full rare-earth mines whenever world demand outruns supply, up to the Tier ceiling of their region (3x the region's base at Tier 5), so R1 covers the rest. For scale, covering 2046 from the map alone at the measured 1980s growth (6.4% a year, 28,128 x 1.064^56 / 169.6 per level at the top rung) would take about 5,200 levels. The multiple is `REE_POOL_MULTIPLE` in `gen_resources.py`. Blocks grow from a median of 3 to about 7 levels.

`sizing_basis.csv` holds, per family, the world 1946 start levels its pool was sized on and the pool total. `--check` now also fails when:

- the start history of a family is more than 20% above its basis (ferroalloys at 99 against 52 would have failed); 20% below is a note;
- the map's ferroalloy or rare-earth blocks differ from what the generator computes (a stale map after a history change);
- the ferroalloy or rare-earth pool is below its demand target;

and, as before, when any 1946 mine has more levels than its state's discovered amount (all 1946 ferroalloy mines are covered: 99 built against 259 discovered).

## Discovery timing: findability classes and the offshore gate

The two shared CWP2 runs to 1991 (07fef5454, b66e35e3d; `~/forge/notes/mining-rework/outcomes/`) opened several frontier deposits decades early: North Sea UK and Norway platforms in 1950-55 (history 1965-71), Haltenbanken in 1950 in one run (1980s), Simandou in 1946 and 1951 (1990s). Simandou did not start discovered: Guinea's iron block was 0 / 104 on the map, and one engine roll in December 1946 found 61 levels. (OUTCOMES.md §M5 pools rigs and platforms for oil, so its offshore "at start" cells are onshore rig finds; the per-block table is `discovery_timing.md` beside it.)

Rule (no dates): the engine's random discovery is kept rare for hard-to-find deposits, and the pulse opens them when the world needs the good or the owner has the technology.

- **Engine rate.** `BASE_RESOURCE_DISCOVER_CHANCE` 0.02% a day per state, so about 0.073 x `discover_chance_mult` finds a year. Measured in the two runs: 2,264 blocks at mult 1.0 gave 0.075 a year, mult 0.25 gave 0.024, mult ~0.5 gave 0.034. `airborne_geophysics` and `three_dimensional_seismic` each add +25% (`country_resource_discovery_chance_mult`). One find takes 20-50% of the undiscovered amount (60% seen at Simandou).
- **Findability classes** (`gen_resources.py` `FINDABILITY`, from deposits.csv `findability`): known 1.0, remote 0.25 (was 0.5), blind 0.08 (was 0.25); floor 0.05. A block's mult is the undiscovered-weighted mean of its rows, the cap-sized rest counting as known. The classes now apply to every metal family's block that has deposit rows; amounts stay frozen (R5), only the mult is regenerated.
- **Offshore gate** (`gen_pulse.py` `OFFSHORE`, deposits.csv `offshore_water`): a platform block with a row unknown in 1946 keeps mult 0.01. It is found by `cwp_mining_offshore_frontier`, a yearly roll that opens only once the owner holds `offshore_extraction` (shelf) or `semi_submersible_platforms` (deep or harsh water: North Sea UK and Norway, Haltenbanken, Campos, North West Shelf). Chance = 32 x the class mult (known 32%, remote 8%, blind 3% a year), until the region's first find; after that the brownfield pulse finds the rest.
- **Start state.** A state whose rows of a family are all unknown in 1946 and that has no 1946 mine of it starts with nothing discovered (`--check` error otherwise). Every such block already met this, Simandou included, so no discovered amount changed.
- **Shortage still opens them early.** Greenfield (R > 1.10, Tier >= 2) is unchanged and ignores class and gate: at Tier 3 and R 1.2 it is about 10% a year. An early opening then has a visible cause (a world shortage of the good).

Expected first-find year from 1946 (mean / median; integrated with the class rate, +25% from 1958 and +50% from 1985 for the discovery technologies; offshore gates assumed held from 1950 for shelf and 1970 for deep water, which is an assumption to check against tech dates in the next shared run):

| Class | Mult | Rate a year | No shortage: mean / median, found by 1991 | Shortage from 1960 (greenfield ~10%/yr): median | History (unknown-in-1946 rows): median / mean | Runs at the old mult (finds, median gap) |
|---|---|---|---|---|---|---|
| known | 1.0 | 0.073 | 1958 / 1955, 98% | - | - | known_undeveloped rows, mostly discovered at start |
| remote | 0.25 | 0.018 | 1989 / 1979, 63% | 1964 | 1965 / 1966 (44 metal rows) | 0.5: 78 finds, +3 y; 16 more than 15 y early, 17 late |
| blind | 0.08 | 0.006 | 2066 / 2034, 27% | 1966 | 1965 / 1977 (12 metal rows) | 0.25: 13 finds, -12 y; 6 more than 15 y early |
| old remote | 0.5 | 0.037 | 1969 / 1964, 86% | - | | |
| offshore shelf, remote | 0.01 + 8% after `offshore_extraction` | | 1962 / 1958, 97%; 0.3% before the gate | | 1965 / 1969 (18 rows) | 0.5: -3 y over all platforms |
| offshore shelf, blind (Campeche) | 0.01 + 3% | | 1982 / 1972, 72% | | 1976 | |
| offshore deep, remote (North Sea, Haltenbanken, NW Shelf) | 0.01 + 8% after `semi_submersible_platforms` | | 1981 / 1978, 83%; 2.0% before the gate | | 1965-71 North Sea, 1980s others | 0.5: North Sea 1950-55, Haltenbanken 1950 / 1986 |
| offshore deep, blind (Campos) | 0.01 + 3% | | 2001 / 1992, 49% | | 1974 | 0.25: never / 1984 |

Reading the table:

- Without a shortage, remote and blind deposits now open later than history (median 1979, and blind mostly after 1991). With a shortage of their good from about 1960, the greenfield roll brings both to the mid-1960s, where history has them. Families with a glut (iron and bauxite in the runs, R below 1) keep their frontier mostly closed, which is what the price says.
- The early tail is what changed. At the old remote 0.5, P(find by 1955) was 28% for every remote deposit, Simandou included; at 0.25 it is 15%, and an offshore deposit is 0.3-2.0% before its technology.
- Offshore deep water depends on when owners research `semi_submersible_platforms` (era 5). If the next run shows leaders getting it after 1975, North Sea finds land after 1980; then the gate, not the class, is the lever.
- Not changed: shale and oil-sands rows share the conventional rig and gas-well blocks (already discovered in most states), so their timing stays with the shale roll (`shale_gas_fracturing`).

Measure: per-block first-find year in the next shared run (`~/forge/notes/mining-rework/outcomes/scripts/timing/step1.py` with the build's map ref), against the table, plus the year each platform owner gets the two offshore technologies.

## AI build priority (recommendation only, not built)

The diagnosis found 262-317 discovered rare-earth levels left unbuilt in able states in 1990 (China, Australia, the USA), with half the mines below 60% staffing while selling at 1.3-1.75x. More potential does not fix that. Recommended next step, as an A/B run, not in this branch: an `ai_value` block on `building_rare_earth_elements_mine` (and, if it helps, every pool-family mine) that adds weight while the good's world ratio is above 1.10, for example base 1000 plus 1000 x min(`cwp_mining_r_<good>` - 1, 2), reading the same global variable. Vanilla gives mines `ai_value` blocks (`03_mines.txt`: coal 1000 plus conditional adds, gold 5000); how strongly the AI responds is not documented, so measure H and staffing in the decade table before landing it. If staffing stays at 55-70%, look at the pops and qualifications of the states that hold the deposits instead.

## Measuring it

Re-run the diagnosis decade table (`~/forge/notes/mining-rework/shortage/scripts/tables.py`) on an observer run of this branch. Target through 1991: D/S <= 1.1 and H >= 0.5 for ferroalloys and rare earths, iron and bauxite pools unchanged (no growth while their R stays below 1.1).
