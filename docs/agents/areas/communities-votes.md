# Votes in the European Communities (`cwp_ecv_`)

Common policies, votes by population and the empty chair, inside `je_cwp_eur_communities` (founding and joining: [western-europe.md](western-europe.md)). Built 24 December 2026, **untested in game**.

## Packages

No date anywhere. From stage 2 (the common market), a new chair (yearly rotation) may table one policy, unless the Council adopted one in the last 3 years or turned one down in the last 600 days. The chair gets `cwp_ecv.1`, the other members `cwp_ecv.2`, and the vote closes on the third monthly pulse. No answer counts as yes.

| Policy | For | Paid by (`cwp_cost_s` a week each) |
|---|---|---|
| Common farm prices | all: agriculture throughput +5%, Rural Folk +1 | members under 75% of the average commercial farm levels per person |
| Regional fund | members under 75% of the average GDP per head: construction +5% | the richest third |
| Open internal market | all: export advantage +5%, manufacturing +3% | nobody |
| Majority voting | the rule changes | needs two adopted policies, 96 months of common market and every vote |

- **Rule:** `global_var:cwp_eur_ec_rule`. Unanimity needs 100% of the votes, majority voting 70% (the Treaty of Rome's 12 of 17 votes is 70.6%), the compromise 70% with a veto for each member with four votes. Accessions and the rule itself always need every vote.
- **Votes:** 4 with 15% of the members' population, 2 with 4%, else 1. The vote runs on the organization template as proposal `ec_package`; `cwp_io_vote_weight_ec` returns the population votes only while a package is open. The first enlargement needs two adopted policies ([western-europe.md](western-europe.md)). Accessions wait while a package is open or a chair is about to propose, so the two never overlap. An accession already before the members when a chair is left stands still until the Council sits again.
- **Who pays** is worked out by `cwp_ecv_sort_members`, each year and before a chair proposes.
- **AI:** yes 80, a price 20 (+60 if it pays), no 0 (+60 if it pays or its cabinet dislikes the policy: `cwp_ecv_government_dislikes`).

## The empty chair

Two ways in, both for a member with four votes that voted no (`cwp_ecv.3`): a package passed over its vote, or majority voting failed while the rule was unanimity. If several voted no, the largest is asked. It may accept (its angriest governing group -2 for 2 years, only when outvoted) or leave its chair empty: legitimacy +5, no packages, no accessions, and no member receives any benefit of membership.

| Month | |
|---|---|
| 3 | the other members with four votes are asked (`cwp_ecv.4`); if there is none, the largest other member |
| 5 | half or more of the answers give way: `compromise` |
| 17 | after a year of holding firm the absent government returns (`majority_stands`: prestige -5% for 2 years), leaves (`member_left`) or stays away another year (`cwp_ecv.5`), and the others are asked again, 20 readier to give way each year |

After a compromise, majority voting can be tabled again once no member with four votes has a Gaullist ruler. A policy adopted over the absent member's vote stays in force after every ending.

- **Targets:** key `ec_empty_chair` and `sys_ec_empty_chair` in `outcome-targets.tsv`. A rough simulation outside the game gave about a third of runs with an empty chair, 69/24/7 between the endings. Levers: the weights of `cwp_ecv.3` option b, `cwp_ecv_guards_sovereignty`, `cwp_ecv.4`.
- **Hook:** the country variable `cwp_eur_ec_outvoted_bitter` (10 years, set on return) is meant for a referendum on leaving. Until one reads it, it makes the member's AI vote no more often (+20), so the game does not log it as unread.

## Test path

`event cwp_ecv.90 FRA` (any West European democracy) founds the Communities; let two months pass; `event cwp_ecv.91 FRA` jumps to an old common market with two policies; `event cwp_ecv.92 FRA` puts France in the chair and asks for its proposal. `event cwp_ecv.93 FRA` asks France whether to leave its chair empty.

## What to check in game

- The status line in each state (rule and chair, vote, empty chair) fits on one line.
- `cwp_ecv.2` shows our votes, the total and whether we pay; the numbers match the modifiers that follow.
- During an empty chair no member has the modifiers of the common market or of a package; they return the month it ends.
- `country_has_building_group_levels(bg_agriculture)` is assumed to include child groups, so subsistence farms and logging are subtracted. If nobody ever pays for farm prices, that is wrong.
