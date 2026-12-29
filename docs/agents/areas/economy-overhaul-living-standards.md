# Economy overhaul: Argentina, Britain and the living standards scale (24 December 2026)

Answers to three questions left by the standard of living work (its page is `standard-of-living.md` on that branch).
**Nothing here has run in game.** Measured numbers come from saves of 1 January and 1 July 1946 of `next-patch`
(241881500) and of 1 July 1946 of the 1946 start branch (9496ff678).

## Why Argentina started as poor as India

Not its economy: GDP per head is close to half of the USA's, above France's. Its people did not get the money.

- **Wages.** The start wage of an unskilled worker follows `building_minimum_wage_mult`, which
  `law_worker_protections` (+0.1 a level), `law_old_age_pension` (+0.15) and `law_wage_subsidies` (+0.1) raise. The Latin American package had
  none, so a thousand laborers earned 32 a week in Argentina, 68 in France, 84 in the USA.
- **A poll tax.** `law_per_capita_based_taxation` took 6.4 a week per thousand people, over a third of what a
  laborer's household earns (a worker keeps about two people).
- **No peasants.** 2% of Argentina are peasants (Brazil 79%), so no farm income hides the low wage.

The poll tax stays in the countries without a large income tax, as a stand-in for customs, excise and land taxes that reached
farm households. It is not a claim that they had one, and dropping it from the package would cost Brazil half its revenue.

## The rule for the Latin American package

Applied to the independent states that use `effect_starting_laws_1946_latin_american_constitutional_republic` and have no
line of their own in that law group. Panama has its own lines in all three groups. The date is the start
of 1946; counts are the nearest year found.

| Law | Given when |
|---|---|
| Worker protections | a statutory minimum wage for wage earners at large was in force, not only for clerks, state staff or home workers |
| Old-age pension | pension insurance covered a tenth of the workforce or more; level 1 under a quarter, else the package's level 2 |
| Proportional taxation | an income tax was in force and gave 15% or more of national revenue in 1940 |

| Country | Minimum wage | Pension insurance, workers covered | Income tax, share of 1940 revenue | Now |
|---|---|---|---|---|
| Argentina | decree-law 33.302, December 1945 [1] | about 1.96m, 1945 [2] | 1932, 17.9% [3, 4] | all three |
| Uruguay | wage councils, November 1943 [5] | about 689,000, 1944 [2] | none until 1960 [3] | wages, pension |
| Brazil | decree-law 2162, May 1940 [6] | about 2.64m, 1944 [2] | 10.2% [4] | wages, pension at level 1 |
| Chile | clerks only (from memory) | about 1.24m, 1946 [2] | 1924, 23.7% [3, 4] | pension, income tax |
| Mexico | January 1934 [7] | about 328,000, 1945 [2] | 1924, 17.0% [3, 4] | wages, income tax |
| Colombia | none found | law of December 1946, not in force [2] | 1920s, 30.4% [3, 4] | income tax |
| Peru | none found | about 245,000, 1945 [2]: right at a tenth | share not readable in the source | unchanged, open |
| Cuba | commissions from 1934 (from memory) | separate funds by trade, coverage not found [2] | not found | unchanged, open |
| Costa Rica, Paraguay | labor codes of the 1940s (from memory) | pensions compulsory from December 1946; about 41,000, 1944 [2] | 7.2% in 1930; none [3, 4] | unchanged, open |

"Open" means a source could still change the answer: these four have not been shown to fail the rule. Shares of the
workforce rest on rough 1940s workforces from memory (Argentina 6.3m, Uruguay 0.9m, Brazil 17m, Chile 1.9m, Mexico 7m, Peru
2.5m, Paraguay 0.45m), which give 31, 75, 16, 65, 5, 10 and 9%.

Sources: [1] text of the decree-law, argentina.gob.ar. [2] Social Security Bulletin, September 1947 (Social Security
Administration), read through a poor scan, so the head counts are approximate. [3] Brambor, "Fiscal Capacity and the Enduring Legacy of the First
Income Tax Law", table 1. [4] Sokoloff and Zolt, "Inequality and the Evolution of Institutions of Taxation", table 3.4
(NBER). [5] Law 10.449, impo.com.uy. [6] camara.leg.br. [7] Wikipedia, "History of the minimum wage".

