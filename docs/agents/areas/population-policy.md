# Population policy (`cwp_fp_`)

One journal entry, Population Policy (`je_cwp_population_policy`), holds what a government does about the number of births. Task 15, piece e. The population curve itself is [population.md](population.md) ("Curve F"); this area reads it and never edits it. Untested in game.

Files: `common/{journal_entries,scripted_buttons,scripted_effects,script_values,scripted_triggers,static_modifiers,on_actions}/cwp_fp_*.txt`, `events/cwp_fp_events.txt`, `localization/english/cwp/economy/cwp_fp_l_english.yml`. No shared script file is edited.

## How it works

Pattern: competing checklists (2) with standing stances and no bar. The number to watch is births per 1,000 people, in the status line. Everything is counted once a year (`cwp_fp_yearly`, chained to `on_yearly_pulse_country`) for countries with a million people that govern themselves.

**Births** = base x (1 + (transition + land - urban density + lever + laws and technologies) / 100 - 0.1 x literacy), then our own policy points. Base is curve F at the country's average standard of living (54 up to 10, 3.12 less a step, 29 from 18). The first four terms are the variables that `cwp_demog_update` puts into its modifiers. Laws and technologies are listed by hand in `cwp_fp_law_terms`: women's rights +5, +2, -2 or -5, and `immunosuppressants` +1.

This does not read `modifier:state_birth_rate_mult`, because nobody has shown that a script value can read it from a country. If it read 0, every crowded country would open and no entry would ever end. The price is upkeep:

- **A new birth term must be added to `cwp_fp_law_terms`.** Find them with `grep -rn birth_rate_mult common`.
- **Curve G (branch j3) also puts -18% on births in `base_values`.** In the combined build `cwp_fp_births_everywhere` is -18 and the low-birth limit is 9 instead of 14 (both only there; elsewhere in this file 14 stands for a branch without Curve G). The simulation has not been run again.
- **Curve G (branch j3) also puts -18% on births in `base_values`.** Set `cwp_fp_births_everywhere` to -18 in the merge that brings it. Rich countries then start near 10 births in 1946, so the low-birth limit comes down with it by itself (`cwp_fp_low_births_limit`: 14 today, 9 then). The simulation must run again.
- Left out on purpose: the food company's prosperity bonus (+5), the devout trait (+2.5), one amendment (-1), and what works on single states (hunger, unemployment). They come to a few births at most.

**Who gets the entry**, after two yearly counts in a row (so none in 1946):

- *Too many births for the land* (`cwp_fp_case` 1): 25 births or more, and 35 or fewer units of arable land a million people (`cwp_demog_transition_land_none`, the point where curve F starts to speak of a lack of land). 80 units are a million hectares. Countries that live from towns and trade stay out: an urban share (`cwp_demog_urban_share`) of 0.15 or more, where curve F's transition is complete, or of 0.08 or more where 70% or more can read.
- *Low births* (`cwp_fp_case` 2): 14 births or fewer (`cwp_fp_low_births_limit`: 14 is its value without curve G, here and below), and no allowances that raise them by 8% or more.

Crowded countries that govern themselves, worked out from the saves of an observer run (build 60269e37e, January 1947, September 1948 and January 1950) with curve F's terms: Nationalist and Communist China, the Philippines, Nepal, the State of Vietnam, Indonesia, Albania, Southern Rhodesia, Yugoslavia, Egypt, Yemen, Haiti, El Salvador, Peru, Saudi Arabia, Lebanon, Guatemala and Ceylon, and the two Koreas once their occupation ends. Colonies count from independence: Vietnam, Nyasaland, Rwanda, Somalia, Sierra Leone.
The urban share keeps out Britain (0.44), Belgium (0.39), New Zealand, Norway, the occupied Germanies, Japan (0.28), Austria, Czechoslovakia, the Netherlands (0.21), Ecuador, Israel and Hong Kong. Literacy with towns keeps out Italy (0.12, 73%), Hungary (0.10, 92%) and Cuba (0.10, 77%). India has 39 units a million people in 1947 and passes 35 at about 475M within its borders of that year; Iran (74) passes it at about 35M.

**Policies** (`cwp_fp_policy`), one at a time. Pressing a policy replaces the one in force; pressing it again ends it. After any change, five years pass before the next adoption.

