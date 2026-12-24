# The army's political weight

Every country's officers and soldiers start with the full power of bearing arms, and the state earns it down: each law or institution level that historically brought armies under civilian control carries a negative term with its own line in the tooltip. Laws that rest on the army (autocracy, oligarchy, colonial administration, professional army, militarized police) carry nothing, which is what leaves the army strong under them. Jack's formula of 19 Dec 2026.

Files: the terms sit in `common/laws/00_*.txt`, `common/institutions/00_institutions.txt` and `base_values` (`common/static_modifiers/zz_vanilla_static_modifiers.txt`). Calculator: [`army_weight_calc.py`](army_weight_calc.py).

## First check in game: is 800 per officer the right unit?

Nothing below is proven until this is read. New game, 1 January 1946, Egypt. Open the officer pop in the capital state (about 500 officers) and read its Political Strength. If it does not hold 500, divide by the workforce shown.

| Political Strength of the pop | Per officer | Meaning | Do |
|---|---|---|---|
| about 450,000 | 900 | per head, inside the multipliers | keep 800 / 30 |
| about 380,000 | 750 | per head, outside the multipliers | keep 800 / 30 |
| about 25,000 to 30,000 | 55 | the term does next to nothing at this size | in `base_values` put back `country_officers_pol_str_mult = 3` and `country_soldiers_pol_str_mult = 1.5`, take the two flat lines out until they are rescaled |

The clout of the Armed Forces group (Defense Establishment in the interface) should read 5-6%; about 3% means the term does nothing. The debug event cannot answer this: it reads the sum of the modifier, which shows that every law and level is counted, not what the engine makes of the number.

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
| Presidential or Parliamentary Republic; the Constitutional Monarchy amendment | -24 | |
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

- **Measured in 1.15.3 saves:** pop strength = workforce x `political_strength` of its wealth level x (1 + the sum of the multipliers: country, pop type, acceptance, capital state +25%) x a factor by state. The factor is 1.0 on 1 January and in Egypt, about 1.5 in Britain and the USA and 1.64 in Thailand by July 1946. It fits dependents who take part in politics (`state_dependent_political_participation_add`): the cause is inferred, the size is measured. An interest group's strength = the sum over pops of strength x supporters / workforce, times (1 + the group's own multipliers). Clout = the group's share, after strength from votes is added.
- **How the calculator handles it:** it takes sum and factor together from the engineers, machinists and farmers of the same state and culture. The first version subtracted the old x3 from the officers' own figure and so overstated the USA 2.3 times and Thailand 2.1 times.
- **The wealth table changed between builds** (wealth 20: 31.9 before, 18 now). Give the save's commit with `--build`; both saves used here hold the older table.
- **Inferred, not measured:** that the flat terms join the wealth value inside the bracket, per head and in the same unit. No save holds one. See the first check.
- **Taken as unchanged:** who supports whom (except for the attraction terms), votes, wealth, army sizes. A stronger army also changes laws and governments, which a calculator cannot see.

## What it gives

Armed Forces clout in percent, recomputed pop by pop from saves of builds before the change: 1 January 1946 and 1 July 1946 (build 1b5f2689d), 1 January 1950 (60269e37e). "Civilians only" is what the group would hold if officers and soldiers had no strength at all (July 1946).

| Country | Before | After | Civilians only |
|---|---|---|---|
| Egypt | 4 / 3 / 3 | 6 / 6 / 6 | 2 |
| Iraq | 3 / 3 / 3 | 5 / 4 / 7 | 3 |
| Thailand | 2 / 2 / 3 | 2 / 3 / 4 | 2 |
| Turkey | 7 / 6 / 5 | 7 / 7 / 9 | 4 |
| Iran | 5 / 2 / 3 | 7 / 4 / 6 | 2 |
| Venezuela | 5 / 2 / 0 | 5 / 4 / 1 | 2 |
| Paraguay | 7 / 8 / 9 | 9 / 14 / 11 | 6 |
| Spain | 8 / 9 / 13 | 8 / 13 / 16 | 3 |
| USA | 3 / 8 / 7 | 3 / 7 / 7 | 6 |
| Britain | 6 / 12 / 13 | 3 / 6 / 7 | 4 |
| France | 4 / 5 / 6 | 4 / 5 / 5 | 4 |
| Canada | 6 / 9 / 9 | 6 / 9 / 9 | 8 |
| Australia | 9 / 7 / 6 | 8 / 7 / 5 | 7 |
| New Zealand | 6 / 9 / 8 | 6 / 9 / 7 | 9 |
| Netherlands | 5 / 7 / 5 | 4 / 7 / 5 | 6 |
| Belgium | 5 / 5 / 4 | 5 / 4 / 4 | 4 |
| Sweden | 6 / 6 / 7 | 5 / 5 / 6 | 4 |
| Soviet Union | 13 / 28 / 36 | 5 / 14 / 18 | 9 |
| Communist China | 13 / 21 / 24 | 17 / 30 / 29 | 17 |
| Nationalist China | 8 / 16 / 15 | 11 / 21 / 32 | 13 |