**What to expect** (calculated from the multiplier, not run). Argentina's multiplier goes from 1.0 to 1.6, so a thousand
laborers start near 51 a week, between Italy's 61 and Ireland's 41, and pay about 20% of it instead of over a third.
Uruguay 1.6, Brazil 1.45, Chile 1.3, Mexico 1.3.

**What it costs.** At the wages of July 1946, thousand a week:

| | Direct taxes | Income without the investment pool | Spending without construction |
|---|---|---|---|
| Argentina | 134 to 95 | 276 to 237 | 136 |
| Chile | 39 to 28 | 84 to 73 | 37 |
| Mexico | 139 to 55 | 251 to 167 | 133 |
| Colombia | 50 to 19 | 108 to 77 | 38 |

Higher wages give part of it back; state wages and pension payments (not calculated) take some. All four can pay for
everything but construction. At the building pace of July 1946 Mexico would go from 60 a week over to about 25 short, and
Argentina and Chile to about even, so they would build less. Mexico loses most, because half its people are peasants, whom
an income tax does not reach.

**Side effect.** Argentina, Uruguay, Brazil and Mexico no longer have the social pact route in the New Left entry, which
asks for worker protections won during the campaign. Britain and the USA are in the same position.

**A launch must check:** Argentina's average living standard on 1 July 1946 well above India's; the four treasuries over
1946-48; construction in Mexico and Colombia; unemployment in Argentina and Brazil (dearer labor); no error lines.

## Britain and the USA

**At the start: fixed, on the 1946 start branch.** The monarchies' package paid social security at level 5, the USA's at
level 2. That gave British laborers 109 a week against 84, and transfers worth a quarter of what households spent. The 1946
start branch lowers the package to 3 (also the social democracies and the dominions). That fits spending: social security cost 11.3% of national
income in Britain in 1949, after the reforms of 1946-48, and 4.8% in the USA (International Labour Review, March 1953). In
its July 1946 save British laborers earn 85 against 93, and households spend 10% less per head
than Americans, where they had spent 22% more. Since 25 December 2026 a level pays 18% of the normal wage instead of 30%
([institutions.md](institutions.md), last section), so level 3 pays less than in that save. Nothing else is changed here, so that the branches do not collide.

**In the mid-1950s** GDP per head is still below the USA's (0.75 to 0.83 in 1955, history about 0.7). Living standards were
above it because of the start level above. That should go with the start branch; no run has shown it yet.

**From about 1970: not fixed.** Britain reaches the USA's GDP per head and passes it (1.1 to 1.3 by 1990). France, Canada
and Australia converge the same way: output per worker, buildings per head and employment end up equal in every rich
country, while the American population grows faster and spreads its investment thinner. That is a property of growth in the
mod, not a British fault, and has no small fix.

## Values to use when the new living standards scale lands

The scale prices each wealth level above 8 at 11% more than the last. "Same income" is this branch's table, medicines
included, run through `rescale_buy_packages.py`. Peasants also lose their false bonus, so in poor countries the same income is
the wrong guide and the value follows the scale's plain meaning (poor under 10, the USA of 1946 about 20, of 1965 about 25).

| Condition | Now | Same income | Use |
|---|---|---|---|
| Disease outbreaks more likely (`disease_outbreak`, poor) | < 15 | 13.4 | **< 10**: at 13 over half of mankind would count, where 15 caught only the worst part of the poor world |
| Disease outbreaks less likely (`disease_outbreak`, rich) | < 25 in the `NOT` | 21.3 | **< 21** |
| Ageing starts high (`cwp_sh_ag_yearly`, combined build) | >= 22 | 19.1 | **>= 16**: the scale's page puts Britain at 19, but with social security at 3 it should be 16 to 17, perhaps lower since payments per level fell on 25 December. Leaves out Poland and India (11), which passed 22 by the old fault. France and the USSR (16) are on the line: read the first save |
| AI starts a mass campaign (`cwp_camp_yearly`, combined build) | >= 18 | 15.6 | **>= 10**: it keeps a hungry country out, and China starts near 9 |
| AI pays disaster relief (`cwp_dis_events.txt`, combined build) | >= 15 | 13.4 | **>= 13** |
| AI appeals abroad after a disaster (`cwp_dis_events.txt`, combined build) | < 10 | 9.7 | **< 10**, unchanged |
| Soviet reforms have paid (`cwp_sh_soviet_question_triggers.txt`, combined build) | rise of 1 | 0.8 | **0.8**, as the perestroika check on the scale's branch |
| Medal score (`cwp_games_values.txt`, combined build) | adds the level, up to 40 | | leave; rich countries score 3 to 5 points less |

