# Infamy

What aggression costs in this mod and why it differs from vanilla 1.15. Set 2026-12-24 (Jack: "infamy in general may be undertuned"). Untested in game.

## How the engine charges it

- A war goal's `infamy` block gives the amount. Conquest, annexation, subjugation, regime change and treaty goals all read `state_infamy_value` (one state) or `country_infamy_value` (the sum over a country's states), times the goal's `infamy_severity`.
- Base per state = share of world population + share of world GDP, times standing (capital 2, incorporated homeland 1.5, incorporated 1, unincorporated 0.5), so it is relative to the world and does not shrink as the world grows. Then homeland, claim (-75%), land border (-10%) and interest level.
- Vanilla's defines give every state value and every war goal a floor of 1 (`WAR_GOAL_INFAMY_MINIMUM`). Nothing in the mod's script reaches -100%.
- According to vanilla's define comments, half is refunded when a goal is dropped in peace and 75% when a side backs down.

Goals that are free on purpose: goals added by script when a rising, secession or unification play starts (`add_infamy_for_starting_initiator_wargoals = no`), the mirrored goal the other side gets when a goal is enforced by occupation, and `cwp_ccw_liberation` in the Chinese Civil War.

## What this mod changes

| Rule | Vanilla | Mod | Where |
|---|---|---|---|
| Taking land from a recognized country ("territorial integrity") | x1 | x2 (1.5 from 2 to 24 Dec 2026) | `REPLACE:state_infamy_value` |
| Minimum for conquering (Conquer State, Annex Country) an incorporated state of a recognized country, no claim | 1 | 15 | same |
| The same, when it is the last state of an independent country, or for annexing one whole | 1 | 40 | same, and `REPLACE:annex_country` |
| Infamy from states of emergency in colonies (`cwp_mr.1`) | - | +2, at most once a year per overlord (2 per emergency before) | `cwp_mr_effects.txt` |
| Taking land from an unrecognized country, by a recognized one | technologies, up to -35% | -60% from rank | `common/country_ranks` |
| Decay per year | 5 | 3 | `common/defines/cwp_defines.txt` |
| Infamous / Notorious / Pariah (25 / 50 / 100, unchanged) | pact cost, radicals from conquest, weaker resistance to separatism | the same, and prestige -5% / -10% / -20% | `zz_vanilla_static_modifiers.txt` |

Annexing a country costs the same as conquering all its states in one war, and at least 40. Exempt from the premium and the minimums: an overlord taking from its own subject, scripted unifications, divided nations. The two sides of a revolution or secession get the premium but not the minimums. A claim lifts the minimums but not the x2, so the scripted Arab-Israeli war, whose opener is given a claim, gets no minimum. Subjugation, liberation and treaty goals get the x2 through `state_infamy_value` but no minimum (the test is `scope:infamy_ignores_claim`, which vanilla's `conquer_state` saves, or `scope:cwp_infamy_conquest`, which our `annex_country` saves).

The amounts are before the multipliers for country rank (superpower +40%, great power +20%, insignificant power -10%, on both sides), the Brinkmanship technology (-25%) and the game rule. For small states the minimum hides the homeland, border and interest discounts.

## Why

Outright conquest of a UN member almost never happened after 1945 and was reversed or never accepted when it did (Kuwait, 1990). Before this change, estimates from the January 1950 save of the 24 Dec trial build put Kuwait at 6 infamy and Oulu (Finland) at 5, about a year's decay each; in the January 1950 and February 1958 saves the highest infamy of any country was 6.6 and 1.1.

Estimates for a whole country taken state by state, no claim, border or interest effects (state GDP is not saved, so it is spread by population): Kuwait 6 to 40, Luxembourg 6 to 40, Lebanon 9 to 40, Guatemala 21 to 40, Iraq 34 to 77, Finland 43 to 95, Denmark 57 to 95, Egypt 100 to 166, Poland 160 to 232.

AI limits are unchanged: most strategies avoid going past 25 and refuse to pass 50 (`common/ai_strategies/02_diplomatic_strategies.txt`), so an AI without a claim now rarely takes more than one or two states in a war. A player who swallows a large country stays a Pariah for decades, open to the Contain Threat play. The AI also reads a goal's infamy when it judges how much sympathy the target deserves, so outsiders should side with the victim more often.

## What a launch must check

- The infamy breakdown on a Conquer State goal shows the premium and, where it applies, the minimum as readable lines (Sweden against Oulu; Iraq against Kuwait once independent).
- Infamy goes up when the goal is added, not in the peace deal; note what the peace deal's war goal tooltip shows.
- The infamy tooltip in the top bar shows a base decay of 3 a year and, past 25, the prestige loss.
- Annex Country (offered against insignificant powers) on a small independent country such as Luxembourg shows at least 40 before rank.
- State of emergency in `cwp_mr.1`: the option shows +2 infamy, and no infamy when another was declared in the last 12 months.
- The first Arab-Israeli war still starts, and its opener is not charged a minimum.
- A long run still has wars, and infamy in decolonizing empires (states of emergency, coups) does not climb without end now that it fades more slowly.
