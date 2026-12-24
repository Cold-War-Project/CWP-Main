# Economy overhaul (branch of 23 December 2026)

One commit per part, so each part can be taken or left. **Nothing here has run in game.** Each part names what a launch or an observer run must check. Compare every run with a baseline of `next-patch` itself: the released population curve has never been run on its own.

Nine observer runs to 1991 ("Set C": control, stack1, stack2, three each) are the evidence behind the numbers.

## Pages of this overhaul

| Page | Part |
|---|---|
| this page | the five repairs, and the building budget of schooled farming countries |
| [economy-overhaul-planning.md](economy-overhaul-planning.md) | planning burden of command economies |
| [economy-overhaul-five-year-plan.md](economy-overhaul-five-year-plan.md) | the Five-Year Plan entry: the plan's priority, and a planning ministry for players |
| [economy-overhaul-oil.md](economy-overhaul-oil.md) | concessions, field yields, cartel and energy repairs |
| [economy-overhaul-trade.md](economy-overhaul-trade.md) | tariff rounds, customs unions, trade preferences between two countries, foreign ownership, trade centers for new countries, transit rights, deliveries of missing inputs, taxes of new countries |
| [economy-overhaul-food.md](economy-overhaul-food.md) | food shortfalls, famine, improved seed |
| [economy-overhaul-health.md](economy-overhaul-health.md) | village health workers, disease outbreaks |
| [economy-overhaul-development.md](economy-overhaul-development.md) | development strategies, land reform, commodity swings |
| [economy-overhaul-poor-giants.md](economy-overhaul-poor-giants.md) | why China and India do not grow: Traditionalism, landlords, idle savings, development planning |
| [collective-farms.md](collective-farms.md) | collective farms, state farms, forced collectivization, household contracting, leaving the collectives |
| [economy-overhaul-living-standards.md](economy-overhaul-living-standards.md) | Latin American start wages, pensions and taxes; Britain against the USA; values for the new living standards scale |

## A. Births slow where farmland runs out

`cwp_demog_transition_crowded_ceiling` (`cwp_population_values.txt`). Rule, replay and pass marks: [population.md](population.md), "Crowded ceiling".

## B. Idle treasuries build

Two parts, both for a market economy with more money than its reserve limit, a surplus, a GDP of at least 2 million, no idle builders and no patrimonial elite:

1. **A sector each month** (two above 40 million people, never two at once in one state), queued directly by `cwp_ai_idle_treasury_construction_backstop` in `common/scripted_effects/cwp_ai_effects.txt`. From 1.5 times the limit and with at least a tenth of its income left over, no loans, debt under a quarter of its limit and fewer than 60 government levels queued. This is the older backstop for command economies, now for both.
2. **A floor under the target**, the last step of `wanted_construction_output` in `common/ai_strategies/00_default_strategy.txt`: what the country builds now plus the points its surplus would pay for (2250 a week each), at most half as much again. The addition is zero at the limit and full at 1.5 times. It keeps the AI from cutting the added sectors while the treasury is over its limit and the budget in surplus.

**Why countries hoarded** (combined build 5a096d598, February 1958; that build had the first version of this repair, which added up to `fixed_income / 16800` points to the target above twice the limit):

- **The building queue had no place for a construction sector.** The vanilla AI stops queuing government buildings at 1 plus 5% of its construction output (`00_ai.txt`, `CONSTRUCTION_MAX_NUM_GOVERNMENT_BUILDING_CONSTRUCTIONS_*`), and a sector takes one of those places. The hoarders were all at that limit, with offices, barracks and universities ahead. Countries that spend their money were far below it (USA 0 of 182, Germany 1 of 35, Japan 5 of 48). A poor country has little construction, so few places, so little construction. Which buildings the engine counts is our reading.
- **The target asked for no more.** It says how much a country of this size should build, whatever it earns, and the hoarders had reached it. So sectors had no priority for the few places.

| Country | Treasury / GDP | Income left over | Builds (points) | Target (approximate) | Places used |
|---|---|---|---|---|---|
| Egypt | 67% | 38% | 68 | 56 | 4 of 4.4 |
| Indonesia | 66% | 43% | 148 | 139 | 8 of 8.4 |
| India | 59% | 29% | 240 | 242 | 14 of 13 |
| Burma | 51% | 15% | 56 | 50 | 3 of 3.8 |

Austria and North Vietnam (`DAI`) held 33-39% with about a fifth of their income left over, so the repair reaches them too. Pakistan, Colombia, Thailand and French West Africa held as much but spent nearly all their income or more. No rich country hoarded.

