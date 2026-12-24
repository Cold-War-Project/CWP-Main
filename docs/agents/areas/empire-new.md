# After independence: terms, currency, federations (`cwp_emp_new`)

Package P3 of the end-of-empire story. **Untested in game.** Three commits, each can be reverted alone: terms, currency, federations. Files: `cwp_emp_new_*` (terms), `cwp_emp_new_currency_*`, `cwp_emp_new_fed_*` and `cwp_emp_new_tables.txt`; all events in `events/cwp_emp/cwp_emp_new_events.txt`.

## Terms of the handover

- **Road.** `on_become_independent` stores `cwp_emp_by_war` (it carries `cwp_fought_overlord`) or `cwp_emp_consent`. The monthly pulse repeats this for a state the hook missed.
- **Who asks what.** `cwp_decolonization.2` now goes only to the former ruler of a state that fought, and never about a settler state. A state that left by agreement gets terms. A settler state (`cwp_settler_state_var`) gets none, also not later.
- **One answer.** `cwp_emp_new.1` asks the metropole once. `cwp_emp_terms` (1 cooperation, 2 with a currency, 3 friendship, 4 nothing) then applies to each colony that leaves, with a toast. It is asked again after 120 months, or when the cabinet has turned from imperialist only to anticolonial only, or back. A mixed cabinet changes nothing, so the question does not return with every reshuffle.
- **The new state answers** offers 1 and 2 in `cwp_emp_new.2`, 15 days after the pulse: sign, sign without bases (half of the benefits), refuse.
- **Treaty.** `cwp_emp_new_treaty` tests `can_create_treaty` for both articles, then for each alone. The new state is the source of both, so the metropole gets the rights. If nothing can be signed (no `international_relations_theory`, no interest in the region) the benefits stand without a treaty, until war or hostile relations.
- **Base.** If the metropole is at least a major power, the full treaty also grants it `cwp_basing_rights` ([bases-and-licenses.md](bases-and-licenses.md)) in one state: a port before inland, not the capital where there is a choice, then the most populous (`cwp_emp_new_choose_base`). It costs the metropole 25 influence; if it cannot be signed, the treaty is signed without it. Parts of a federation grant none. A base ended through `cwp_basing.3` to `.5` ends the whole treaty and with it the cooperation.
- **End.** The pulse ends the benefits when the treaty is gone (either side may withdraw after 10 years), at war, when the metropole dies or when the state becomes a subject again. The metropole pays `cwp_cost_s` while any cooperation holds.

| Modifier | On | Effect | Time |
|---|---|---|---|
| `cwp_emp_cooperation` | new state | bureaucracy +5%, loan interest -10%, coup resistance +10% (half without bases) | while the treaty stands |
| `cwp_emp_friendship` | metropole | influence +5%, not stacked; relations +20 | 24 months |
| `cwp_emp_abrupt_withdrawal` | new state | bureaucracy and construction -10%, fading; relations -30 if the metropole chose it | 24 months |
| `cwp_emp_terms_refused` | new state | legitimacy +10, fading | 60 months |

## Common currency

Offer 2 adds `cwp_emp_currency_zone` (loan interest a further -20%, minting -50%); the metropole gains prestige +1% per member, at most 10%. Yearly, 20%: `cwp_emp_new.5` asks a member that is communist, has relations below 0, or has been in for ten years. Leaving gives legitimacy +5 for 60 months; staying closes the question for 120 months. **Seam:** task 14 may replace the modifier; keep its name.

## Federations

- **Federal colony** (`cwp_emp_is_federal`): seats of three territories of the table, under 2 million people per state. Tested once, in the first month, because the population grows past the limit later. In 1946: French West Africa (1.6 million) and French Equatorial Africa (1.0 million).
- `cwp_emp_new.3`, metropole, once per federal colony at tide tier 1 or liberty desire 40: powers to the territories (`cwp_emp_devolved` 1) or to the federation (2). It only shifts the AI weights of the next event.
- `cwp_emp_new.4`, the new state, 60 days after independence: part, keep the core (the capital's territory and its most populous neighbor), or hold (`cwp_emp_held_federation`, bureaucracy -10%, authority -5%, 120 months). A held federation is asked once more after 60 months if legitimacy is under 40 or turmoil 15% or more, unless National Integration is open. `cwp_emp_federation_pending` marks the open question for `cwp_frag_gate`.
- **Table** `cwp_emp_new_rows` (`cwp_emp_new_tables.txt`): tag, seat, further state regions. A new seat also goes into `cwp_emp_new_holds_seats`, which counts only territories whose country does not exist yet, so the question never comes when nobody could leave. Chad's seat is `STATE_WADDAI`, where N'Djamena is.
- **Partition** `cwp_emp_new_part = { CORE = yes/no }`: a territory is skipped if its tag exists or its seat is lost. States are found by region **within the federation**, because Senegal, Guinea, Waddai, Congo and Gabon are shared with other colonies. The new country copies the federation's laws, metropole, road and recognition. The rest changes tag to its own territory (`MAL`, `LNG`), so a player keeps the country. Three days later `cwp_emp_new.6` sets the primary cultures (20% in, under 5% out; the former ruler's own people never, unless no other could be).
- Parts carry `cwp_emp_part_of` and **inherit the federation's answer** (`cwp_emp_answer`) without any event. It signed: so do they, in the currency zone if it is a member. It signed without bases: so do they, with half of the benefits. Friendship: the same; nothing: the same while its Abrupt Withdrawal lasts. It refused, or its cooperation has ended: they get no terms. While the federation still waits for terms or thinks about an offer, they wait.
- Parts never carry `cwp_colony`, so the tide counts one independence, and they are left out of the count of free former colonies.
- The tag `WAU` is free after a split, so the West African Union can form later.

## Popups

A human gets at most one of `.1`, `.3` and `.5` in six months (`cwp_emp_popup_cd`, shared with P1 and P4); a new state waits for its terms meanwhile.

## Records

`emp_terms` (cases, on the new state): `cooperation`, `currency`, `friendship`, `nothing`, `refused`. Parts are not counted. `emp_federation`: `parted`, `core_kept`, `held`; the second question adds `held_then_parted`, `held_then_core_kept`, `held_twice`.

## Console

`event cwp_emp_new.90 <colony>` leaves by agreement; `.91 <former colony>` gets the cooperation offer; `.92 <former colony>` the currency question; `.93 <WAU/EQA>` asks its metropole who inherits; `.94 <WAU/EQA>` becomes independent and asks about the federation at once.

## What a launch must check

1. `.94 WAU`, option a: eight countries with the right names, flags, capitals, laws and primary cultures; a player keeps Mali. Option b keeps Mali and one neighbor. `.94 EQA` gives four.
2. No error lines from `$DO$ = { ... }`, `create_country` from a split region, `copy_laws` or `change_tag`.
3. After `.91` option a: the treaty exists the next day, with the new state granting both articles; withdraw and the modifiers go at the next month.
4. No `cwp_decolonization.2` after an agreed handover; it still comes after a war.
5. Sign without bases as the federation, then part: the parts have the investment article and half of the benefits. Refuse, then part: no treaty and no modifier on any part.
6. No fragmentation entry in the first 90 days; speed with 10 more small states.
7. Screens: the four options of `.1`, `.2`, `.4`, the toasts.
