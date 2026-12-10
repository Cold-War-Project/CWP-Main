# Subject types

Which subject relationships exist in the mod and how they are created. Jack (2 Dec 2026): tributaries, vassals, personal unions, crown lands and chartered companies belong to the Victorian age; nothing creates them any more. The recognized/unrecognized country types stay a live mechanic: breakaway, rogue and warlord states are unrecognized, cheap to conquer and need a path to recognition, which the decolonization thread builds into its journal entries.

## Inventory

| Subject type | Defined in | Created by | Status |
|---|---|---|---|
| Protectorate | vanilla, `REPLACE:` in `common/subject_types/zz_vanilla_subject_types.txt` (superpower overlords) | war goal `make_protectorate`; treaty article `establish_protectorate` (1.15.3; **still open to any target**, pending the vanilla file, below); bloc action `force_become_subject` (default); autonomy changes. Not sway offers (below) | Cold War |
| Puppet | vanilla, `REPLACE:` | released countries (`use_for_release_country`); autonomy changes; `force_become_subject` for an unrecognized bloc leader | Cold War. Since 2 Dec 2026 unrecognized countries (unrecognized major and regional powers) may also hold puppets, the client-regime form that replaces vanilla's vassals and tributaries for them |
| Dominion | `zz_vanilla_dominion.txt` | war goal `make_dominion`; `force_become_subject` on a colonial target; history | Cold War (Commonwealth realms) |
| Colony | vanilla, `REPLACE:` | released countries; history; colonial content | Cold War (colonial empires until decolonization) |
| Military occupation, occupation statute | mod (`cwp_military_occupation.txt`, its diplomatic actions) | the mod's occupation content and history | Cold War |
| **Personal union** | vanilla, `REPLACE:` (kept) | autonomy changes (now closed). Already dead: the pact action and war goal `make_personal_union` (`always = no` in vanilla); war goal `restore_union` / play `dp_restore_union` (needs a variable only a stubbed Lusosphere event sets); the Victorian decisions and journal entries (Portugal-Brazil, Congress Poland, Confederation of the Rhine, Romanian union), all `REPLACE:`d away in `zz_vanilla_decisions.txt`, `zz_unwanted_vanilla_journal_entries.txt` and `zz_vanilla_scripted_buttons.txt` or emptied | **disabled** |
| **Crown land** | vanilla, `REPLACE:` (kept) | released countries, Austria's release on_actions, autonomy changes (all now closed); war goal `make_crown_land` (already `possible = { always = no }` in vanilla; the `REPLACE:` adds `valid = { always = no }`) | **disabled** |
| **Chartered company** | vanilla, `REPLACE:` (kept) | released countries and autonomy changes (now closed). Already dead: the pact action and war goal `make_chartered_company` (`always = no` in vanilla); India's `bic_end_company_rule` decision (`REPLACE:`d); the `company` country type defaults to it, but no country uses that type | **disabled** |
| **Tributary** | vanilla, `REPLACE:` (kept so references resolve) | war goal `make_tributary`, play `dp_make_tributary`, treaty `establish_tributary`, `force_become_subject` for an unrecognized bloc leader, autonomy changes | **disabled** |
| **Vassal** | vanilla, `REPLACE:` (kept) | released countries (`use_for_release_country = yes`), autonomy changes from puppet, colony, crown land and personal union | **disabled** |

No country starts 1946 as a tributary, vassal, personal union, crown land or chartered company (`common/history/diplomacy`; the Commonwealth realms are dominions, the crown colonies colonies), so no history changed.

## What is disabled (branch `feat/no-victorian-subjects`)