**What did not hold India back:** it had 43 fully staffed construction sectors and no idle builders; a point cost 11% more than at base prices, so materials were there; and 257 million of its people of working age were peasants.

**What the repair does not fix: what India builds.** From January 1950 to February 1958 it built about 79,000 points: telecommunications 21%, railways 16%, government offices 12% (94 of them), skyscrapers 9%, universities 5%. Factories, power plants, mines and plantations got about a quarter. Textile mills stayed at 104 and food plants at 76. More builders shorten the queue and make places in it (5% of points), but India will not leap from this alone. The mix is the subject of [economy-overhaul-poor-giants.md](economy-overhaul-poor-giants.md).

- **Pass:** by 1958 India, Indonesia and Egypt each leave under 15% of income unspent (the monthly sector stops at about 10%) and build at least a third more than in the table; India's GDP per head in 1970 at least 15% above the baseline with no overlap; at most one more country in default by 1970; the USA, Britain, France and Germany within 5%. Treasuries should settle near 1.5 times the limit, about 30% of GDP, not at the limit.
- **Launch check:** no error lines on `modifier:country_construction_add` in the strategy file; within a year of reaching 1.5 times the limit, India has a construction sector in its government queue.
- **Watch:** the floor may flicker, because `has_wasted_construction` changes from week to week; if that trigger also counts an unused private share, it switches off both parts. If sectors are built and removed in turn, replace the test with a yearly flag.
- **Risk: Turkey.** It went from 14 sector levels in 1950 to 239 in 1958 and used a seventh of them; Brazil had 110 and used about 60%. Without this branch Turkey had 13 in 1956 and 45 in 1962. The cause is open: most of its levels stand in small provinces, where the backstops don't build, so the engine's own AI put them there, far above its target. Turkey had 2.9 times its limit in 1950, so the first version may have started it. Both parts now stop while builders stand idle, and so does the older private-queue backstop `cwp_ai_construction_backstop`. Check Turkey and Brazil first; if they overbuild again, take out the floor and keep the monthly sector.

### Slow growers in the combined run

Mostly older than this branch. GDP in February 1958 (millions; growth since the start), combined run against a run with no sprint feature in it (a8a767bc6): India 92.7 (+2%) against 91.9 (0%), Yugoslavia 8.5 (+10%) against 7.8 (-1%), Philippines 8.3 (+15%) against 7.0 (+3%), Finland 8.9 (+6%) against 10.5 (+25%). One run each, so chance, this branch or another sprint branch could be behind any difference.

- **India** loses a quarter or more of its GDP when Pakistan leaves. From then to 1958 it grew about 37% against 56%, from a higher low point, and both runs end level.
- **Finland** has been 10-25% lower since 1951. The cause is open, and this branch may have a part in it. It changes nothing in Finland's start data, and it is not idle money: Finland has none.
  - In January 1950 Finland spent 81,000 a week on construction from an income of 55,000 and went into debt. By 1958 it had lost all ten universities, three shipyards and two of its five sectors. The other run kept eight universities. The rule for schooled farming countries (below) can add only 2-3 points to its target, so it is not the main cause of that.
  - Parts of this branch that reach Finland later: the common market no longer gives members +5% output (834c4a058), and the tariff round.
  - From another branch: the combined build starts Finland with fewer private owners (87 levels owned from financial districts instead of 137). Poland, Czechoslovakia, Turkey and Austria lose a larger share and grow faster than in the other run, so this alone does not explain it.
  - It may be chance. Across 57 countries the two runs differ by a factor of 0.7 to 2.2, and Norway, Portugal and Switzerland are as far down.
- **South Vietnam's -36%** is the partition: `VNM` holds all Vietnam in 1946 and only the Mekong from 1947. From 1948 it doubles, and it ends above the other run (3.5 against 2.8).

## C. The planner builds a whole economy

`cwp_ai_planned_economy` and its passes in `common/scripted_effects/cwp_ai_effects.txt`; caps generated by `python3 -m tools.labour_density planner --write`.

