# Area notes: war refugees (`cwp_rf_`)

Built 24 December 2026 (sprint 2, task 15 piece d1). **Untested in game.** The return of ethnic kin (piece d2) is in `kin-return.md`, so that each piece can land alone.

| File | Holds |
|---|---|
| `common/scripted_effects/cwp_rf_effects.txt` | variable contract (header), quarterly loop, flight, return, the host's quarter |
| `common/scripted_triggers/cwp_rf_triggers.txt`, `common/script_values/cwp_rf_values.txt` | conditions, thresholds, formulas |
| `common/on_actions/cwp_rf_on_actions.txt` | one chain on `on_monthly_pulse` |
| `common/static_modifiers/cwp_rf_modifiers.txt` | four modifiers; states use `cwp_mig_refugee_housing` |
| `events/cwp_rf/cwp_rf_events.txt` | `.1` the host's decision, `.2` ten years in the camps, debug `.90`-`.92` |

## What the engine already does

- Market migration: devastation cuts a state's migration attraction (`state_region_devastation`: -200% at full devastation), so people leave for other states of the **same market**. It never crosses to another market.
- Mass migration crosses markets, but goes by culture, needs trade and 15% turmoil at home, a state with arable land as target, and at most one wave per culture in 48 months. War is no condition.
- `cwp_mig_` covers partitions, settlers, takeovers and expulsions, not fighting.

So flight from fighting over a border was missing. This system moves people only to another country, leaves alone any state with a `cwp_mig` flow, and does not start or need a mass migration. In a shared market both can run; there the engine's part is small (at most 0.5% of a state a week, usually far less).

## Rules

**Flight.** Every three months, for each country at war, up to three new home states (ten at once per country, 40 in the world): 10% or more devastation *from this war*, or turmoil 30% in a civil war. The largest culture of the state leaves (one culture, so that the same people can go home), civilians only. Share: 3%, 6% from 25% new devastation, 12% from 50%. It stops when 40% have left (two thirds of those still there). Devastation from before the war does not count: each state remembers its level when the war began, or from the start of the game (`cwp_rf_old_d`), and that level falls as the state recovers.

**Who qualifies in January 1946: nobody.** The start map carries the damage of 1939-45. Counting it, month one would have had people fleeing from 24 states of the Republic of China and 7 of the PRC (18%), 5 of the Indonesian republic (59%), the Dutch states (16%), and, once a war in Indochina begins, all of France (34%). With the rule above the first refugees come from states where battles are fought in the game. A battle adds at most 15 points, times the root of 1 million / population, so populous Chinese states need several.

**Destination.** Only over a land border of the home state itself: a neighbouring state of another country (or the part of the same state region that another country holds) that the home country borders on land, with open borders, not at war with the home country, under 35% devastation. A host whose remaining room (below) is at least 5% of the home state's people goes before any other. Among those the highest score wins: average living standard, +1 per million people of the host (20 at most), +10 if the culture already lives there (5%). Without the size a rich microstate won, filled up at once and left the big neighbour empty. A state without such a neighbour sends nobody abroad: as in most wars, its people flee inside the country, which the engine's own migration covers. Refugees over sea are not modelled.

**Room.** A host takes refugees up to 2% of its own population, and at most 1.5% of it in a quarter, over all home states together. Beyond that people stay: a home state keeps one host, because its record (`cwp_rf_n`, `_d`, `_h`) says where the people are and so where the way home starts. Only while fewer than 1,000 of its people are counted there, and nobody can follow, does the record end and the state choose again: at once if another host would take them, otherwise after half a year. Different home states of one country can have different hosts. No pair with ISR or PAL while `global_var:cwp_mig_exc_palestine` is not 1; the pair is tested at the start, on every quarter's flight and on every return, so a home state that changes owner is covered.

**Decision** (`cwp_rf.1`, once per case, at 0.5% of the people or 50,000, whichever is less):

| Option | Cost | Effect |
|---|---|---|
| Camps (default) | 2% of revenue while refugees are here, not in default | removes the housing penalty that this system gave (not the one from partitions); 50% go home every three months once home is safe, 15% from two years after the first of them fled (counted per home state, not per person) |
| Settlement | 5% of revenue for 24 months; lower middle class -2, intelligentsia +1 for 60 months | 6% go home every three months; after ten years the rest stay for good |
| Close the border | prestige -5% for 24 months, relations -20 | nobody else enters until the case ends; those here go home at 50% and 15% as from camps |