**Births.** `cwp_demog_transition_premium_fade` (0.75 here) was fitted to Curve F. Curve G already lowers the rural premium
from 18 to 12 and lands China near history without the fade, and Egypt below it. Use **0** for the first run with both, and
raise it (0.35 first) if China or India passes 120% of its 1990 population. India is the likelier: Curve G runs it at 2.5 to
3.1% a year against 2.0 in history. In the merge take the Curve G numbers and keep this
branch's fade term and `cwp_demog_transition_crowded_ceiling`.

**Buy packages.** Never merge the table by hand. Take this branch's unscaled table and run the tool with it as `--source`.
It was tried on this table and works.

## Rich countries that turn into peasant countries

Measured in the AI-only run of build 60269e37e (with the new living standards scale; the USA had no AI) against build 5a096d598 (without the scale). **The repairs have not run in game.** "Idle" is peasants plus unemployed, as a share of the workforce.

| | Idle 1950 | 1958 | 1962 | 1958, build without the scale | Jobs 1950 to 1962, millions | Profits, share of value added, 1950 without and with the scale; 1962 |
|---|---|---|---|---|---|---|
| Canada | 33% | 52% | 57% | 32% | 5.4 to 5.1 | 78%, 58%; 21% |
| Britain | 34% | 46% | 49% | 34% | 20.8 to 15.8 | 58%, 24%; 21% |
| Sweden | 37% | 53% | 53% | 32% | 2.6 to 2.2 | 51%, 20%; 18% |
| Australia | 21% | 35% | 48% | 47% | 3.8 to 4.1 | 78%, 55%; 20% |
| France | 65% | 61% | 62% | 67% | 11.5 to 12.6 | 69%, 53%; 24% |
| Japan | 78% | 75% | 72% | 75% | 10.9 to 15.7 | 81%, 70%; 62% |

### Three causes

1. **Missing jobs: wages ate the profits.** This is most of the rise after 1950. The engine aims wages at a share of expected living standards (`BUILDING_WAGES_EXPECTED_SOL_TARGET_FACTOR`), multiplied by worker protections and pensions (`building_minimum_wage_mult`, up to 2.25). The new scale makes each level dearer, and Rising Expectations adds 5 or 6 levels by 1962. A Canadian or British firm then aims at 28 instead of 18.5, which costs 3.5 times as much. It pays, so profits fall, the investment pool dries up and nothing replaces the mills that close.
   - The clean test is July 1946, two builds that differ only by the scale, both with an American AI: profits fall from 63% to 43% of value added in Canada, 38 to 28% in Britain, 68 to 49% in the USA, 31 to 18% in Sweden.
   - Canada spent 17.7% of GDP on construction in 1950 without the scale, 8.7% with it and 4.0% in 1955; Britain 11.2, 3.5 and 3.0%. Canadian builders went from 25 sectors to 6 to 10.
   - Over 62 countries, those with profits under 30% of value added in 1955 lost 0.7% of their jobs a year (median), those above 70% gained 1.4%.
   - Buildings that still stand are full (6% open places in Canada, 10% in Britain in 1962). The losses are closed buildings: British tool works 112 to 18 levels, logging 180 to 19, furniture 80 to 28.
   - The missing American AI adds to it (57 construction sectors against 233), but Japan and India, under the same condition, gained jobs faster than before.
2. **Wrong start data: too many workers.** The workforce is a quarter of the people, plus 30% under women's suffrage (vanilla 15%), plus 2% a level of the health system (vanilla none), less 1% a level of pensions. The saves match this sum to the third decimal: 56% in Canada and Britain, 59% in the USA in 1946, 60% later. In history about 40 to 46% of people there worked or looked for work around 1950 (from memory). Canada's 5.4 million jobs are about what it had; the 2.6 million peasants are housewives and students. France, Italy, Germany and Japan also start with too few jobs (idle 58 to 77%): that is the start history's limit on GDP, see [start-situation.md](start-situation.md).
3. **Farmland takes everybody.** Every free unit of arable land holds 25,000 peasants, so Canada has places for 68 million and New York State for 22 million. The jobless become peasants wherever land is free and stay jobless where it is full: in 1962 the English Midlands had 1.4 million unemployed, the West Country none. Peasants live at wealth 16, laborers at 26 to 29, so peasants would leave at once if there were jobs. Land and pay do not pull them out of work.

