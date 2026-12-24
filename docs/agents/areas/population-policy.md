# Population policy (`cwp_fp_`)

One journal entry, Population Policy (`je_cwp_population_policy`), holds what a government does about the number of births. Task 15, piece e. The population curve itself is [population.md](population.md) ("Curve F"); this area reads it and never edits it. Untested in game.

Files: `common/{journal_entries,scripted_buttons,scripted_effects,script_values,scripted_triggers,static_modifiers,on_actions}/cwp_fp_*.txt`, `events/cwp_fp_events.txt`, `localization/english/cwp/economy/cwp_fp_l_english.yml`. No shared script file is edited.

## How it works

Pattern: competing checklists (2) with standing stances and no bar. The number to watch is births per 1,000 people, in the status line. Everything is counted once a year (`cwp_fp_yearly`, chained to `on_yearly_pulse_country`) for countries with a million people that govern themselves.

**Births** = base x (1 + (transition + land - urban density + lever + laws and technologies) / 100 - 0.1 x literacy), then our own policy points. Base is curve F at the country's average standard of living (54 up to 10, 3.12 less a step, 29 from 18). The first four terms are the variables that `cwp_demog_update` puts into its modifiers. Laws and technologies are listed by hand in `cwp_fp_law_terms`: women's rights +5, +2, -2 or -5, and `immunosuppressants` +1.

This does not read `modifier:state_birth_rate_mult`, because nobody has shown that a script value can read it from a country. If it read 0, every crowded country would open and no entry would ever end. The price is upkeep:

- **A new birth term must be added to `cwp_fp_law_terms`.** Find them with `grep -rn birth_rate_mult common`.
- **Curve G (branch j3) also puts -18% on births in `base_values`.** Set `cwp_fp_births_everywhere` to -18 in the merge that brings it. Rich countries then start near 10 births in 1946, so the low-birth limit of 14 must come down too, and the simulation must run again.
- Left out on purpose: the food company's prosperity bonus (+5), the devout trait (+2.5), one amendment (-1), and what works on single states (hunger, unemployment). They come to a few births at most.

**Who gets the entry**, after two yearly counts in a row (so none in 1946):

- *Too many births for the land* (`cwp_fp_case` 1): 25 births or more, and 35 or fewer units of arable land a million people (`cwp_demog_transition_land_none`, the point where curve F starts to speak of a lack of land). 80 units are a million hectares. Countries that live from towns and trade stay out: an urban share (`cwp_demog_urban_share`) of 0.15 or more, where curve F's transition is complete, or of 0.08 or more where 70% or more can read.

Crowded countries that govern themselves, worked out from the saves of an observer run (build 60269e37e, January 1947, September 1948 and January 1950) with curve F's terms: Nationalist and Communist China, the Philippines, Nepal, the State of Vietnam, Indonesia, Albania, Southern Rhodesia, Yugoslavia, Egypt, Yemen, Haiti, El Salvador, Peru, Saudi Arabia, Lebanon, Guatemala and Ceylon, and the two Koreas once their occupation ends. Colonies count from independence: Vietnam, Nyasaland, Rwanda, Somalia, Sierra Leone.
The urban share keeps out Britain (0.44), Belgium (0.39), New Zealand, Norway, the occupied Germanies, Japan (0.28), Austria, Czechoslovakia, the Netherlands (0.21), Ecuador, Israel and Hong Kong. Literacy with towns keeps out Italy (0.12, 73%), Hungary (0.10, 92%) and Cuba (0.10, 77%). India has 39 units a million people in 1947 and passes 35 at about 475M within its borders of that year; Iran (74) passes it at about 35M.

**Policies** (`cwp_fp_policy`), one at a time. Pressing a policy replaces the one in force; pressing it again ends it. After any change, five years pass before the next adoption.

| Policy | Needs | Effect on births (percent of births) | A year | Price |
|---|---|---|---|---|
| 1 Family Planning Clinics | a health law, Health System 1 | up to -30% x schooling x clinics x clergy, x fade | 2 points | 2% of revenue, bureaucracy -5%, devout -2 approval |

- Schooling = 0.4 + 0.6 x literacy x what the law lets women do (no rights 0.5, own property 0.7, workplace 0.9, suffrage 1). Clinics = 0.4 + 0.12 x Health System level (0.52 at level 1, 1 at level 5; 0 without a health law): the first clinics reach the women who want them most. At 25% literacy and women who may own property, a level 1 country gets 8% fewer births, 5% if the clergy takes 40%. The tooltip shows each factor.
- Clergy: without state atheism, and while the devout are outside the government with 5% clout or more, they take away twice their clout (at most 50%), three times under a state religion (at most 60%). Bringing them into the government or accepting their terms in event `cwp_fp.1` ends it. Iran's clergy endorsed the program of 1989.
- Fade: clinics lose force from 25 births and have none at 12 (they give people the families they want).
- An ended policy leaves births at 5 points a year.
- Repealing the health law closes the clinics within a month.

