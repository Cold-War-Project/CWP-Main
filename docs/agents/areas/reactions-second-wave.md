# Reaction events, second wave

Design 5 of the new-ideas list. Same class and rules as [reactions.md](reactions.md). Namespace `cwp_rx2`, prefix `cwp_rx2_`. Untested in game.

## Files

`events/cwp_rx2_events.txt`, `common/scripted_effects/cwp_rx2_effects.txt`, `common/scripted_triggers/cwp_rx2_triggers.txt`, `common/on_actions/cwp_rx2_on_actions.txt`, `common/static_modifiers/cwp_rx2_modifiers.txt`, `common/customizable_localization/cwp_rx2_custom_loc.txt`, `localization/english/cwp/rx2/`.

## Happenings

| Event | Happening | Detected from | Who is asked |
|---|---|---|---|
| `.1` | A great or major power becomes a communist state | monthly, `cwp_cw_is_communist_state` | neighbours (not communist ones), four largest major powers with cordial, cold or rival relations; camp leaders excluded |
| `.2` | A great or major power gets a fascist or integralist ruler | monthly | neighbours, same four |
| `.3` | A country of minor rank or more leaves a camp leader's bloc | monthly, cached core camp | neighbours outside its bloc, three largest of the old bloc; a leader only if `cwp_cold_war.1/.2` did not tell it |
| `.4` | Such a country joins one | same | neighbours outside its bloc, three largest of the other bloc |
| `.5` | A great or major power defaults | `on_country_default` | four largest independent countries sharing its market or trading 1000+ with it |
| `.6` | A monarchy that stood at the first pulse becomes a republic | monthly | six largest monarchies that are adjacent, share a language trait or the crown |
| `.7` | A rising is crushed | `cwp_ebloc_soviet_occupation` appears on a subject | six largest of: neighbours, Western countries with communists at 3%+ |
| `.8` | A country below great-power rank swallows a neighbour | `on_wargoal_enforced`, then the target is gone within 3 months and the actor holds its old capital | its neighbours and the opposing camp leader |

## Rules

- A country seen for the first time is only noted, so the start of a game or a save that adds the mod reports nothing.
- One happening of each kind per 12 months worldwide (`cwp_rx2_cap_<kind>`); a second in that year is dropped, not queued.
- Recipients are of minor rank or more and share the first wave's 180-day cooldown (`cwp_rx_recent`).
- A change in a camp's leader re-notes all bloc membership in silence.
- Events name a cause only when the script saw one in the last year (election: 120 days): civil war, coup (`cwp_coup_on_succeeded`), defeat (`on_capitulation`), election.

## Popups per player per decade (estimate, not measured)

A major power: about 3 to 6. A minor country: 1 to 3, mostly from neighbours. Worldwide ceiling: 80 happenings per decade (8 kinds), far above what the simulation should produce.

## Numbers to tune

Cap length (365 days), audience maxima (4, 3, 4, 6, 6), relations +-5 to 25, costs `cwp_rx_cost_small` (rescue loan `cwp_rx_cost_rearmament`), legitimacy +-5, communist appeal +10%, -15%, -10%, fear +5, trade threshold 1000.

## Left out

Canal or strait closure: no trigger proves that a given country is cut off (`on_strait_access_setting_changed` only names the country that changed a setting). Annexation without a war goal (voluntary union, subject integration) is not reported.

## What a game launch must check

1. error.log: the `cwp_rx2` files, especially parameterized `trigger_event` ids and `cwp_rx2_check_camp`.
2. First month: no `cwp_rx2` popup.
3. Event windows and the cause sentence: `event cwp_rx2.1` to `.8` (most need their scopes, so also force real happenings in an observer run).
4. After a revolution in a monarchy, that `.6` still fires (assumes the winner keeps the old country's variables).
5. After a small country annexes another in war, that `.8` fires (assumes `on_wargoal_enforced` runs while the target still carries its variables).
6. That a new far-right ruler at a great power reaches `.2`, and that bloc changes at game start do not produce a burst.
