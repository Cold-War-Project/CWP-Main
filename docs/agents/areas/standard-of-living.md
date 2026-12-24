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
   J-curve: trouble comes when a long rise is followed by a fall. Expected SoL also sets wage targets, so profitable firms in rich
   countries pay the lowest paid more.
   Calculated on the pops of four saves, radicals from living standards stay under 7% of people in 1946 and 1956 almost
   everywhere (Argentina 6%, Mexico 7%, Iran 8% are the highest), and only countries that stayed very poor for 45 years go
   above 10% by 1991 (Egypt 32%, China 16-20%; 24% and 12% without this rule).
6. **Births and deaths** are refitted to the scale: [population.md](population.md), "Curve G".
7. **Migration**: 1 point of pull per SoL level instead of 2, because gaps inside one market (India and Britain) doubled.
8. The "loyalties grace period" game rules work again (their dates were still in the 1830s and 40s). The default is none.

## The start

`common/history/global/cwp_subsistence_start_1946.txt` puts every country's subsistence ceiling where the monthly runs of 1946
would take it. The first start test (1b5f2689d) showed that this is not enough: the engine computes pop wealth at setup before
the steps count, so peasants began 5-8 levels too high and lost a level a month, still falling on 1 July. The settle gate
opened after four months and the monthly rule cut 3-4 more steps on a fall that was not finished. World radicals went from
0.7% to 3.8%, against 0.7% in 0.3.0. So now:

- `cwp_subsistence_start_wealth` (on_game_started) lowers peasants' wealth by what their steps cost, once, without radicals;
- the gate waits as long as wealth is still moving (at most 12 runs until July 1947), and the first cut cannot come before July;
- the steps were recomputed from that test (most countries within one step of before).

Average SoL on 1 January 1946 in 0.3.0, on 1 July in the first start test (pops' own SoL, peasants still falling), and what
the next test should show in February (calculated). Wages rise in the spring: about 2 more by July in Britain and the USA, 1
elsewhere in industrial countries.

| Country | 0.3.0, January | First test, July | Expected, February |
|---|---|---|---|
| World | 19 | 11.9 | 11 |
| United States (USA) | 21 | 21.3 | 19 |
| Sweden (SWE) | 24 | 22.5 | 21 |
| Britain (GBR) | 24 | 19.0 | 16 |
| France (FRA) | 21 | 14.8 | 14 |
| Italy (ITA) | 21 | 17.7 | 16 |
| Soviet zone of Germany (DDR) | 21 | 14.5 | 14 |
| Japan (JAP) | 21 | 15.0 | 15 |
| Soviet Union (RUS) | 21 | 18.0 | 16 |
| Poland (POL) | 22 | 12.7 | 10 |
| Argentina (ARG) | 11 | 12.8 | 11 |
| Brazil (BRZ) | 19 | 10.0 | 10 |
| Mexico (MEX) | 16 | 10.1 | 9 |
| Turkey (TUR) | 21 | 15.3 | 14 |
| Egypt (EGY) | 14 | 7.4 | 7 |
| India (HND) | 19 | 9.7 | 9 |
| China, Nationalist (ROC) | 17 | 8.0 | 8 |
| Indonesia (IDS) | 15 | 6.9 | 6 |
| Nigeria (SOK) | 17 | 9.2 | 9 |

On vanilla's names: 5-9 struggling, 10-14 impoverished, 15-19 middling, 20-24 secure, 25-29 prosperous, 30-39 affluent.

## Thresholds in script

Many conditions kept from the base game ask for SoL below 10 or above 15; they could never be true or false before and now
work as written. Use these when writing new ones: poor country < 10, industrial country 15, the USA of 1946 about 20, the
USA of the mid-1960s about 25, rich country of 1990 30 and over. `je_cwp_obj_west_affluent_society` moved from 18 to 25.
`je_cwp_ebloc_stagnation` asks for +1.5 (was 2), the perestroika check for a gap 0.8 wider (was 1), and the income tax law event
splits at 34 (was 40): the same incomes as before. Both Soviet entries decide endings, so watch them in long runs.
The economy branch has conditions at 15 and 25 written for the old scale (`any_scope_state = { average_sol < 15 / 25 }`),
and the combined trial build one at 22: check them when the branches meet.

## Saves

Needs a new campaign. In a running one peasants lose 3-18 points at once and every wealth level is repriced.

## What a launch must check

1. error.log clean; the birth and death terms of `base_values` show in a state's tooltip.
2. SoL of the table above on 1 February, 1 July and 1 January 1947 (the 1 January 1946 save has no country averages yet; its
   pops do); no country falls more than 1 point after February, and world radicals stay under about 1.5%.
3. Radicals and unrest in 1946-50 in India, China, Indonesia, Egypt, Mexico and Argentina. Too many: lower
   `cwp_expect_from_demonstration` first.
   Indonesia is the lowest of the large countries (6): ruins, a war of independence.
4. War damage fades fast: Poland's cost was 2 points in February and 1 in July 1946. If ruined countries are whole by 1947,
   slow the recovery of devastation, not the penalty.
5. Peasants in countries with devastation: famine deaths in Indonesia, Poland, Japan, Germany.
6. Screens: the country's SoL tooltip, a state's population tab (birth rate, death rate), the modifiers "Rising
   Expectations" and "Postwar Rationing" in the country's modifier list.
7. A run to 1991: population of the USA, India, China and the USSR against history; SoL of the USA about 32, Western Europe
   30-40 (Britain runs high because its income a head does; that belongs to the economy work), the USSR 17-20, India about 10.
