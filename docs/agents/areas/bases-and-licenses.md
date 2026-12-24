# Bases abroad and licensed production

Built 2026-12-24 for the next patch, **never launched**. Each part is its own commit and can be left out. The arms supplier system is in [arms-and-doctrine.md](arms-and-doctrine.md).

## Bases abroad (`cwp_basing_*`, treaty article `cwp_basing_rights`)

A base is a right in one state of a sovereign country: asked for, paid for, and lost. The land stays with the host, and armies cannot be stationed there. Bases in one's own subjects need no treaty.

| Part | How it works |
|---|---|
| Article | Host = source, power = target (major power or more, pays 25 influence). Input: any one state. Rent: see below. At most one base a state and four a host |
| Effects | Host: +3% army defense a base. State: `cwp_foreign_base` (+5 infrastructure, +0.25 standard of living, +10% radicals from movements). Power: up to 1,500 involvement in the region (the engaged tier starts at 1,000) |
| AI power asks | `cwp_basing_ai_seek`, yearly, great powers only, at most 4 bases (a camp leader 10): one country, one state that faces an enemy or rival or lies in the region of `cwp_air_wants_base`. The host answers in `cwp_basing.1`: sign, ask for twice the rent (`cwp_basing.2`), or refuse (no AI asks again for five years) |
| AI host offers | Through the treaty AI (`offer`), when it is threatened, on good terms with the power, and the power needs the state. It adds the rent with vanilla's money transfer |
| Player asks | The treaty screen. The host's score is in `inherent_accept_score`; rent adds vanilla's own points |
| Rent agreed in events | `cwp_basing_rent_offer`: 5% of the host's income, at most 1% of the power's. Kept on the state (`cwp_basing_rent_due`), paid as one modifier on each side (`cwp_basing_rent_paid`, `cwp_basing_rent_received`: weekly expenses up and down), refreshed at every change and monthly. It costs no influence, ends with the base, and touches no other treaty. For the treaty AI of the host it counts like a money transfer (a point for each 100, at most 75) |
| Rent in the treaty screen | The game's `money_transfer` article. The host, as its target, pays 25 influence for it, times 1.5 with a major power, 2 with a great power, 2.5 with a superpower (`common/country_ranks`). The article's text says so |
| A raise | `cwp_basing_rent_raise`: the rent grows by half, to at least today's offer and at most three times that offer. At that limit the host can no longer ask for more |
| Grievance | `cwp_basing_grievance` on the state, 0 to 100, monthly (`cwp_basing_grievance_change`). At 50 `cwp_basing_protests` appears and both sides are told. At 100 the host gets `cwp_basing.3` |
| The base question | `cwp_basing.3` (host, one base at a time in a country: `cwp_basing_question_open`, 7 months): higher rent, order them out, or let it stand. `cwp_basing.4` (power): pay (grievance 0), keep the old terms (grievance stays at 50), or leave. `cwp_basing.5` (power): leave now (prestige -5% for 12 months), agree a date 20 months away (no prestige loss), or stay against the host's will (+10 infamy; Guantanamo). The host gets a notification of every answer |
| After a base is lost | No AI power asks the host again for five years (`cwp_basing_refused`), also after an agreed date |
| Lost at once | The host loses the state, or the two countries are at war. The article breaks, and the monthly pulse cleans up |

| Grievance a month | Points |
|---|---|
| Host threatened (at war, or a rival with a stronger army) / not | -3 / +1 |
| Rent (or other treaty money) paid / not | -1 / +1 |
| Opposite camps / same camp | +10 / -2 |
| Relations poor or worse / cordial or better | +2 / -1 |
| Nationalist or communist leader (`cwp_basing_government_turned`), not in the power's camp | +4 |
| The power fights a friend of the host | +4 |
| The power refused to leave | +2 |

**For other systems.** `cwp_basing_has_rights_in_state = { USER = <country scope> }` (state scope) is one variable read. Variables on the state: `cwp_basing_power`, `cwp_basing_host`, `cwp_basing_grievance`, `cwp_basing_leaving`, `cwp_basing_held`, `cwp_basing_rent_due`. On the power: variable list `cwp_basing_states`. The air power system sets `cwp_air_wants_base` (a strategic region) on a country; without it nothing changes, but until that branch lands the game may log the variable as read and never set.

**Cleanup.** The start of a treaty opens the base (`on_entry_into_force`), a withdrawal closes it (`on_withdrawal`), and a monthly comparison of `cwp_basing_states` with the treaties in force catches every other ending. The article has no `non_fulfillment`, so it never freezes. Leaving through an event ends the whole treaty that holds the article, and closes every other base in it without counting it as lost.

**Bases on 1 January 1946** (`common/history/treaties/cwp_basing_rights.txt`). No rent is scripted: the real sums (4,085 dollars a year for Guantanamo) are below the smallest transfer. Panama gets `international_relations_theory` in its country history: the article needs it, and its technology package lacks it.

