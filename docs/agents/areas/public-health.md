# Public health: health laws and hospitals (`cwp_hl_`)

Sprint 2 task 15, pieces a1 (laws) and a2 (hospitals). Untested in game.

**Rule of the area.** The population curve ([population.md](population.md), Curve F) was fitted with the cuts in deaths the mod already had. Health content moves or withholds those cuts; it never adds a permanent new one for a country that does everything.

## The health laws (`common/laws/00_health_system.txt`)

| Law | Shown as | What it is |
|---|---|---|
| `law_no_health_system` | No Health System | The state neither pays for nor organizes care |
| `law_charitable_health_system` | Charity Hospitals | Churches, missions, charities, municipal poor relief |
| `law_private_health_insurance` | Private Health Insurance | Voluntary insurance and fees |
| `law_public_health_insurance` | Statutory Health Insurance (key unchanged) | Compulsory sickness funds, paid by contributions from wages |
| `law_national_health_service` | National Health Service (new) | Paid from taxes, hospitals run by the state, open to everybody |

All five use `institution_health_system`. What a level of it gives, everything built:

| | Charity | Private | Statutory insurance | National Health Service |
|---|---|---|---|---|
| Deaths, public hospitals included (below) | -3% | -0.1% per wealth level and -0.1% per point of average living standard | -5%, peasants -4% | -5% |
| Standard of living | - | +0.5, upper strata only | +0.5 | +0.5, lower strata +0.6 |
| Bureaucracy cost of the institution | -20% | -40% | 0 | +25% |

- The service cuts deaths as the old public insurance did, never more. Insurance now gives peasants 1 point less a level (5 points at level 5): they pay no contributions from wages.
- An urban country without peasants also gains from the service: +0.1 standard of living a level for the lower strata (+0.5 at level 5), because care is free for people who earn little. On Curve F between living standard 12 and 50, +0.5 lowers deaths by 0.5 x 0.000037 x 12 = 0.2 per 1,000 a year and births by 0.5 x 0.0000875 x 12 = 0.5, so it adds no people.
- The +25% is the price of both: USSR, level 5, 217M people: about 12.5 bureaucracy a level per million (institutions.md) x 5 x 217 = 13,600, so +3,400, about 2% of what the USSR uses.
- `law_national_health_service` is a law of its own, not a variant (`parent`): 1.15 gives a variant its parent's stances and rejects its own, and the two must differ.
- **"Public health care" in script is `cwp_hl_state_health_law = yes`** (country scope, `cwp_hl_triggers.txt`): either of the two. Do not test one law where both are meant.
- The AI does not start on the service while it is short of bureaucracy or in default (`ai_will_do`).

### Stances on the National Health Service

| Stance | Ideologies |
|---|---|
| Strongly approve | proletarian (group and movement), free trade unionism, social democratic, democratic socialist (leader and movement) |
| Approve | state paternalism, cooperative agrarianism, paternal conservative |
| Neutral | religious social solidarity, traditionalist minoritarian movement |
| Disapprove | organized employers, corporatist, pious, traditionalist movement |
| Strongly disapprove | individualist |

The democratic socialist movement now only approves of insurance, so it presses on for the service once insurance stands. That, organized labor and social democrats are how Britain reaches a health service: nothing forces it.

## 1946 start laws

A start law describes what people met in 1946, not what a new act promised ([start-laws.md](start-laws.md)). In order:

1. **National Health Service**: the state runs hospitals from taxes and any resident may use them.
2. **Statutory insurance**: a compulsory scheme with medical care in operation for the wage earners of the country or its main cities, or sick clubs that a pension rule makes near compulsory.
3. **Private insurance**: voluntary insurance and fees pay for most care.
4. **Charity**: hospitals of churches, missions, charities, welfare boards or the state treat the poor; no insured right.
5. **None**: most people have no hospital in reach, or (tag comments "could not fund") the start-situation work took the institution away for want of money.

A cash benefit alone (Ireland) or a maternity scheme alone (Turkey, Cuba) is not insurance. A scheme in one district (Mexico, Venezuela 1944) is not either.