| Policy | Needs | Effect on births (percent of births) | A year | Price |
|---|---|---|---|---|
| 1 Family Planning Clinics | a health law, Health System 1 | up to -30% x schooling x clinics x clergy, x fade | 2 points | 2% of revenue, bureaucracy -5%, devout -2 approval |
| 2 Birth Quotas | a health law, Health System 1, censorship or outlawed dissent, Police 2 | up to -35% x (0.5 + 0.1 x Police), x fade | 4 points | bureaucracy -10%, legitimacy -10, rural folk -4, intelligentsia -2, devout -4, 2% of the lower strata radical a year |
| 3 Family Allowances and Nurseries | Social Security 1 | up to +12% x (0.3 + 0.7 x Social Security / 5), x 0.6 where the law bars women from work and vote | 2 points | 5% of revenue; the poor gain 0.5 standard of living, unions +1 |
| 4 Abortion and Contraception Ban | censorship or outlawed dissent, Police 2 | a jump of up to +80%, 30% of it lost each year down to +5% | at once | authority -10%, legitimacy -5, deaths +1%, intelligentsia -4, unions -2, 1% of all people radical a year (2% where women work or vote); devout +2 |

- Schooling = 0.4 + 0.6 x literacy x what the law lets women do (no rights 0.5, own property 0.7, workplace 0.9, suffrage 1). Clinics = 0.4 + 0.12 x Health System level (0.52 at level 1, 1 at level 5; 0 without a health law): the first clinics reach the women who want them most. At 25% literacy and women who may own property, a level 1 country gets 8% fewer births, 5% if the clergy takes 40%. The tooltip shows each factor.
- Clergy: without state atheism, and while the devout are outside the government with 5% clout or more, they take away twice their clout (at most 50%), three times under a state religion (at most 60%). Bringing them into the government or accepting their terms in event `cwp_fp.1` ends it. Iran's clergy endorsed the program of 1989.
- Fade: clinics lose force from 25 births and have none at 12 (they give people the families they want).
  Quotas fade from 25 to 8: they push births below what families want. The ban's jump needs people who already limit their families: full at 20 births, none at 35.
- An ended policy leaves births at 5 points a year.
- Clinics that follow quotas do not hold on to the larger cut: it also goes back at 5 a year.
- An ended ban leaves at once, down to +5%. Otherwise a ban of one day would give extra births for years without its costs.
- Repealing the health law closes the clinics within a month.

The percent becomes points of `state_birth_rate_mult`: percent x the multiplier without the policy (-20% at a multiplier of 0.6 is -12 points). **Curve F and the clinics meet at the same floor**: curve F brings births down as towns grow, the clinics bring part of that forward, and both stop near 12. So clinics shorten the transition and do not deepen it. Curve G (branch j3) changes the numbers, not the logic: re-run the simulation when it lands.

**If nothing is done:** Overcrowded Classrooms (education access -3 points) while births are 25 or more and land is short.
Small Age Groups (conscription -10%, armed forces and petty bourgeoisie -1) while births are 14 or fewer and the entry is open. Allowances that raise births by 8% or more end it (`cwp_fp_low_births_answered`), and each such year counts toward `births_recovered`. 12 x (0.3 + 0.7 x 3 / 5) = 8.6, so this takes three Social Security levels and a law that lets women work or vote (two levels give 7.0; five without that law 7.2).

**The generations.** The game takes a birth cut from workers and children alike, at once. Missing births per 1,000 people are therefore added up in five-year groups (`cwp_fp_gen_1` to `_4`); 15 to 19 years after the birth they move to `cwp_fp_gen_old`, which loses an eighth every five years (40 working years). (Children missing - workers missing) / 5 is the number of units of 0.1 points of Workforce Ratio, capped at 5 points. Positive: Demographic Dividend. Negative: Missing Generation. Scale: 200 missing per 1,000 people (20 years of strict quotas) would shift a true ratio of 0.45 by about 9 points; the mod uses 4, near the unions' +5.
After a rise in births the first 15 to 20 years cost workers (More Children to Raise). When the loss reaches 1.2 points and 60 workers per 1,000 people are missing, event `cwp_fp.3` tells it once: a later retirement age or higher wages.
A ban's births are booked by the month (`cwp_fp_book_ban`): the jump x births before policy x months in force / 12, at each yearly count and when the ban ends. A ban of six months at Police 2 (+56%) on 14 births books 0.56 x 14 x 6 / 12 = 4 extra births per 1,000 people. Before, a ban that ended ahead of its first count left no trace here.

**Backlash.** Quotas and the ban collapse when (a) the interest group that led the government when they began leaves it within 12 months of an election, (b) legitimacy is below 25 or radicals are 25% for 12 months in a row, or (c) the free speech law no longer silences people. Event `cwp_fp.2` warns once (at an election, or 10% radicals) and offers clinics instead. After a collapse, clinics work half as well for 10 years, as in India after 1977.

## Endings (`cwp_record_ending`, key `population_policy`)

