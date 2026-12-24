# The army's political weight

Every country's officers and soldiers start with the full power of bearing arms, and the state earns it down: each law or institution level that historically brought armies under civilian control carries a negative term with its own line in the tooltip. Laws that rest on the army (autocracy, oligarchy, colonial administration, professional army, militarized police) carry nothing, which is what leaves the army strong under them. Jack's formula of 19 Dec 2026.

Files: the terms sit in `common/laws/00_*.txt`, `common/institutions/00_institutions.txt` and `base_values` (`common/static_modifiers/zz_vanilla_static_modifiers.txt`). Calculator: [`army_weight_calc.py`](army_weight_calc.py).

## The table

Base political strength per head, `country_officers_pol_str_add` / `country_soldiers_pol_str_add`.

| Term | Officers | Soldiers |
|---|---|---|
| **Base, every country** | **+800** | **+30** |
| Administration, per level | -64 | -0.6 |
| Home Affairs, per level | -20 | -0.6 |
| Schools, per level | -16 | -0.6 |
| Council Republic; Single-Party State (each) | -96 | -3 |
| Universal Suffrage | -112 | |
| Census, Wealth or Landed Voting | -80 | |
| Presidential or Parliamentary Republic | -24 | |
| National Militia | -24 | -3 |
| Peasant Levies | -20 | -3 |
| Mass Conscription | -16 | |
| Disarmed Nation | -25% (multiplier, as before) | -12 |
| Secret Police / Domestic Intelligence Agency | -24 / -12 | |
| Dedicated / Local Police | -4 / -2 | |
| Independent Judiciary | -4 | |

**Rule: the negative terms that can be in force together stay below the base**, because nobody has checked what the engine does with a negative strength. `python3 docs/agents/areas/army_weight_calc.py --floor` adds up the worst case (now -764 of 800 and -27 of 30) and fails if it reaches the base. Run it after touching any term or adding one. This is why the terms are smaller than in Jack's draft table, which adds up to more than 100% (commissars twice, all institutions at 5, disarmed: about 190%). Administration, Schools and the franchise keep about their drafted size; Home Affairs, party control, the army models and the secret police gave way.

**Removed with it:** officers x3 and soldiers x1.5 in `base_values`; the officer multipliers on professional army, militia, mass conscription, autocracy, neo-absolutism, technocracy, oligarchy, organic regulation, council of elders and colonial administration; the Armed Forces group terms on corporate state, national guard, militarized police and the chiefs' aid law. Kept on the flat base they would have multiplied 800.

## How sure the arithmetic is

- **Measured (exact to the last digit, 1.15.3 saves):** pop strength = workforce x `political_strength` of its wealth level x (1 + the sum of all multipliers: country, pop type, acceptance, capital state +25%). An interest group's strength = the sum over pops of strength x supporters / workforce, times (1 + the group's own multipliers). Clout = the group's share, after strength from votes is added.
- **Inferred, not measured:** that the flat terms join the wealth value inside the bracket, per head and in the same unit. No save holds one. Reasons: the modifier's text is "base political strength of each of the officers", and vanilla 1.15.3 swapped x3 for +10 to +25 at officer wealth where the table gives 5 to 15, which is the same size. If the flat term sits outside the bracket the result moves by the remaining multipliers only (up to a quarter). If the unit is different, everything is off: the debug event shows it at once.
- **Taken as unchanged:** who supports whom, votes, wealth, army sizes. A stronger army also changes laws and governments, which a calculator cannot see.

## What it gives

Armed Forces clout in percent, recomputed pop by pop from three saves of builds before the change (1 January 1946, 1 July 1946, 1 January 1950). "Civilians only" is what the group would hold if officers and soldiers had no strength at all (July 1946). The figures include Civilian Supremacy (next section) for its start holders.

| Country | Before | After | Civilians only |
|---|---|---|---|
| Egypt | 3 / 3 / 3 | 5 / 6 / 9 | 2 |
| Iraq | 3 / 3 / 3 | 5 / 4 / 6 | 2 |
| Thailand | 2 / 2 / 2 | 2 / 3 / 5 | 1 |
| Turkey | 5 / 4 / 6 | 5 / 6 / 13 | 3 |
| Iran | 5 / 2 / 4 | 6 / 5 / 10 | 1 |
| Venezuela | 5 / 2 / 4 | 5 / 4 / 15 | 2 |
| Paraguay | 7 / 8 / 8 | 9 / 16 / 18 | 6 |
| Indonesia | 8 / 7 / 9 | 13 / 12 / 14 | 5 |
| Spain | 6 / 9 / 11 | 6 / 12 / 15 | 3 |
| USA | 3 / 6 / 7 | 1 / 4 / 5 | 2 |
| Britain | 6 / 11 / 11 | 3 / 7 / 8 | 4 |
| France | 2 / 3 / 6 | 1 / 2 / 4 | 1 |
| Canada, Australia, New Zealand | 6-7 / 7-9 / 9 | 4-5 / 4-5 / 6 | 4 |
| Nordics, Benelux, Switzerland, Ireland | 2-7 / 4-6 / 4-6 | 1-4 / 1-4 / 2-4 | 1-3 |
| Soviet Union | 17 / 31 / 38 | 6 / 20 / 25 | 9 |
| Communist China | 12 / 24 / 21 | 15 / 36 / 32 | 17 |

