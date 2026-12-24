# Bases abroad and licensed production

Built 2026-12-24 for the next patch, **never launched**. Each part is its own commit and can be left out. The arms supplier system is in [arms-and-doctrine.md](arms-and-doctrine.md).

## Bases abroad (`cwp_base_*`, treaty article `cwp_basing_rights`)

A base is a right in one state of a sovereign country: asked for, paid for, and lost. The land stays with the host, and armies cannot be stationed there. Bases in one's own subjects need no treaty.

| Part | How it works |
|---|---|
| Article | Host = source, power = target (major power or more, pays 25 influence). Input: any one state. Rent is a `money_transfer` article in the same treaty. At most one base a state and four a host |
| Effects | Host: +3% army defense a base. State: `cwp_foreign_base` (+5 infrastructure, +0.25 standard of living, +10% radicals from movements). Power: up to 1,500 involvement in the region (the engaged tier starts at 1,000) |
| AI power asks | `cwp_base_ai_seek`, yearly, great powers only, at most 4 bases (a camp leader 10): one country, one state that faces an enemy or rival or lies in the region of `cwp_air_wants_base`. The host answers in `cwp_base.1`: sign, ask for twice the rent (`cwp_base.2`), or refuse (no AI asks again for five years) |
| AI host offers | Through the treaty AI (`offer`), when it is threatened, on good terms with the power, and the power needs the state. It adds the rent with vanilla's money transfer |
| Player asks | The treaty screen. The host's score is in `inherent_accept_score`; rent adds vanilla's own points |
| Rent offered | `cwp_base_rent_offer`: 5% of the host's income, at most 1% of the power's |
| Grievance | `cwp_base_grievance` on the state, 0 to 100, monthly (`cwp_base_grievance_change`). At 50 `cwp_base_protests` appears and both sides are told. At 100 the host gets `cwp_base.3` |
| The base question | `cwp_base.3` (host): higher rent, order them out, or let it stand. `cwp_base.4` (power): pay, keep the old terms, or leave. `cwp_base.5` (power): leave now (prestige -5% for 12 months), agree a date 20 months away (no prestige loss), or stay against the host's will (+10 infamy; Guantanamo) |
| Lost at once | The host loses the state, or the two countries are at war. The article breaks, and the monthly pulse cleans up |

| Grievance a month | Points |
|---|---|
| Host threatened (at war, or a rival with a stronger army) / not | -3 / +1 |
| Rent paid / not | -1 / +1 |
| Opposite camps / same camp | +10 / -2 |
| Relations poor or worse / cordial or better | +2 / -1 |
| Nationalist or communist leader (`cwp_base_government_turned`), not in the power's camp | +4 |
| The power fights a friend of the host | +4 |
| The power refused to leave | +2 |

**For other systems.** `cwp_base_has_rights_in_state = { USER = <country scope> }` (state scope) is one variable read. Variables on the state: `cwp_base_power`, `cwp_base_host`, `cwp_base_grievance`, `cwp_base_leaving`, `cwp_base_held`. On the power: variable list `cwp_base_states`. The air power system sets `cwp_air_wants_base` (a strategic region) on a country; without it nothing changes, but until that branch lands the game may log the variable as read and never set.

**Cleanup.** The start of a treaty opens the base (`on_entry_into_force`), a withdrawal closes it (`on_withdrawal`), and a monthly comparison of `cwp_base_states` with the treaties in force catches every other ending. The article has no `non_fulfillment`, so it never freezes. Leaving through an event ends the whole treaty that holds the article. A money transfer that stands alone in a treaty with a former host stops too.

**Bases on 1 January 1946** (`common/history/treaties/cwp_basing_rights.txt`). No rent is scripted: the real sums (4,085 dollars a year for Guantanamo) are below the smallest transfer.

| Base | State | Source |
|---|---|---|
| Britain, Suez Canal zone | Lower Egypt | [Treaty of 1936](https://wikiwand.com/EN/Anglo-Egyptian_treaty_of_1936): 20 years |
| Britain, Habbaniya and near Basra | Baghdad, Basra | [Treaty of 1930](https://en.wikipedia.org/wiki/Anglo-Iraqi_Treaty_of_1930), [RAF Habbaniya](https://en.wikipedia.org/wiki/RAF_Habbaniya): used until 1959 |
| Soviet Union, Porkkala | Uusimaa | [Porkkala Naval Base](https://en.wikipedia.org/wiki/Porkkala_Naval_Base): 50 years from September 1944 |
| United States, Guantanamo | Eastern Cuba | [CRS R44137](https://www.everycrsreport.com/reports/R44137.html): lease of 1903, kept by the treaty of 1934 |
| United States, defense sites | Panama | [FRUS 1945 IX, 994](https://history.state.gov/historicaldocuments/frus1945v09/d994): some still held, due back by September 1946 |
| United States | Iceland | [Iceland in the Cold War](https://en.wikipedia.org/wiki/Iceland_in_the_Cold_War), [Keflavik Agreement](https://en.wikipedia.org/wiki/Keflavik_Agreement): troops there, earlier agreements ended in October 1946 |
| United States, Santa Maria | Azores | [FRUS 1946 V, 656](https://history.state.gov/historicaldocuments/frus1946v05/d656): until June 1946 |

Not checked against a source: the exact days on which the older treaties entered into force, and the 25-year term for Iraq. Left out: Dhahran (not finished before 1946) and Roberts Field in Liberia ([run by contractors since 1945](https://history.state.gov/historicaldocuments/frus1952-54v11p1/d219)).

**Levers:** the points above, `cwp_base_rent_offer`, the caps in `cwp_base_ai_wants_more`, `ai_chance` in the events, the article's influence cost.

| # | Test in game | If it fails |
|---|---|---|
| B1 | Do the seven 1946 treaties (eight bases) exist, and do the states show Foreign Base? | Look for "cannot be ratified" lines; loosen `possible` |
| B2 | Does the state input list offer every state of the host? | Loosen `state_valid_trigger` |
| B3 | Does a `quantity` from a saved scope value reach the money transfer? (Vanilla does it in 00_sepoy_mutiny_scripted_effects.txt) | Fixed steps of rent |
| B4 | Host withdraws: does the power get Ordered Out once, and do the modifier and the list entry go? | Read the state in the monthly pulse only |
| B5 | Does the power gain involvement in the host's region? | Turn `target_involvement_applies_to` round |
| B6 | Observer 1946 to 1960: how many bases, how many lost, do AI hosts end treaties by themselves? | Points and caps |
| B7 | Screens: article in the treaty screen, both state modifiers, events 1 to 5, six notifications | Shorten the text |
