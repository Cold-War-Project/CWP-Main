# Association of Southeast Asian Nations (`cwp_asean`)

Built 24 December 2026 on the organization template ([intl-orgs.md](intl-orgs.md)), ORG `asean`. **Untested in game.** It never votes: the template's threshold, votes and tally are not used, only membership, involvement and the display lists.

## What it does

| Part | Rule |
|---|---|
| Founding | `cwp_asean_found_decision`: an independent Southeast Asian state outside the Eastern camp, at peace, with four others it is on better than poor terms with, none of them at war or on poor terms with another such state (Bangkok 1967, after Konfrontasi ended). The AI is keener when the region has a council republic. |
| Membership | +3 prestige, +10% speed of improving relations. Join by decision: no war or poor relations with a member; states in the Eastern camp only after the opening. Nobody is expelled for its government (non-interference). |
| Quarrels frozen | At the founding and then monthly, each pair of members gets a 24-month truce when it has none, so no diplomatic play and no pressed claim, and relations below cordial rise by 1. |
| Common position (`je_cwp_asean_question`) | One question at a time. Each member agrees or objects for one stated reason. Taken after three months in a row without an objection; lapses after 24 months, and rests for five years. An AI objector gives way when its relations with the sponsor are amicable (50), which is how a player wins it over. |

| Question | Possible when | AI objects when | In force |
|---|---|---|---|
| `neutrality` (ZOPFAN 1971) | two years old | its bloc is led from outside the region and the camp leaders are on cold terms (never once a camp has no leader) | +25% leverage resistance, +5% influence |
| `neighbor` (Cambodia 1979-1991) | a neighbor outside ASEAN is the subject of a country of the region, or a non-member fights a war of conquest against it | cordial relations with the occupier | occupier -10% prestige and trade advantage; victim +0.2 liberty desire, 10% cheaper military goods; until the victim is free. If the occupier annexes the victim, its own penalty lasts five more years |
| `opening` (Vietnam 1995) | ten years old, no occupation condemned, a council republic of the region at peace outside ASEAN | poor relations with such a state | +20 relations with them, and they can join |
| `free_trade` (AFTA 1992) | ten years old | protectionism, mercantilism or isolationism | +10% trade advantage |

## State and triggers others may read

Header of `common/scripted_effects/cwp_asean_effects.txt`. Stable: `cwp_asean_is_founded`, `cwp_asean_is_member`, `cwp_asean_shares_membership_with = { TARGET = <country> }`, `cwp_asean_position_in_force = { NAME = neutrality / neighbor / opening / free_trade }`.

## Files

`cwp_asean*.txt` in journal_entries, decisions, scripted_buttons, scripted_effects, scripted_triggers, script_values, static_modifiers and customizable_localization; `events/cwp_intl_orgs/cwp_asean_events.txt` (`.1` founded, `.2` question raised, `.3` result; players only); `localization/english/cwp/diplomacy/cwp_asean_l_english.yml`.

## Targets (guesses, to tune)

Founded by 1980 in 60 to 85% of runs; at least one position by 1991 in 60 to 85%; `no_consensus` at least once in 20 to 50%. Endings: `asean_founding`, `asean_question`.

## Known limits

- The truce stops plays, not covert acts: the coup and regime change actions do not read `cwp_asean_shares_membership_with` yet.
- A truce that runs out is renewed at the next monthly pulse, so a pair has none for up to a month every two years.
- The game puts eastern New Guinea in the region, so Papua New Guinea can join.

## Check in a launch

- The founding condition counts the right states; players get `.1`; truces show between members and claims cannot be pressed.
- A question names its objector and reason; raising relations to 50 clears it next month; month 3 without objection takes the position.
- The neighbor position ends when the subject becomes independent or the war ends; if the occupier annexes the victim, the occupier's modifier shows five years.
- Custom texts through `GetPlayer` (also in observer mode), the empty line key, text height, no new error lines.