The percent becomes points of `state_birth_rate_mult`: percent x the multiplier without the policy (-20% at a multiplier of 0.6 is -12 points). **Curve F and the clinics meet at the same floor**: curve F brings births down as towns grow, the clinics bring part of that forward, and both stop near 12. So clinics shorten the transition and do not deepen it. Curve G (branch j3) changes the numbers, not the logic: re-run the simulation when it lands.

**If nothing is done:** Overcrowded Classrooms (education access -3 points) while births are 25 or more and land is short.

**The generations.** The game takes a birth cut from workers and children alike, at once. Missing births per 1,000 people are therefore added up in five-year groups (`cwp_fp_gen_1` to `_4`); 15 to 19 years after the birth they move to `cwp_fp_gen_old`, which loses an eighth every five years (40 working years). (Children missing - workers missing) / 5 is the number of units of 0.1 points of Workforce Ratio, capped at 5 points. Positive: Demographic Dividend. Negative: Missing Generation. Scale: 200 missing per 1,000 people (20 years of strict quotas) would shift a true ratio of 0.45 by about 9 points; the mod uses 4, near the unions' +5.

## Endings (`cwp_record_ending`, key `population_policy`)

| Ending | When |
|---|---|
| `births_fell` | 20 births or fewer, with a policy during the entry and never coercion. Clinics in force go on as ordinary health care (`cwp_fp_policy` 5), without the extra cost |
| `births_fell_unaided` | 20 births or fewer, never a policy |
| `policy_dropped` | the government ended its policy 7 years ago and took no other |
| `void` (hidden) | another country governs here, or land has been ample for 5 years without a policy |

The entry cannot reopen for 10 years. A policy that already goes on as an ordinary service stays whatever ending comes; its button ends it. It stays open as long as a policy is in force: it is where the policy is held.

## AI

Clinics: weight 25 (5 where a preaching clergy meets a state religion), times `cwp_ai_money_factor`.

## Simulation

A throwaway Python interpreter ran the shipped script files (values, triggers, yearly and monthly effects, outcomes) on three toy countries from 1965 to 2045, with curve F and a mortality modifier falling from 0.95 to 0.75 (poor), 0.9 to 0.7 (middle), 0.75 to 0.65 (rich). No migration, no feedback on living standards. Inputs: poor 300M people, arable 8,000, living standard 20 to 25.5, literacy 25 to 80%, Health System 1 to 3.5, clergy 20% clout; middle 30M, 1,000, 20 to 28, 50 to 95%, 2 to 5; rich 50M, 1,500, 27 to 40. Population in millions; births per 1,000 in brackets.

| Country, policy | 1985 | 2005 | 2025 | 2045 | 2045 against none |
|---|---|---|---|---|---|
| Poor, none | 480 (33.6) | 719 (24.3) | 870 (13.4) | 963 (13.4) | |
| Poor, clinics from 1970 | 469 (31.8) | 676 (22.6) | 805 (13.1) | 885 (13.1) | -8% |
| Middle, none | 47 (29.5) | 60 (13.6) | 67 (12.3) | 74 (12.3) | |
| Middle, clinics from 1970 | 46 (26.3) | 56 (13.4) | 62 (12.3) | 68 (12.3) | -7% |

Against history:

- **Clinics.** Matlab, Bangladesh: the program villages had about 15% fewer births than the control villages ([Joshi and Schultz 2007](https://docs.iza.org/dp2639.pdf)). The formula gives 16% for full clinics at 20% literacy: 30 x (0.4 + 0.6 x 0.2). Iran fell from 6.6 children a woman (1977) to 2.0 (2000) ([PRB](https://www.prb.org/resources/iran-achieves-replacement-level-fertility/)), but one study finds that clinics explain "a relatively small part" of the rural fall ([Hashemi and Salehi-Isfahani](https://ideas.repec.org/a/ucp/ecdecc/doi10.1086-668281.html)). Thailand: 6.8 (1957) to 2.03 (1991) ([CS Monitor 1992](https://csmonitor.com/1992/0708/08111.html)). Curve F carries most of such falls; the clinics add 5 to 11 percent at their height.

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

## Limits

- The schooling of girls is a proxy (literacy and one law). The game does not count girls at school.
- The policy modifier works on every pop alike, though its size is taken at the country's average living standard.
- A new country that wins a civil war starts without the old one's variables, so its generations are lost.
- `births_fell` counts any policy during the entry, however short.