Against the targets (coup states 10-20%, Western democracies and the Soviet Union 5% or less), **most are missed**:

- **Coup states: missed.** Egypt, Iraq, Thailand, Turkey and Iran land at 3-9%. Egypt and Iraq about double, Thailand moves from 2 to 3-4. Only Paraguay, Spain, China and Yugoslavia pass 10%. One number per officer cannot serve them all: in July 1946 Thailand has 1,000 officers and Spain 21,000. Do not raise the base before the first check is done.
- **Western democracies: missed on purpose.** France 4-5, Britain 6-7, the USA 7, Canada and New Zealand 7-9. Below 5% a group outside government is marginal (4% once it has been relevant), and content that reads `is_marginal` shuts: the French "hold the line" stance in the colonies and the American army hearings. Terms that bring the USA to 5% take France to 3%. Most of this clout is civilian supporters, which no officer term reaches.
- **The Soviet Union: missed**, 14% in July 1946 and 18% in 1950, about half of what it was. Civilians support the Armed Forces (every accepted pop has a base attraction of 25, 12.5 under a professional army), and prominent marshals multiply the group's strength by 2.6 (vanilla's `prominence_ig_modifier`). The levers are `pop_weight` in `common/interest_groups/cwp_armed_forces.txt` and the prominence modifier. Neither is touched here.
- **The Soviet government loses clout**, because the Armed Forces are in it: 49 -> 43, 61 -> 54, 64 -> 53. Under autocracy a full share is worth 120 legitimacy, so expect 6 to 13 points less.
- **Small states jump on 1 January only:** Fez 42 -> 73, Macao 18 -> 36, Tibet 9 -> 28, Libya 11 -> 28. A month later pops have their normal strength and all four read as before the change or a few points above (Libya 9 -> 12, and 15 in July). Xinjiang (37-45%) and Nationalist China on Taiwan (32% in 1950) stay high: a warlord's army in a poor province, and an army larger than its island. No rule for small states was added: a flat term cannot read a country's size, and a check by population would need a pulse for a jump that is over by February.
- **Coup gates:** by 1950 eighteen countries cross the 5% floor of `cwp_coup_army_has_weight` upward, among them Turkey, Iraq, Egypt, Iran, Portugal, Nicaragua, Honduras and Guatemala, and each gains 1 pressure.

## Numbers to tune, in this order

1. The two base values (800, 30). Everything else is a share of them, so scale the table with them. Double it only after the first check, and run the calculator with the new numbers.
2. Administration's -64: the biggest single lever between weak and strong states.
3. The base attraction of 25 in `cwp_armed_forces.txt`, if the Soviet Union, Britain and the dominions stay too high.

## Group terms: Parliamentary Sovereignty and Nomenklatura

Both existing amendments (`common/amendments/cwp_amendments.txt`) now carry Armed Forces strength -25% and attraction -50%. The attraction term is what reaches civilian supporters.

- **Parliamentary Sovereignty** (Britain only): since 1689 the Crown keeps a standing army only with Parliament's consent. Without it Britain would stand at 11%.
- **Nomenklatura** (the Soviet Union at the start, other party-states through `cwp_ideology_drift`): the party's lists cover senior commands. Without it the Soviet Union would stand at 23-29%. Reforms that revoke it give the army its weight back.

## Subordination of the Military

`cwp_amendment_civilian_control` (`common/amendments/cwp_army_weight_amendments.txt`): an amendment on the army model law. Armed Forces approval -1, coup resistance +0.25, no Military Guardianship beside it. It has no term on clout (see the Western democracies above).