| Tag | 1946 law | Before | Why | Source |
|---|---|---|---|---|
| GBR | insurance | private | Act of 1911, insured workers. The 1946 Act is not in force | [A], [D] |
| FRA | insurance | private | reorganized in 1945; the fund repays 80% | [B] |
| BEL | insurance | private | compulsory by the orders of December 1944 | [A], [B] |
| NET | insurance | private | decree of 1 July 1941, 3.4M compulsorily insured in 1942, kept after 1945 | [E] |
| LUX | insurance | private | 1901 | [C], [B] |
| NOR | insurance | private | 1909; compulsory, employer pays a share | [C], [B] |
| DEN | insurance | private | voluntary in law, over 80% insured because pensions require it | [B] |
| ITA | insurance | private | unified system from the Act of 1943 | [B] |
| GRE | insurance | private | general social insurance institute | [B] |
| SPA | insurance | charity | Act of 1942, in operation | [A], [B] |
| AOZ, BOZ, FOZ, DDR, AUS | insurance | same | sickness funds since 1883 and 1888, restored after the war | [C], [B] |
| CZH, HUN, POL, YUG, BUL, ROM | insurance | same | 1919, 1891, 1920, 1922, 1924, 1912 | [C] |
| JAP | insurance | same | 1922 for firms, 1938 for communities, about 40M members in the war | [B], [C] |
| CHL | insurance | charity | 1924, all manual workers, farm and domestic workers included | [A], [C] |
| PEU | insurance | charity | 1936, manual workers, farm workers included | [A] |
| COS | insurance | charity | 1941, six leading cities | [A] |
| RUS | service | insurance | free state care for all persons, run by the health departments | [B] |
| NZL | service | private | 1938; hospital care for every resident without an income test | [A], [F] |
| MGL | service | none | Soviet model, national budget, free and universal | [G] |
| USA, CAN | private | same | no national health insurance | [A], [B] |
| AST, SAF | private | same | Australian acts of 1938 and 1944 not in force; South African service only planned | [A] |
| SWE, ICL | private | same | voluntary subsidized funds | [B] |
| FIN | private | same | no health insurance | [B] |
| SWI | private | insurance | voluntary subsidized funds, compulsory in some cantons only | [B] |
| IRE | charity | private | national insurance pays mainly cash | [B] |
| TUR | charity | insurance | only maternity insurance from 1945 | [B] |
| SRI | charity | none | about 250 public institutions by 1948; fees until 1951 | [H] |
| URU | charity | same | law 9202 of 1934: free only in "notorious poverty" | [I] |
| ARG, BRZ, CUB, CLM, MEX, POR, PRG | charity | same | insurance planned, partial or for one district or trade | [A], [B] |
| ECU, PNM | none | same | insurance for industry, commerce and officials existed; the institution was taken away for want of money | [A] |
| HND, ALB, NRK, others | none | same | Indian health insurance is of 1948, Albanian of 1947 | [B] |

