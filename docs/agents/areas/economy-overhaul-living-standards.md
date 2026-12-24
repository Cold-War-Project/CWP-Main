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
