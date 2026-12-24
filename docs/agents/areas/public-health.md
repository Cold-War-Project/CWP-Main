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

`building_public_hospital` (Development tab, group `bg_public_health`, 200 construction, government-owned) delivers the part of the cut that needs money, medicines and educated staff.

**Coverage.** `cwp_hl_coverage` (state scope, 0 to 1) = levels x places of the active method (`cwp_hl_full_places`) x occupancy, x 0.75 while the market is short of pharmaceuticals, / `state_population`. Script computes it from the building, because no vanilla or mod production method feeds a script-only modifier that script then reads. `state_cwp_hl_served_add` on the production method only shows the number to the player; if it reads 0 in game, the tooltip is empty and the deaths are still right. A state without hospitals reads 0. Only a medicine shortage counts, not `building_has_goods_shortage`: most markets run short of some paper (note in `07_government.txt`). Other pieces may read the coverage. `cwp_hl_country_coverage` (country scope) is the same for the whole country, weighted by state population; the epidemics read it.

**Start bridge.** 1,052 levels stand empty at the start. `on_game_started` sets the global variable `cwp_hl_start_staffing` for 12 months; while it lasts, occupancy counts as 100% and medicine as supplied, everywhere. So deaths do not jump on day one, and from January 1947 only real staff and medicine count.

**The cut.** `cwp_hl_hospital_care` on the state: -0.1% deaths a unit, multiplier `cwp_hl_hospital_care_value` = coverage x Health System level x weight of the law. Weight and law line change together:

| Per level | Old law line | Law line now | Hospitals at full coverage | Sum |
|---|---|---|---|---|
| Charity | -3% | -2% | -1% | -3% |
| Private | -0.2% per wealth level | -0.1% per wealth level | -0.1% per point of the state's average standard of living | the same for a pop at the average, at any wealth; the poor a little better off, the rich a little worse |
| Statutory insurance | -5% (peasants -4%) | -3% (peasants -2%) | -2% | the same |
| National Health Service | -5% | -3% | -2% | the same |

`state_mortality_wealth_mult` is taken to multiply by the pop's wealth level (its name says "per Wealth"); not proven in game. Standard of living is wealth plus living-standard modifiers, so hospitals give private insurance a little more where those modifiers are high (+0.1% a level per point).

**Refresh** (`cwp_hl_on_actions.txt`): players monthly, everybody monthly in 1946, the AI every half year, and at once on a new health law. Only states with a hospital are visited, and the modifier is rewritten only when its value moved. Unincorporated states get nothing. State variable: `cwp_hl_care` (the multiplier applied).

**Bounds.** A level can be built only in an incorporated state, under a health law other than none, in a state without a hospital or while more than 100,000 people would lack a place if all levels had full staff. If the law is repealed the hospitals stay, cost money and do nothing.