| Base | State | Source |
|---|---|---|
| Britain, Suez Canal zone | Lower Egypt | [Treaty of 1936](https://wikiwand.com/EN/Anglo-Egyptian_treaty_of_1936): 20 years |
| Britain, Habbaniya and near Basra | Baghdad, Basra | [Treaty of 1930](https://en.wikipedia.org/wiki/Anglo-Iraqi_Treaty_of_1930), [RAF Habbaniya](https://en.wikipedia.org/wiki/RAF_Habbaniya): used until 1959. Two treaties, one a base |
| Soviet Union, Porkkala | Uusimaa | [Porkkala Naval Base](https://en.wikipedia.org/wiki/Porkkala_Naval_Base): 50 years from September 1944 |
| United States, Guantanamo | Eastern Cuba | [CRS R44137](https://www.everycrsreport.com/reports/R44137.html): lease of 1903, kept by the treaty of 1934 |
| United States, defense sites | Panama | [FRUS 1945 IX, 994](https://history.state.gov/historicaldocuments/frus1945v09/d994): some still held, due back by September 1946 |
| United States | Iceland | [Iceland in the Cold War](https://en.wikipedia.org/wiki/Iceland_in_the_Cold_War), [Keflavik Agreement](https://en.wikipedia.org/wiki/Keflavik_Agreement): troops there, earlier agreements ended in October 1946 |
| United States, Santa Maria | Azores | [FRUS 1946 V, 656](https://history.state.gov/historicaldocuments/frus1946v05/d656): until June 1946 |

Not checked against a source: the exact days on which the older treaties entered into force, and the 25-year term for Iraq. Left out: Dhahran (not finished before 1946) and Roberts Field in Liberia ([run by contractors since 1945](https://history.state.gov/historicaldocuments/frus1952-54v11p1/d219)).

**Levers:** the points above, `cwp_basing_rent_offer`, `cwp_basing_rent_raise`, the caps in `cwp_basing_ai_wants_more`, `ai_chance` in the events, the article's influence cost.

| # | Test in game | If it fails |
|---|---|---|
| B1 | Do the eight 1946 treaties, one a base, exist, and do the states show Foreign Base? | Look for "cannot be ratified" lines; loosen `possible` |
| B2 | Does the state input list offer every state of the host? | Loosen `state_valid_trigger` |
| B3 | Do both sides show the rent modifier with the agreed sum, and do both go when the base closes? | Pay the host with `add_treasury` monthly, as `cwp_garrison_subsidy_update` does |
| B4 | Host withdraws: does the power get Ordered Out once, and do the modifier and the list entry go? | Read the state in the monthly pulse only |
| B5 | Does the power gain involvement in the host's region? | Turn `target_involvement_applies_to` round |
| B6 | Observer 1946 to 1960: how many bases, how many lost, do AI hosts end treaties by themselves? | Points and caps |
| B7 | Screens: article in the treaty screen, both state modifiers, events 1 to 5, eleven notifications, both rent modifiers | Shorten the text |

## Licensed production (`cwp_license_*`, treaty article `cwp_licensed_production`)

| Part | How it works |
|---|---|
| Article | Licensor = source (pays 15 influence), licensee = target. Input: small arms, tanks, military aircraft or missiles. Both need the plant, and the licensor must have a technology of that line that the licensee lacks. The fee is a `money_transfer` in the same treaty. One licensor a weapon |
| Learning | Monthly, with a working plant: 1.5% of the cost of the first technology of the line that the licensee can research and the licensor has; 0.75% while it is the licensor's newest. Nothing on a locked technology. Sums are written out per technology in `cwp_license_learn_<good>`: change them with `common/technology/eras/` |
| Lines | The technologies that unlock the better production methods of each plant (`common/production_methods/01_industry.txt`), in tree order |
| Five years | `cwp_license_known_<good>` is kept for good. While the plant stands it halves a supply cut (`cwp_license_softens_cut` in `cwp_arms_own_plants_factor`), on top of the quarter for two kinds of plant |
| The choice (`cwp_license.1`) | Once a weapon, after five years: go on under license (relations +10); design a successor (license ends, 30% of the next technology even without the licensor, +10% military research and +5% military goods cost for 5 years, relations -20); or sell copies abroad (-10% military goods cost for 5 years, relations -15) |
| The licensor's answer (`cwp_license.2`) | To the copies: withdraw the license, or say nothing |
| AI | Never ends a license (`cwp_license.1`, `.2`) whose treaty holds more than the license and its fee. Offers and asks through the treaty AI (`evaluation_chance` 0.05), only at amicable relations or better and never across the camps. A buyer that relies on a foreign supplier wants it more |

**Edit in the supplier system:** five lines in `common/script_values/cwp_arms_values.txt` (`cwp_arms_own_plants_factor`).

| # | Test in game | If it fails |
|---|---|---|
| L1 | Does the input list show only the four goods, and only those with a plant on both sides? | Loosen `goods_valid_trigger` |
| L2 | Does progress land each month (technology screen of the licensee)? | `country_military_tech_spread_mult` +0.25 on the article |
| L3 | Does the event come after 60 months, and only once a weapon? | Compare `cwp_license_months_<good>` in the console |
| L4 | Does a cut after five years show half the numbers? | Read `cwp_arms_cut_strength` |
| L5 | Observer 1946 to 1960: how many licenses, and between whom? | `evaluation_chance`, the points |
| L6 | Screens: article in the treaty screen, both events, both modifiers | Shorten the text |