- **Who can have it:** a country with a vote or under a communist leadership, not within five years of a coup, not next to Military Guardianship or either version of Article 9. The AI revokes it when neither the vote nor the party rules.
- **Start holders by condition** (`cwp_army_weight_start_1946`, called from `cwp_amendments_1946.txt`): the long-established democracies (`cwp_coup_established_democracy`), and a communist state with Home Affairs at level 4 or more, which in 1946 is the Soviet Union.
- **In play:** the decision "Subordinate the Armed Forces to a Civilian Ministry" (`common/decisions/cwp_army_weight_decisions.txt`) for a country with universal or census suffrage and no governing monarch. It needs legitimacy 50, Administration 2, an army group that is neither in government nor powerful, no Military Guardianship, no plot and no coup in five years. It costs 2 approval for five years on top of the amendment's 1. The AI takes it only when the officers' approval is 3 or more. The Intelligentsia, Trade Unions and Bureaucrats also sponsor the amendment, but groups offer amendments only while a law is negotiated, so a country already on Professional Army rarely sees that.
- **A successful coup** (`cwp_coup_on_succeeded`, own on_action file) repeals it and adds Praetorian Politics for five years: officers +160. A notification tells the player (`common/messages/cwp_army_weight_messages.txt`). Not after a constitutional crisis in which the head of state governs alone with a civilian premier (`cwp_crisis.4` a, `cwp_crisis_civilian_coup`): no officer took power.
- **Seam:** the coup redesign has a modifier `cwp_coup_civilian_control` ("Civilian Control of the Military"), and `cwp_tmpl_ac_civilian` is named "Civilian Supremacy". Both are different things.

## Optional follow-up in other areas' files

Three gates read "not marginal". France stands within half a point of the line, before and after this change, so the gates open and close by chance. To make them ask for an army of any size, the keepers can replace:

- `common/scripted_buttons/cwp_decolonization_buttons.txt:271` and `common/scripted_effects/cwp_decolonization_stance_effects.txt:62` and `events/cwp_usa/cwp_usa_events.txt:119`: `ig:ig_armed_forces ?= { is_marginal = no }` becomes `ig:ig_armed_forces ?= { ig_clout >= 0.01 }`
- `localization/english/cwp/decolonization/cwp_decolonization_l_english.yml:432` becomes ` cwp_woc_armed_forces_not_marginal_tt: "The $ig_armed_forces$ holds at least #v 1%#! of [concept_clout]"`

## Not built

- The -5% tradition after 20 years without a coup. Subordination of the Military stands in for it.
- Coup resistance from a foreign garrison or guarantee, and the coup pressure edits: they belong to the coup system.
- The coup gates' clout floors (5%, 2%, 1%) were lowered in December because clout was tiny. With clout two to four times higher they may open more often: see below.

## What a launch must check

- The first check above, before anything else.
- `event cwp_army_weight.90` as Egypt: officers 702 of 800 on 1 January 1946, soldiers 29.4. As the USA: 256. Any other figure means a law or level is not read.
- The same event, "as if a coup", as the USA: the amendment leaves the army law, the notification names the country and both effects, and it fits its toast.
- The decision as India or Chile (or any country with a broad vote and no holder): its conditions read as sentences, the amendment appears on the army law.
- Soviet legitimacy on 1 January and in July, against a save of the build before: expect 6 to 13 points less. Trouble if it drops a band and the government falls.
- The start: the ruling interest groups. The calculator expects the Armed Forces to lead the ruling groups of Libya on 1 January, and the government's share of clout to fall in the Soviet Union (49 to 43) and Xinjiang (50 to 38). Re-run `tools/character_roster/setup_clout.py` on that save.

## What an observer run must show (to 1960, three seeds)

- Armed Forces clout near the table in January 1950. The Soviet Union near 18% (36% before), the USA near 7%, France at 4% or more.
- No country above 50% that is not at war or a one-army state (Fez on 1 January).
- Successful coups a year inside the target of [coups.md](coups.md) (2-4 in 1946-59). If above, raise the clout floors first, not the base.
- A country that raises Administration from 0 to 3 loses army clout, visible within a few weeks.