Not causes: population (Canada 19.4 million in 1962, history 18.6), automation (British shops kept their jobs per level), or arable land that is too large by a little: it never binds.

### Repairs

- **Fewer hands** (this branch). The health system adds 1% of the people a level to the workforce, not 2%. India and Egypt have no health system and keep all their peasants. In July 1946 it leaves 1.3% of American jobs open, 0.4% of British and 0.2% of Canadian ones, but 3% of Argentine and 8% of Swiss ones; the whole 2% would leave 3% open in the USA and 17% in Switzerland. World grain loses 2%, and grain sells at a quarter to two thirds of its base price.
- **Wages** (for the living standards branch, where the files are). The target share 0.85 becomes 0.75, and each point of Rising Expectations takes 0.10 off the wage target. The money that firms aim at, against the old scale: Britain 1962 1.4 times (was 3.6), Canada 1.4 (3.5), USA 1.1 (2.7), Japan 1.0 (1.4), Brazil 1.05 (1.4), India 0.96 (1.1). Radicals from disappointed expectations stay as they are.

| Idle, estimate | 1962 as run | with fewer hands only | with both, about 1958 | with both, about 1962 | History, farm work plus unemployed, about 1960 (from memory) |
|---|---|---|---|---|---|
| Canada | 57% | 54% | 26% | 23% | 18% |
| Britain | 49% | 44% | 28% | 24% | 6% |
| Sweden | 53% | 49% | 26% | 27% | 16% |
| Denmark | 50% | 45% | 19% | 19% | 20% |
| USA | 32% | 28% | 21% | 30% | 14% |
| France | 62% | 58% | 64% | 61% | 23% |
| Japan | 72% | 70% | 73% | 69% | 33% |
| India | 95% | 95% | 97% | 97% | 75% |

"With both" takes the jobs of runs made before the scale (5a096d598 for 1958, a8a767bc6 for 1962), so it assumes that the wage repair brings those profits back in full. The mod's farm workers on commercial farms are not in "idle".

### Left alone until measured

**A limit on peasant places** in rich or urban states. With the numbers above, a limit at historical farm numbers would leave about a sixth of Canada's workforce and a quarter of Britain's unemployed, and unemployment above 5% makes radicals. **Measure first**, in a run with both repairs and an American AI: profits as a share of value added in July 1946 and January 1950 (Canada above 60%, Britain above 35%); construction as a share of GDP in 1950 and 1955 (above 10% and 6%); jobs in Canada and Britain in 1955 against 1950 (not falling); idle hands in Canada in 1955. Add the limit only if idle hands stay above 20% in countries where jobs grow. The next step for the workforce is women's suffrage at 20% instead of 30%, but that also takes almost a fifth of India's farm hands.

## Radicals and loyalists

Untested in game. Files: `cwp_grievance_*` in `common/script_values`, `scripted_effects`, `static_modifiers`, `on_actions` and `localization/english/cwp/politics`.

### Why 2% of the world was radical in 1958

A pop holds one number, `loyalists_and_radicals`: it is on balance either loyal or radical. The saves also keep a year of flows by cause (`pop_radicals_and_loyalists_statistics`; the names of the causes were matched to their numbers by pattern). In percent of the world's people, over the year before the save:

| Flow | 1949 | 1957 | 1990 (older run) |
|---|---|---|---|
| Loyalists: SoL rose | 0.69 | 0.62 | 0.77 |
| Loyalists: high legitimacy | 1.88 | 0.70 | 0.89 |
| Radicals: SoL fell | 0.43 | 0.52 | 0.79 |
| Radicals: SoL below the expected minimum | 0.04 | 0.04 | 0.72 |
| Radicals: low legitimacy | 0.38 | 0.23 | 0.38 |
| Radicals: movements above 50 activism | 0.05 | 0.14 | 0.14 |
| Radicals: lost job | 0.01 | 0.01 | 0.01 |

