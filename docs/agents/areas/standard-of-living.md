# Standard of living

Jack, 24 Dec 2026: players report that SoL is too high at the start and all game long; make it dynamic and match history.
Branch `claude/project-thread-jm00q8`. **One start test (1b5f2689d); the corrections after it are not launched yet.** Everything marked "calculated" comes from moving the pops of
real saves to the new rules offline, not from a run.

## What was wrong (measured in 0.3.0 saves)

- The world average was 21 in July 1946, the same as the United States (23) and India (22). Poland and East Germany stood at 26.
- Three quarters of mankind are subsistence peasants, and each got a SoL bonus of 3 plus up to 15 "own produce" on top of
  the wealth that income already gave. Indian peasants with wealth 8 showed SoL 23 in 1956; Polish peasants with wealth 13
  showed 31, twice a Polish factory worker.
- The bonus grew as their income was cut, so SoL did not move with the economy: India stayed at 22-25 and the USSR at 25-26
  from 1946 to 1991.
- One level of wealth cost half of what it costs in the base game from level 25 up, so rich countries ran to 45-52 by 1991.
- Minimum expected SoL stopped at 10 for workers for the whole century (the base game's technologies that raise it are
  not in our tree), so practically nobody was ever below it.

## The rules now

1. **Peasants' SoL is their wealth.** No own-produce bonus.
2. **Wealth scale.** Levels 1-8 of `common/buy_packages` are unchanged; each level above costs 11% more than the last
   (`tools/sol_scale/rescale_buy_packages.py`). A household with a given income buys the same goods and has the same
   political strength as before; only the number changes: old 14, 18, 22, 27, 35, 45 are new 12.7, 15.6, 19.1, 22.9, 29.7, 38.2.
   The file is generated. If the old table changes in a merge (the economy branch adds medicines), rerun the tool on the merged unscaled
   table with `--source`; never merge the two tables by hand.
3. **War damage** (`state_region_devastation`): up to -5 SoL at full devastation, -3 at the 60 of the 1946 ruins. It returns
   as the state is rebuilt, and applies to every later war.
4. **Rationing.** Nine countries that were not in ruins start with ration books: Britain 5 points, France, the Low
   Countries, Denmark, Norway and Finland 2, the USSR and Czechoslovakia 1. A point (1 SoL) goes each year the economy grows
   in peace, from the second yearly check on (the first only notes the size of the economy). The points are a judgement, not a measurement.
5. **Rising expectations** (`cwp_expectations_*`, yearly). Minimum expected SoL rises above vanilla's with what a country has
   grown used to (its own SoL, followed at 25% of the gap a year upward and 5% downward: gains are soon taken for granted,
   losses remembered) and with what it sees abroad (the best-off great power, times literacy). At most +12. This is Davies'
   J-curve: trouble comes when a long rise is followed by a fall. Expected SoL also sets wage targets, multiplied by labor and pension laws (up to 2.25). Each point
   therefore also takes 0.10 off the wage target (`cwp_rising_expectations_wages`, six points at most, so the target stays above zero without labor laws), and the share of expected SoL that firms aim for is 0.75, not 0.85: in the
   first run to 1962 they aimed at 3.5 times the money of the old scale, profits fell to a fifth of value added, and the rich
   countries stopped building.
   Calculated on the pops of four saves, radicals from living standards stay under 7% of people in 1946 and 1956 almost
   everywhere (Argentina 6%, Mexico 7%, Iran 8% are the highest), and only countries that stayed very poor for 45 years go
   above 10% by 1991 (Egypt 32%, China 16-20%; 24% and 12% without this rule).
6. **Births and deaths** are refitted to the scale: [population.md](population.md), "Curve G".
7. **Migration**: 1 point of pull per SoL level instead of 2, because gaps inside one market (India and Britain) doubled.
8. The "loyalties grace period" game rules work again (their dates were still in the 1830s and 40s). The default is none.

## The start

The engine computes pop wealth at setup before the start ceilings of `common/history/global/cwp_subsistence_start_1946.txt`
count, so `cwp_subsistence_start_wealth` (on_game_started) lowers peasants' wealth by what their steps cost, once, without
radicals. What the start tests taught:

- **1b5f2689d** (no lowering): peasants slid 5-8 levels, a level a month, and world radicals went from 0.7% to 3.8% by July.
- **d357e342f**: Indian peasants started at 8.5 as meant, radicals were 0.9% in July and 1.4% in January 1947. But a step
  costs peasants only about 3/4 of what the model said. They were set too low, rose 1-2 levels by July, and the monthly rule
  then cut again because the start steps were too few: China 9.9 to 7.8, Brazil 10.8 to 8.8. In the poorest countries wages
  fell with the peasants' demand and the ceiling followed them down (EQA).
- So now: the model uses the measured 0.0375 a step, start steps and their cost are calibrated per country on both tests,
  no cut goes below wealth 6, and the start steps are neither raised nor released before July. Pakistan, which becomes
  independent in the spring, fell from 7.0 to 4.7 by January 1947 the same way; the floor should hold it near 6.

