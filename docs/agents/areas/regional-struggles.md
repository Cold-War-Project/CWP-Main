# Regional struggles of the Cold War (`cwp_th_`)

Who leads the Middle East (`me`), Southeast Asia (`se`), Latin America (`la`) and Africa south of the Sahara (`af`), and why. Europe (`eu`), East Asia (`ea`) and South Asia (`sa`) have the monthly reading without an entry. Untested in game.

## What the player sees

- Four contextless entries, `je_cwp_th_<r>`: a bar with the shares of both sides, a map mode, a tooltip that lists every source of influence in a country, one button that opens the choice of policy. `me` and `la` open with the Cold War; `se` and `af` when at least as many governments of the region are sovereign as are colonies.
- Toasts when a country changes sides and when the lead of a region changes.

## The reading (each month, `cwp_th_tick`)

`cwp_th_west_points` and `cwp_th_east_points` (`common/script_values/cwp_th_values.txt`) add up points from things that already exist in the game: bloc, camp, pacts, aid, arms, relations, credibility, policy and the region's rule. Each source is one trigger in `cwp_th_triggers.txt`, used by the value and by the map tooltip. **Change a number in both places** (the value file and `cwp_th_map_*` in the text file).

A country joins a side 20 points ahead and leaves it under 5, after three months in a row. `cwp_th_region` follows the capital and is checked once a year.

| Region | Its own rule |
|---|---|
| Middle East | The richest wells, the owner of the canal and the strongest army weigh 2 more each |
| Southeast Asia | A communist government pushes its neighbors 10 points East, 20 while it is new; nothing where legitimacy is 50 or more and the communist movement under 10% |
| Latin America | `cwp_th_la_reputation` (0 to 100): exposed coups, wars and security aid raise it, development and restraint lower it; it takes up to 15 points from the West everywhere |
| Africa | One state, one vote; the first helper after independence has 15 points for ten years; colonies and minority rule on the Western side cost the West up to 15 points, half of that under a policy of restraint |

## Chapters

`empire` (se, af), `contest`, `west`, `east`, `neutral` in `cwp_th_<r>_lead`. A lead takes 12 months at 50% with the rival at 25% or less and is lost after 6 months under 40%; `neutral` takes 24 months. The entry closes with the Cold War only, because a concluded contextless entry can't be reopened, and records `th_<r>` (targets in `outcome-targets.tsv`).

Leading a region: Middle East influence +10%, prestige +5%; Southeast Asia prestige +5%, military goods -5%; Latin America prestige and influence +5%; Africa prestige +5%, leverage +10%.

## Policies

`cwp_th.20` to `.23`, one per region and superpower, at most once in 24 months. West: `doctrine`, `development`, `restraint`, `own` (pillars, counterinsurgency, security aid, minority governments). East: `clients`, `liberation`, `coexist`. What a policy does in a country is one modifier (`cwp_th_country_modifiers`). The money is one modifier for all policies (`cwp_th_policy_cost`).

## Answers and crises (`cwp_th_answer_effects.txt`)

When a country changes sides, the superpower that lost it is asked (`cwp_th.1`): demand, draw a line at the neighbors, open the intervention file, or accept. Limits: one question in 6 months per superpower, 18 per region, 60 per country, none for a state's first three years. A country that only leaves a side is a lighter question (2 months, 18 per region, 2) without the demand; if it joins the rival within three years, its old superpower is asked again.

A demand starts a crisis, at most one in the world: `.2` patron, `.3` challenger, `.4` patron, `.5` challenger's last word; each step raises the stakes (1 to 5). One proposal of neutrality per crisis (`.6`, `.12`), a neutral mediator (`.11`), and the country itself can declare neutrality (`.7`). Backing down costs 8 credibility and 5% prestige per step and 10 relations with every country that relies on our word. Nothing here starts a war. At `.5` the challenger may let the crisis die down for half the price in credibility. A crisis nobody answers cools after ten months. Recorded as `th_crisis`.

A courted country gets offers from both superpowers once in three years (`.8`, `.9`). When a major ally attacks a country of the four regions, its superpower restrains it or stands by it, and the region remembers for five years (`.10`).

## Contacts (`cwp_th_contacts_tick`, `cwp_thc.1` to `.4`)

Single events. After a crisis at stakes 4 or more a superpower may propose a direct line (a quarter less credibility lost in later crises). During such a crisis the challenger may get a private message (a secret bargain, one chance in four that it leaks). In quiet years both open exhibitions; the model home works only for the country with the higher standard of living.

## Names for other content (read only)

| Name | Scope | Meaning |
|---|---|---|
| `cwp_th_<r>_west`, `_east`, `_none`, `_lead` | global | shares 0 to 100, chapter flag |
| `cwp_th_tension` | global | world tension, 0 to 100 |
| `cwp_th_region`, `cwp_th_w`, `cwp_th_e`, `cwp_th_side`, `cwp_th_turned` | country | region, influence, side, side it left in the last 36 months |
| `cwp_th_policy_<r>`, `cwp_th_credibility` | superpower | policy flag, 0 to 100 (normally 50) |
| `cwp_th_in`, `cwp_th_on_west_side`, `cwp_th_on_east_side`, `cwp_th_uncommitted`, `cwp_th_turned_recently`, `cwp_th_is_courted`, `cwp_th_led_by` | triggers | first section of `cwp_th_triggers.txt` |
| `cwp_th_policy_<r>_sgui` | scripted gui | opens the choice of policy |

Guard reads with `has_global_variable` or `?=`.

## Levers

- Too many crises: the limits in `cwp_th_ask_in`, then the weight of option a in `cwp_th.1`. One ending dominates: option weights in `.2` to `.6`.
- Too much stays uncommitted: lower the 20 in `cwp_th_read_side`. Sides flicker: raise the three months or lower the 5.
- One camp always leads a region: the region block at the end of the two point values, then the option weights of the policy events.