- **No define or law swallows radicals.** Every define for them is vanilla's, and so are the legitimacy levels and event sizes. Our laws differ by at most 25% on one flow (secret police add 25% to radicals from movements, vanilla's lower activism by 0.05).
- **Expected SoL is out of reach.** Workers expect 5 plus up to 5 for literacy; the world lives at 23.5. Vanilla's five society technologies that add up to 5 more are not in our tree. This was vanilla's main steady source of radicals.
- **SoL changes hardly count.** Vanilla divides their effect by up to 10 between SoL 15 and 30. At 23.5 the divisor is 6, in vanilla's usual range of 10 to 15 it is 1.
- **Nothing wears off.** With legitimacy at 100, 15.6% of the politically active turn loyal each year; at 25, 18% turn radical; and both stay so. This makes the extremes: the USSR gained 9% loyalists from legitimacy in 1949 alone and stood at 50% in 1958. Romania gained 13% radicals from low legitimacy in 1949, Chile 5% from legitimacy and 7% from movements, and nothing took them away. Ceylon also has 28% unemployment and the lowest SoL of the group (14).
- **Unemployment, stagnation, exclusion from the vote and discrimination add nothing by themselves.** India did not grow for eight years and had 0.1% radicals. The flow "from low acceptance" is zero in every save.

### The rule