Sources: [A] [Social Security Bulletin, August 1945](https://www.ssa.gov/policy/docs/ssb/v8n8/v8n8p27.pdf). [B] [Social Security Bulletin, March 1950](https://ssa.gov/policy/docs/ssb/v13n3/v13n3p3.pdf). [C] [ILO, Studies and Reports, Series M no. 6](https://zenodo.org/records/3582818/files/ILO-SR_M6_engl.pdf.txt?download=1). [D] [Social Security Administration, programs before 1935](https://www.ssa.gov/history/pre1935table2.html). [E] [Dutch sickness funds, Erasmus University](https://repub.eur.nl/pub/22116/Medical-wage-slave-or-worthy-professional.pdf). [F] [Social Security Bulletin, September 1945](https://www.ssa.gov/policy/docs/ssb/v8n9/v8n9p3.pdf). [G] [Asian Development Bank, Mongolia](https://www.adb.org/sites/default/files/publication/936456/evolution-mongolia-health-care-system.pdf) (no dates for single hospitals). [H] [Globalization and Health 2019](https://globalizationandhealth.biomedcentral.com/articles/10.1186/s12992-019-0522-6). [I] [Uruguay, law 9202](https://www.impo.com.uy/bases/leyes/9202-1934). The sources were read through a summarizing reader, not page by page. Colonies keep their package's law (charity in most colonies, none in protectorates); no source was checked for them.

What the changed laws do on day one: insurance gives +0.5 standard of living a level, so the nine countries that leave private for it gain 1.5 (Luxembourg 1), Spain 1.5, Chile, Peru and Costa Rica 1; Switzerland loses 2.5 and Turkey 1.5. The service gives the lower strata another +0.5 in the USSR, less in New Zealand and Mongolia (0.1 a level). Mongolia and Ceylon gain an institution: 24 and 90 bureaucracy a week (12.5 a level per million people). If the start offices are resized, rerun `start-admin` (institutions.md).

A console check in game: Britain shows Statutory Health Insurance at level 3, the USSR the National Health Service at level 5, India no health system.

## Public hospitals (a2)

A production method of the offices (`building_government_administration`, group `pmg_cwp_hl_public_hospitals`), not a building. The first version was a building of its own: 1,052 levels in 460 states. Counted in saves, one more government building per state adds about 2 pops in 1947 and 4 in 1991, so that version meant 700 to 1,200 pops at the start and 1,600 to 2,000 by 1991 (1 to 2.5% of all), and 460 buildings. The number of pops is the first suspect for slow late years (`performance.md` on the combined build). Hospitals now sit in a workplace that exists already and employ clerks, or bureaucrats from Intensive Care on, whom the offices of the time employ anyway. A clerk group that grows can still split a little.

**What the player does.** Chooses in which states' offices run hospitals and with which method, pays for staff and medicine, and builds more offices where the existing ones cannot serve everybody. Without a health law the methods are locked (`unlocking_laws`).

| Method | Technology | Serves, per office | Staff | Goods | Per million served: goods, wage units |
|---|---|---|---|---|---|
| General Wards | - | 300,000 | 750 clerks | 1 paper | 100, 3,750 |
| Specialist Departments | paracetamol (era 3) | 400,000 | 750 clerks | 1.5 paper | 113, 2,813 |
| Intensive Care | immunosuppressants (era 6) | 600,000 | 250 bureaucrats | 2 paper | 100, 1,667 |
| Electronic Health Records | big_data_science (era 9) | 800,000 | 250 bureaucrats | 1 computers | 113, 1,250 |

At 1946 wages (0.07 to 0.117 a wage unit) a million people cost 360 to 540 a week.

**Medicine is not an input.** An input shortage cuts everything a building makes (institutions.md, "Measuring it"), so an office that lacks medicine or electricity would lose bureaucracy and tax capacity, and most countries have no pharmaceutical plant. Medicine counts through the market instead: while the market is short of it, coverage falls by a quarter. Without the economy branch, whose households buy medicine, that will be rare.

**Coverage** is counted for the country, because offices stand in few states (USA 16, USSR 80): `cwp_hl_coverage_now` = people served by all offices with hospitals x occupancy, x 0.75 while the capital's market is short of pharmaceuticals, / population, at most 1. The refresh stores it in `cwp_hl_served`; the epidemics read that (`cwp_hl_country_coverage`).

**The cut.** `cwp_hl_hospital_care` on the country: -0.1% deaths a unit, multiplier `cwp_hl_hospital_care_value` = coverage x Health System level x weight of the law, in steps of 2. Weight and law line change together:

| Per level | Old law line | Law line now | Hospitals at full coverage | Sum |
|---|---|---|---|---|
| Charity | -3% | -2% | -1% | -3% |
| Private | -0.2% per wealth level | -0.1% per wealth level | -0.1% per point of the country's average standard of living | the same for a pop at the average, at any wealth; the poor a little better off, the rich a little worse |
| Statutory insurance | -5% (peasants -4%) | -3% (peasants -2%) | -2% | the same |
| National Health Service | -5% | -3% | -2% | the same |

`state_mortality_wealth_mult` is taken to multiply by the pop's wealth level (its name says "per Wealth"); not proven in game. The modifier is on the country, so unincorporated states get it too.

**Start.** `common/history/global/cwp_hl_health_1946.txt` runs `cwp_hl_start_plan` for every country with a health law: hospitals open, first in the states with the most offices, until they can serve 100% of the people (capacity tiers 5 and 4), 60% (3), 40% (2) or 20% (1). The tier effects leave the tier in `cwp_hl_start_tier`; the start on_action makes the same plan again and removes it. A branch that changes the offices needs no new generated file. A state opens as a whole, and one that could serve more than twice the people still to serve is passed over, so small countries land near their share, not on it. Computed from the history files, about 3,300 of 6,500 offices run hospitals. Misses above 12 points in bigger countries: Netherlands 78% for 100%, Switzerland 74% for 100%, Czechoslovakia 86% for 100%, Turkey 74% for 60%, Greece 100% for 60%, Peru 58% for 40%, Ceylon 20% for 60% (it has 6 offices), Colombia 0% for 40% (all its offices are in one state). Eleven very small countries, Iceland, Luxembourg and Malta among them, start without. For the first 12 months occupancy counts as 100% and medicine as supplied (`cwp_hl_start_staffing`).

**AI** (`cwp_hl_ai_year`, once a year). The government keeps a goal, a share of its people (`cwp_hl_goal`). In lasting deficit (`cwp_hl_in_deficit`) it halves; with a fixed surplus of 1% of income (50 to 1,000) and little debt or no new loans, half of the surplus raises it (`cwp_hl_ai_step`, at most a fifth a year); otherwise it stays, so places grow with the people. The plan then opens and closes states to match and moves them to the best method known. A state with hospitals closes only when it could serve more than three times the people still to serve, so a country with all its offices in one state closes in the second bad year. The AI builds no offices for hospitals, so big countries with few offices stay partly served. A country without a health law closes what it finds. A new country has no Hospital Care until its first yearly pulse.

The engine's own AI also weighs production methods. By the defines (`PRODUCTION_METHOD_STICKINESS_DOWNGRADE` 0.75, `_EMPLOYMENT_CHANGE_FACTOR` 2) the `ai_value` of 1,000 for none and 1,500 to 1,600 for hospitals should keep it from switching either way in most offices: worked out on paper, not proven. If it switches anyway, the next yearly plan returns to the goal.

**Running cost.** Players monthly and the AI yearly, over the states with offices. No loop over pops, no state modifiers.

### Deaths before and after

Points of the engine's additive mortality multiplier from the health law and hospitals only. Wealth: USA 18, Britain 19 (assumed near average standard of living).

| | Before, 1946 | Now, 1946 | Now, no hospitals | Before, level 5 | Now, level 5, full hospitals |
|---|---|---|---|---|---|
| USA (private, level 3, 95% served) | -10.8 | -5.4 - 5.1 = -10.5 | -5.4 | -18 | -9 - 9 = -18 |
| Britain (private -> insurance, level 3, 99%) | -11.4 | -9 - 5.9 = -14.9 (peasants -11.9) | -9 | -25 as insurance | -15 - 10 = -25 (peasants -20) |
| USSR (service, level 5, 98%) | -25 | -15 - 9.8 = -24.8 | -15 | -25 | -15 - 10 = -25 |
| India (none, 0) | 0 | 0 | 0 | -25 as insurance | -25 as service if its offices can serve everybody; a poor start: charity level 1, 20% served, -2.2 |

With all six medical technologies (-22 points) the floor stays 1 - 0.25 - 0.22 = 0.53, or 5.8 deaths per 1,000 on Curve F's 11: the same as before this work. Britain's extra 3.5 points in 1946 come from the law change, about 0.4 deaths per 1,000 a year, and it was above its history already; watch it. Under the start bridge the 1946 column holds from day one. Losers on day one: countries whose hospitals do not reach everybody, by the unserved share of the hospital part (Colombia, charity level 2, none served: 2 points).

### Test and force

- `event cwp_hl.90 TAG`: hospitals for everybody, as far as the offices reach. `.92`: none. `.93`: half of them close. `.94`: the AI's yearly decision. `.91`: refresh and log. All refresh Hospital Care at once.

## What a launch must check

- The country modifier "Hospital Care" is there on day one (USSR about -10%, Britain about -6%) and stays in 1947 once the bridge ends. If it falls to 0 in January 1947 while offices are staffed, `b:building_government_administration.occupancy` does not read as a value: fix before landing.
- The offices' panel has the group "Public Hospitals"; the method tooltip shows the number of people served; the methods are locked under No Health System.
- In 1946 offices in the USA and the USSR run General Wards in the biggest states, and the extra clerks do not push bureaucracy below zero in the first weeks.
- Bureaucracy of a country with a small margin (Greece, Yugoslavia) in June 1946 against a run without this commit.
- An observer run: hospitals in AI countries neither vanish nor appear in all offices within a few months (the engine's own choice), and poor countries do not fall into debt over them.
- The law panel: five health laws, the new icon, the names; the tooltip of the service shows its +25% cost.
- No `Failed to read key reference` for `law_national_health_service`, no variant or stance warnings from `common/ideologies`.
- Console: `enact_law law_national_health_service`.

## Where the law hooks live

Vanilla entries that the mod overrides exist twice: the vanilla-named file and a `REPLACE:` in a `zz_vanilla_` file, and only the `REPLACE:` counts. The live copies that know the new law:

| Hook | Live copy | Copy without effect |
|---|---|---|
| `je_social_revolution` outcome | `common/journal_entries/zz_vanilla_journal_entries.txt` | `00_communism.txt` |
| `movement_labor` support | `common/political_movements/zz_vanilla_ideological_political_movements.txt` | `00_ideological_movements.txt` |
| `ai_has_enact_weight_modifier_journal_entries` | `common/scripted_triggers/zz_vanilla_scripted_triggers.txt` | `00_ai_triggers.txt` |
| `reform_or_revolution_map_country_contribution_value` | `common/script_values/zz_vanilla_script_values.txt`, a stub that returns 0 | `ip5_je_values.txt` |

Both copies carry the new law, so they stay alike. The law events `healthcare_laws.4` to `.6` also fire while a country with statutory insurance enacts the service; event 5 picks a group that dislikes the law being enacted.

## Seams with the economy branches, and cost in game time

- **Medicines.** The economy branch makes people buy medicines from wealth 12 up (`popneed_healthcare`). Hospitals buy none, so they add nothing to that demand, but a shortage cuts their coverage by a quarter. With both branches in, check the price of pharmaceuticals in July 1946 and in the 1960s.
- **Offices.** Hospitals follow the number of offices. A branch that changes the 1946 offices changes who can be served; nothing has to be regenerated.
