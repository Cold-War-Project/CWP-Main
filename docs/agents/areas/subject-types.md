# Subject types

Which subject relationships exist in the mod and how they are created. Jack (2 Dec 2026): tributaries and vassals belong to the Victorian age and are disabled. The recognized/unrecognized country types stay a live mechanic: breakaway, rogue and warlord states are unrecognized, cheap to conquer and need a path to recognition, which the decolonization thread builds into its journal entries.

## Inventory

| Subject type | Defined in | Created by | Status |
|---|---|---|---|
| Protectorate | vanilla, `REPLACE:` in `common/subject_types/zz_vanilla_subject_types.txt` (superpower overlords) | war goal `make_protectorate`; treaty article `establish_protectorate` (1.15.3); bloc action `force_become_subject` (default); autonomy changes | Cold War |
| Puppet | vanilla, `REPLACE:` | released countries (`use_for_release_country`); autonomy changes | Cold War |
| Dominion | `zz_vanilla_dominion.txt` | war goal `make_dominion`; `force_become_subject` on a colonial target; history | Cold War (Commonwealth realms) |
| Colony | vanilla, `REPLACE:` | released countries; history; colonial content | Cold War (colonial empires until decolonization) |
| Military occupation, occupation statute | mod (`cwp_military_occupation.txt`, its diplomatic actions) | the mod's occupation content and history | Cold War |
| Personal union | vanilla, `REPLACE:`; diplomatic action overwritten (`22_subject_personal_union.txt`) | diplomatic action, history | open question for Jack: rare in the period |
| Crown land | vanilla, `REPLACE:` | war goal `make_crown_land`; released countries | open question for Jack: Victorian in flavour (Habsburg and Russian crown lands) |
| Chartered company | vanilla, `REPLACE:` | company charters; released countries | open question for Jack: company rule is Victorian |
| **Tributary** | vanilla, `REPLACE:` (kept so references resolve) | war goal `make_tributary`, play `dp_make_tributary`, treaty `establish_tributary`, `force_become_subject` for an unrecognized bloc leader, autonomy changes | **disabled** |
| **Vassal** | vanilla, `REPLACE:` (kept) | released countries (`use_for_release_country = yes`), autonomy changes from puppet, colony, crown land and personal union | **disabled** |

No country starts 1946 as a tributary or vassal (`common/history/diplomacy`), so no history changed.

## What is disabled (branch `feat/no-victorian-subjects`)

- War goal `make_tributary`: `possible` and `valid` are `always = no` (`common/war_goal_types/zz_vanilla_war_goal_types.txt`).
- Diplomatic play `dp_make_tributary`: `possible` starts with `always = no` (`common/diplomatic_plays/00_diplomatic_plays.txt`).
- Treaty article `establish_tributary`: disabled on `feat/vanilla-1.15.3` (`zz_vanilla_treaty_article_establish_tributary.txt`).
- Bloc action `force_become_subject`: an unrecognized bloc leader now makes a protectorate, like a recognized one, not a tributary (`REPLACE:` in `common/diplomatic_actions/zz_vanilla_diplomatic_actions.txt`). The colonial-target dominion branch is unchanged.
- `subject_type_tributary` and `subject_type_vassal`: `use_for_release_country`, `can_offer_to_become_in_sway_offers` and `can_be_used_in_sway_offers` set to `no`, and every other subject type's autonomy alternatives no longer list them. Increasing or decreasing autonomy therefore never leads into them.
- The `tributary` and `vassal` diplomatic actions were already `potential = { always = no }` in vanilla (created only by plays), so they need no change.

## Recognition: left live, for the decolonization thread

These rules key infamy or conquest to recognition and are untouched:
- Infamy: `state_infamy_value` (vanilla `common/script_values/00_infamy_values.txt`) multiplies by `country_infamy_generation_against_unrecognized_mult` when a recognized country takes land from an unrecognized or decentralized one. In the mod only power-bloc principles grant that modifier (`common/power_bloc_principles/zz_vanilla_power_bloc_principles.txt`); vanilla's technology source is gone with the vanilla tech tree. The `force_nationalization` war goal and the subject state-handling actions use it too.
- AI conquest: `ai_conquest_requires_justification` (`common/scripted_triggers/00_ai_triggers.txt`) exempts unrecognized and decentralized countries on either side.
- Recognition paths: vanilla's Earn Recognition journal entry (`00_request_recognition.txt`, loaded unchanged), rank ladders for unrecognized countries (`common/country_ranks`), and recognition checks in many treaty articles, diplomatic actions (invite to power bloc, colonial claims, governors, subjects handling states) and journal entries.