Once a year, in every state and for each culture with 1% of its people, grievances call for a share of radicals, at least 2%. Below it the culture moves up by 11% of that level a year (4% once it is half way) and 8% of the state's loyalists' share drifts back to neutral. Above it, it is made more loyal by 1% of the people a year from 3 points too many, 3% from 10 and 6% from 30. One point is 1% of the people. (Until 28 December 2026 the step was 15% of the gap, read with a number that turned out to be the whole state's; see the last section.)

| Modifier | Where | Points |
|---|---|---|
| Economic Stagnation | country | 0 at 2% growth of income per head a year, 6 at none, at most 10 |
| Unmet Demands for Reform | country | 12 x literacy without elections, 6 x with an unequal vote; 15 x the support of movements from 25 activism, whatever they demand; at most 12 |
| Mass Unemployment | state | 1.5 for each percent above 5, at most 12 |
| Regional Inequality | state | 0.5 for each percent of SoL below 95% of the country's, at most 8 |
| Second-Class Citizenship | state | 9, 18 or 25 among a culture with acceptance under 60, 40 or 20 |
| Silenced Discontent | country | secret police hide 30% of it, outlawed dissent 30% (censorship 15%), militarized police 15%; at most 60% |
| Political Thaw | country | stored discontent that repression no longer holds; half comes out each year |

The first four together stop at 22. Hidden discontent is stored and fades by 5% a year. Repression holds up to 30 points at its ceiling of 60%, 15 with secret police alone; at the ceiling nothing comes out. The country modifiers also lower loyalists from legitimacy by 2% a point (1% for Silenced Discontent): -74% at the most, -89% in the first year of a thaw. Below -100% the engine would stop at no gain (`min = 0` in the legitimacy levels). A cause with less than one point shows no modifier. The engine's own flows go on as before: prosperity still makes loyalists, and famine, bankruptcy, lost battles and low war support still make radicals. No SoL level is used, so the rule works on both living standards scales.

Not covered: inflation (the mod has no price level) and income inequality between classes (no trigger reads SoL by stratum).

### Estimate

Made with the first version of the step (15% of the gap, loyalties always fading); not calculated again for the steps above.

Calculated offline, not from a run: the pops, laws, movements and unemployment of the February 1958 save stand for all twelve years, and the engine's flows are the ones that led to that save, spread evenly. The flow of loyal groups is already cut by the country's percentages above. The whole flow is cut, although the game cuts only the part from legitimacy, so radicals come out slightly high where prosperity makes the loyalists. For one group, with r radicals and l loyalists, next r - l = r - l - engine flow + 0.15 x (called for - r) + 0.08 x l. The country's result is the sum over its groups, so it is lower than the points where loyal groups absorb the push.

| Country | Stagnation + reforms | State + minorities | Hidden | Called for | Engine, net a year (+ is loyal) | 1958 save | New 1958 |
|---|---|---|---|---|---|---|---|
| USA | 0 + 0 | 0.7 + 3.2 | 0 | 3.9 | +0.8 | 0.1 | 2.6 |
| Britain | 0 + 0 | 5.8 + 1.5 | 0 | 7.3 | +1.7 | 0.3 | 2.0 |
| France | 0 + 0 | 1.5 + 5.6 | 0 | 7.1 | +0.3 | 0.7 | 6.0 |
| USSR | 6.5 + 10.9 | 1.0 + 6.4 | 60% | 9.6 | +2.3 | 0.0 | 0.4 |
| India | 6.1 + 2.4 | 0.4 + 0.8 | 0 | 9.3 | +1.3 | 0.1 | 1.3 |
| Brazil | 0 + 12 | 0 + 2.2 | 0 | 14.2 | -0.7 | 8.5 | 15.3 |
| Egypt | 0 + 5.9 | 0.5 + 1.4 | 0 | 7.9 | -0.3 | 4.1 | 8.2 |
| Korea | 3.0 + 7.7 | 0 + 0 | 60% | 4.4 | -0.8 | 10.1 | 8.4 |
| South Africa | 0 + 12 | 0.8 + 14.0 | 30% | 18.8 | -2.5 | 29.8 | 29.4 |
| Ceylon | 0 + 11.6 | 12 + 0 | 0 | 22.0 | -4.3 | 52.1 | 42.6 |

Example, the USSR: (6.5 + 10.9 + 1.0 + 6.4) x 0.4 is about 9.6 with rounding. Twelve years less two of grace cover 1 - 0.85^10 = 80% of the way, 7.7. But at 0.6 repression the cut is only about half, legitimacy still wins 2.3% of the people a year, and they outweigh nearly all of it. With the first version's 5% a point the result was 5.8%.

World: 2.2% becomes 4.6%, the middle country over 2 million people 8.2%. Italy, Japan, Germany, Sweden and Belgium stay under 1%: they grow, vote and have loyal pops. India stays low because legitimacy keeps making loyalists. If the conditions of the 1991 save lasted for good, the world would settle at 14%.

**The start.** The first two yearly pulses of a country only note its income. On the January 1947 save of the living standards branch the first working pulse takes the world from 1.4% to 1.8%, or to 2.4% if every country is in a slump. India goes from 0.1% to 0.4%, or 0.8%.

### With Rising Expectations

That branch raises the expected SoL, which is about the level people live at; this rule is about growth, work, votes and rights. The two do not add up: the engine stops adding radicals at 7.5% for each point of SoL below the minimum, and this rule pulls back everything above its own points, so a country ends between the two values, not at their sum.

### Side effects and what limits them

- **Turmoil** costs taxes from 25% radicals in a state. The general causes stop at 22, so they can't get there alone. People living in such states: 1.8% in the 1958 save, 3.2% in the estimate.
- **Movements and revolutions.** Radical supporters raise activism and loyal ones lower it. In the 1958 save 22 of 1,169 movements stand at 75 activism or more and 4 at 100, where a civil war can start. If all rose by 10 points it would be 41 and 8. More radical supporters also raise "Unmet Demands for Reform"; that loop ends at its 12 points.
- **AI collapse.** The pull back to the called-for level now cools the worst cases, which only grew before.
- **Content that asks for radicals** (coups 15%, the East German and Eastern Bloc entries 8 to 20%, fragmentation 15 to 25%) fires more often than in the calm runs.

Levers, in this order: `cwp_grievance_adapt` (upward steps and stored discontent only; the downward steps of 6, 3 and 1% are numbers in `cwp_grievance_push_value`), `cwp_grievance_points_max`, `cwp_grievance_loyalty_fade` in `cwp_grievance_values.txt`.

## What the run to 1991 showed (425eb55fb, read 28 December 2026)

From the saves n98b-1958 to n98b-1991 and, for 0.3.3, wf0long-1991. One run each.

**Farms torn down every week (also in 0.3.3).** In states the USSR conquered back or annexed (Poland, Riga, Courland, Lithuania), the farm building is never older than a week: establishment date 1979.12.26 in the save of 1 January 1980, 10% staffed, with dead copies of the weeks before still in the save.

- The 30 farms rebuilt that way in three saves are all `building_subsistence_farm`, never pasture, orchard, fishing village or rice farm; at least 29 belong to manor houses alone. That building was the only one of the five without vanilla's `can_switch_owner = no` (removed in b653d8d51, February 2025, for state-owned farms; the other four got the line back). Restored now. In 0.3.3's run the rice farms and pastures in the same position stood untouched beside three such farms.
- What the engine does each week is inferred, not seen: the USSR's land reform at level 5 asks for 100% worker-owned farms (`..._allowed_collectivization_add`).
- Effect in 1980: the 12 rebuilt Soviet farms stand in states with 24.5 million people, 7.5 of the country's 12.3 million unemployed and 15.2 of its 61.9 million radicals. Standard of living in most of them is 2 to 5.
- It isn't only the USSR: British Guatemala in 1991, Ecuador once in 0.3.3's run.
- The line may not bring all the jobs back. Old, untouched pastures in Uralsk, Syrdarya, Aktobe and Yakutsk also stay at 4 to 10% staff for years, unexplained. Against that, Manchuria's rice farms are full, and Riga's farm, untouched since 1988, stands at 50%.
- Launch check: a save with annexed Poland, a month later: farm establishment dates stay put, staffing rises above 10%. Farms with the line still turn worker-owned (Brazil's rice farms did), but conquered ones may stay with the manor houses, as the Manchurian rice farms did.

**Soviet radicals: 6% in 1970, 18% in 1975, 20% in 1980 and 1991.** Besides the farms:

- The union crisis (`cwp_frag_`) opened between 1970 and 1975. The save of 1975 counts about 10 million new radicals in a year under one engine cause that the save names only by number; low legitimacy is a guess.
- The yearly grievance rule pulls the wrong way in mixed states. In 1970 Tatars are 25-29% radical where they are half the people (Kazan, Ufa) and 55-89% where they are 2-9% (Samara, Ryazan), with the same grievances. That fits `"radical_fraction(scope:cwp_grievance_culture)"` returning the whole state's share: a small minority is pushed until the entire state reaches its level.
- The rule hardly lowers radicals either. By its own points 16 million would be called for in 1980 and 22 million in 1991, against 62 and 67. The pull down should then move about 4 million people a year; the statistics show at most 1.7 million loyalists from all events together.
- **Fixed on this branch, run for 14 months (test 13-u).** A culture's radicals are only tested against its own level, in the form vanilla uses (`radical_fraction = { culture = .. value < .. }`), and it moves in fixed steps (`cwp_grievance_push_value`). Loyalties no longer fade while radicals are above the level: at 30% loyalists that fade cancelled the pull on 15 points of radicals too many. In a small model a minority with 18 points settles at 19 to 21%, whether it is 3% or half of the people and whether it starts at 0 or 90%. A crisis that makes 4% of a minority radical each year still holds it at 48%.
- The console check planned here can't be run (the game's console has no `effect` command). Test 13-u answers it, see the end.

**Soviet paid jobs: 21%, the same in 0.3.3.** Not a fault of the new features. Industry is staffed (11,502 of 12,138 levels in 1980; railways are the exception, 24 of 275); there is simply little of it. The workforce is also counted about 10 points too high (workforce.md on its own branch). Construction took 32% of income in 1958, 5% in 1970, 18% in 1980 and 30% in 1991, against 62% in 0.3.3 in 1991, while 367 million lay in the treasury in 1991. Military and office goods took 37% of income in 1970, programs about 11 to 16%.

**Communist northern China: its queue is plugged.** 108 million people in 1958, 145 in 1991.

| | 1952 | 1958 | 1965 | 1970 | 1975 | 1980 | 1991 |
|---|---|---|---|---|---|---|---|
| Income a week, thousands | 216 | 273 | 332 | 407 | 466 | 493 | 873 |
| Spent besides construction | 149 | 146 | 184 | 230 | 315 | 351 | 461 |
| Construction | 19 | 0 | 0 | 0 | 0 | 330 | 460 |
| Debt, millions | 7.9 | 3.0 | 2.4 | 2.6 | 5.6 | 1.1 | 0 |

- From 1958 to 1975 a third to half of the income is left over and nothing is built, with 19 idle construction sectors.
- **Cause.** The government queue holds the same three orders in every save from 1958 to 1980: a food factory and a textile factory in Shanxi, a textile factory in Xi'an, all with their 400 points untouched. In the save they lack `valid_construction=yes`, so the engine skips them, but they stay queued. `construction_queue_government_duration < 52` is then false when nothing else is queued, so our planner took the queue for full. The states show no planner order from the last 25 days in 1958 to 1975 (the USSR's do). In 1980 the game's AI had ordered a university, and that same month the planner ordered too.
- Debt isn't the cause, as first thought: with a surplus `taking_loans` is no, and the planner may order up to a quarter of the credit limit.
- **Fixed on this branch, run for 14 months (test 13-u):** the queue also counts as short with fewer projects than two rounds of the country's builders or fewer than four (`cwp_builders_queue_nearly_empty`: points times 2 over the weekly limit of a project). The take-off commission's test (`cwp_takeoff_plan_queue_short`) has the same gap, left alone: those countries have private investors.
- **Stuck orders are everywhere,** also in 0.3.3 (four Soviet computer plants from before 1950 to 1980, skyscrapers, statues of a bloc the country has left; 46 government and 16 private orders worldwide in 1970). They cost nothing but a place in the queue. Why the engine calls them invalid is unknown. All the stuck Soviet and Chinese ones would be the first of their type in the state, but others like that get built.
- Not explained: why the debt stays at 2 to 6 million with that surplus.
- At work, the 19 sectors cost two thirds of the income (1980), so steady building at full pace isn't affordable; the planner skips months with a deficit over 2% of income. The Nationalists have private investors besides (1.1 million a week in 1980), a planned economy has none.
- Taxes are at "low" in every save from 1958 on, even in debt.
- Bureaucracy is used up from 1958 to 1980, so schools and land reform stay at level 1. Literacy is 19% in 1958 and 20% in 1980 (Nationalists: 26% and 60%). Paper for the offices takes 32-39% of income.
- Land reform at level 1 makes only a fifth of the farms collective. Landlords' manor houses keep 1,356 of 1,739 farm levels and pay out 181,000 a week in 1980, more than a third of the state's income.
- If a run shows it still stalls, in this order: (1) raise low taxes while the country owes money or its sectors stand idle; (2) Collectivized Agriculture hands over the landlords' farms by itself, not by the level of an institution a poor country can't pay for; (3) the first levels of schools cost a poor country less bureaucracy.