**Measure with `python3 tools/sol_scale/read_sol.py SAVE...`, not with the country's `avgsoltrend`** (the graph in the country
panel, and econ_bench's `sol`). The trend's first point is taken before the lowering, so on 1 February it still read 15.2 for
Communist China when its pops stood at 9.6. The falls of 7-8 points first reported for d357e342f were this. The script trigger
`average_sol` reads the real value.

Average SoL of the pops, measured in d357e342f, and what the next test should start at (calculated, before war damage and
rationing, which take 1-3 points in the ruined countries and 5 in Britain from the first month):

| Country | Feb 1946 | Jul 1946 | Jan 1947 | Next test, 1 Jan 1946 (wealth) |
|---|---|---|---|---|
| World | 11.7 | 12.3 | 11.6 | 11.4 |
| United States (USA) | 19.7 | 21.4 | 22.0 | 19.4 |
| Britain (GBR) | 16.9 | 20.0 | 20.0 | 20.6 |
| France (FRA) | 14.2 | 14.9 | 17.2 | 16.9 |
| Soviet Union (RUS) | 16.1 | 17.7 | 18.1 | 15.9 |
| Soviet zone of Germany (DDR) | 14.8 | 14.8 | 14.6 | 13.9 |
| Japan (JAP) | 15.8 | 16.0 | 15.2 | 15.0 |
| Poland (POL) | 10.7 | 12.6 | 12.5 | 11.8 |
| Yugoslavia (YUG) | 11.6 | 12.5 | 11.2 | 10.8 |
| Argentina (ARG) | 11.0 | 12.2 | 12.8 | 10.9 |
| Brazil (BRZ) | 10.3 | 10.8 | 8.8 | 9.5 |
| Mexico (MEX) | 9.2 | 9.6 | 8.8 | 8.8 |
| Turkey (TUR) | 15.2 | 16.1 | 15.4 | 13.6 |
| Egypt (EGY) | 7.8 | 8.1 | 7.2 | 7.3 |
| India (HND) | 9.4 | 10.5 | 9.3 | 8.6 |
| China, Nationalist (ROC) | 9.3 | 9.8 | 8.6 | 8.0 |
| China, Communist (PRC) | 9.6 | 9.9 | 7.8 | 8.5 |
| Indonesia (IDS) | 7.2 | 7.7 | 7.2 | 8.7 |
| Nigeria (SOK) | 9.3 | 9.5 | 8.9 | 9.3 |
| Tanganyika (TNZ) | 7.3 | 7.3 | 5.3 | 6.4 |

On vanilla's names: 5-9 struggling, 10-14 impoverished, 15-19 middling, 20-24 secure, 25-29 prosperous, 30-39 affluent.

## Thresholds in script

Many conditions kept from the base game ask for SoL below 10 or above 15; they could never be true or false before and now
work as written. Use these when writing new ones: poor country < 10, industrial country 15, the USA of 1946 about 20, the
USA of the mid-1960s about 25, rich country of 1990 30 and over. `je_cwp_obj_west_affluent_society` moved from 18 to 25.
`je_cwp_ebloc_stagnation` asks for +1.5 (was 2), the perestroika check for a gap 0.8 wider (was 1), and the income tax law event
splits at 34 (was 40): the same incomes as before. Both Soviet entries decide endings, so watch them in long runs.
The economy branch's conditions (disease, ageing, mass campaigns, disaster relief) were moved to this scale in the
combined trial build; the values are in [economy-overhaul-living-standards.md](economy-overhaul-living-standards.md).

## Saves

Needs a new campaign. In a running one peasants lose 3-18 points at once and every wealth level is repriced.

## What a launch must check

1. error.log clean; the birth and death terms of `base_values` show in a state's tooltip.
2. SoL by country with `read_sol.py` on 1 January, 1 February and 1 July 1946 and 1 January 1947 against the table above. The
   `change` column is the last save given minus the first, so give February first to judge the year. No country over 5 million people down more than 1 point from February to January 1947; world radicals under 1.5%.
3. Radicals and unrest in 1946-50 in India, China, Indonesia, Egypt, Mexico and Argentina. Too many: lower
   `cwp_expect_from_demonstration` first.
   Indonesia is the lowest of the large countries (6): ruins, a war of independence.
4. War damage fades with devastation, at vanilla's rate: the worst states went from about 55 in February to 40 in July 1946
   and 20 in January 1947, so ruins are whole by about the summer of 1947. History took until 1948-50. Slowing it would change the
   whole postwar economy, so it is left as it is.
5. Peasants in countries with devastation: famine deaths in Indonesia, Poland, Japan, Germany.
6. Screens: the country's SoL tooltip, a state's population tab (birth rate, death rate), the modifiers "Rising
   Expectations" and "Postwar Rationing" in the country's modifier list.
7. A run to 1991: population of the USA, India, China and the USSR against history; SoL of the USA about 32, Western Europe
   30-40 (Britain runs high because its income a head does; that belongs to the economy work), the USSR 17-20, India about 10.