| Ending | When |
|---|---|
| `births_fell` | 20 births or fewer, with a policy during the entry and never coercion. Clinics in force go on as ordinary health care (`cwp_fp_policy` 5), without the extra cost |
| `births_forced_down` | 20 births or fewer, with quotas or a ban during the entry and none in force now. Coercion Exposed for 5 years |
| `births_fell_unaided` | 20 births or fewer, never a policy |
| `policy_dropped` | the government ended its policy 7 years ago and took no other |
| `coercion_collapsed` | backlash, above |
| `births_recovered` | 10 counts in a row with more than 14 births, or with allowances worth 8% or more, without the ban, in a low-birth entry; allowances go on (`cwp_fp_policy` 6) |
| `small_families_accepted` | 15 years of low births without any policy; the entry does not reopen for low births for 30 years |
| `void` (hidden) | another country governs here, or land has been ample for 5 years without a policy |

`generation_missing` is counted under its own key, `population_echo`, because it comes after the entry's own ending.

The entry cannot reopen for 10 years. A policy that already goes on as an ordinary service stays whatever ending comes; its button ends it. It stays open as long as a policy is in force: it is where the policy is held.

## AI

Clinics: weight 25 (5 where a preaching clergy meets a state religion), times `cwp_ai_money_factor`; 0 while less than 10% of its bureaucracy is unused (`relative_bureaucracy`, a fraction) or `scaled_debt` is above 0.5. Above 0.5 it also closes the clinics that the program pays (weight 25), as it ends allowances; clinics that became ordinary health care stay.
Most states never coerce. Quotas: only with 20 or fewer units of arable land a million people, ten crowded counts in a row, no voting franchise, unfree speech, no state religion and no devout in the government; then a 1% roll a year, about 3% in a one-party state or a command economy (`cwp_fp_ai_resolved`). That is about 60% within 30 years for the hardest case, a quarter for the others. It ends quotas at 14 births. The ban: low births, no franchise, outlawed dissent, the same roll. Allowances: only from a surplus larger than their cost and debt under 25% of the limit; ended above 50%.

## Simulation

A throwaway Python interpreter ran the shipped script files (values, triggers, yearly and monthly effects, outcomes) on three toy countries from 1965 to 2045, with curve F and a mortality modifier falling from 0.95 to 0.75 (poor), 0.9 to 0.7 (middle), 0.75 to 0.65 (rich). No migration, no feedback on living standards. Inputs: poor 300M people, arable 8,000, living standard 20 to 25.5, literacy 25 to 80%, Health System 1 to 3.5, clergy 20% clout; middle 30M, 1,000, 20 to 28, 50 to 95%, 2 to 5; rich 50M, 1,500, 27 to 40. Population in millions; births per 1,000 in brackets.

| Country, policy | 1985 | 2005 | 2025 | 2045 | 2045 against none |
|---|---|---|---|---|---|
| Poor, none | 480 (33.6) | 719 (24.3) | 870 (13.4) | 963 (13.4) | |
| Poor, clinics from 1970 | 469 (31.8) | 676 (22.6) | 805 (13.1) | 885 (13.1) | -8% |
| Poor, quotas 1975-77, voted out | 477 (33.6) | 716 (24.3) | 866 (13.4) | 959 (13.4) | -0.5% |
| Poor, quotas 1979-2015 | 470 (25.5) | 599 (17.7) | 689 (13.4) | 763 (13.4) | -21% |
| Middle, none | 47 (29.5) | 60 (13.6) | 67 (12.3) | 74 (12.3) | |
| Middle, clinics from 1970 | 46 (26.3) | 56 (13.4) | 62 (12.3) | 68 (12.3) | -7% |
| Middle, quotas 1979-2015 | 47 (22.5) | 54 (12.5) | 59 (12.3) | 65 (12.3) | -11% |
| Rich, none | 54 (12.1) | 59 (12.0) | 65 (11.6) | 71 (11.6) | |
| Rich, allowances from 1970 | 55 (13.3) | 62 (13.2) | 69 (12.8) | 77 (12.8) | +9% |
| Rich, ban 1967-90 | 56 (12.7) | 61 (12.0) | 67 (11.6) | 74 (11.6) | +3% |

Workforce Ratio under the poor country's quotas (points): +0.8 in 1986, +2.8 in 1998, then falling: +1.2 in 2007, -1.1 in 2016, -3.0 in 2031, -2.4 in 2043. The fall starts about 20 years after the quotas began.

Against history:

- **Clinics.** Matlab, Bangladesh: the program villages had about 15% fewer births than the control villages ([Joshi and Schultz 2007](https://docs.iza.org/dp2639.pdf)). The formula gives 16% for full clinics at 20% literacy: 30 x (0.4 + 0.6 x 0.2). Iran fell from 6.6 children a woman (1977) to 2.0 (2000) ([PRB](https://www.prb.org/resources/iran-achieves-replacement-level-fertility/)), but one study finds that clinics explain "a relatively small part" of the rural fall ([Hashemi and Salehi-Isfahani](https://ideas.repec.org/a/ucp/ecdecc/doi10.1086-668281.html)). Thailand: 6.8 (1957) to 2.03 (1991) ([CS Monitor 1992](https://csmonitor.com/1992/0708/08111.html)). Curve F carries most of such falls; the clinics add 5 to 11 percent at their height.
- **India 1976-77.** Over 8 million sterilizations, quotas with pay withheld, and a lost election in 1977 ([Al Jazeera](https://www.aljazeera.com/features/2025/6/25/india-forcibly-sterilised-eight-m-men-one-village-remembers-fifty-years-later)). In the game two years of quotas reach about -8% and leave almost no trace in the population.
- **China.** Births per 1,000: 33.4 (1970), 17.8 (1979), 23.3 (1987), 14.0 (2000), 12.0 (2015) ([World Bank data at FRED](https://fred.stlouisfed.org/data/SPDYNCBRTINCHN)). Estimates of births averted run from 100 to 400 million ([review](https://pmc.ncbi.nlm.nih.gov/articles/PMC4657744)); the game's 181 to 200 million fewer people of 870 to 963 sits inside.
- **Romania.** Births 14.3 (1966) to 27.4 (1967), back to 14.3 in 1983; over 9,000 women died of illegal abortions 1965-1989 ([Wikipedia](https://en.wikipedia.org/wiki/Abortion_in_Romania), [Decree 770](https://en.wikipedia.org/wiki/Decree_770)). At Police 5 the jump takes 14.3 to 25.7. The +1% deaths is about 2,300 a year in a country of 23 million: more than the 400 or so women a year. It also stands for deaths of unwanted infants (assumed, not sourced), and 1% is the smallest whole step.
- **France, Singapore.** French policy added about 0.1 to 0.2 children a woman ([Institute for Family Studies](https://ifstudies.org/blog/does-pronatal-policy-work-it-did-in-france)); Singapore's rose from 1.43 (1986) to 1.96 (1988, a Dragon year) and fell back to 1.75 in 1989 ([figures](https://demography.subwiki.org/wiki/Fertility_in_Singapore)). +10 to 12% on 1.7 children is 0.17 to 0.2. The Swedish effect was not looked up.

## The ageing entry

An entry about an ageing society exists on another branch. The two do not name each other in script. They meet in the numbers: that branch counts an age index from births and growth, so policies here move it, and both use small `state_working_adult_ratio_add` steps, which add up. When it lands, check that a country with a missing generation does not lose more than about 5 points of Workforce Ratio in total, and that both entries' texts stay distinct: this one is about births, that one about pensions and care.

## What a launch must check

- error.log: `cwp_fp_` lines.
- `event cwp_fp.90 TAG` logs the terms. Add them up and compare with the Birth Rate tooltip of a state: a term that the tooltip has and the log lacks belongs in `cwp_fp_law_terms`.
- The entry's status line and buttons on screen (two to a row), the long clinic tooltip, the ending boxes.
- Birth rate tooltip of a state: Fewer Births by Policy with a whole number.
- The devout interest group's approval line "Preaching against Birth Control", and that it goes away when the devout enter the government (after the next yearly count).
- Variables built from a parameter (`cwp_fp_$V$`): no "read but never set" lines.
- An observer run: how many entries open, and the shares in `outcome-targets.tsv`.

Console (`event cwp_fp.9N TAG`):

| Event | Does |
|---|---|
| 90 | logs births, multiplier, policy, generations |
| 91 | opens the entry for too many births |
| 92 | one yearly count at once; repeat it to move years, and let a day pass between two, because modifiers removed and added again on one day may not add up |
| 93 | lifts the five-year wait |
| 94 | opens the entry for low births (the USA or Belgium) |
| 95, 96 | quotas, ban without their conditions |
| 97 | makes quotas or the ban collapse at the next check |
| 98, then 92 | a missing generation |

## Limits

- The schooling of girls is a proxy (literacy and one law). The game does not count girls at school.
- The policy modifier works on every pop alike, though its size is taken at the country's average living standard.
- The ban stays under curve F's ceiling of 3.5% a year for every pop. It opens at 14 births or fewer, a multiplier of 0.48 or less; +80% makes that 0.87, and the ceiling is 1.26.
- A new country that wins a civil war starts without the old one's variables, so its generations are lost.
- `births_fell` counts any policy during the entry, however short.