**Test 13-u** (29 December): the 1980 save, 14 months to 1 March 1981 in observer mode, one run with both fixes and one without. Test build 425eb55fb plus the farm fix in both.

- **No cost of the new rule shows above the noise** (about 1 to 2 s a month, one run each). `on_yearly_pulse_country` runs on a different day for each country, not on 1 January (start dates of the `cwp_grievance_` modifiers in the saves). The same countries are updated each January and February: in 1980 these two months took 56.2 s with the new rule and 55.8 s with the old one, in 1981 49.9 s and 38.7 s. March and April, also full of updates, took 38.7 s and 38.2 s.
- The run with the fixes was 5 to 6 s a month slower from December to February. The likely cause is a war that the other run didn't have: Nationalist China attacked the Communists on 1 October 1980 (in the test build at most a 1% roll each month, `cwp_sit_cn_ai_land_war`) and eleven countries joined. October and November were hardly slower; the first battle in the save dates from 18 December. The number of pops is the same within 0.5%. No run without the war confirms it.
- The differences below come from one run each, and the war and the planner fix are in them too.
- **The rule reads and moves one culture at a time.** Against the other run, Tatars in Samara fell by 6.6 points while Russians there rose by 0.4. Worldwide, groups that started at 70% radicals or more ended 5 to 12 points lower than in the other run. A step takes at most 6 points, so by the steps alone a minority at 90% takes about 13 years to come within 10 points of a level of 20%.
- **Content groups become less loyal, and mixed states no longer fall as fast.** Loyalists ended at 6.5% of the world's people against 7.2% (6.8% at the start), radicals at 6.4% against 6.6%. Indonesia's radicals went from 9.0% to 12.8% (7.9% in the other run; its reform points were 12 against 9). South Africa stayed at 22% where the old rule took it from 21.5% to 16.1%. The USSR ended at 16.5% against 17.2%. Watch loyalists and Indonesia in the next long run.
- **Northern China's queue moves again:** three live orders (motor, explosives, textiles) beside the three dead ones, against only the dead ones in the other run, and about five more mines and factories. The save doesn't tell whether our planner or the game's AI placed them. Its debt, 8.9 of 33 million, can't be judged: it was at war for five of the 14 months.
- `has_law_or_variant` logs an error when given a law that has a `parent`. Name the parent, which covers its variants, or use `has_law` for the variant alone.