Against the targets (coup states 10-20%, Western democracies and the Soviet Union 5% or less):

- **The West is met** except Britain and the older dominions in some years (6-8%).
- **The coup states get two to four times their old weight but only some reach 10%.** One number per officer cannot serve them all: in July 1946 Thailand has 1,000 officers and Spain 21,000. With every term eight times larger Thailand would hold 12%, but Communist China 64%, Nationalist China 48%, Paraguay 42% and Spain 35%. Egypt, Iraq and Thailand get closer to 10% as their armies grow.
- **The Soviet Union cannot get to 5% with officer and soldier terms.** With both at zero it would still hold 9%, because civilians support the Armed Forces (every accepted pop has a base attraction of 25, 12.5 under a professional army) and because prominent marshals multiply the group's strength by 2.8 (vanilla's `prominence_ig_modifier`, +25% per character at full prominence). The levers for that are `pop_weight` in `common/interest_groups/cwp_armed_forces.txt` and the prominence modifier. Neither is touched here.

## Numbers to tune, in this order

1. The two base values (800, 30). Everything else is a share of them, so scale the table with them. Doubling everything gives, in January 1950: Egypt 14, Iraq 10, Thailand 7, Turkey 20, Spain 22, Paraguay 25, Communist China 40, USA 6, Britain 10, Soviet Union 31.
2. Administration's -64: the biggest single lever between weak and strong states.
3. The base attraction of 25 in `cwp_armed_forces.txt`, if the Soviet Union, Britain and the dominions stay too high.

## Civilian Supremacy

`cwp_amendment_civilian_control` (`common/amendments/cwp_army_weight_amendments.txt`, draft): an amendment on the army model law. Armed Forces group strength -25%, attraction -50% (this is what reaches the civilians who support the group), approval -1, coup resistance +0.25. Without it the Western armies would keep about their old clout (USA 7%, Britain 12% in July 1946).

- **Who can have it:** a country with a vote or under a communist leadership, not within five years of a coup, and not next to Military Guardianship: each blocks the other. The Intelligentsia, Trade Unions and Bureaucrats sponsor it. The AI revokes it when neither the vote nor the party rules.
- **Start holders by condition** (`cwp_army_weight_start_1946`, called from `cwp_amendments_1946.txt`): the long-established democracies (`cwp_coup_established_democracy`), and a communist state with Home Affairs at level 4 or more, which in 1946 is the Soviet Union.
- **A successful coup** (`cwp_coup_on_succeeded`, own on_action file) repeals it and adds Praetorian Politics for five years: officers +160.
- **Seam:** the coup redesign has a modifier `cwp_coup_civilian_control` ("Civilian Control of the Military"). It is a different thing, a reward for surviving a plot.

## Not built

- The -5% tradition after 20 years without a coup. Civilian Supremacy does that work.
- Coup resistance from a foreign garrison or guarantee, and the coup pressure edits: they belong to the coup system.
- The coup gates' clout floors (5%, 2%, 1%) were lowered in December because clout was tiny. With clout two to four times higher they may open more often: see below.

## What a launch must check

- `event cwp_army_weight.90` as Egypt: officers 702 of 800 on 1 January 1946, soldiers 29.4. As the USA: 256. Any other figure means a term is not read.
- Pop tooltip of an officer pop: a base strength line in the hundreds. If it shows a few points or many thousands, the unit is wrong and the base must be rescaled.
- The start: the ruling interest groups. The calculator expects the Armed Forces to become the strongest ruling group in Libya on 1 January, and the government's share of clout to fall below 50% in the Soviet Union (48.8), Macao (48.4) and Xinjiang (42.4). Re-run `tools/character_roster/setup_clout.py` on that save.

## What an observer run must show (to 1960, three seeds)

- Armed Forces clout near the table in January 1950. The Soviet Union below its old 38%, the USA at or under 6%.
- No country above 50% that is not at war or a one-army state (Fez, a small colonial enclave, is 46% before and about 70% after).
- Successful coups a year inside the target of [coups.md](coups.md) (2-4 in 1946-59). If above, raise the clout floors first, not the base.
- A country that raises Administration from 0 to 3 loses army clout, visible within a few weeks.