- War goal `make_tributary`: `possible` and `valid` are `always = no` (`common/war_goal_types/zz_vanilla_war_goal_types.txt`).
- Diplomatic play `dp_make_tributary`: `possible` starts with `always = no` (`common/diplomatic_plays/00_diplomatic_plays.txt`).
- Treaty article `establish_tributary`: disabled on `feat/vanilla-1.15.3` (`zz_vanilla_treaty_article_establish_tributary.txt`).
- Bloc action `force_become_subject`: an unrecognized bloc leader now makes a puppet, not a tributary (`REPLACE:` in `common/diplomatic_actions/zz_vanilla_diplomatic_actions.txt`). Protectorates, dominions and colonies do not allow unrecognized overlords. The colonial-target dominion branch and the protectorate default are unchanged.
- Country type `unrecognized`: `default_subject_type` is `subject_type_puppet`, not vassal (`REPLACE:` in `common/country_types/zz_vanilla_country_types.txt`), so releases by an unrecognized country make puppets. The puppet type now lists `unrecognized` among its overlord country types and the two upper unrecognized ranks among its overlord ranks.
- `subject_type_tributary` and `subject_type_vassal`: `use_for_release_country`, `can_offer_to_become_in_sway_offers` (tributary) and `can_be_used_in_sway_offers` set to `no`, and every other subject type's autonomy alternatives no longer list them. Increasing or decreasing autonomy therefore never leads into them.
- The `tributary`, `vassal` and `personal_union` diplomatic actions were already `potential = { always = no }` (created only by plays or script), so they need no change.
- War goal `make_crown_land`: vanilla already has `possible = { always = no }`; the `REPLACE:` adds `valid = { always = no }`.
- `subject_type_personal_union`, `subject_type_crown_land`, `subject_type_chartered_company`: not used for released countries or sway offers, and protectorate, puppet and colony no longer list them as autonomy alternatives.
- `on_country_released_as_own_subject` / `..._as_overlord_subject` (`common/on_actions/00_code_on_actions.txt`): a monarchist Austria's European releases no longer become crown lands; they keep the default subject type.
- Nothing in the mod's own content creates these types: the crown work (shared crowns, dominions, monarchy tradition, dynasties) uses dominions and `cwp_shared_crown_var`, and the `cwp_` government types only check `is_subject_type = subject_type_chartered_company`.

## Recognition: left live, for the decolonization thread

These rules key infamy or conquest to recognition and are untouched:
- Infamy: `state_infamy_value` (vanilla `common/script_values/00_infamy_values.txt`) multiplies by `country_infamy_generation_against_unrecognized_mult` when a recognized country takes land from an unrecognized or decentralized one. In the mod only power-bloc principles grant that modifier (`common/power_bloc_principles/zz_vanilla_power_bloc_principles.txt`); vanilla's technology source is gone with the vanilla tech tree. The `force_nationalization` war goal and the subject state-handling actions use it too.
- AI conquest: `ai_conquest_requires_justification` (`common/scripted_triggers/00_ai_triggers.txt`) exempts unrecognized and decentralized countries on either side.
- Recognition paths: vanilla's Earn Recognition journal entry (`00_request_recognition.txt`, loaded unchanged), rank ladders for unrecognized countries (`common/country_ranks`), and recognition checks in many treaty articles, diplomatic actions (invite to power bloc, colonial claims, governors, subjects handling states) and journal entries.

## Unrecognized overlords

Vanilla let unrecognized countries hold only tributaries and vassals. With those gone they hold puppets instead (above); kept on 2 Dec 2026.

## Protectorates over sovereign states (2026-12-10)

AAR 1991 run b66e35e3d: recognized sovereign states became protectorates without a war (Austria to Italy, Switzerland to Germany, Iceland to the USA, Syria to Turkey). Rule: a recognized sovereign state becomes a subject only by losing a war. Done so far: the sway-offer route is closed. **Not done: the `establish_protectorate` treaty route is still open, to recognized and unrecognized targets alike, until the vanilla 1.15.3 file is copied into the repo** (below).
- War (`dp_make_protectorate`, war goal `make_protectorate`): unchanged.
- Sway offers: `can_offer_to_become_in_sway_offers = no` on `subject_type_protectorate` (`zz_vanilla_subject_types.txt`; vanilla `yes`). The flag cannot tell recognized from unrecognized targets, so the route is closed for both.
- Treaty article `establish_protectorate` (vanilla `common/treaty_articles/37_establish_protectorate.txt`, 1.15.3): **not changed, still open.** The vanilla file is not in the repo, so a `REPLACE:` copy cannot be written safely, and no shared lever fits: the subject type's `valid_subject_country_types` would also block the war route and the 1946 protectorates; `acquire_subject_through_treaty` runs only after the treaty is signed; the AI helper triggers it calls (`ai_is_threatening_neighbor`, `has_powerful_protectors`, ...) are used elsewhere and do not gate it. To close it: copy the 1.15.3 file into `common/treaty_articles/zz_vanilla_treaty_article_establish_protectorate.txt` as `REPLACE:establish_protectorate` (the `establish_tributary` pattern) and require the would-be subject to be unrecognized in `possible` (and `can_ratify`), keeping the AI acceptance in step.
- Bloc action `force_become_subject`: owned by another thread, unchanged.