Ten years after the first flight, with camps and refugees left (at home there may be peace or not): `cwp_rf.2`. Citizenship (5% of revenue for 24 months) ends the case; keeping the camps costs 30% radicals in the community and lasts ten more years at most.

**Every case ends.** Ten years after a home state's first refugees left, those still here stay for good, with camps after twenty. If its war still goes on, a new case can open.

**Home is safe:** no war, devastation under 35%, turmoil under 25%, borders not closed.

**Endings.** One per large case when the last count closes: `war_refugees` `returned` or `stayed` (rows in `outcome-targets.tsv`). `stayed` if at least 1,000 people of any home state were left at its end, including when the host annexes the home state or loses the state that took them, or if the home states themselves disappeared.

**Why an own loop, not `cwp_mig_flow_start`.** Its flows have a fixed length and one direction, keep no count, fire the events about expulsion, and share one cap of 30 states that a world war would fill at once.

## Arithmetic against history

Rates per month, for reading; the script moves three times as many every third month.

| Case | Real | Rule |
|---|---|---|
| Afghanistan 1979-90 | 6.2m at the peak, about 40% of the people | 1-2% a month, but Pakistan (80m) and Iran (40m) together have room for 2.4m: too few, the price of the 2% cap |
| East Pakistan 1971 | 10m of about 65m (15%) in nine months; over 9m back by the end of February 1972 | 2% a month: 17% in nine months, 11m; India (about 560m) has room for 11m. Return 20% a month: 74% in six months |
| Rwanda 1994 | over 2m of about 7m within months; most back in late 1996 | 4% a month: 22% in six months; but the country is one state on our map and so has one host: Zaire (40m) or Tanzania (28m), room for 0.8m or 0.6m. All four neighbours together would have had 1.8m. About two years on, 5-20% a month |
| Ukraine 2022 | about 6m of 41m (15%) | 4% a month: 15% in four months, but the neighbours have room for about 1.5m: countries further away are not modelled |

Real floods came faster in the first weeks; the quarterly step smooths them. `move_partial_pop` takes literal shares, so flight uses a ladder (0.01% to 12%) rounded down and returns one (0.01% to 50%) rounded to the nearest rung: on average they run at the stated rate.

Sources: UNHCR, *The State of the World's Refugees* 2000, ch. 3 (East Pakistan) and ch. 10 (Rwanda); UNHCR, *Refugees* 108 (Afghanistan, 6.2m). The Ukrainian figure and the population bases are from general knowledge, not checked.

States that send or take refugees carry `cwp_rf_busy` (four months, renewed); the kin return skips them.

## What a launch must check

1. `event cwp_rf.91 BEL`, then `event cwp_rf.90 BEL` up to three months later: the home state logs a dump, its people drop about 3% (less if the neighbour's room is smaller), the neighbour's rise. The host should be France or another large neighbour, not Luxembourg. After 12 months the state counts as safe again and they return.
2. `cwp_rf.1` opens in the host with a number above 0, both country names and the costs; after "camps" the cost modifier is renewed quarterly and goes when they are home. `event cwp_rf.92 <host>` brings `cwp_rf.2` within three months.
3. `ordered_neighbouring_state` from a state region, a state stored in a variable, and a state destroyed while stored.
4. `cwp_rf.90` in January 1946 logs no home state; `is_land_adjacent_to_state` with a state saved in a trigger; `owner.average_sol` in a state value.
5. Observer run: which wars produce refugees at all (tune `cwp_rf_damage_unsafe`); number of cases, share returned, cost of the pulse in a large war.

Left out: a donor or United Nations contribution (no cheap hook), famine and pure repression as causes, more than one culture per state.

## Cost in game time

- People move every three months, in larger groups: the number of pops is the first suspect for slow late years, and each move can leave a new pop.
- Monthly work: one look at which countries have begun or ended a war. When a war begins, the damage of the country's states is noted once.
- Every three months: the states in the global list `cwp_rf_homes` (40 at most), and the states of countries at war. No search of all states.
- A state whose people no neighbour takes waits half a year (`cwp_rf_no_host`).
- Of each group at least 50 people move or none (`MIN` = 50 / share on every rung), and only the people who moved are counted. If all groups are too small for a return, one whole group goes. One home state has one host state and one culture.