- **Electricity first** (`cwp_ai_plan_power`, taken from `econ/command-growth`): the USSR paid 1.38 to 1.58 times the base price from 1976 to 1991.
- **New on the list:** copper, bauxite, lead, sulfur, wood, media and professional services (factories now buy them); services and telecommunications are local goods, priced per state, so they have their own pass (`cwp_ai_plan_local_industry`).
- **Consumer electronics** is planned only in the consumer pass, which runs while the treasury is idle; it was in both lists.
- **Planned economies inside another country's market** (the Soviet satellites) now plan too, with half the monthly allowance.
- **The Era of Stagnation entry** counts only years in which peasants are under 40% of the people. Replayed on the nine runs it opens in 1968-84 in eight, instead of 1949-53. See [ebloc.md](ebloc.md).
- Left out of `econ/command-growth` on purpose: no glut feeding (it goes with the collapse of Soviet construction in stack2), plant concentration (no gain) and the automatic social wage.
- **Pass:** USSR electricity at or under 1.35 of base in 1970-90; copper, bauxite and lead within 30% of base; no stagnation entry before 1960 and one by about 1985 in most runs; Soviet construction goods per sector no lower than the baseline; no slower monthly tick.
- **Launch check:** no error lines from the planner in a month as the USSR (observer), and one satellite under command law with `cwp_ai_plan_cap_final` set.

## D. People buy medicines

`popneed_healthcare` ("Medicines") in `common/pop_needs/`, from wealth 12 in `common/buy_packages/`. The amount at each wealth level is taken in proportion from that level's other needs, so no wealth level costs more than before. Medicines are the main good, services the weak substitute.

| Wealth | 12-17 | 18-22 | 25 | 30 | 35 | 40 | 50 | 60 | 70 and up |
|---|---|---|---|---|---|---|---|---|---|
| Amount | 1 | 2 | 4 | 8 | 15 | 32 | 100 | 260 | 1.3% of the package |

- **Pass:** world medicine price between -30% and +45% of base to 1990; population within 1% of the baseline.
- **Risk:** shortage around 1960-70, when medicines already sold 22-28% above base. First remedy: cut the amounts at wealth 18 to 30. Second: raise the output of the era-2 and era-3 methods.
- **Launch check:** the needs panel of a pop in a closed market (Tibet) shows the need and no unmet-need penalty; the name reads "Medicines".

## E. Shops that pay

**Why shops did not grow.** In nine runs an American shop worker earned 0.28 to 0.37 a week in 1970 and about 0.40 in 1990 (game money). At base prices a shop on its best method made 0.26 a worker, so shops stood still and services rose to 55% above base. The two restaurant methods made 0.25 and 0.34, so almost nobody used them.

| Method | Era | Services | Value a worker, before | now |
|---|---|---|---|---|
| Corporatized Services | 2 | 100 | 0.26 | 0.26 |
| **Chain Stores** (new, `consumer_credit`) | 3 | 130 | – | 0.42 |
| **Barcode Checkouts** (new, `universal_barcode_system`) | 6 | 160 | – | 0.53 |
| Gig Economy | 8 | 140 -> 190 | 0.39 | 0.66 |
| AI Agent Services | 11 | 170 -> 230 | 0.49 | 0.87 |
| Restaurants | 1 | 40 -> 50 | 0.25 | 0.42 |
| Franchise Restaurants | 4 | 80 -> 100 | 0.34 | 0.65 |

- **Offices get customers.** From era 4 (one aircraft method from era 3) the main methods of electronics, computers, semiconductors, aircraft, cars, medicines and engines buy professional services worth about 5% of their inputs, 10% from era 6, in place of another input of the same value. World offices sold at 60% under base in 1990.
- **The first chip plant** (`pm_discrete_semiconductors`) buys a sixth less: value a worker 0.5 -> 0.82, so market economies can start the ladder.
- The new methods reuse existing icons.
- **Pass:** services under 30% above base in 1990 (55% before); at least half of US shop levels on Corporatized Services or newer by 1970; restaurants in use; US service jobs up; professional services above -35% in 1990, and under +30% in the Soviet market; US and Soviet GDP no more than 5% down.
- **Watch:** staples got cheaper to supply, so check that services do not fall under -30% in the 1950s (they start 20% under base). If they do, move Chain Stores to 120 services.

## Schooled farming countries build more

`wanted_construction_output`: the cap on budget-funded construction is about 14% of GDP instead of 7% while a market economy is at least half literate, over 40% peasant, solvent, with debt under 15% of its limit and no patrimonial elite. In the test runs that is Korea, Thailand and the Philippines. Expected: about one point of growth a year. **Test after B, not with it** (the combined build had both, so its numbers can't separate them). **Pass:** Korea's and Thailand's GDP per head grows 0.7 points a year faster by 1970; median debt under 0.2 of the limit.
