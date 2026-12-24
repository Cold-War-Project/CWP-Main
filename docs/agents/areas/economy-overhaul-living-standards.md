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
than Americans, where they had spent 22% more. Nothing is changed here, so that the branches do not collide.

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
| Ageing starts high (`cwp_sh_ag_yearly`, combined build) | >= 22 | 19.1 | **>= 16**: the scale's page puts Britain at 19, but with social security at 3 it should be 16 to 17. Leaves out Poland and India (11), which passed 22 by the old fault. France and the USSR (16) are on the line: read the first save |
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

Once a year, in every state and for each culture with 1% of its people, grievances call for a share of radicals. The culture moves 15% of the way there, up or down, and 8% of its loyalists drift back to neutral. One point is 1% of the people.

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

Levers, in this order: `cwp_grievance_adapt`, `cwp_grievance_points_max`, `cwp_grievance_loyalty_fade` in `cwp_grievance_values.txt`.