**Production methods** (2,500 staff each; goods value at base price; a wage unit is the pop type's `wage_weight`):

| Method | Technology | Serves | Goods | Value | Wage units | Per million served: goods, wage units |
|---|---|---|---|---|---|---|
| General Wards | - | 1.0M | 1 pharmaceuticals, 1 paper | 90 | 3,875 | 90, 3,875 |
| Specialist Departments | paracetamol (era 3) | 1.25M | 2 pharmaceuticals, 1 electricity | 150 | 4,450 | 120, 3,560 |
| Intensive Care | immunosuppressants (era 6) | 1.5M | 2 pharmaceuticals, 1 electricity, 0.5 professional services, 0.5 electronics | 225 | 5,200 | 150, 3,467 |
| Electronic Health Records | big_data_science (era 9) | 2.0M | the same and 0.5 computers | 270 | 6,350 | 135, 3,175 |

Goods value a level grows 3 times over the century (90 to 270), places 2 times. A new method also raises the bill of every level already built. The same number of levels, at base prices and 1946 wages (0.07 to 0.117 a wage unit, from the cost of an office below):

| | Goods a level | Wages a level | Total a level | USA, 152 levels | Total per million places |
|---|---|---|---|---|---|
| General Wards | 90 | 270-455 | 360-545 | 55,000-83,000 | 360-545 |
| Specialist Departments | 150 | 310-520 | 460-670 | 70,000-102,000 | 370-535 |
| Intensive Care | 225 | 365-610 | 590-835 | 90,000-127,000 | 390-555 |
| Electronic Health Records | 270 | 445-745 | 715-1,015 | 109,000-154,000 | 355-505 |

So the same levels cost about 1.9 times as much at the end, before wages grow, and care for a million people costs the same throughout. A country that keeps its levels serves twice the people.

**Cost.** An office (7,250 wage units and 150 of paper) costs 650 to 1,000 a week in 1946 (institutions.md), so a hospital costs about 360 to 545, 0.55 of an office. The USA's 152 levels are then about 85 offices, 2.5% of its income (227 offices are 7%); the USSR's 202 about 110 offices; Britain's 53 about 30.

**AI** (`ai_value`, `should_auto_expand`; both use `cwp_hl_can_afford_hospitals`). It builds only with a health law, `cwp_ai_state_affordable`, no loans, and `net_fixed_income` of at least 1,000 or 1% of `total_income`, whichever is more (`cwp_hl_surplus_needed`: 1,000 carries about two levels; 1% of the USA's weekly 2.8M carries about 60, because one wave can queue a level in every state). One level at a time in a state: none while one is under construction. A first hospital only in the capital state or where 250,000 people or more live. `ai_value` is then 1,000, +500 at Health System 3 or more, +500 under half coverage (administration is 1,000 to 2,500, a university 1,000). Automatic expansion follows the same money rule for a player who turns it on. India without a law builds none; at full coverage it would need 423 levels, about 190,000 a week, more than its income of about 100,000 in 1957 (institutions.md).

**AI in lasting deficit** (`cwp_hl_ai_retrench`, half-yearly, from 1947). Vanilla does not shrink hospitals as far as its files show: automatic downsizing needs empty private levels (`AUTO_DOWNSIZE_BUILDING_MIN_EMPTY_PRIVATE_LEVELS`), and the AI's spending defines name only military, construction, bureaucracy and innovation. So script does it. A country in default, or with `scaled_debt` of 0.5 or more while it takes loans and its `net_fixed_income` is negative (loans alone come and go with construction), at two half-yearly pulses in a row closes half the hospitals (32 or more to 16, 16 to 8, 8 to 4, 4 to 2, 2 to 1, 1 to none) of the state that has most, and again every half year until the deficit ends. No effect lowers a level, so `cwp_hl_close_half` removes the building and creates a smaller one, which hires again and starts on General Wards. The state keeps its old Hospital Care until the next half-yearly refresh. A player closes levels by hand.

### 1946 start

`common/history/global/cwp_hl_hospitals_1946.txt`, generated by `python3 tools/start_hospitals/gen.py --write` (without `--write` it prints the table). It is a history file of its own, so no generated file in `common/history/buildings` changes. Share of the people served by capacity tier: tiers 5 and 4 all, 3 60%, 2 40%, 1 20%; each incorporated state's levels round up from a quarter. 1,052 levels: RUS 202, USA 152, JAP 79, GBR 53, FRA 50, ITA 49, BRZ 35. HKN, SGP, MAO and RYU have no incorporated state and get none, nor do ICL, DJI and GRN (under 250,000 people).

**Medicine.** 1,052 pharmaceuticals a week against about 3,900 from the 1946 plants, which had almost no buyers. Three big countries made less than their hospitals need, so the generator adds plants (30 a level): USA 4 levels in New Jersey (60 -> 180, need 152), USSR 5 in Moscow (120 -> 270, need 202), France 3 in Paris (0 -> 90, need 50). Britain and Italy have 60 each against 53 and 49. Poland, Czechoslovakia, Hungary, Yugoslavia, Romania and Japan must import part.

### Deaths before and after

Points of the engine's additive mortality multiplier from the health law and hospitals only. Wealth: USA 18, Britain 19 (assumed near average standard of living).

| | Before, 1946 | Now, 1946 | Now, no hospitals | Before, level 5 | Now, level 5, full hospitals |
|---|---|---|---|---|---|
| USA (private, level 3, 99% served) | -10.8 | -5.4 - 5.3 = -10.7 | -5.4 | -18 | -9 - 9 = -18 |
| Britain (private -> insurance, level 3, 99%) | -11.4 | -9 - 5.9 = -14.9 (peasants -11.9) | -9 | -25 as insurance | -15 - 10 = -25 (peasants -20) |
| USSR (service, level 5, 98%) | -25 | -15 - 9.8 = -24.8 | -15 | -25 | -15 - 10 = -25 |
| India (none, 0) | 0 | 0 | 0 | -25 as insurance | -25 as service, 423 levels; a poor start: charity level 1, 20% served, -2.2 |

With all six medical technologies (-22 points) the floor stays 1 - 0.25 - 0.22 = 0.53, or 5.8 deaths per 1,000 on Curve F's 11: the same as before this work. Britain's extra 3.5 points in 1946 come from the law change, about 0.4 deaths per 1,000 a year, and it was above its history already; watch it. Under the start bridge the 1946 column holds from day one. Losers on day one: countries on tiers 1 to 3 (coverage 20 to 80%), by about 2 points at most (Greece: level 3 x 2 x 0.33 unserved), because their hospitals did not reach everybody.

### Test and force

- `event cwp_hl.90 TAG`: enough hospitals in every incorporated state (after 1946 they still have to hire). `event cwp_hl.93 TAG`: the state with most hospitals closes half, as the AI does in a lasting deficit. `event cwp_hl.91 TAG`: refresh now and log each state's `cwp_hl_care`. `event cwp_hl.92 TAG`: no hospitals.

## What a launch must check

- Hospitals: the state modifier "Hospital Care" appears on day one or within the first month (USSR about -10%, Britain about -6%) and stays in 1947 once the bridge ends. If it falls to 0 in January 1947 while hospitals are staffed, `b:building_public_hospital.occupancy` does not read as a value: fix before landing.
- `state_cwp_hl_served_add` shows a number in the hospital's panel (display only).
- `event cwp_hl.93 RUS`: the hospital comes back at about half its level, does not vanish and does not stay whole.
- The hospital stands in cities on the map (`gfx/map/city_data/city_types`, it borrows the university's model).
- Screens: the Public Hospital in the Development tab, its panel with the served number, the two reasons when it cannot be built, the law tooltips.
- Hospitals are staffed by mid 1946 and pharmaceuticals sell near base price in the USA and the USSR.
- An observer run: hospitals in poor countries grow without pushing them into debt.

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

- **Medicines.** The economy branch makes people buy medicines from wealth 12 up (`popneed_healthcare`). Then the 1946 plants do have buyers, the 12 extra plants may be too few, and a shortage cuts coverage to 0.75. With both branches in, check the price of pharmaceuticals in July 1946 and in the 1960s. If they run short, first lower the household amounts at wealth 18 to 30 on that branch.
- **Building queue.** Hospitals count as government levels in the AI's queue, and their `ai_value` of 1,000 to 2,000 may crowd out universities, offices and railways in poor countries. Check India and Egypt in the first long run.
- **Game time.** The script is light (the AI twice a year). The building itself is the cost: the 1946 hospitals stand in 460 states, and each employs pops of its own. Compare the number of pops and the minutes a year with and without the hospitals before landing them.
