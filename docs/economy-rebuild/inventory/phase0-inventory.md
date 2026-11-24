# Economy rebuild, phase 0: reference inventory

Generated on branch `full-economy-rebuild` by a scripted scan (Python, token-boundary regex over every `.txt`, `.yml`, `.gui`, `.gfx` file in the mod folders the game reads: `common`, `events`, `gui`, `gfx`, `map_data`, `localization`; and the same folders of vanilla 1.15, `localization/english` only). Comments (`#`) are ignored. In `.yml` files only the loc key itself and the reference parts of the text (`@icon!`, `$key$`, `[...]`) are counted, never prose.

Counting rules: one line counts once per key. "exact" = the token is the key; "derived" = the key is part of a longer token (a loc key `<key>_desc`, a modifier type `<key>_throughput_add`, `country_disallow_<law>_bool`...). Tokens that are themselves tracked keys are counted under their own key, not as derived.

Liveness of vanilla lines: a vanilla line is **live** when its folder is not in `replace_paths` (treated as non-recursive: only the exact folder), no mod file has the same relative path, and its top-level entry is not `REPLACE:` / `TRY_REPLACE:` / `REPLACE_OR_CREATE:` in the same mod folder. Vanilla loc lines are live unless the mod defines the same loc key.

## Override mechanisms found in the mod

`replace_paths` (66 folders): `common/achievements`, `common/ai_strategies`, `common/building_groups`, `common/buildings`, `common/buy_packages`, `common/character_templates`, `common/combat_unit_groups`, `common/combat_unit_types`, `common/company_types`, `common/country_creation`, `common/country_definitions`, `common/cultures`, `common/dynamic_country_names`, `common/goods`, `common/government_types`, `common/history/ai`, `common/history/buildings`, `common/history/characters`, `common/history/conscription`, `common/history/countries`, `common/history/cultures`, `common/history/diplomacy`, `common/history/diplomatic_plays`, `common/history/global`, `common/history/governments`, `common/history/lobbies`, `common/history/military_deployments`, `common/history/military_formations`, `common/history/political_movements`, `common/history/pops`, `common/history/population`, `common/history/power_blocs`, `common/history/production_methods`, `common/history/states`, `common/history/trade`, `common/history/treaties`, `common/ideologies`, `common/institutions`, `common/interest_groups`, `common/law_groups`, `common/laws`, `common/objective_subgoals`, `common/objectives`, `common/parties`, `common/pop_needs`, `common/pop_types`, `common/power_bloc_names`, `common/prestige_goods`, `common/production_method_groups`, `common/production_methods`, `common/ship_groups`, `common/ship_modification_slots`, `common/ship_modifications`, `common/ship_name_definitions`, `common/ship_types`, `common/technology`, `gfx/map/army_dioramas`, `gfx/map/fleet_dioramas`, `gfx/map/fleet_entities`, `gfx/map/front_entities`, `gfx/map/spline_network/military_route_graphics`, `gfx/map/spline_network/route_graphics`, `gfx/portraits/portrait_animations`, `gfx/portraits/portrait_modifiers`, `map_data`, `map_data/state_regions`.

Existing `zz_vanilla_*.txt` files and their folders:

| Folder | File(s) |
|---|---|
| common/amendments | zz_vanilla_amendments.txt, zz_vanilla_unwanted_amendments.txt |
| common/character_interactions | zz_vanilla_character_interactions.txt |
| common/character_traits | zz_vanilla_character_skills.txt, zz_vanilla_character_traits.txt |
| common/company_charter_types | zz_vanilla_company_charter_types.txt |
| common/country_creation | zz_vanilla_releasable_countries.txt |
| common/country_definitions | zz_vanilla_country_definitions.txt |
| common/decisions | zz_vanilla_decisions.txt |
| common/decrees | zz_vanilla_decrees.txt |
| common/diplomatic_actions | zz_vanilla_diplomatic_actions.txt |
| common/diplomatic_catalysts | zz_vanilla_diplomatic_catalysts.txt |
| common/diplomatic_plays | zz_vanilla_diplomatic_plays.txt |
| common/dynamic_country_map_colors | zz_vanilla_dynamic_country_map_colors.txt |
| common/flag_definitions | zz_vanilla_flag_definitions.txt |
| common/journal_entries | zz_vanilla_journal_entries.txt |
| common/mobilization_options | zz_vanilla_mobilization_options.txt |
| common/political_lobbies | zz_vanilla_political_lobbies.txt |
| common/political_movement_pop_support | zz_vanilla_political_movement_pop_support.txt |
| common/political_movements | zz_vanilla_cultural_political_movements.txt, zz_vanilla_ideological_political_movements.txt, zz_vanilla_national_political_movements.txt, zz_vanilla_religious_political_movements.txt, zz_vanilla_unwanted_political_movements.txt |
| common/power_bloc_identities | zz_vanilla_power_bloc_identities.txt |
| common/power_bloc_principles | zz_vanilla_power_bloc_principles.txt |
| common/script_values | zz_vanilla_script_values.txt |
| common/scripted_buttons | zz_vanilla_scripted_buttons.txt |
| common/scripted_effects | zz_vanilla_scripted_effects.txt |
| common/scripted_guis | zz_vanilla_journal_entry_sguis.txt |
| common/scripted_progress_bars | zz_vanilla_scripted_progress_bars.txt |
| common/scripted_triggers | zz_vanilla_scripted_triggers.txt |
| common/social_hierarchies | zz_vanilla_social_hierarchies.txt |
| common/state_traits | zz_vanilla_state_traits.txt |
| common/subject_types | zz_vanilla_dominion.txt, zz_vanilla_subject_types.txt |
| common/treaty_articles | zz_vanilla_treaty_article_abandon_piracy.txt, zz_vanilla_treaty_article_acquire_monopoly_for_company.txt, zz_vanilla_treaty_article_alliance.txt, zz_vanilla_treaty_article_defensive_pact.txt, zz_vanilla_treaty_article_foreign_investment_rights.txt, zz_vanilla_treaty_article_goods_transfer.txt, zz_vanilla_treaty_article_guarantee_independence.txt, zz_vanilla_treaty_article_host_power_bloc_embassy.txt, zz_vanilla_treaty_article_law_commitment.txt, zz_vanilla_treaty_article_military_access.txt, zz_vanilla_treaty_article_military_assistance.txt, zz_vanilla_treaty_article_no_strait_closure.txt, zz_vanilla_treaty_article_no_subventions.txt, zz_vanilla_treaty_article_no_tariffs.txt, zz_vanilla_treaty_article_no_tolls.txt, zz_vanilla_treaty_article_non_colonization_agreement.txt, zz_vanilla_treaty_article_non_piracy_agreement.txt, zz_vanilla_treaty_article_prohibit_trade_with_global_market.txt, zz_vanilla_treaty_article_strait_access.txt, zz_vanilla_treaty_article_support_independence.txt, zz_vanilla_treaty_article_take_on_debt.txt, zz_vanilla_treaty_article_toll_exemption.txt, zz_vanilla_treaty_article_trade_privilege.txt, zz_vanilla_treaty_article_transfer_money.txt, zz_vanilla_treaty_article_transit_rights.txt, zz_vanilla_treaty_article_treaty_port.txt |
| common/tutorial_lessons | zz_vanilla_tutorial_lessons.txt |
| common/war_goal_types | zz_vanilla_war_goal_types.txt |
| localization/english/replace/cultures_and_religions | zz_vanilla_names_l_english.yml |

Folders with `REPLACE:`-family entries in the mod (key count): `common/amendments` 26, `common/character_interactions` 13, `common/character_traits` 17, `common/commander_orders` 5, `common/company_charter_types` 5, `common/country_definitions` 80, `common/decisions` 48, `common/decrees` 18, `common/diplomatic_actions` 19, `common/diplomatic_catalysts` 3, `common/diplomatic_plays` 13, `common/dynamic_country_map_colors` 21, `common/flag_definitions` 172, `common/journal_entries` 248, `common/mobilization_options` 14, `common/modifier_type_definitions` 1590, `common/political_lobbies` 4, `common/political_movement_pop_support` 2, `common/political_movements` 37, `common/power_bloc_identities` 2, `common/power_bloc_principles` 11, `common/script_values` 73, `common/scripted_buttons` 100, `common/scripted_effects` 225, `common/scripted_guis` 11, `common/scripted_progress_bars` 10, `common/scripted_triggers` 116, `common/social_hierarchies` 1, `common/state_traits` 2, `common/static_modifiers` 1008, `common/subject_types` 7, `common/treaty_articles` 26, `common/tutorial_lessons` 1, `common/war_goal_types` 1

**Snapshot.** Every count and line number refers to commit `16f95f818` (the P0 commit of `full-economy-rebuild`, before any conversion), exported with `git archive`, not to the working tree. The conversion started while this inventory ran: commits `5bcf355db` (mine buildings, PMGs, PMs and four mining goods) and `e093adda1` (history chain, first step: mines in `common/history/buildings` and `map_data/state_regions`) landed, and the working tree held further uncommitted edits to `common/production_methods/*`. So for mines, goods and production methods this file is the **pre-change baseline**; re-grep the current tree before acting on a line number in those files. Every other file was unchanged.

## Summary

| Group | Mod lines | Mod files | Vanilla live script lines | Vanilla live loc lines (inert) | Vanilla not live |
|---|---|---|---|---|---|
| A1 institutions | 175 | 32 | 45 | 43 | 204 |
| A2 goods | 1155 | 42 | 12 | 28 | 259 |
| A3 mines | 2777 | 57 | 55 | 140 | 1325 |
| A4 urban center | 43 | 5 | 0 | 0 | 6 |
| B skyscraper | 277 | 17 | 10 | 2 | 18 |
| C law groups | 633 | 135 | 67 | 101 | 766 |

Group D: 158 input/output lines in 138 PMs.

## Group A1: institutions (remove)

### `institution_health_system`

- In the mod: **47 lines in 12 files**.
- By folder: `common/ai_strategies` 17, `common/institutions` 1, `common/journal_entries` 2, `common/laws` 5, `common/script_values` 2, `common/scripted_effects` 17, `common/technology/technologies` 2, `events/agitators_events` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/ai_strategies/00_default_strategy.txt | 148 | `ai_strategy_default` | `institution_health_system` | exact |
| common/ai_strategies/03_political_strategies.txt | 86, 244, 433, 632, 820, 968, 1065, 1160, 1255, 1351, 1449, 1565, ... (16 groups) | 16 entries: `ai_strategy_conservative_agenda` ... `ai_strategy_human_rights_agenda` | `institution_health_system` | exact |
| common/institutions/00_institutions.txt | 112 | `institution_health_system` | `institution_health_system` | exact |
| common/journal_entries/00_communism.txt | 867 | `je_social_revolution` | `institution_health_system` | exact |
| common/journal_entries/zz_vanilla_journal_entries.txt | 966 | `REPLACE:je_social_revolution` | `institution_health_system` | exact |
| common/laws/00_health_system.txt | 33 | `law_charitable_health_system` | `country_institution_cost_institution_health_system_mult` | derived |
| common/laws/00_health_system.txt | 71 | `law_private_health_insurance` | `country_institution_cost_institution_health_system_mult` | derived |
| common/laws/00_health_system.txt | 36 | `law_charitable_health_system` | `institution_health_system` | exact |
| common/laws/00_health_system.txt | 74 | `law_private_health_insurance` | `institution_health_system` | exact |
| common/laws/00_health_system.txt | 103 | `law_public_health_insurance` | `institution_health_system` | exact |
| common/script_values/ip5_je_values.txt | 201 | `journal_entry_public_health_institution_coverage` | `institution_health_system` | exact |
| common/script_values/ip5_je_values.txt | 368 | `reform_or_revolution_map_country_contribution_value` | `institution_health_system` | exact |
| common/scripted_effects/00_spanish_flu_effects.txt | 68 | `randomize_plague_level_effect` | `institution_health_system` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 37, 79, 122, 163, 206, 249, 291, 392, 434, 477, 642, 714 | 12 entries: `effect_starting_laws_1946_liberal_republic` ... `effect_starting_laws_1946_postwar_military_occupation` | `institution_health_system` | exact |
| common/scripted_effects/cwp_ai_effects.txt | 314-316, 318 | `cwp_ai_institution_austerity` | `institution_health_system` | exact |
| common/technology/technologies/30_society.txt | 100 | `medical_science` | `country_institution_health_system_max_investment_add` | derived |
| common/technology/technologies/30_society.txt | 934 | `immunosuppressants` | `country_institution_health_system_max_investment_add` | derived |
| events/agitators_events/exiles_events.txt | 1045 | `exiles_events.10` | `institution_health_system` | exact |

- Vanilla, **live script lines: 6**.

| File | Line | Entry | Token | How to neutralise |
|---|---|---|---|---|
| common/modifier_type_definitions/06_country_modifier_types.txt | 211 | `country_institution_cost_institution_health_system_mult` | `country_institution_cost_institution_health_system_mult` | no zz_vanilla file; mod already REPLACEs entries of this folder in cwp_building_modifier_types.txt, cwp_country_culture_cultural_acceptance_modifier_types.txt (+8 more) |
| common/modifier_type_definitions/06_country_modifier_types.txt | 229 | `country_institution_impact_institution_health_system_mult` | `country_institution_impact_institution_health_system_mult` | no zz_vanilla file; mod already REPLACEs entries of this folder in cwp_building_modifier_types.txt, cwp_country_culture_cultural_acceptance_modifier_types.txt (+8 more) |
| common/modifier_type_definitions/99_todo_sort_into_other_files.txt | 2624 | `country_institution_health_system_max_investment_add` | `country_institution_health_system_max_investment_add` | no zz_vanilla file; mod already REPLACEs entries of this folder in cwp_building_modifier_types.txt, cwp_country_culture_cultural_acceptance_modifier_types.txt (+8 more) |
| events/law_events/theocracy.txt | 16, 161, 178 | `theocracy.1` | `institution_health_system` | events: no keywords, same-name overwrite of the file |

- Vanilla, live loc lines (inert text, key not redefined by the mod): 12: institutions_l_english.yml:12 `institution_health_system`; institutions_l_english.yml:13 `institution_health_system_desc`; interfaces_l_english.yml:5447 `INSTITUTION_FUNDING_LEVEL_health_system`; interfaces_l_english.yml:5454 `NO_INSTITUTION_health_system`; ip5_04_l_english.yml:53 `REFORM_OR_REVOLUTION_HEALTH_TT`; ip5_04_l_english.yml:91 `REFORM_OR_REVOLUTION_COUNTRY_HEALTH_TT`; modifiers_l_english.yml:346 `country_institution_health_system_max_investment_add`; modifiers_l_english.yml:347 `country_institution_health_system_max_investment_add_desc`; modifiers_l_english.yml:2744 `country_institution_cost_institution_health_system_mult`; modifiers_l_english.yml:2745 `country_institution_cost_institution_health_system_mult_desc`; modifiers_l_english.yml:2746 `country_institution_impact_institution_health_system_mult`; modifiers_l_english.yml:2747 `country_institution_impact_institution_health_system_mult_desc`.
- Vanilla, not live: 47 lines (REPLACE in mod 4, replace_paths 27, same-name overwrite 16).

### `institution_schools`

- In the mod: **54 lines in 15 files**.
- By folder: `common/ai_strategies` 17, `common/institutions` 1, `common/interest_groups` 1, `common/journal_entries` 3, `common/laws` 7, `common/political_movements` 6, `common/scripted_buttons` 1, `common/scripted_effects` 17, `common/technology/technologies` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/ai_strategies/00_default_strategy.txt | 141 | `ai_strategy_default` | `institution_schools` | exact |
| common/ai_strategies/03_political_strategies.txt | 80, 238, 427, 626, 814, 962, 1059, 1154, 1249, 1345, 1443, 1559, ... (16 groups) | 16 entries: `ai_strategy_conservative_agenda` ... `ai_strategy_human_rights_agenda` | `institution_schools` | exact |
| common/institutions/00_institutions.txt | 121 | `institution_schools` | `institution_schools` | exact |
| common/interest_groups/cwp_devout.txt | 153 | `ig_devout` | `institution_schools` | exact |
| common/journal_entries/00_communism.txt | 860 | `je_social_revolution` | `institution_schools` | exact |
| common/journal_entries/06_language_policy.txt | 74 | `je_vernacular_policy` | `institution_schools` | exact |
| common/journal_entries/zz_vanilla_journal_entries.txt | 959 | `REPLACE:je_social_revolution` | `institution_schools` | exact |
| common/laws/00_childrens_rights.txt | 51 | `law_restricted_child_labor` | `country_institution_schools_max_investment_add` | derived |
| common/laws/00_childrens_rights.txt | 88 | `law_compulsory_primary_school` | `country_institution_schools_max_investment_add` | derived |
| common/laws/00_education_system.txt | 52 | `law_religious_schools` | `country_institution_cost_institution_schools_mult` | derived |
| common/laws/00_education_system.txt | 127 | `law_private_schools` | `country_institution_cost_institution_schools_mult` | derived |
| common/laws/00_education_system.txt | 55 | `law_religious_schools` | `institution_schools` | exact |
| common/laws/00_education_system.txt | 130 | `law_private_schools` | `institution_schools` | exact |
| common/laws/00_education_system.txt | 204 | `law_public_schools` | `institution_schools` | exact |
| common/political_movements/zz_vanilla_ideological_political_movements.txt | 1066, 1069 | `REPLACE:movement_corporatist` | `institution_schools` | exact |
| common/political_movements/zz_vanilla_ideological_political_movements.txt | 2823, 2826 | `REPLACE:movement_liberal` | `institution_schools` | exact |
| common/political_movements/zz_vanilla_ideological_political_movements.txt | 3275, 3278 | `REPLACE:movement_radical` | `institution_schools` | exact |
| common/scripted_buttons/08_tsarpoints_buttons.txt | 931 | `je_tp_tsar_gendarme_of_europe_button_2` | `institution_schools` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 36, 78, 121, 162, 205, 248, 290, 391, 433, 476, 641, 713 | 12 entries: `effect_starting_laws_1946_liberal_republic` ... `effect_starting_laws_1946_postwar_military_occupation` | `institution_schools` | exact |
| common/scripted_effects/05_tsarpoints_scripted_effects.txt | 283 | `je_tsarpoints_draw_random_pool_mission` | `institution_schools` | exact |
| common/scripted_effects/cwp_ai_effects.txt | 330-332, 334 | `cwp_ai_institution_austerity` | `institution_schools` | exact |
| common/technology/technologies/30_society.txt | 83 | `academia` | `country_institution_schools_max_investment_add` | derived |

- Vanilla, **live script lines: 24**.

| File | Line | Entry | Token | How to neutralise |
|---|---|---|---|---|
| common/amendments/00_amendments_enactment_04.txt | 101 | `amendment_ragged_schools` | `country_institution_cost_institution_schools_mult` | REPLACE in zz_vanilla_amendments.txt, zz_vanilla_unwanted_amendments.txt |
| common/amendments/00_amendments_enactment_04.txt | 785 | `amendment_co_ed_schools` | `country_institution_cost_institution_schools_mult` | REPLACE in zz_vanilla_amendments.txt, zz_vanilla_unwanted_amendments.txt |
| common/amendments/00_amendments_enactment_04.txt | 825 | `amendment_single_sex_education` | `country_institution_cost_institution_schools_mult` | REPLACE in zz_vanilla_amendments.txt, zz_vanilla_unwanted_amendments.txt |
| common/amendments/00_amendments_enactment_04.txt | 1482 | `amendment_provided_school_supplies` | `country_institution_cost_institution_schools_mult` | REPLACE in zz_vanilla_amendments.txt, zz_vanilla_unwanted_amendments.txt |
| common/amendments/00_amendments_enactment_04.txt | 1526 | `amendment_unfunded_school_supplies` | `country_institution_cost_institution_schools_mult` | REPLACE in zz_vanilla_amendments.txt, zz_vanilla_unwanted_amendments.txt |
| common/amendments/00_amendments_enactment_04.txt | 1762 | `amendment_secular_school_system` | `country_institution_cost_institution_schools_mult` | REPLACE in zz_vanilla_amendments.txt, zz_vanilla_unwanted_amendments.txt |
| common/modifier_type_definitions/06_country_modifier_types.txt | 166 | `country_institution_size_change_speed_institution_schools_mult` | `country_institution_size_change_speed_institution_schools_mult` | no zz_vanilla file; mod already REPLACEs entries of this folder in cwp_building_modifier_types.txt, cwp_country_culture_cultural_acceptance_modifier_types.txt (+8 more) |
| common/modifier_type_definitions/06_country_modifier_types.txt | 193 | `country_institution_cost_institution_schools_mult` | `country_institution_cost_institution_schools_mult` | no zz_vanilla file; mod already REPLACEs entries of this folder in cwp_building_modifier_types.txt, cwp_country_culture_cultural_acceptance_modifier_types.txt (+8 more) |
| common/modifier_type_definitions/99_todo_sort_into_other_files.txt | 2608 | `country_institution_schools_max_investment_add` | `country_institution_schools_max_investment_add` | no zz_vanilla file; mod already REPLACEs entries of this folder in cwp_building_modifier_types.txt, cwp_country_culture_cultural_acceptance_modifier_types.txt (+8 more) |
| common/power_bloc_principles/00_power_bloc_principles.txt | 302 | `principle_advanced_research_1` | `country_institution_size_change_speed_institution_schools_mult` | REPLACE in zz_vanilla_power_bloc_principles.txt |
| common/power_bloc_principles/00_power_bloc_principles.txt | 303 | `principle_advanced_research_1` | `country_institution_cost_institution_schools_mult` | REPLACE in zz_vanilla_power_bloc_principles.txt |
| common/power_bloc_principles/00_power_bloc_principles.txt | 311 | `principle_advanced_research_1` | `institution_schools` | REPLACE in zz_vanilla_power_bloc_principles.txt |
| common/power_bloc_principles/00_power_bloc_principles.txt | 339 | `principle_advanced_research_2` | `country_institution_size_change_speed_institution_schools_mult` | REPLACE in zz_vanilla_power_bloc_principles.txt |
| common/power_bloc_principles/00_power_bloc_principles.txt | 340 | `principle_advanced_research_2` | `country_institution_cost_institution_schools_mult` | REPLACE in zz_vanilla_power_bloc_principles.txt |
| common/power_bloc_principles/00_power_bloc_principles.txt | 348 | `principle_advanced_research_2` | `institution_schools` | REPLACE in zz_vanilla_power_bloc_principles.txt |
| common/power_bloc_principles/00_power_bloc_principles.txt | 367 | `principle_advanced_research_3` | `country_institution_size_change_speed_institution_schools_mult` | REPLACE in zz_vanilla_power_bloc_principles.txt |
| common/power_bloc_principles/00_power_bloc_principles.txt | 368 | `principle_advanced_research_3` | `country_institution_cost_institution_schools_mult` | REPLACE in zz_vanilla_power_bloc_principles.txt |
| common/power_bloc_principles/00_power_bloc_principles.txt | 376 | `principle_advanced_research_3` | `institution_schools` | REPLACE in zz_vanilla_power_bloc_principles.txt |
| common/script_values/movement_values.txt | 94, 98 | `movement_radicalism_schools_funding` | `institution_schools` | REPLACE in zz_vanilla_script_values.txt |
| common/static_modifiers/montenegrin_modifiers.txt | 295 | `mon_founded_schools` | `country_institution_cost_institution_schools_mult` | no zz_vanilla file; mod already REPLACEs entries of this folder in cwp_culture_cultural_acceptance_modifiers.txt, cwp_culture_fervor_target_modifiers.txt (+1 more) |
| events/discrimination_events.txt | 393 | `discrimination_events.3` | `institution_schools` | events: no keywords, same-name overwrite of the file |
| events/law_events/theocracy.txt | 26, 168 | `theocracy.1` | `institution_schools` | events: no keywords, same-name overwrite of the file |

- Vanilla, live loc lines (inert text, key not redefined by the mod): 17: concepts_l_english.yml:1419 `concept_literacy_desc_added`; concepts_l_english.yml:2797 `concept_fervor_desc`; institutions_l_english.yml:4 `institution_schools`; institutions_l_english.yml:5 `institution_schools_desc`; interfaces_l_english.yml:5445 `INSTITUTION_FUNDING_LEVEL_schools`; interfaces_l_english.yml:5452 `NO_INSTITUTION_schools`; interfaces_l_english.yml:6001 `CULTURAL_FERVOR_FROM_PUBLIC_SCHOOLS`; interfaces_l_english.yml:9531 `EDUCATION_ACCESS_UNIVERSAL`; modifiers_l_english.yml:342 `country_institution_schools_max_investment_add`; modifiers_l_english.yml:343 `country_institution_schools_max_investment_add_desc`; modifiers_l_english.yml:1238 `country_education_fervor_add`; modifiers_l_english.yml:1239 `country_education_fervor_add_desc`; modifiers_l_english.yml:2730 `country_institution_size_change_speed_institution_schools_mult`; modifiers_l_english.yml:2731 `country_institution_size_change_speed_institution_schools_mult_desc`; modifiers_l_english.yml:2741 `country_institution_cost_institution_schools_mult`; modifiers_l_english.yml:2742 `country_institution_cost_institution_schools_mult_desc`; rlit_l_english.yml:498 `rlit_bar_censorship_schools`.
- Vanilla, not live: 77 lines (REPLACE in mod 5, replace_paths 63, same-name overwrite 9).

### `institution_police`

- In the mod: **74 lines in 23 files**.
- By folder: `common/ai_strategies` 17, `common/customizable_localization` 2, `common/institutions` 1, `common/journal_entries` 1, `common/laws` 5, `common/political_movements` 4, `common/script_values` 3, `common/scripted_buttons` 2, `common/scripted_effects` 26, `common/technology/technologies` 1, `events` 4, `events/election_events` 3, `events/law_events` 5.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/ai_strategies/00_default_strategy.txt | 145 | `ai_strategy_default` | `institution_police` | exact |
| common/ai_strategies/03_political_strategies.txt | 83, 241, 430, 629, 817, 965, 1062, 1157, 1252, 1348, 1446, 1562, ... (16 groups) | 16 entries: `ai_strategy_conservative_agenda` ... `ai_strategy_human_rights_agenda` | `institution_police` | exact |
| common/customizable_localization/ip3_custom_loc.txt | 677, 685 | `metternich_institution_checkbox` | `institution_police` | exact |
| common/institutions/00_institutions.txt | 56 | `institution_police` | `institution_police` | exact |
| common/journal_entries/zz_vanilla_journal_entries.txt | 215 | `REPLACE:je_assassination` | `institution_police` | exact |
| common/laws/00_policing.txt | 42 | `law_local_police` | `institution_police` | exact |
| common/laws/00_policing.txt | 120 | `law_dedicated_police` | `institution_police` | exact |
| common/laws/00_policing.txt | 189 | `law_militarized_police` | `institution_police` | exact |
| common/laws/00_policing.txt | 117 | `law_dedicated_police` | `country_institution_police_max_investment_add` | derived |
| common/laws/00_policing.txt | 186 | `law_militarized_police` | `country_institution_police_max_investment_add` | derived |
| common/political_movements/00_ideological_movements.txt | 5420, 5423 | `movement_radical` | `institution_police` | exact |
| common/political_movements/zz_vanilla_ideological_political_movements.txt | 3291, 3293 | `REPLACE:movement_radical` | `institution_police` | exact |
| common/script_values/ip5_je_values.txt | 1838, 1840 | `forest_of_bayonets_country_institution_levels` | `institution_police` | exact |
| common/script_values/je_values.txt | 227 | `metternich_agenda_value` | `institution_police` | exact |
| common/scripted_buttons/08_tsarpoints_buttons.txt | 1448 | `je_tp_tsar_unshakable_autocracy_button_1` | `institution_police` | exact |
| common/scripted_buttons/zz_vanilla_scripted_buttons.txt | 1723 | `REPLACE:je_tp_tsar_unshakable_autocracy_button_1` | `institution_police` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 32, 74, 117, 158, 200, 243, 287, 352, 387, 428, 471, 511, ... (19 groups) | 19 entries: `effect_starting_laws_1946_liberal_republic` ... `effect_starting_laws_1946_colonial_entrepot` | `institution_police` | exact |
| common/scripted_effects/00_victoria_scripted_effects.txt | 2454 | `calculate_populism_progress` | `institution_police` | exact |
| common/scripted_effects/00_victoria_scripted_effects.txt | 2528 | `calculate_communism_progress` | `institution_police` | exact |
| common/scripted_effects/cwp_ai_effects.txt | 306-308, 310 | `cwp_ai_institution_austerity` | `institution_police` | exact |
| common/scripted_effects/zz_vanilla_scripted_effects.txt | 783 | `REPLACE:calculate_communism_progress` | `institution_police` | exact |
| common/technology/technologies/30_society.txt | 52 | `telephone` | `country_institution_police_max_investment_add` | derived |
| events/crime_events.txt | 29 | `crime_events.1` | `institution_police` | exact |
| events/crime_events.txt | 144 | `crime_events.2` | `institution_police` | exact |
| events/crime_events.txt | 492 | `crime_events.12` | `institution_police` | exact |
| events/election_events/communist_fascist_election_events.txt | 637, 713 | `communist_elections.4` | `institution_police` | exact |
| events/election_events/election_other_parties_events.txt | 661 | `election_other_parties_events.5` | `institution_police` | exact |
| events/ig_suppression_events.txt | 668 | `ig_suppression_events.6` | `institution_police` | exact |
| events/law_events/anarchy_law.txt | 157, 190, 199 | `anarchy.2` | `institution_police` | exact |
| events/law_events/internal_security_events.txt | 422 | `internal_security_events.4` | `institution_police` | exact |
| events/law_events/internal_security_events.txt | 594 | `internal_security_events.6` | `institution_police` | exact |

- Vanilla, **live script lines: 15**.

| File | Line | Entry | Token | How to neutralise |
|---|---|---|---|---|
| common/journal_entries/00_fascism.txt | 335 | `je_fascism_2` | `institution_police` | REPLACE in zz_vanilla_journal_entries.txt |
| common/modifier_type_definitions/06_country_modifier_types.txt | 157 | `country_institution_size_change_speed_institution_police_mult` | `country_institution_size_change_speed_institution_police_mult` | no zz_vanilla file; mod already REPLACEs entries of this folder in cwp_building_modifier_types.txt, cwp_country_culture_cultural_acceptance_modifier_types.txt (+8 more) |
| common/modifier_type_definitions/06_country_modifier_types.txt | 184 | `country_institution_cost_institution_police_mult` | `country_institution_cost_institution_police_mult` | no zz_vanilla file; mod already REPLACEs entries of this folder in cwp_building_modifier_types.txt, cwp_country_culture_cultural_acceptance_modifier_types.txt (+8 more) |
| common/modifier_type_definitions/99_todo_sort_into_other_files.txt | 2616 | `country_institution_police_max_investment_add` | `country_institution_police_max_investment_add` | no zz_vanilla file; mod already REPLACEs entries of this folder in cwp_building_modifier_types.txt, cwp_country_culture_cultural_acceptance_modifier_types.txt (+8 more) |
| common/power_bloc_principles/00_power_bloc_principles.txt | 724 | `principle_police_coordination_1` | `country_institution_size_change_speed_institution_police_mult` | REPLACE in zz_vanilla_power_bloc_principles.txt |
| common/power_bloc_principles/00_power_bloc_principles.txt | 725 | `principle_police_coordination_1` | `country_institution_cost_institution_police_mult` | REPLACE in zz_vanilla_power_bloc_principles.txt |
| common/power_bloc_principles/00_power_bloc_principles.txt | 764 | `principle_police_coordination_2` | `country_institution_size_change_speed_institution_police_mult` | REPLACE in zz_vanilla_power_bloc_principles.txt |
| common/power_bloc_principles/00_power_bloc_principles.txt | 765 | `principle_police_coordination_2` | `country_institution_cost_institution_police_mult` | REPLACE in zz_vanilla_power_bloc_principles.txt |
| common/power_bloc_principles/00_power_bloc_principles.txt | 773 | `principle_police_coordination_2` | `institution_police` | REPLACE in zz_vanilla_power_bloc_principles.txt |
| common/power_bloc_principles/00_power_bloc_principles.txt | 790 | `principle_police_coordination_3` | `country_institution_size_change_speed_institution_police_mult` | REPLACE in zz_vanilla_power_bloc_principles.txt |
| common/power_bloc_principles/00_power_bloc_principles.txt | 791 | `principle_police_coordination_3` | `country_institution_cost_institution_police_mult` | REPLACE in zz_vanilla_power_bloc_principles.txt |
| common/power_bloc_principles/00_power_bloc_principles.txt | 799 | `principle_police_coordination_3` | `institution_police` | REPLACE in zz_vanilla_power_bloc_principles.txt |
| events/election_events/election_conservative_events.txt | 253 | `election_conservative_events.3` | `institution_police` | events: no keywords, same-name overwrite of the file |
| events/law_events/tax_laws.txt | 494 | `tax.4` | `institution_police` | events: no keywords, same-name overwrite of the file |
| events/law_events/theocracy.txt | 578 | `theocracy.3` | `institution_police` | events: no keywords, same-name overwrite of the file |

- Vanilla, live loc lines (inert text, key not redefined by the mod): 14: institutions_l_english.yml:10 `institution_police`; institutions_l_english.yml:11 `institution_police_desc`; interfaces_l_english.yml:5446 `INSTITUTION_FUNDING_LEVEL_police`; interfaces_l_english.yml:5453 `NO_INSTITUTION_police`; ip3_misc_01_l_english.yml:726 `je_metternich_reason`; ip5_04_l_english.yml:547 `FOREST_OF_BAYONETS_INSTITUTIONS_TT`; ip5_04_l_english.yml:574 `FOREST_OF_BAYONETS_COUNTRY_INSTITUTIONS_TT`; modifiers_l_english.yml:344 `country_institution_police_max_investment_add`; modifiers_l_english.yml:345 `country_institution_police_max_investment_add_desc`; modifiers_l_english.yml:2728 `country_institution_size_change_speed_institution_police_mult`; modifiers_l_english.yml:2729 `country_institution_size_change_speed_institution_police_mult_desc`; modifiers_l_english.yml:2735 `country_institution_cost_institution_police_mult`; modifiers_l_english.yml:2736 `country_institution_cost_institution_police_mult_desc`; rlit_l_english.yml:497 `rlit_bar_censorship_police`.
- Vanilla, not live: 80 lines (REPLACE in mod 11, replace_paths 30, same-name overwrite 39).

## Group A2: goods (remove)

Per good: real key uses, classified. "goods key" = the bare key (`iron = {...}`, `g:iron`, `sg:`, `mg:`, `goods = iron`, ai strategy and culture obsession lists...). "goods modifier type" = `goods_input/output_<good>_add/mult`. "A3" = mine building / PM / PMG / bg tokens (listed under Group A3, only counted here). "asset path" = the name inside a texture or icon path. "loc key/icon" = a loc key named exactly after the good, `@good!` text icon, or a `[...]`/`$...$` reference. "other" = tokens that contain the word but name something else (judged per token in the second table).

### `iron`

Kinds in the mod: goods modifier type 215, resource-discovery script 35, goods key (sg:) 30, goods key 14, goods key (g:) 9, goods key (mg:) 3, asset path 1. Plus 756 lines whose token is an A3 mine key (counted under A3).

- In the mod: **307 lines in 32 files**.
- By folder: `common/ai_strategies` 6, `common/customizable_localization` 2, `common/goods` 2, `common/journal_entries` 1, `common/modifier_type_definitions` 2, `common/on_actions` 31, `common/production_methods` 26, `common/script_values` 3, `common/scripted_buttons` 1, `common/scripted_effects` 33, `common/scripted_triggers` 2, `common/ship_modifications` 156, `common/ship_types` 27, `common/treaty_articles` 4, `gfx/map/spline_network/route_graphics` 7, `localization/english/cwp/modifiers` 4.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/ai_strategies/01_admin_strategies.txt | 71 | `ai_strategy_superpower_industrial_complex` | `iron` | goods key |
| common/ai_strategies/01_admin_strategies.txt | 244 | `ai_strategy_postwar_reconstruction` | `iron` | goods key |
| common/ai_strategies/01_admin_strategies.txt | 438 | `ai_strategy_industrial_expansion` | `iron` | goods key |
| common/ai_strategies/01_admin_strategies.txt | 559 | `ai_strategy_elite_controlled_production` | `iron` | goods key |
| common/ai_strategies/01_admin_strategies.txt | 883 | `ai_strategy_resource_expansion` | `iron` | goods key |
| common/ai_strategies/01_admin_strategies.txt | 1020 | `ai_strategy_colonial_extraction` | `iron` | goods key |
| common/customizable_localization/99_fr_custom_loc.txt | 553 | `FR_goods_template` | `iron` | goods key (g:) |
| common/customizable_localization/99_fr_custom_loc.txt | 554 | `FR_goods_template` | `iron` | goods key |
| common/goods/00_goods.txt | 294 | `iron` | `iron` | goods key |
| common/goods/00_goods.txt | 295 | `iron` | `iron` | asset path |
| common/journal_entries/06_economic_regeneration.txt | 356 | `je_spa_economic_regeneration_mining` | `iron` | goods key (g:) |
| common/modifier_type_definitions/cwp_goods_modifier_types.txt | 705 | `REPLACE_OR_CREATE:goods_input_iron_add` | `goods_input_iron_add` | goods modifier type |
| common/modifier_type_definitions/cwp_goods_modifier_types.txt | 713 | `REPLACE_OR_CREATE:goods_output_iron_add` | `goods_output_iron_add` | goods modifier type |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 781 | `on_yearly_pulse_resource_discovery` | `iron_resource_discovery_add_levels` | resource-discovery script |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 831, 835, 839, 843, 847, 851, 855, 859, 863, 867, 871, 875, ... (30 groups) | `on_yearly_pulse_resource_discovery` | `iron` | goods key (sg:) |
| common/production_methods/01_industry.txt | 1596, 1622, 1650, 2717, 3016, 3042, 4516, 4541, 4568, 4596, 4623, 5106 | 12 entries: `pm_pre_war_chemicals` ... `pm_basic_tools` | `goods_input_iron_add` | goods modifier type |
| common/production_methods/02_agro.txt | 924 | `pm_barbed_wire_fences` | `goods_input_iron_add` | goods modifier type |
| common/production_methods/02_agro.txt | 940 | `pm_electric_fencing` | `goods_input_iron_add` | goods modifier type |
| common/production_methods/03_mines.txt | 245, 270, 297, 326, 355, 381, 405, 431, 457 | 9 entries: `pm_manual_resource_extraction_iron` ... `pm_computer_aided_mine_planning_iron` | `goods_output_iron_add` | goods modifier type |
| common/production_methods/05_military.txt | 322 | `pm_naval_fortification_basic` | `goods_input_iron_add` | goods modifier type |
| common/production_methods/11_private_infrastructure.txt | 461 | `pm_basic_rolling_stock` | `goods_input_iron_add` | goods modifier type |
| common/production_methods/13_construction.txt | 17 | `pm_brick_wood_construction` | `goods_input_iron_add` | goods modifier type |
| common/script_values/cwp_resource_discovery_values.txt | 5 | (file level) | `iron_resource_discovery_add_level_amount` | resource-discovery script |
| common/script_values/cwp_resource_discovery_values.txt | 44 | `iron_resource_discovery_add_level_value` | `iron_resource_discovery_add_level_amount` | resource-discovery script |
| common/script_values/cwp_resource_discovery_values.txt | 41 | `iron_resource_discovery_add_level_value` | `iron_resource_discovery_add_level_value` | resource-discovery script |
| common/scripted_buttons/08_tsarpoints_buttons.txt | 1932 | `je_tp_tsar_heir_of_alexander_button_2b` | `iron` | goods key (g:) |
| common/scripted_effects/cwp_ai_effects.txt | 418, 422 | `cwp_ai_planned_economy` | `iron` | goods key |
| common/scripted_effects/cwp_resource_discovery_effects.txt | 855 | `iron_resource_discovery_add_levels` | `iron_resource_discovery_add_levels` | resource-discovery script |
| common/scripted_effects/cwp_resource_discovery_effects.txt | 857, 864, 871, 878, 885, 892, 899, 906, 913, 920, 927, 934, ... (30 groups) | `iron_resource_discovery_add_levels` | `iron_resource_discovery_add_level_value` | resource-discovery script |
| common/scripted_triggers/00_victoria_scripted_triggers.txt | 499 | `goods_is_industrial` | `iron` | goods key (g:) |
| common/scripted_triggers/zz_vanilla_scripted_triggers.txt | 294 | `REPLACE:goods_is_industrial` | `iron` | goods key (g:) |
| common/ship_modifications/cwp_auxillary_ships_ship_modifications.txt | 19, 48, 77, 107, 139, 172, 929, 958, 987, 1017, 1049, 1673, ... (17 groups) | 17 entries: `ship_mod_landing_ship_armor_tier_1` ... `ship_mod_underway_replenishment_ship_armor_tier_6` | `goods_input_iron_add` | goods modifier type |
| common/ship_modifications/cwp_aviation_ships_ship_modifications.txt | 19, 48, 77, 107, 139, 172, 1674, 1703, 1732, 1762, 1794, 2888, ... (29 groups) | 29 entries: `ship_mod_aviation_cruiser_armor_tier_1` ... `ship_mod_ultracarrier_armor_tier_7` | `goods_input_iron_add` | goods modifier type |
| common/ship_modifications/cwp_escort_ships_ship_modifications.txt | 19, 48, 77, 107, 139, 1204, 1233, 1262, 1292, 1324, 2419, 2448, ... (52 groups) | 52 entries: `ship_mod_corvette_armor_tier_1` ... `ship_mod_modern_frigate_armor_tier_6` | `goods_input_iron_add` | goods modifier type |
| common/ship_modifications/cwp_submarines_ship_modifications.txt | 20, 51, 82, 114, 147, 181, 216, 2100, 2131, 2162, 2194, 2227, ... (27 groups) | 27 entries: `ship_mod_attack_submarine_armor_tier_1` ... `ship_mod_nuclear_attack_submarine_armor_tier_7` | `goods_input_iron_add` | goods modifier type |
| common/ship_modifications/cwp_surface_combatants_ship_modifications.txt | 22, 55, 90, 788, 817, 846, 876, 908, 1973, 2002, 2031, 2061, ... (31 groups) | 31 entries: `ship_mod_arsenal_ship_armor_tier_5` ... `ship_mod_modern_cruiser_armor_tier_6` | `goods_input_iron_add` | goods modifier type |
| common/ship_types/cwp_auxiliary_ships.txt | 45 | `ship_type_landing_ship` | `goods_input_iron_add` | goods modifier type |
| common/ship_types/cwp_auxiliary_ships.txt | 175 | `ship_type_troopship` | `goods_input_iron_add` | goods modifier type |
| common/ship_types/cwp_auxiliary_ships.txt | 298 | `ship_type_underway_replenishment_ship` | `goods_input_iron_add` | goods modifier type |
| common/ship_types/cwp_aviation_ships.txt | 44 | `ship_type_aviation_cruiser` | `goods_input_iron_add` | goods modifier type |
| common/ship_types/cwp_aviation_ships.txt | 175 | `ship_type_escort_carrier` | `goods_input_iron_add` | goods modifier type |
| common/ship_types/cwp_aviation_ships.txt | 304 | `ship_type_fleet_carrier` | `goods_input_iron_add` | goods modifier type |
| common/ship_types/cwp_aviation_ships.txt | 445 | `ship_type_supercarrier` | `goods_input_iron_add` | goods modifier type |
| common/ship_types/cwp_aviation_ships.txt | 586 | `ship_type_ultracarrier` | `goods_input_iron_add` | goods modifier type |
| common/ship_types/cwp_escort_ships.txt | 44, 156, 270, 386, 508, 647, 771, 893, 1026 | 9 entries: `ship_type_corvette` ... `ship_type_modern_frigate` | `goods_input_iron_add` | goods modifier type |
| common/ship_types/cwp_submarines.txt | 46 | `ship_type_attack_submarine` | `goods_input_iron_add` | goods modifier type |
| common/ship_types/cwp_submarines.txt | 186 | `ship_type_cruise_missile_submarine` | `goods_input_iron_add` | goods modifier type |
| common/ship_types/cwp_submarines.txt | 326 | `ship_type_diesel_electric_submarine` | `goods_input_iron_add` | goods modifier type |
| common/ship_types/cwp_submarines.txt | 458 | `ship_type_nuclear_attack_submarine` | `goods_input_iron_add` | goods modifier type |
| common/ship_types/cwp_surface_combatants.txt | 48 | `ship_type_arsenal_ship` | `goods_input_iron_add` | goods modifier type |
| common/ship_types/cwp_surface_combatants.txt | 173 | `ship_type_battlecruiser` | `goods_input_iron_add` | goods modifier type |
| common/ship_types/cwp_surface_combatants.txt | 286 | `ship_type_battleship` | `goods_input_iron_add` | goods modifier type |
| common/ship_types/cwp_surface_combatants.txt | 400 | `ship_type_cruiser` | `goods_input_iron_add` | goods modifier type |
| common/ship_types/cwp_surface_combatants.txt | 516 | `ship_type_guided_missile_cruiser` | `goods_input_iron_add` | goods modifier type |
| common/ship_types/cwp_surface_combatants.txt | 655 | `ship_type_modern_cruiser` | `goods_input_iron_add` | goods modifier type |
| common/treaty_articles/13_goods_transfer.txt | 361, 523 | `goods_transfer` | `iron` | goods key (g:) |
| common/treaty_articles/zz_vanilla_treaty_article_goods_transfer.txt | 318, 463 | `REPLACE:goods_transfer` | `iron` | goods key (g:) |
| gfx/map/spline_network/route_graphics/cwp_railroad_vehicles.txt | 192, 341, 370, 399 | `mining_train` | `iron` | goods key |
| gfx/map/spline_network/route_graphics/cwp_railroad_vehicles.txt | 350, 379, 408 | `mining_train` | `iron` | goods key (mg:) |
| localization/english/cwp/modifiers/cwp_goods_io_modifiers_l_english.yml | 146 | `goods_input_iron_mult` | `goods_input_iron_mult` | goods modifier type |
| localization/english/cwp/modifiers/cwp_goods_io_modifiers_l_english.yml | 147 | `goods_input_iron_mult_desc` | `goods_input_iron_mult_desc` | goods modifier type |
| localization/english/cwp/modifiers/cwp_goods_io_modifiers_l_english.yml | 148 | `goods_output_iron_mult` | `goods_output_iron_mult` | goods modifier type |
| localization/english/cwp/modifiers/cwp_goods_io_modifiers_l_english.yml | 149 | `goods_output_iron_mult_desc` | `goods_output_iron_mult_desc` | goods modifier type |

- Vanilla, **live script lines: 3**.

| File | Line | Entry | Token | How to neutralise |
|---|---|---|---|---|
| common/named_colors/00_goods_colors.txt | 27 | `colors` | `iron` | named colour, inert; same-name overwrite if it must go |
| gui/goods_texticons.gui | 321, 327 | `texticon` | `iron` | no keywords: same-name overwrite of the file (inert unless the engine validates the key) |

- Vanilla, live loc lines (inert text, key not redefined by the mod): 9: goods_l_english.yml:16 `iron`; ip4_spain_l_english.yml:103 `spa_economic_regeneration_events.3.a`; modifiers_l_english.yml:929 `goods_iron_output_mult`; modifiers_l_english.yml:930 `goods_iron_output_mult_desc`; modifiers_l_english.yml:1777 `goods_output_iron_add`; modifiers_l_english.yml:1778 `goods_output_iron_add_desc`; modifiers_l_english.yml:1822 `goods_input_iron_add`; modifiers_l_english.yml:1823 `goods_input_iron_add_desc`; objectives_l_english.yml:128 `tt_lower_production_costs_sub_obj`.
- Vanilla, not live: 117 lines (REPLACE in mod 2, replace_paths 100, same-name overwrite 15).

- Vanilla lines with A3 tokens for this good: 621 (see A3).

Other tokens containing `iron` (not counted above; mod count / live vanilla count): `GER_iron_cross` 2/1, `african_mining_iron_01_mesh` 0/1, `arabic_mining_iron_01_mesh` 0/1, `asian_mining_iron_01_mesh` 0/1, `cargo_iron_wagon_1` 1/0, `cargo_iron_wagon_2` 1/0, `cargo_iron_wagon_3` 1/0, `ce_iron_cross` 2/5, `european_mining_iron_01_mesh` 0/1, `iron_frame_buildings` 1/0, `iron_horse_raids` 0/2, `iron_mine` 1/0, `iron_scope` 0/1, `latin_mining_iron_01_mesh` 0/1, `party_iron_guard` 0/1, `pb_iron_cross` 0/3, `pig_iron_tools` 1/0, `pm_bulk_rail_transportation_mines_for_iron_mine` 1/0, `pm_double_stack_containers_mines_for_iron_mine` 1/0, `pm_hauling_trucks_mines_for_iron_mine` 1/0, `pm_intermodal_containers_mines_for_iron_mine` 1/0, `pm_iron_frame_buildings` 0/1, `pm_pig_iron` 0/1, `prestige_good_russia_iron` 0/2, `prestige_good_swedish_bar_iron` 0/2, `rlit_status_iron_muse` 3/1, `russia_iron_prestige` 0/1, `ship_mod_full_length_iron_belt` 0/2, `ship_mod_iron_belt_armored_battery` 0/2, `ship_mod_iron_frigate_armor_high` 0/1, `ship_mod_iron_frigate_armor_light` 0/1, `ship_mod_iron_frigate_armor_medium` 0/1, `ship_mod_iron_frigate_guns_high` 0/1, `ship_mod_iron_frigate_guns_light` 0/1, `ship_mod_iron_frigate_guns_medium` 0/1, `ship_mod_iron_frigate_propulsion_high` 0/1, `ship_mod_iron_frigate_propulsion_light` 0/1, `ship_mod_iron_frigate_propulsion_medium` 0/1, `ship_mod_iron_frigate_range_high` 0/1, `ship_mod_iron_frigate_range_light` 0/1, `ship_mod_iron_frigate_range_medium` 0/1, `ship_mod_iron_reinforced_hull` 0/4, `ship_mod_laminated_iron_turret` 0/2, `ship_mod_light_iron_breastwork` 0/2, `ship_mod_light_iron_plate` 0/2, `ship_mod_partial_iron_belt` 0/2, `ship_mod_thin_iron_plating` 0/1, `ship_mod_unarmored_iron_hull` 0/1, `ship_type_iron_frigate` 0/1, `ship_type_iron_frigate_desc` 0/1, `sn_iron_duke` 0/1, `state_trait_swedish_iron_ore` 0/1, `state_trait_ural_iron` 4/2, `swedish_bar_iron_prestige` 0/1, `train_cargo_iron_01_entity` 1/0, `train_cargo_iron_02_entity` 1/0, `train_cargo_iron_03_entity` 1/0, `ybycui_iron_works_button` 1/1, `ybycui_iron_works_button_desc` 0/1, `ybycui_iron_works_modifier` 0/2

### `copper`

Kinds in the mod: goods modifier type 296, resource-discovery script 35, goods key (sg:) 30, goods key 8, goods key (mg:) 3, goods key (g:) 2, asset path 1. Plus 488 lines whose token is an A3 mine key (counted under A3).

- In the mod: **375 lines in 22 files**.
- By folder: `common/ai_strategies` 7, `common/goods` 2, `common/modifier_type_definitions` 2, `common/on_actions` 31, `common/production_methods` 37, `common/script_values` 3, `common/scripted_buttons` 1, `common/scripted_effects` 31, `common/scripted_triggers` 1, `common/ship_modifications` 240, `common/ship_types` 13, `gfx/map/spline_network/route_graphics` 3, `localization/english/cwp/modifiers` 4.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/ai_strategies/01_admin_strategies.txt | 70, 166, 334, 437, 556, 882, 1018 | 7 entries: `ai_strategy_superpower_industrial_complex` ... `ai_strategy_colonial_extraction` | `copper` | goods key |
| common/goods/00_goods.txt | 242 | `copper` | `copper` | goods key |
| common/goods/00_goods.txt | 243 | `copper` | `copper` | asset path |
| common/modifier_type_definitions/cwp_goods_modifier_types.txt | 602 | `REPLACE_OR_CREATE:goods_input_copper_add` | `goods_input_copper_add` | goods modifier type |
| common/modifier_type_definitions/cwp_goods_modifier_types.txt | 610 | `REPLACE_OR_CREATE:goods_output_copper_add` | `goods_output_copper_add` | goods modifier type |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 405 | `on_yearly_pulse_resource_discovery` | `copper_resource_discovery_add_levels` | resource-discovery script |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 455, 459, 463, 467, 471, 475, 479, 483, 487, 491, 495, 499, ... (30 groups) | `on_yearly_pulse_resource_discovery` | `copper` | goods key (sg:) |
| common/production_methods/01_industry.txt | 1104, 1131, 1158, 2188, 2213, 2239, 2266, 2293, 2352 | 9 entries: `pm_hoopes_process` ... `pm_microprocessor_boards` | `goods_input_copper_add` | goods modifier type |
| common/production_methods/03_mines.txt | 476, 501, 528, 557, 586, 612, 636, 662, 688 | 9 entries: `pm_manual_resource_extraction_copper` ... `pm_computer_aided_mine_planning_copper` | `goods_output_copper_add` | goods modifier type |
| common/production_methods/06_urban.txt | 123, 149, 175, 201, 224, 247, 270, 293, 316, 340, 363, 387, ... (19 groups) | 19 entries: `pm_coal_fired_plant` ... `pm_third_generation_broadband` | `goods_input_copper_add` | goods modifier type |
| common/script_values/cwp_resource_discovery_values.txt | 3 | (file level) | `copper_resource_discovery_add_level_amount` | resource-discovery script |
| common/script_values/cwp_resource_discovery_values.txt | 30 | `copper_resource_discovery_add_level_value` | `copper_resource_discovery_add_level_amount` | resource-discovery script |
| common/script_values/cwp_resource_discovery_values.txt | 27 | `copper_resource_discovery_add_level_value` | `copper_resource_discovery_add_level_value` | resource-discovery script |
| common/scripted_buttons/08_tsarpoints_buttons.txt | 1934 | `je_tp_tsar_heir_of_alexander_button_2b` | `copper` | goods key (g:) |
| common/scripted_effects/cwp_resource_discovery_effects.txt | 429 | `copper_resource_discovery_add_levels` | `copper_resource_discovery_add_levels` | resource-discovery script |
| common/scripted_effects/cwp_resource_discovery_effects.txt | 431, 438, 445, 452, 459, 466, 473, 480, 487, 494, 501, 508, ... (30 groups) | `copper_resource_discovery_add_levels` | `copper_resource_discovery_add_level_value` | resource-discovery script |
| common/scripted_triggers/zz_vanilla_scripted_triggers.txt | 311 | `REPLACE:goods_is_industrial` | `copper` | goods key (g:) |
| common/ship_modifications/cwp_auxillary_ships_ship_modifications.txt | 300, 332, 366, 752, 780, 808, 836, 865, 895, 1171, 1202, 1527, ... (25 groups) | 25 entries: `ship_mod_landing_ship_control_tier_4` ... `ship_mod_underway_replenishment_ship_sensors_tier_6` | `goods_input_copper_add` | goods modifier type |
| common/ship_modifications/cwp_aviation_ships_ship_modifications.txt | 480, 557, 636, 1022, 1050, 1078, 1106, 1135, 1165, 2040, 2102, 2427, ... (46 groups) | 46 entries: `ship_mod_aviation_cruiser_control_tier_4` ... `ship_mod_ultracarrier_sensors_tier_7` | `goods_input_copper_add` | goods modifier type |
| common/ship_modifications/cwp_escort_ships_ship_modifications.txt | 373, 432, 757, 785, 813, 841, 870, 1570, 1632, 1957, 1985, 2013, ... (77 groups) | 77 entries: `ship_mod_corvette_control_tier_4` ... `ship_mod_modern_frigate_sensors_tier_6` | `goods_input_copper_add` | goods modifier type |
| common/ship_modifications/cwp_submarines_ship_modifications.txt | 560, 646, 734, 822, 1278, 1306, 1334, 1362, 1391, 1421, 1452, 2616, ... (42 groups) | 42 entries: `ship_mod_attack_submarine_control_tier_4` ... `ship_mod_nuclear_attack_submarine_sensors_tier_7` | `goods_input_copper_add` | goods modifier type |
| common/ship_modifications/cwp_surface_combatants_ship_modifications.txt | 155, 219, 283, 503, 533, 564, 1142, 1201, 1526, 1554, 1582, 1610, ... (47 groups) | 47 entries: `ship_mod_arsenal_ship_control_tier_5` ... `ship_mod_modern_cruiser_sensors_tier_6` | `goods_input_copper_add` | goods modifier type |
| common/ship_modifications/cwp_utility_ship_modifications.txt | 1421 | `ship_mod_utility_towed_sonar_handling_facilities` | `goods_input_copper_add` | goods modifier type |
| common/ship_modifications/cwp_utility_ship_modifications.txt | 1538 | `ship_mod_utility_unmanned_underwater_vehicle_support_bay` | `goods_input_copper_add` | goods modifier type |
| common/ship_modifications/cwp_utility_ship_modifications.txt | 1570 | `ship_mod_utility_variable_depth_sonar_system` | `goods_input_copper_add` | goods modifier type |
| common/ship_types/cwp_escort_ships.txt | 383 | `ship_type_guided_missile_corvette` | `goods_input_copper_add` | goods modifier type |
| common/ship_types/cwp_escort_ships.txt | 505 | `ship_type_guided_missile_destroyer` | `goods_input_copper_add` | goods modifier type |
| common/ship_types/cwp_escort_ships.txt | 644 | `ship_type_guided_missile_frigate` | `goods_input_copper_add` | goods modifier type |
| common/ship_types/cwp_escort_ships.txt | 768 | `ship_type_modern_corvette` | `goods_input_copper_add` | goods modifier type |
| common/ship_types/cwp_escort_ships.txt | 890 | `ship_type_modern_destroyer` | `goods_input_copper_add` | goods modifier type |
| common/ship_types/cwp_escort_ships.txt | 1023 | `ship_type_modern_frigate` | `goods_input_copper_add` | goods modifier type |
| common/ship_types/cwp_submarines.txt | 43 | `ship_type_attack_submarine` | `goods_input_copper_add` | goods modifier type |
| common/ship_types/cwp_submarines.txt | 183 | `ship_type_cruise_missile_submarine` | `goods_input_copper_add` | goods modifier type |
| common/ship_types/cwp_submarines.txt | 323 | `ship_type_diesel_electric_submarine` | `goods_input_copper_add` | goods modifier type |
| common/ship_types/cwp_submarines.txt | 455 | `ship_type_nuclear_attack_submarine` | `goods_input_copper_add` | goods modifier type |
| common/ship_types/cwp_surface_combatants.txt | 45 | `ship_type_arsenal_ship` | `goods_input_copper_add` | goods modifier type |
| common/ship_types/cwp_surface_combatants.txt | 513 | `ship_type_guided_missile_cruiser` | `goods_input_copper_add` | goods modifier type |
| common/ship_types/cwp_surface_combatants.txt | 652 | `ship_type_modern_cruiser` | `goods_input_copper_add` | goods modifier type |
| gfx/map/spline_network/route_graphics/cwp_railroad_vehicles.txt | 353, 382, 411 | `mining_train` | `copper` | goods key (mg:) |
| localization/english/cwp/modifiers/cwp_goods_io_modifiers_l_english.yml | 116 | `goods_input_copper_mult` | `goods_input_copper_mult` | goods modifier type |
| localization/english/cwp/modifiers/cwp_goods_io_modifiers_l_english.yml | 117 | `goods_input_copper_mult_desc` | `goods_input_copper_mult_desc` | goods modifier type |
| localization/english/cwp/modifiers/cwp_goods_io_modifiers_l_english.yml | 118 | `goods_output_copper_mult` | `goods_output_copper_mult` | goods modifier type |
| localization/english/cwp/modifiers/cwp_goods_io_modifiers_l_english.yml | 119 | `goods_output_copper_mult_desc` | `goods_output_copper_mult_desc` | goods modifier type |

- Vanilla, **live script lines: 3**.

| File | Line | Entry | Token | How to neutralise |
|---|---|---|---|---|
| common/named_colors/00_goods_colors.txt | 55 | `colors` | `copper` | named colour, inert; same-name overwrite if it must go |
| gui/goods_texticons.gui | 597, 603 | `texticon` | `copper` | no keywords: same-name overwrite of the file (inert unless the engine validates the key) |

- Vanilla, live loc lines (inert text, key not redefined by the mod): 5: goods_l_english.yml:25 `copper`; modifiers_l_english.yml:1815 `goods_output_copper_add`; modifiers_l_english.yml:1816 `goods_output_copper_add_desc`; modifiers_l_english.yml:1908 `goods_input_copper_add`; modifiers_l_english.yml:1909 `goods_input_copper_add_desc`.
- Vanilla, not live: 62 lines (REPLACE in mod 2, replace_paths 54, same-name overwrite 6).

- Vanilla lines with A3 tokens for this good: 178 (see A3).

Other tokens containing `copper` (not counted above; mod count / live vanilla count): `african_mining_copper_01_mesh` 0/1, `arabic_mining_copper_01_mesh` 0/1, `asian_mining_copper_01_mesh` 0/1, `copper_mine` 1/0, `european_mining_copper_01_mesh` 0/1, `latin_mining_copper_01_mesh` 0/1, `pm_bulk_rail_transportation_mines_for_copper_mine` 1/0, `pm_copper_lines` 370/0, `pm_double_stack_containers_mines_for_copper_mine` 1/0, `pm_hauling_trucks_mines_for_copper_mine` 1/0, `pm_intermodal_containers_mines_for_copper_mine` 1/0, `state_trait_african_copper_belt` 0/2, `state_trait_american_copper_belt` 0/2, `state_trait_copper_coast` 1/2, `state_trait_copper_country` 0/2

### `lead`

Kinds in the mod: goods modifier type 36, resource-discovery script 35, goods key (sg:) 30, goods key (g:) 9, goods key 8, goods key (mg:) 3, asset path 1. Plus 422 lines whose token is an A3 mine key (counted under A3).

- In the mod: **122 lines in 18 files**.
- By folder: `common/ai_strategies` 6, `common/customizable_localization` 2, `common/goods` 2, `common/journal_entries` 1, `common/modifier_type_definitions` 2, `common/on_actions` 31, `common/production_methods` 30, `common/script_values` 3, `common/scripted_buttons` 1, `common/scripted_effects` 31, `common/scripted_triggers` 2, `common/treaty_articles` 4, `gfx/map/spline_network/route_graphics` 3, `localization/english/cwp/modifiers` 4.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/ai_strategies/01_admin_strategies.txt | 72 | `ai_strategy_superpower_industrial_complex` | `lead` | goods key |
| common/ai_strategies/01_admin_strategies.txt | 339 | `ai_strategy_high_value_export_economy` | `lead` | goods key |
| common/ai_strategies/01_admin_strategies.txt | 439 | `ai_strategy_industrial_expansion` | `lead` | goods key |
| common/ai_strategies/01_admin_strategies.txt | 560 | `ai_strategy_elite_controlled_production` | `lead` | goods key |
| common/ai_strategies/01_admin_strategies.txt | 884 | `ai_strategy_resource_expansion` | `lead` | goods key |
| common/ai_strategies/01_admin_strategies.txt | 1021 | `ai_strategy_colonial_extraction` | `lead` | goods key |
| common/customizable_localization/99_fr_custom_loc.txt | 557 | `FR_goods_template` | `lead` | goods key (g:) |
| common/customizable_localization/99_fr_custom_loc.txt | 558 | `FR_goods_template` | `lead` | goods key |
| common/goods/00_goods.txt | 302 | `lead` | `lead` | goods key |
| common/goods/00_goods.txt | 303 | `lead` | `lead` | asset path |
| common/journal_entries/06_economic_regeneration.txt | 357 | `je_spa_economic_regeneration_mining` | `lead` | goods key (g:) |
| common/modifier_type_definitions/cwp_goods_modifier_types.txt | 722 | `REPLACE_OR_CREATE:goods_input_lead_add` | `goods_input_lead_add` | goods modifier type |
| common/modifier_type_definitions/cwp_goods_modifier_types.txt | 730 | `REPLACE_OR_CREATE:goods_output_lead_add` | `goods_output_lead_add` | goods modifier type |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 969 | `on_yearly_pulse_resource_discovery` | `lead_resource_discovery_add_levels` | resource-discovery script |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 1019, 1023, 1027, 1031, 1035, 1039, 1043, 1047, 1051, 1055, 1059, 1063, ... (30 groups) | `on_yearly_pulse_resource_discovery` | `lead` | goods key (sg:) |
| common/production_methods/01_industry.txt | 1103, 1130, 1157, 2993, 3017, 3043, 3069, 3273, 3301, 3329, 3358, 4732 | 12 entries: `pm_hoopes_process` ... `pm_polyester` | `goods_input_lead_add` | goods modifier type |
| common/production_methods/03_mines.txt | 1400, 1425, 1452, 1481, 1510, 1536, 1560, 1586, 1612 | 9 entries: `pm_manual_resource_extraction_lead` ... `pm_computer_aided_mine_planning_lead` | `goods_output_lead_add` | goods modifier type |
| common/production_methods/06_urban.txt | 223, 246, 269, 292, 315, 339, 362, 386, 410 | 9 entries: `pm_utility_scale_solar` ... `pm_pumped_storage_hydroelectricity` | `goods_input_lead_add` | goods modifier type |
| common/script_values/cwp_resource_discovery_values.txt | 6 | (file level) | `lead_resource_discovery_add_level_amount` | resource-discovery script |
| common/script_values/cwp_resource_discovery_values.txt | 51 | `lead_resource_discovery_add_level_value` | `lead_resource_discovery_add_level_amount` | resource-discovery script |
| common/script_values/cwp_resource_discovery_values.txt | 48 | `lead_resource_discovery_add_level_value` | `lead_resource_discovery_add_level_value` | resource-discovery script |
| common/scripted_buttons/08_tsarpoints_buttons.txt | 1935 | `je_tp_tsar_heir_of_alexander_button_2b` | `lead` | goods key (g:) |
| common/scripted_effects/cwp_resource_discovery_effects.txt | 1068 | `lead_resource_discovery_add_levels` | `lead_resource_discovery_add_levels` | resource-discovery script |
| common/scripted_effects/cwp_resource_discovery_effects.txt | 1070, 1077, 1084, 1091, 1098, 1105, 1112, 1119, 1126, 1133, 1140, 1147, ... (30 groups) | `lead_resource_discovery_add_levels` | `lead_resource_discovery_add_level_value` | resource-discovery script |
| common/scripted_triggers/00_victoria_scripted_triggers.txt | 500 | `goods_is_industrial` | `lead` | goods key (g:) |
| common/scripted_triggers/zz_vanilla_scripted_triggers.txt | 295 | `REPLACE:goods_is_industrial` | `lead` | goods key (g:) |
| common/treaty_articles/13_goods_transfer.txt | 363, 526 | `goods_transfer` | `lead` | goods key (g:) |
| common/treaty_articles/zz_vanilla_treaty_article_goods_transfer.txt | 320, 466 | `REPLACE:goods_transfer` | `lead` | goods key (g:) |
| gfx/map/spline_network/route_graphics/cwp_railroad_vehicles.txt | 359, 388, 417 | `mining_train` | `lead` | goods key (mg:) |
| localization/english/cwp/modifiers/cwp_goods_io_modifiers_l_english.yml | 150 | `goods_input_lead_mult` | `goods_input_lead_mult` | goods modifier type |
| localization/english/cwp/modifiers/cwp_goods_io_modifiers_l_english.yml | 151 | `goods_input_lead_mult_desc` | `goods_input_lead_mult_desc` | goods modifier type |
| localization/english/cwp/modifiers/cwp_goods_io_modifiers_l_english.yml | 152 | `goods_output_lead_mult` | `goods_output_lead_mult` | goods modifier type |
| localization/english/cwp/modifiers/cwp_goods_io_modifiers_l_english.yml | 153 | `goods_output_lead_mult_desc` | `goods_output_lead_mult_desc` | goods modifier type |

- Vanilla, **live script lines: 3**.

| File | Line | Entry | Token | How to neutralise |
|---|---|---|---|---|
| common/named_colors/00_goods_colors.txt | 28 | `colors` | `lead` | named colour, inert; same-name overwrite if it must go |
| gui/goods_texticons.gui | 332, 338 | `texticon` | `lead` | no keywords: same-name overwrite of the file (inert unless the engine validates the key) |

- Vanilla, live loc lines (inert text, key not redefined by the mod): 6: goods_l_english.yml:18 `lead`; ip4_spain_l_english.yml:105 `spa_economic_regeneration_events.3.c`; modifiers_l_english.yml:1779 `goods_output_lead_add`; modifiers_l_english.yml:1780 `goods_output_lead_add_desc`; modifiers_l_english.yml:1826 `goods_input_lead_add`; modifiers_l_english.yml:1827 `goods_input_lead_add_desc`.
- Vanilla, not live: 30 lines (REPLACE in mod 2, replace_paths 16, same-name overwrite 12).

- Vanilla lines with A3 tokens for this good: 264 (see A3).

Other tokens containing `lead` (not counted above; mod count / live vanilla count): `african_mining_lead_01_mesh` 0/1, `arabic_mining_lead_01_mesh` 0/1, `asian_mining_lead_01_mesh` 0/1, `can_lead_power_bloc` 0/1, `european_mining_lead_01_mesh` 0/1, `hungary_likely_lead_to_war_tt` 2/1, `ice_coast_lead` 0/1, `je_cwp_obj_nam_lead_the_movement` 5/0, `je_cwp_obj_nam_lead_the_movement_activation_1_tt` 2/0, `je_cwp_obj_nam_lead_the_movement_reason` 1/0, `latin_mining_lead_01_mesh` 0/1, `lead_mine` 1/0, `pm_bulk_rail_transportation_mines_for_lead_mine` 1/0, `pm_double_stack_containers_mines_for_lead_mine` 1/0, `pm_hauling_trucks_mines_for_lead_mine` 1/0, `pm_intermodal_containers_mines_for_lead_mine` 1/0, `sg_cwp_obj_nam_lead_the_movement` 4/0, `snow_height_lead` 0/1, `status_in_lead_and_on_throne_fra` 0/1, `will_lead_to_expulsions_tt` 0/1

### `bauxite`

Kinds in the mod: resource-discovery script 35, goods key (sg:) 30, goods modifier type 27, goods key 8, goods key (mg:) 3, asset path 2, goods key (g:) 1, loc key/icon 1. Plus 274 lines whose token is an A3 mine key (counted under A3).

- In the mod: **107 lines in 14 files**.
- By folder: `common/ai_strategies` 5, `common/goods` 2, `common/modifier_type_definitions` 2, `common/on_actions` 31, `common/production_methods` 17, `common/script_values` 3, `common/scripted_effects` 32, `common/scripted_triggers` 1, `gfx/map/spline_network/route_graphics` 3, `gui` 2, `localization/english/cwp/interface` 1, `localization/english/cwp/modifiers` 8.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/ai_strategies/01_admin_strategies.txt | 68 | `ai_strategy_superpower_industrial_complex` | `bauxite` | goods key |
| common/ai_strategies/01_admin_strategies.txt | 435 | `ai_strategy_industrial_expansion` | `bauxite` | goods key |
| common/ai_strategies/01_admin_strategies.txt | 553 | `ai_strategy_elite_controlled_production` | `bauxite` | goods key |
| common/ai_strategies/01_admin_strategies.txt | 880 | `ai_strategy_resource_expansion` | `bauxite` | goods key |
| common/ai_strategies/01_admin_strategies.txt | 1015 | `ai_strategy_colonial_extraction` | `bauxite` | goods key |
| common/goods/00_goods.txt | 180 | `bauxite` | `bauxite` | goods key |
| common/goods/00_goods.txt | 181 | `bauxite` | `bauxite` | asset path |
| common/modifier_type_definitions/cwp_goods_modifier_types.txt | 500 | `REPLACE_OR_CREATE:goods_input_bauxite_add` | `goods_input_bauxite_add` | goods modifier type |
| common/modifier_type_definitions/cwp_goods_modifier_types.txt | 508 | `REPLACE_OR_CREATE:goods_output_bauxite_add` | `goods_output_bauxite_add` | goods modifier type |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 29 | `on_yearly_pulse_resource_discovery` | `bauxite_resource_discovery_add_levels` | resource-discovery script |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 79, 83, 87, 91, 95, 99, 103, 107, 111, 115, 119, 123, ... (30 groups) | `on_yearly_pulse_resource_discovery` | `bauxite` | goods key (sg:) |
| common/production_methods/01_industry.txt | 1076, 1101, 1128, 1155, 1182, 1196, 1210, 1224 | 8 entries: `pm_hall_heroult_process` ... `pm_electrolytic_aluminum_recycling` | `goods_input_bauxite_add` | goods modifier type |
| common/production_methods/03_mines.txt | 938, 963, 990, 1019, 1048, 1074, 1098, 1124, 1150 | 9 entries: `pm_manual_resource_extraction_bauxite` ... `pm_computer_aided_mine_planning_bauxite` | `goods_output_bauxite_add` | goods modifier type |
| common/script_values/cwp_resource_discovery_values.txt | 1 | (file level) | `bauxite_resource_discovery_add_level_amount` | resource-discovery script |
| common/script_values/cwp_resource_discovery_values.txt | 16 | `bauxite_resource_discovery_add_level_value` | `bauxite_resource_discovery_add_level_amount` | resource-discovery script |
| common/script_values/cwp_resource_discovery_values.txt | 13 | `bauxite_resource_discovery_add_level_value` | `bauxite_resource_discovery_add_level_value` | resource-discovery script |
| common/scripted_effects/cwp_ai_effects.txt | 430 | `cwp_ai_planned_economy` | `bauxite` | goods key |
| common/scripted_effects/cwp_resource_discovery_effects.txt | 3 | `bauxite_resource_discovery_add_levels` | `bauxite_resource_discovery_add_levels` | resource-discovery script |
| common/scripted_effects/cwp_resource_discovery_effects.txt | 5, 12, 19, 26, 33, 40, 47, 54, 61, 68, 75, 82, ... (30 groups) | `bauxite_resource_discovery_add_levels` | `bauxite_resource_discovery_add_level_value` | resource-discovery script |
| common/scripted_triggers/zz_vanilla_scripted_triggers.txt | 312 | `REPLACE:goods_is_industrial` | `bauxite` | goods key (g:) |
| gfx/map/spline_network/route_graphics/cwp_railroad_vehicles.txt | 356, 385, 414 | `mining_train` | `bauxite` | goods key (mg:) |
| gui/cwp_goods_texticons.gui | 15 | `texticon` | `bauxite` | goods key |
| gui/cwp_goods_texticons.gui | 21 | `texticon` | `bauxite` | asset path |
| localization/english/cwp/interface/cwp_missing_modifier_loc_l_english.yml | 6 | `bauxite` | `bauxite` | loc key/icon |
| localization/english/cwp/modifiers/cwp_goods_io_modifiers_l_english.yml | 70 | `goods_input_bauxite_add` | `goods_input_bauxite_add` | goods modifier type |
| localization/english/cwp/modifiers/cwp_goods_io_modifiers_l_english.yml | 71 | `goods_input_bauxite_add_desc` | `goods_input_bauxite_add_desc` | goods modifier type |
| localization/english/cwp/modifiers/cwp_goods_io_modifiers_l_english.yml | 72 | `goods_input_bauxite_mult` | `goods_input_bauxite_mult` | goods modifier type |
| localization/english/cwp/modifiers/cwp_goods_io_modifiers_l_english.yml | 73 | `goods_input_bauxite_mult_desc` | `goods_input_bauxite_mult_desc` | goods modifier type |
| localization/english/cwp/modifiers/cwp_goods_io_modifiers_l_english.yml | 74 | `goods_output_bauxite_add` | `goods_output_bauxite_add` | goods modifier type |
| localization/english/cwp/modifiers/cwp_goods_io_modifiers_l_english.yml | 75 | `goods_output_bauxite_add_desc` | `goods_output_bauxite_add_desc` | goods modifier type |
| localization/english/cwp/modifiers/cwp_goods_io_modifiers_l_english.yml | 76 | `goods_output_bauxite_mult` | `goods_output_bauxite_mult` | goods modifier type |
| localization/english/cwp/modifiers/cwp_goods_io_modifiers_l_english.yml | 77 | `goods_output_bauxite_mult_desc` | `goods_output_bauxite_mult_desc` | goods modifier type |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

- Vanilla lines with A3 tokens for this good: 0 (see A3).

Other tokens containing `bauxite` (not counted above; mod count / live vanilla count): `bauxite_mine` 1/0, `pm_bulk_rail_transportation_mines_for_bauxite_mine` 1/0, `pm_double_stack_containers_mines_for_bauxite_mine` 1/0, `pm_hauling_trucks_mines_for_bauxite_mine` 1/0, `pm_intermodal_containers_mines_for_bauxite_mine` 1/0

### `sulfur`

Kinds in the mod: resource-discovery script 35, goods modifier type 33, goods key (sg:) 30, goods key 13, goods key (g:) 8, goods key (mg:) 4, asset path 1. Plus 391 lines whose token is an A3 mine key (counted under A3).

- In the mod: **124 lines in 18 files**.
- By folder: `common/ai_strategies` 6, `common/customizable_localization` 2, `common/goods` 2, `common/journal_entries` 1, `common/mobilization_options` 2, `common/modifier_type_definitions` 2, `common/on_actions` 31, `common/production_methods` 26, `common/script_values` 3, `common/scripted_effects` 32, `common/scripted_triggers` 2, `common/treaty_articles` 4, `gfx/map/spline_network/route_graphics` 7, `localization/english/cwp/modifiers` 4.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/ai_strategies/01_admin_strategies.txt | 76 | `ai_strategy_superpower_industrial_complex` | `sulfur` | goods key |
| common/ai_strategies/01_admin_strategies.txt | 347 | `ai_strategy_high_value_export_economy` | `sulfur` | goods key |
| common/ai_strategies/01_admin_strategies.txt | 442 | `ai_strategy_industrial_expansion` | `sulfur` | goods key |
| common/ai_strategies/01_admin_strategies.txt | 565 | `ai_strategy_elite_controlled_production` | `sulfur` | goods key |
| common/ai_strategies/01_admin_strategies.txt | 888 | `ai_strategy_resource_expansion` | `sulfur` | goods key |
| common/ai_strategies/01_admin_strategies.txt | 1025 | `ai_strategy_colonial_extraction` | `sulfur` | goods key |
| common/customizable_localization/99_fr_custom_loc.txt | 593 | `FR_goods_template` | `sulfur` | goods key (g:) |
| common/customizable_localization/99_fr_custom_loc.txt | 594 | `FR_goods_template` | `sulfur` | goods key |
| common/goods/00_goods.txt | 375 | `sulfur` | `sulfur` | goods key |
| common/goods/00_goods.txt | 376 | `sulfur` | `sulfur` | asset path |
| common/journal_entries/06_economic_regeneration.txt | 359 | `je_spa_economic_regeneration_mining` | `sulfur` | goods key (g:) |
| common/mobilization_options/cwp_mobilization_options.txt | 601 | `mobilization_option_thermobaric_munitions` | `sulfur` | goods key (mg:) |
| common/mobilization_options/cwp_mobilization_options.txt | 631 | `mobilization_option_thermobaric_munitions` | `goods_input_sulfur_add` | goods modifier type |
| common/modifier_type_definitions/cwp_goods_modifier_types.txt | 903 | `REPLACE_OR_CREATE:goods_input_sulfur_add` | `goods_input_sulfur_add` | goods modifier type |
| common/modifier_type_definitions/cwp_goods_modifier_types.txt | 911 | `REPLACE_OR_CREATE:goods_output_sulfur_add` | `goods_output_sulfur_add` | goods modifier type |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 1873 | `on_yearly_pulse_resource_discovery` | `sulfur_resource_discovery_add_levels` | resource-discovery script |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 1923, 1927, 1931, 1935, 1939, 1943, 1947, 1951, 1955, 1959, 1963, 1967, ... (30 groups) | `on_yearly_pulse_resource_discovery` | `sulfur` | goods key (sg:) |
| common/production_methods/01_industry.txt | 1597, 1623, 1651, 1679, 1707, 2549, 2579, 2608, 3852, 3875, 3902, 3929, ... (17 groups) | 17 entries: `pm_pre_war_chemicals` ... `pm_antiviral_drugs` | `goods_input_sulfur_add` | goods modifier type |
| common/production_methods/03_mines.txt | 1630, 1655, 1682, 1711, 1740, 1766, 1790, 1816, 1842 | 9 entries: `pm_manual_resource_extraction_sulfur` ... `pm_computer_aided_mine_planning_sulfur` | `goods_output_sulfur_add` | goods modifier type |
| common/script_values/cwp_resource_discovery_values.txt | 10 | (file level) | `sulfur_resource_discovery_add_level_amount` | resource-discovery script |
| common/script_values/cwp_resource_discovery_values.txt | 86 | `sulfur_resource_discovery_add_level_value` | `sulfur_resource_discovery_add_level_amount` | resource-discovery script |
| common/script_values/cwp_resource_discovery_values.txt | 83 | `sulfur_resource_discovery_add_level_value` | `sulfur_resource_discovery_add_level_value` | resource-discovery script |
| common/scripted_effects/cwp_ai_effects.txt | 424 | `cwp_ai_planned_economy` | `sulfur` | goods key |
| common/scripted_effects/cwp_resource_discovery_effects.txt | 2133 | `sulfur_resource_discovery_add_levels` | `sulfur_resource_discovery_add_levels` | resource-discovery script |
| common/scripted_effects/cwp_resource_discovery_effects.txt | 2135, 2142, 2149, 2156, 2163, 2170, 2177, 2184, 2191, 2198, 2205, 2212, ... (30 groups) | `sulfur_resource_discovery_add_levels` | `sulfur_resource_discovery_add_level_value` | resource-discovery script |
| common/scripted_triggers/00_victoria_scripted_triggers.txt | 507 | `goods_is_industrial` | `sulfur` | goods key (g:) |
| common/scripted_triggers/zz_vanilla_scripted_triggers.txt | 306 | `REPLACE:goods_is_industrial` | `sulfur` | goods key (g:) |
| common/treaty_articles/13_goods_transfer.txt | 366, 528 | `goods_transfer` | `sulfur` | goods key (g:) |
| common/treaty_articles/zz_vanilla_treaty_article_goods_transfer.txt | 322, 468 | `REPLACE:goods_transfer` | `sulfur` | goods key (g:) |
| gfx/map/spline_network/route_graphics/cwp_railroad_vehicles.txt | 211, 514, 540, 566 | `mining_train` | `sulfur` | goods key |
| gfx/map/spline_network/route_graphics/cwp_railroad_vehicles.txt | 523, 549, 575 | `mining_train` | `sulfur` | goods key (mg:) |
| localization/english/cwp/modifiers/cwp_goods_io_modifiers_l_english.yml | 198 | `goods_input_sulfur_mult` | `goods_input_sulfur_mult` | goods modifier type |
| localization/english/cwp/modifiers/cwp_goods_io_modifiers_l_english.yml | 199 | `goods_input_sulfur_mult_desc` | `goods_input_sulfur_mult_desc` | goods modifier type |
| localization/english/cwp/modifiers/cwp_goods_io_modifiers_l_english.yml | 200 | `goods_output_sulfur_mult` | `goods_output_sulfur_mult` | goods modifier type |
| localization/english/cwp/modifiers/cwp_goods_io_modifiers_l_english.yml | 201 | `goods_output_sulfur_mult_desc` | `goods_output_sulfur_mult_desc` | goods modifier type |

- Vanilla, **live script lines: 3**.

| File | Line | Entry | Token | How to neutralise |
|---|---|---|---|---|
| common/named_colors/00_goods_colors.txt | 25 | `colors` | `sulfur` | named colour, inert; same-name overwrite if it must go |
| gui/goods_texticons.gui | 310, 316 | `texticon` | `sulfur` | no keywords: same-name overwrite of the file (inert unless the engine validates the key) |

- Vanilla, live loc lines (inert text, key not redefined by the mod): 8: goods_l_english.yml:15 `sulfur`; ip4_spain_l_english.yml:104 `spa_economic_regeneration_events.3.b`; modifiers_l_english.yml:927 `goods_sulfur_output_mult`; modifiers_l_english.yml:928 `goods_sulfur_output_mult_desc`; modifiers_l_english.yml:1785 `goods_output_sulfur_add`; modifiers_l_english.yml:1786 `goods_output_sulfur_add_desc`; modifiers_l_english.yml:1850 `goods_input_sulfur_add`; modifiers_l_english.yml:1851 `goods_input_sulfur_add_desc`.
- Vanilla, not live: 50 lines (REPLACE in mod 2, replace_paths 37, same-name overwrite 11).

- Vanilla lines with A3 tokens for this good: 251 (see A3).

Other tokens containing `sulfur` (not counted above; mod count / live vanilla count): `african_mining_sulfur_01_mesh` 0/1, `arabic_mining_sulfur_01_mesh` 0/1, `asian_mining_sulfur_01_mesh` 0/1, `cargo_sulfur_wagon_1` 1/0, `cargo_sulfur_wagon_2` 1/0, `cargo_sulfur_wagon_3` 1/0, `european_mining_sulfur_01_mesh` 0/1, `latin_mining_sulfur_01_mesh` 0/1, `pm_bulk_rail_transportation_mines_for_sulfur_mine` 1/0, `pm_double_stack_containers_mines_for_sulfur_mine` 1/0, `pm_hauling_trucks_mines_for_sulfur_mine` 1/0, `pm_intermodal_containers_mines_for_sulfur_mine` 1/0, `prestige_good_sicilian_sulfur` 0/2, `sicilian_sulfur_prestige` 0/1, `state_trait_sicilian_sulfur_mines` 1/2, `sulfur_mine` 1/0, `train_cargo_sulfur_01_entity` 1/0, `train_cargo_sulfur_02_entity` 1/0, `train_cargo_sulfur_03_entity` 1/0

### `media`

Kinds in the mod: goods modifier type 15, goods key 6, goods key (g:) 4, asset path 2, loc key/icon 1. Plus 0 lines whose token is an A3 mine key (counted under A3).

- In the mod: **28 lines in 12 files**.
- By folder: `common/ai_strategies` 1, `common/cultures` 1, `common/customizable_localization` 2, `common/goods` 2, `common/modifier_type_definitions` 3, `common/pop_needs` 2, `common/production_methods` 4, `common/scripted_buttons` 1, `common/scripted_triggers` 1, `gui` 2, `localization/english/cwp/interface` 1, `localization/english/cwp/modifiers` 8.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/ai_strategies/01_admin_strategies.txt | 354 | `ai_strategy_high_value_export_economy` | `media` | goods key |
| common/cultures/cwp_black_american_cultures.txt | 15 | `afro_american` | `media` | goods key |
| common/customizable_localization/ip3_custom_loc.txt | 549, 556 | `metternich_art_checkbox` | `media` | goods key (g:) |
| common/goods/00_goods.txt | 511 | `media` | `media` | goods key |
| common/goods/00_goods.txt | 512 | `media` | `media` | asset path |
| common/modifier_type_definitions/cwp_goods_modifier_types.txt | 1163 | `REPLACE_OR_CREATE:goods_input_media_add` | `goods_input_media_add` | goods modifier type |
| common/modifier_type_definitions/cwp_goods_modifier_types.txt | 1171 | `REPLACE_OR_CREATE:goods_output_media_add` | `goods_output_media_add` | goods modifier type |
| common/modifier_type_definitions/cwp_goods_modifier_types.txt | 1179 | `REPLACE_OR_CREATE:goods_output_media_mult` | `goods_output_media_mult` | goods modifier type |
| common/pop_needs/00_pop_needs.txt | 392, 400 | `popneed_media` | `media` | goods key |
| common/production_methods/06_urban.txt | 431 | `pm_print_and_radio` | `goods_output_media_add` | goods modifier type |
| common/production_methods/06_urban.txt | 452 | `pm_terrestrial_broadcasting` | `goods_output_media_add` | goods modifier type |
| common/production_methods/06_urban.txt | 472 | `pm_cable_television` | `goods_output_media_add` | goods modifier type |
| common/production_methods/06_urban.txt | 493 | `pm_satellite_television` | `goods_output_media_add` | goods modifier type |
| common/scripted_buttons/zz_vanilla_scripted_buttons.txt | 1359 | `REPLACE:je_tp_tsar_crown_of_perfection_button_1` | `media` | goods key (g:) |
| common/scripted_triggers/zz_vanilla_scripted_triggers.txt | 325 | `REPLACE:goods_is_industrial` | `media` | goods key (g:) |
| gui/cwp_goods_texticons.gui | 114 | `texticon` | `media` | goods key |
| gui/cwp_goods_texticons.gui | 120 | `texticon` | `media` | asset path |
| localization/english/cwp/interface/cwp_missing_modifier_loc_l_english.yml | 15 | `media` | `media` | loc key/icon |
| localization/english/cwp/modifiers/cwp_goods_io_modifiers_l_english.yml | 274 | `goods_input_media_add` | `goods_input_media_add` | goods modifier type |
| localization/english/cwp/modifiers/cwp_goods_io_modifiers_l_english.yml | 275 | `goods_input_media_add_desc` | `goods_input_media_add_desc` | goods modifier type |
| localization/english/cwp/modifiers/cwp_goods_io_modifiers_l_english.yml | 276 | `goods_input_media_mult` | `goods_input_media_mult` | goods modifier type |
| localization/english/cwp/modifiers/cwp_goods_io_modifiers_l_english.yml | 277 | `goods_input_media_mult_desc` | `goods_input_media_mult_desc` | goods modifier type |
| localization/english/cwp/modifiers/cwp_goods_io_modifiers_l_english.yml | 278 | `goods_output_media_add` | `goods_output_media_add` | goods modifier type |
| localization/english/cwp/modifiers/cwp_goods_io_modifiers_l_english.yml | 279 | `goods_output_media_add_desc` | `goods_output_media_add_desc` | goods modifier type |
| localization/english/cwp/modifiers/cwp_goods_io_modifiers_l_english.yml | 280 | `goods_output_media_mult` | `goods_output_media_mult` | goods modifier type |
| localization/english/cwp/modifiers/cwp_goods_io_modifiers_l_english.yml | 281 | `goods_output_media_mult_desc` | `goods_output_media_mult_desc` | goods modifier type |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

- Vanilla lines with A3 tokens for this good: 0 (see A3).

Other tokens containing `media` (not counted above; mod count / live vanilla count): `bg_media` 5/0, `building_media_industry` 317/0, `building_media_industry_lens_option` 1/0, `home_media_devices` 16/0, `home_media_devices_desc` 1/0, `media_industry` 1/0, `pm_home_media_devices` 3/0, `pmg_base_media_industry` 3/0

### `popneed_media`

- In the mod: **92 lines in 3 files**.
- By folder: `common/buy_packages` 90, `common/pop_needs` 1, `localization/english/cwp/interface` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/buy_packages/00_buy_packages.txt | 134, 157, 180, 203, 226, 249, 272, 295, 318, 341, 364, 387, ... (90 groups) | 90 entries: `wealth_10` ... `wealth_99` | `popneed_media` | exact |
| common/pop_needs/00_pop_needs.txt | 391 | `popneed_media` | `popneed_media` | exact |
| localization/english/cwp/interface/cwp_missing_modifier_loc_l_english.yml | 30 | `popneed_media` | `popneed_media` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

## Group A3: mine building groups, buildings, PMGs, PMs (remove)

Keys taken from the mod files: `common/building_groups/00_building_groups.txt`, `common/buildings/03_mines.txt`, `common/production_method_groups/03_mines.txt`, `common/production_methods/03_mines.txt`.

- Building groups (6): `bg_iron_mining`, `bg_copper_mining`, `bg_lead_mining`, `bg_bauxite_mining`, `bg_sulfur_mining`, `bg_gold_mining` (parent `bg_mining`, which stays for coal, uranium, rare earths).
- Buildings (6): `building_iron_mine`, `building_copper_mine`, `building_lead_mine`, `building_bauxite_mine`, `building_sulfur_mine`, `building_gold_mine`.
- PMGs (18): `pmg_base_iron_mine`, `pmg_mining_processes_iron_mine`, `pmg_mine_transportation_iron_mine`, `pmg_base_copper_mine`, `pmg_mining_processes_copper_mine`, `pmg_mine_transportation_copper_mine`, `pmg_base_lead_mine`, `pmg_mining_processes_lead_mine`, `pmg_mine_transportation_lead_mine`, `pmg_base_bauxite_mine`, `pmg_mining_processes_bauxite_mine`, `pmg_mine_transportation_bauxite_mine`, `pmg_base_sulfur_mine`, `pmg_mining_processes_sulfur_mine`, `pmg_mine_transportation_sulfur_mine`, `pmg_base_gold_mine`, `pmg_mining_processes_gold_mine`, `pmg_mine_transportation_gold_mine`.
- Good-specific PMs (54): `pm_manual_resource_extraction_iron`, `pm_mechanized_extraction_iron`, `pm_bucket_wheel_excavators_iron`, `pm_borehole_tunneling_iron`, `pm_deep_vein_mining_iron`, `pm_conventional_blasting_iron`, `pm_bulk_explosives_iron`, `pm_safe_mining_explosives_iron`, `pm_computer_aided_mine_planning_iron`, `pm_manual_resource_extraction_copper`, `pm_mechanized_extraction_copper`, `pm_bucket_wheel_excavators_copper`, `pm_borehole_tunneling_copper`, `pm_deep_vein_mining_copper`, `pm_conventional_blasting_copper`, `pm_bulk_explosives_copper`, `pm_safe_mining_explosives_copper`, `pm_computer_aided_mine_planning_copper`, `pm_manual_resource_extraction_lead`, `pm_mechanized_extraction_lead`, `pm_bucket_wheel_excavators_lead`, `pm_borehole_tunneling_lead`, `pm_deep_vein_mining_lead`, `pm_conventional_blasting_lead`, `pm_bulk_explosives_lead`, `pm_safe_mining_explosives_lead`, `pm_computer_aided_mine_planning_lead`, `pm_manual_resource_extraction_bauxite`, `pm_mechanized_extraction_bauxite`, `pm_bucket_wheel_excavators_bauxite`, `pm_borehole_tunneling_bauxite`, `pm_deep_vein_mining_bauxite`, `pm_conventional_blasting_bauxite`, `pm_bulk_explosives_bauxite`, `pm_safe_mining_explosives_bauxite`, `pm_computer_aided_mine_planning_bauxite`, `pm_manual_resource_extraction_sulfur`, `pm_mechanized_extraction_sulfur`, `pm_bucket_wheel_excavators_sulfur`, `pm_borehole_tunneling_sulfur`, `pm_deep_vein_mining_sulfur`, `pm_conventional_blasting_sulfur`, `pm_bulk_explosives_sulfur`, `pm_safe_mining_explosives_sulfur`, `pm_computer_aided_mine_planning_sulfur`, `pm_manual_resource_extraction_gold`, `pm_mechanized_extraction_gold`, `pm_bucket_wheel_excavators_gold`, `pm_borehole_tunneling_gold`, `pm_deep_vein_mining_gold`, `pm_conventional_blasting_gold`, `pm_bulk_explosives_gold`, `pm_safe_mining_explosives_gold`, `pm_computer_aided_mine_planning_gold`.
- Shared PMs used by these PMGs and also by the coal, uranium and rare-earth mine PMGs (they stay): `pm_standard_process`, `pm_manual_transportation_mines`, `pm_hauling_trucks_mines`, `pm_bulk_rail_transportation_mines`, `pm_intermodal_containers_mines`, `pm_double_stack_containers_mines`.

### Building groups

#### `bg_iron_mining`

- In the mod: **2 lines in 2 files**.
- By folder: `common/building_groups` 1, `common/buildings` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/building_groups/00_building_groups.txt | 264 | `bg_iron_mining` | `bg_iron_mining` | exact |
| common/buildings/03_mines.txt | 91 | `building_iron_mine` | `bg_iron_mining` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, live loc lines (inert text, key not redefined by the mod): 11: buildings_l_english.yml:133 `bg_iron_mining`; modifiers_l_english.yml:1560 `building_group_bg_iron_mining_tax_mult`; modifiers_l_english.yml:1561 `building_group_bg_iron_mining_tax_mult_desc`; modifiers_l_english.yml:1599 `building_group_bg_iron_mining_mortality_mult`; modifiers_l_english.yml:1600 `building_group_bg_iron_mining_mortality_mult_desc`; modifiers_l_english.yml:1638 `building_group_bg_iron_mining_standard_of_living_add`; modifiers_l_english.yml:1639 `building_group_bg_iron_mining_standard_of_living_add_desc`; modifiers_l_english.yml:1677 `building_group_bg_iron_mining_employee_mult`; modifiers_l_english.yml:1678 `building_group_bg_iron_mining_employee_mult_desc`; modifiers_l_english.yml:2142 `building_group_bg_iron_mining_throughput_add`; modifiers_l_english.yml:2143 `building_group_bg_iron_mining_throughput_add_desc`.
- Vanilla, not live: 1 lines (replace_paths 1).

#### `bg_copper_mining`

- In the mod: **3 lines in 3 files**.
- By folder: `common/building_groups` 1, `common/buildings` 1, `localization/english/cwp/buildings` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/building_groups/00_building_groups.txt | 285 | `bg_copper_mining` | `bg_copper_mining` | exact |
| common/buildings/03_mines.txt | 45 | `building_copper_mine` | `bg_copper_mining` | exact |
| localization/english/cwp/buildings/cwp_building_groups_l_english.yml | 15 | `bg_copper_mining` | `bg_copper_mining` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

#### `bg_lead_mining`

- In the mod: **2 lines in 2 files**.
- By folder: `common/building_groups` 1, `common/buildings` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/building_groups/00_building_groups.txt | 269 | `bg_lead_mining` | `bg_lead_mining` | exact |
| common/buildings/03_mines.txt | 113 | `building_lead_mine` | `bg_lead_mining` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, live loc lines (inert text, key not redefined by the mod): 11: buildings_l_english.yml:134 `bg_lead_mining`; modifiers_l_english.yml:1562 `building_group_bg_lead_mining_tax_mult`; modifiers_l_english.yml:1563 `building_group_bg_lead_mining_tax_mult_desc`; modifiers_l_english.yml:1601 `building_group_bg_lead_mining_mortality_mult`; modifiers_l_english.yml:1602 `building_group_bg_lead_mining_mortality_mult_desc`; modifiers_l_english.yml:1640 `building_group_bg_lead_mining_standard_of_living_add`; modifiers_l_english.yml:1641 `building_group_bg_lead_mining_standard_of_living_add_desc`; modifiers_l_english.yml:1679 `building_group_bg_lead_mining_employee_mult`; modifiers_l_english.yml:1680 `building_group_bg_lead_mining_employee_mult_desc`; modifiers_l_english.yml:2144 `building_group_bg_lead_mining_throughput_add`; modifiers_l_english.yml:2145 `building_group_bg_lead_mining_throughput_add_desc`.
- Vanilla, not live: 1 lines (replace_paths 1).

#### `bg_bauxite_mining`

- In the mod: **3 lines in 3 files**.
- By folder: `common/building_groups` 1, `common/buildings` 1, `localization/english/cwp/buildings` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/building_groups/00_building_groups.txt | 296 | `bg_bauxite_mining` | `bg_bauxite_mining` | exact |
| common/buildings/03_mines.txt | 2 | `building_bauxite_mine` | `bg_bauxite_mining` | exact |
| localization/english/cwp/buildings/cwp_building_groups_l_english.yml | 14 | `bg_bauxite_mining` | `bg_bauxite_mining` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

#### `bg_sulfur_mining`

- In the mod: **2 lines in 2 files**.
- By folder: `common/building_groups` 1, `common/buildings` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/building_groups/00_building_groups.txt | 274 | `bg_sulfur_mining` | `bg_sulfur_mining` | exact |
| common/buildings/03_mines.txt | 134 | `building_sulfur_mine` | `bg_sulfur_mining` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, live loc lines (inert text, key not redefined by the mod): 11: buildings_l_english.yml:135 `bg_sulfur_mining`; modifiers_l_english.yml:1564 `building_group_bg_sulfur_mining_tax_mult`; modifiers_l_english.yml:1565 `building_group_bg_sulfur_mining_tax_mult_desc`; modifiers_l_english.yml:1603 `building_group_bg_sulfur_mining_mortality_mult`; modifiers_l_english.yml:1604 `building_group_bg_sulfur_mining_mortality_mult_desc`; modifiers_l_english.yml:1642 `building_group_bg_sulfur_mining_standard_of_living_add`; modifiers_l_english.yml:1643 `building_group_bg_sulfur_mining_standard_of_living_add_desc`; modifiers_l_english.yml:1681 `building_group_bg_sulfur_mining_employee_mult`; modifiers_l_english.yml:1682 `building_group_bg_sulfur_mining_employee_mult_desc`; modifiers_l_english.yml:2146 `building_group_bg_sulfur_mining_throughput_add`; modifiers_l_english.yml:2147 `building_group_bg_sulfur_mining_throughput_add_desc`.
- Vanilla, not live: 1 lines (replace_paths 1).

#### `bg_gold_mining`

- In the mod: **2 lines in 2 files**.
- By folder: `common/building_groups` 1, `common/buildings` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/building_groups/00_building_groups.txt | 254 | `bg_gold_mining` | `bg_gold_mining` | exact |
| common/buildings/03_mines.txt | 66 | `building_gold_mine` | `bg_gold_mining` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, live loc lines (inert text, key not redefined by the mod): 11: buildings_l_english.yml:131 `bg_gold_mining`; modifiers_l_english.yml:1558 `building_group_bg_gold_mining_tax_mult`; modifiers_l_english.yml:1559 `building_group_bg_gold_mining_tax_mult_desc`; modifiers_l_english.yml:1597 `building_group_bg_gold_mining_mortality_mult`; modifiers_l_english.yml:1598 `building_group_bg_gold_mining_mortality_mult_desc`; modifiers_l_english.yml:1636 `building_group_bg_gold_mining_standard_of_living_add`; modifiers_l_english.yml:1637 `building_group_bg_gold_mining_standard_of_living_add_desc`; modifiers_l_english.yml:1673 `building_group_bg_gold_mining_employee_mult`; modifiers_l_english.yml:1674 `building_group_bg_gold_mining_employee_mult_desc`; modifiers_l_english.yml:2138 `building_group_bg_gold_mining_throughput_add`; modifiers_l_english.yml:2139 `building_group_bg_gold_mining_throughput_add_desc`.
- Vanilla, not live: 1 lines (replace_paths 1).

### Buildings

#### `building_iron_mine`

- In the mod: **557 lines in 50 files**.
- By folder: `common/building_groups` 1, `common/buildings` 1, `common/history/buildings` 155, `common/modifier_type_definitions` 1, `common/on_actions` 7, `common/script_values` 1, `common/scripted_effects` 32, `common/scripted_triggers` 5, `events` 4, `gfx/map/city_data/city_types` 7, `gfx/map/spline_network/route_graphics` 1, `map_data/state_regions` 342.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/building_groups/00_building_groups.txt | 266 | `bg_iron_mining` | `building_iron_mine` | exact |
| common/buildings/03_mines.txt | 90 | `building_iron_mine` | `building_iron_mine` | exact |
| common/modifier_type_definitions/cwp_building_modifier_types.txt | 600 | `REPLACE_OR_CREATE:building_iron_mine_throughput_add` | `building_iron_mine_throughput_add` | derived |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 772, 774, 787, 796, 805, 814, 823 | `on_yearly_pulse_resource_discovery` | `building_iron_mine` | exact |
| common/script_values/cwp_resource_discovery_values.txt | 43 | `iron_resource_discovery_add_level_value` | `building_iron_mine` | exact |
| common/scripted_effects/cwp_ai_effects.txt | 141 | `cwp_ai_empty_building_cleanup` | `building_iron_mine` | exact |
| common/scripted_effects/cwp_ai_effects.txt | 422 | `cwp_ai_planned_economy` | `building_iron_mine` | exact |
| common/scripted_effects/cwp_resource_discovery_effects.txt | 859, 866, 873, 880, 887, 894, 901, 908, 915, 922, 929, 936, ... (30 groups) | `iron_resource_discovery_add_levels` | `building_iron_mine` | exact |
| common/scripted_triggers/00_scripted_triggers.txt | 794 | `is_production_building` | `building_iron_mine` | exact |
| common/scripted_triggers/00_scripted_triggers.txt | 931 | `is_raw_industries_building` | `building_iron_mine` | exact |
| common/scripted_triggers/00_scripted_triggers.txt | 957 | `is_economic_objective_building` | `building_iron_mine` | exact |
| common/scripted_triggers/cwp_gfx_route_graphics_triggers.txt | 89 | `cwp_gfx_mining_train_condition_trigger` | `building_iron_mine` | exact |
| common/scripted_triggers/zz_vanilla_scripted_triggers.txt | 615 | `REPLACE:is_raw_industries_building` | `building_iron_mine` | exact |
| events/decree_events_02.txt | 516, 551 | `decree_events.104` | `building_iron_mine` | exact |
| events/decree_events_02.txt | 624, 661 | `decree_events.105` | `building_iron_mine` | exact |
| gfx/map/city_data/city_types/african_mine.txt | 45 | `african_mine` | `building_iron_mine` | exact |
| gfx/map/city_data/city_types/american_mining_oilrig.txt | 48 | `american_oilrig_mine` | `building_iron_mine` | exact |
| gfx/map/city_data/city_types/arabic_mine.txt | 45 | `arabic_mine` | `building_iron_mine` | exact |
| gfx/map/city_data/city_types/asian_mine.txt | 45 | `asian_mine` | `building_iron_mine` | exact |
| gfx/map/city_data/city_types/default_mine.txt | 47 | `default_mine` | `building_iron_mine` | exact |
| gfx/map/city_data/city_types/latin_mine.txt | 45 | `latin_mine` | `building_iron_mine` | exact |
| gfx/map/city_data/city_types/southasian_mine.txt | 45 | `southasian_mine` | `building_iron_mine` | exact |
| gfx/map/spline_network/route_graphics/cwp_railroad_vehicles.txt | 196 | `mining_train` | `building_iron_mine` | exact |

- `common/history/buildings/` (per-file line counts, 155 lines in 15 files): 00_west_europe.txt 30, 01_south_europe.txt 14, 02_east_europe.txt 5, 03_north_africa.txt 6, 04_subsaharan_africa.txt 13, 05_north_america.txt 17, 06_central_america.txt 3, 07_south_america.txt 15, 08_middle_east.txt 7, 10_india.txt 6, 11_east_asia.txt 13, 12_indonesia.txt 5, 13_australasia.txt 6, 14_siberia.txt 5, 15_russia.txt 10.
- `map_data/state_regions/` (per-file line counts, 342 lines in 16 files): 00_west_europe.txt 49, 01_south_europe.txt 33, 02_east_europe.txt 14, 03_north_africa.txt 9, 04_subsaharan_africa.txt 16, 05_north_america.txt 39, 06_central_america.txt 4, 07_south_america.txt 23, 08_middle_east.txt 19, 09_central_asia.txt 14, 10_india.txt 25, 11_east_asia.txt 29, 12_indonesia.txt 9, 13_australasia.txt 6, 14_siberia.txt 10, 15_russia.txt 43.

- Vanilla, **live script lines: 22**.

| File | Line | Entry | Token | How to neutralise |
|---|---|---|---|---|
| common/scripted_triggers/00_gfx_route_graphics_triggers.txt | 127 | `gfx_mining_train_trigger` | `building_iron_mine` | REPLACE in zz_vanilla_scripted_triggers.txt |
| common/state_traits/01_scandinavia_traits.txt | 13 | `state_trait_bergslagen` | `building_iron_mine_throughput_add` | REPLACE in zz_vanilla_state_traits.txt |
| common/state_traits/01_scandinavia_traits.txt | 22 | `state_trait_malmberget` | `building_iron_mine_throughput_add` | REPLACE in zz_vanilla_state_traits.txt |
| common/state_traits/01_scandinavia_traits.txt | 93 | `state_trait_kongsberg_silver_mine` | `building_iron_mine_throughput_add` | REPLACE in zz_vanilla_state_traits.txt |
| common/state_traits/03_north_america_traits.txt | 247 | `state_trait_sierra_maestra` | `building_iron_mine_throughput_add` | REPLACE in zz_vanilla_state_traits.txt |
| common/state_traits/04_south_america_traits.txt | 5 | `state_trait_serra_dos_carajas` | `building_iron_mine_throughput_add` | REPLACE in zz_vanilla_state_traits.txt |
| common/state_traits/04_south_america_traits.txt | 39 | `state_trait_el_mutun` | `building_iron_mine_throughput_add` | REPLACE in zz_vanilla_state_traits.txt |
| common/state_traits/05_western_europe_traits.txt | 123 | `state_trait_somorrostro_valley` | `building_iron_mine_throughput_add` | REPLACE in zz_vanilla_state_traits.txt |
| common/state_traits/05_western_europe_traits.txt | 138 | `state_trait_black_country` | `building_iron_mine_throughput_add` | REPLACE in zz_vanilla_state_traits.txt |
| common/state_traits/05_western_europe_traits.txt | 274 | `state_trait_somorrostro_valley_upgraded` | `building_iron_mine_throughput_add` | REPLACE in zz_vanilla_state_traits.txt |
| common/state_traits/06_eastern_europe_traits.txt | 30 | `state_trait_ural_iron` | `building_iron_mine_throughput_add` | REPLACE in zz_vanilla_state_traits.txt |
| common/state_traits/07_africa_traits.txt | 87 | `state_trait_mokta_el_hadid` | `building_iron_mine_throughput_add` | REPLACE in zz_vanilla_state_traits.txt |
| common/static_modifiers/02_event_modifiers.txt | 1516 | `atmospheric_engine_mining` | `building_iron_mine_throughput_add` | no zz_vanilla file; mod already REPLACEs entries of this folder in cwp_culture_cultural_acceptance_modifiers.txt, cwp_culture_fervor_target_modifiers.txt (+1 more) |
| common/static_modifiers/02_event_modifiers.txt | 1538 | `mining_production_modifier` | `building_iron_mine_throughput_add` | no zz_vanilla file; mod already REPLACEs entries of this folder in cwp_culture_cultural_acceptance_modifiers.txt, cwp_culture_fervor_target_modifiers.txt (+1 more) |
| common/static_modifiers/agitators_2_modifiers.txt | 122 | `algerian_industry_focus` | `building_iron_mine_throughput_add` | no zz_vanilla file; mod already REPLACEs entries of this folder in cwp_culture_cultural_acceptance_modifiers.txt, cwp_culture_fervor_target_modifiers.txt (+1 more) |
| common/static_modifiers/brazil_2_modifiers.txt | 284 | `ybycui_iron_works_modifier` | `building_iron_mine_throughput_add` | no zz_vanilla file; mod already REPLACEs entries of this folder in cwp_culture_cultural_acceptance_modifiers.txt, cwp_culture_fervor_target_modifiers.txt (+1 more) |
| common/static_modifiers/brazil_2_modifiers.txt | 291 | `ybycui_prisoner_workforce_modifier` | `building_iron_mine_throughput_add` | no zz_vanilla file; mod already REPLACEs entries of this folder in cwp_culture_cultural_acceptance_modifiers.txt, cwp_culture_fervor_target_modifiers.txt (+1 more) |
| common/static_modifiers/content_1_modifiers.txt | 939 | `siberia_mining` | `building_iron_mine_throughput_add` | no zz_vanilla file; mod already REPLACEs entries of this folder in cwp_culture_cultural_acceptance_modifiers.txt, cwp_culture_fervor_target_modifiers.txt (+1 more) |
| common/terrain/01_terrain.txt | 1013, 1015 | `mining` | `building_iron_mine` | no zz_vanilla file for this folder: REPLACE in a new zz_vanilla_ file (if the folder takes keywords) or same-name overwrite |
| events/law_events/law_events.txt | 159, 171 | `law_events.5` | `building_iron_mine` | events: no keywords, same-name overwrite of the file |

- Vanilla, live loc lines (inert text, key not redefined by the mod): 21: buildings_l_english.yml:64 `building_iron_mine`; buildings_l_english.yml:65 `building_iron_mine_lens_option`; modifiers_l_english.yml:2053 `building_iron_mine_throughput_add`; modifiers_l_english.yml:2054 `building_iron_mine_throughput_add_desc`; objectives_l_english.yml:77 `je_objective_expand_goods_production_activation_tt`; production_methods_l_english.yml:386 `pmg_mining_equipment_building_iron_mine`; production_methods_l_english.yml:395 `pm_picks_and_shovels_building_iron_mine`; production_methods_l_english.yml:402 `pm_atmospheric_engine_pump_building_iron_mine`; production_methods_l_english.yml:414 `pmg_explosives_building_iron_mine`; production_methods_l_english.yml:423 `pm_nitroglycerin_building_iron_mine`; production_methods_l_english.yml:430 `pm_dynamite_building_iron_mine`; production_methods_l_english.yml:440 `pm_condensing_engine_pump_building_iron_mine`; production_methods_l_english.yml:447 `pm_diesel_pump_building_iron_mine`; production_methods_l_english.yml:590 `pmg_steam_automation_building_iron_mine`; production_methods_l_english.yml:598 `pmg_train_automation_building_iron_mine`; production_methods_l_english.yml:789 `pmg_ownership_capital_building_iron_mine`; production_methods_l_english.yml:840 `pm_merchant_guilds_building_iron_mine`; production_methods_l_english.yml:849 `pm_privately_owned_building_iron_mine`; production_methods_l_english.yml:904 `pm_publicly_traded_building_iron_mine`; production_methods_l_english.yml:937 `pm_government_run_building_iron_mine`; production_methods_l_english.yml:966 `pm_worker_cooperative_building_iron_mine`.
- Vanilla, not live: 567 lines (REPLACE in mod 2, replace_paths 533, same-name overwrite 32).

#### `building_copper_mine`

- In the mod: **336 lines in 49 files**.
- By folder: `common/building_groups` 1, `common/buildings` 1, `common/history/buildings` 106, `common/on_actions` 7, `common/script_values` 1, `common/scripted_effects` 31, `common/scripted_triggers` 2, `gfx/map/city_data/city_types` 6, `gfx/map/spline_network/route_graphics` 1, `localization/english/cwp/buildings` 1, `localization/english/replace/buildings` 2, `map_data/state_regions` 177.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/building_groups/00_building_groups.txt | 287 | `bg_copper_mining` | `building_copper_mine` | exact |
| common/buildings/03_mines.txt | 44 | `building_copper_mine` | `building_copper_mine` | exact |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 396, 398, 411, 420, 429, 438, 447 | `on_yearly_pulse_resource_discovery` | `building_copper_mine` | exact |
| common/script_values/cwp_resource_discovery_values.txt | 29 | `copper_resource_discovery_add_level_value` | `building_copper_mine` | exact |
| common/scripted_effects/cwp_ai_effects.txt | 139 | `cwp_ai_empty_building_cleanup` | `building_copper_mine` | exact |
| common/scripted_effects/cwp_resource_discovery_effects.txt | 433, 440, 447, 454, 461, 468, 475, 482, 489, 496, 503, 510, ... (30 groups) | `copper_resource_discovery_add_levels` | `building_copper_mine` | exact |
| common/scripted_triggers/cwp_gfx_route_graphics_triggers.txt | 87 | `cwp_gfx_mining_train_condition_trigger` | `building_copper_mine` | exact |
| common/scripted_triggers/zz_vanilla_scripted_triggers.txt | 613 | `REPLACE:is_raw_industries_building` | `building_copper_mine` | exact |
| gfx/map/city_data/city_types/african_mine.txt | 43 | `african_mine` | `building_copper_mine` | exact |
| gfx/map/city_data/city_types/arabic_mine.txt | 43 | `arabic_mine` | `building_copper_mine` | exact |
| gfx/map/city_data/city_types/asian_mine.txt | 43 | `asian_mine` | `building_copper_mine` | exact |
| gfx/map/city_data/city_types/default_mine.txt | 45 | `default_mine` | `building_copper_mine` | exact |
| gfx/map/city_data/city_types/latin_mine.txt | 43 | `latin_mine` | `building_copper_mine` | exact |
| gfx/map/city_data/city_types/southasian_mine.txt | 43 | `southasian_mine` | `building_copper_mine` | exact |
| gfx/map/spline_network/route_graphics/cwp_railroad_vehicles.txt | 197 | `mining_train` | `building_copper_mine` | exact |
| localization/english/cwp/buildings/cwp_buildings_mines_l_english.yml | 11 | `building_copper_mine_discovered_resource` | `building_copper_mine_discovered_resource` | derived |
| localization/english/replace/buildings/cwp_buildings_mines_l_english.yml | 2 | `building_copper_mine` | `building_copper_mine` | exact |
| localization/english/replace/buildings/cwp_buildings_mines_l_english.yml | 3 | `building_copper_mine_lens_option` | `building_copper_mine_lens_option` | derived |

- `common/history/buildings/` (per-file line counts, 106 lines in 16 files): 00_west_europe.txt 8, 01_south_europe.txt 6, 02_east_europe.txt 4, 03_north_africa.txt 5, 04_subsaharan_africa.txt 9, 05_north_america.txt 14, 06_central_america.txt 1, 07_south_america.txt 13, 08_middle_east.txt 7, 09_central_asia.txt 2, 10_india.txt 4, 11_east_asia.txt 8, 12_indonesia.txt 8, 13_australasia.txt 2, 14_siberia.txt 5, 15_russia.txt 10.
- `map_data/state_regions/` (per-file line counts, 177 lines in 16 files): 00_west_europe.txt 9, 01_south_europe.txt 12, 02_east_europe.txt 8, 03_north_africa.txt 6, 04_subsaharan_africa.txt 11, 05_north_america.txt 18, 06_central_america.txt 2, 07_south_america.txt 15, 08_middle_east.txt 17, 09_central_asia.txt 11, 10_india.txt 8, 11_east_asia.txt 17, 12_indonesia.txt 11, 13_australasia.txt 4, 14_siberia.txt 10, 15_russia.txt 18.

- Vanilla, **live script lines: 6**.

| File | Line | Entry | Token | How to neutralise |
|---|---|---|---|---|
| common/modifier_type_definitions/01_building_modifier_types.txt | 2084 | `building_copper_mine_throughput_add` | `building_copper_mine_throughput_add` | no zz_vanilla file; mod already REPLACEs entries of this folder in cwp_building_modifier_types.txt, cwp_country_culture_cultural_acceptance_modifier_types.txt (+8 more) |
| common/state_traits/03_north_america_traits.txt | 323 | `state_trait_copper_country` | `building_copper_mine_throughput_add` | REPLACE in zz_vanilla_state_traits.txt |
| common/state_traits/03_north_america_traits.txt | 331 | `state_trait_american_copper_belt` | `building_copper_mine_throughput_add` | REPLACE in zz_vanilla_state_traits.txt |
| common/state_traits/04_south_america_traits.txt | 242 | `state_trait_domeyko_fault` | `building_copper_mine_throughput_add` | REPLACE in zz_vanilla_state_traits.txt |
| common/state_traits/07_africa_traits.txt | 148 | `state_trait_african_copper_belt` | `building_copper_mine_throughput_add` | REPLACE in zz_vanilla_state_traits.txt |
| common/state_traits/12_oceania_traits.txt | 70 | `state_trait_copper_coast` | `building_copper_mine_throughput_add` | REPLACE in zz_vanilla_state_traits.txt |

- Vanilla, live loc lines (inert text, key not redefined by the mod): 12: modifiers_l_english.yml:2057 `building_copper_mine_throughput_add`; modifiers_l_english.yml:2058 `building_copper_mine_throughput_add_desc`; production_methods_l_english.yml:390 `pmg_mining_equipment_building_copper_mine`; production_methods_l_english.yml:399 `pm_picks_and_shovels_building_copper_mine`; production_methods_l_english.yml:406 `pm_atmospheric_engine_pump_building_copper_mine`; production_methods_l_english.yml:418 `pmg_explosives_building_copper_mine`; production_methods_l_english.yml:427 `pm_nitroglycerin_building_copper_mine`; production_methods_l_english.yml:434 `pm_dynamite_building_copper_mine`; production_methods_l_english.yml:444 `pm_condensing_engine_pump_building_copper_mine`; production_methods_l_english.yml:451 `pm_diesel_pump_building_copper_mine`; production_methods_l_english.yml:594 `pmg_steam_automation_building_copper_mine`; production_methods_l_english.yml:602 `pmg_train_automation_building_copper_mine`.
- Vanilla, not live: 160 lines (loc key redefined by mod 2, replace_paths 142, same-name overwrite 16).

#### `building_lead_mine`

- In the mod: **300 lines in 49 files**.
- By folder: `common/building_groups` 1, `common/buildings` 1, `common/history/buildings` 77, `common/modifier_type_definitions` 1, `common/on_actions` 7, `common/script_values` 1, `common/scripted_effects` 31, `common/scripted_triggers` 4, `events` 4, `gfx/map/city_data/city_types` 7, `gfx/map/spline_network/route_graphics` 1, `map_data/state_regions` 165.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/building_groups/00_building_groups.txt | 271 | `bg_lead_mining` | `building_lead_mine` | exact |
| common/buildings/03_mines.txt | 112 | `building_lead_mine` | `building_lead_mine` | exact |
| common/modifier_type_definitions/cwp_building_modifier_types.txt | 655 | `REPLACE_OR_CREATE:building_lead_mine_throughput_add` | `building_lead_mine_throughput_add` | derived |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 960, 962, 975, 984, 993, 1002, 1011 | `on_yearly_pulse_resource_discovery` | `building_lead_mine` | exact |
| common/script_values/cwp_resource_discovery_values.txt | 50 | `lead_resource_discovery_add_level_value` | `building_lead_mine` | exact |
| common/scripted_effects/cwp_ai_effects.txt | 142 | `cwp_ai_empty_building_cleanup` | `building_lead_mine` | exact |
| common/scripted_effects/cwp_resource_discovery_effects.txt | 1072, 1079, 1086, 1093, 1100, 1107, 1114, 1121, 1128, 1135, 1142, 1149, ... (30 groups) | `lead_resource_discovery_add_levels` | `building_lead_mine` | exact |
| common/scripted_triggers/00_scripted_triggers.txt | 795 | `is_production_building` | `building_lead_mine` | exact |
| common/scripted_triggers/00_scripted_triggers.txt | 932 | `is_raw_industries_building` | `building_lead_mine` | exact |
| common/scripted_triggers/cwp_gfx_route_graphics_triggers.txt | 90 | `cwp_gfx_mining_train_condition_trigger` | `building_lead_mine` | exact |
| common/scripted_triggers/zz_vanilla_scripted_triggers.txt | 616 | `REPLACE:is_raw_industries_building` | `building_lead_mine` | exact |
| events/decree_events_02.txt | 517, 552 | `decree_events.104` | `building_lead_mine` | exact |
| events/decree_events_02.txt | 625, 662 | `decree_events.105` | `building_lead_mine` | exact |
| gfx/map/city_data/city_types/african_mine.txt | 46 | `african_mine` | `building_lead_mine` | exact |
| gfx/map/city_data/city_types/american_mining_oilrig.txt | 51 | `american_oilrig_mine` | `building_lead_mine` | exact |
| gfx/map/city_data/city_types/arabic_mine.txt | 46 | `arabic_mine` | `building_lead_mine` | exact |
| gfx/map/city_data/city_types/asian_mine.txt | 46 | `asian_mine` | `building_lead_mine` | exact |
| gfx/map/city_data/city_types/default_mine.txt | 48 | `default_mine` | `building_lead_mine` | exact |
| gfx/map/city_data/city_types/latin_mine.txt | 46 | `latin_mine` | `building_lead_mine` | exact |
| gfx/map/city_data/city_types/southasian_mine.txt | 46 | `southasian_mine` | `building_lead_mine` | exact |
| gfx/map/spline_network/route_graphics/cwp_railroad_vehicles.txt | 199 | `mining_train` | `building_lead_mine` | exact |

- `common/history/buildings/` (per-file line counts, 77 lines in 14 files): 00_west_europe.txt 15, 01_south_europe.txt 8, 02_east_europe.txt 2, 03_north_africa.txt 4, 04_subsaharan_africa.txt 3, 05_north_america.txt 11, 07_south_america.txt 6, 08_middle_east.txt 8, 09_central_asia.txt 4, 10_india.txt 2, 11_east_asia.txt 7, 12_indonesia.txt 3, 13_australasia.txt 3, 14_siberia.txt 1.
- `map_data/state_regions/` (per-file line counts, 165 lines in 16 files): 00_west_europe.txt 26, 01_south_europe.txt 17, 02_east_europe.txt 8, 03_north_africa.txt 7, 04_subsaharan_africa.txt 4, 05_north_america.txt 18, 06_central_america.txt 1, 07_south_america.txt 9, 08_middle_east.txt 10, 09_central_asia.txt 10, 10_india.txt 7, 11_east_asia.txt 23, 12_indonesia.txt 4, 13_australasia.txt 4, 14_siberia.txt 5, 15_russia.txt 12.

- Vanilla, **live script lines: 10**.

| File | Line | Entry | Token | How to neutralise |
|---|---|---|---|---|
| common/state_traits/01_scandinavia_traits.txt | 14 | `state_trait_bergslagen` | `building_lead_mine_throughput_add` | REPLACE in zz_vanilla_state_traits.txt |
| common/state_traits/05_western_europe_traits.txt | 211 | `state_trait_sierra_minera_de_cartagena` | `building_lead_mine_throughput_add` | REPLACE in zz_vanilla_state_traits.txt |
| common/state_traits/05_western_europe_traits.txt | 290 | `state_trait_sierra_minera_de_cartagena_upgraded` | `building_lead_mine_throughput_add` | REPLACE in zz_vanilla_state_traits.txt |
| common/state_traits/12_oceania_traits.txt | 5 | `state_trait_new_caledonian_nickel` | `building_lead_mine_throughput_add` | REPLACE in zz_vanilla_state_traits.txt |
| common/static_modifiers/02_event_modifiers.txt | 1517 | `atmospheric_engine_mining` | `building_lead_mine_throughput_add` | no zz_vanilla file; mod already REPLACEs entries of this folder in cwp_culture_cultural_acceptance_modifiers.txt, cwp_culture_fervor_target_modifiers.txt (+1 more) |
| common/static_modifiers/02_event_modifiers.txt | 1540 | `mining_production_modifier` | `building_lead_mine_throughput_add` | no zz_vanilla file; mod already REPLACEs entries of this folder in cwp_culture_cultural_acceptance_modifiers.txt, cwp_culture_fervor_target_modifiers.txt (+1 more) |
| common/terrain/01_terrain.txt | 1019, 1021 | `mining` | `building_lead_mine` | no zz_vanilla file for this folder: REPLACE in a new zz_vanilla_ file (if the folder takes keywords) or same-name overwrite |
| events/law_events/law_events.txt | 160, 172 | `law_events.5` | `building_lead_mine` | events: no keywords, same-name overwrite of the file |

- Vanilla, live loc lines (inert text, key not redefined by the mod): 21: buildings_l_english.yml:70 `building_lead_mine`; buildings_l_english.yml:71 `building_lead_mine_lens_option`; modifiers_l_english.yml:2059 `building_lead_mine_throughput_add`; modifiers_l_english.yml:2060 `building_lead_mine_throughput_add_desc`; production_methods_l_english.yml:387 `pmg_mining_equipment_building_lead_mine`; production_methods_l_english.yml:396 `pm_picks_and_shovels_building_lead_mine`; production_methods_l_english.yml:403 `pm_atmospheric_engine_pump_building_lead_mine`; production_methods_l_english.yml:415 `pmg_explosives_building_lead_mine`; production_methods_l_english.yml:424 `pm_nitroglycerin_building_lead_mine`; production_methods_l_english.yml:431 `pm_dynamite_building_lead_mine`; production_methods_l_english.yml:441 `pm_condensing_engine_pump_building_lead_mine`; production_methods_l_english.yml:448 `pm_diesel_pump_building_lead_mine`; production_methods_l_english.yml:591 `pmg_steam_automation_building_lead_mine`; production_methods_l_english.yml:599 `pmg_train_automation_building_lead_mine`; production_methods_l_english.yml:625 `pm_rail_transport_building_lead_mine`; production_methods_l_english.yml:790 `pmg_ownership_capital_building_lead_mine`; production_methods_l_english.yml:841 `pm_merchant_guilds_building_lead_mine`; production_methods_l_english.yml:850 `pm_privately_owned_building_lead_mine`; production_methods_l_english.yml:905 `pm_publicly_traded_building_lead_mine`; production_methods_l_english.yml:938 `pm_government_run_building_lead_mine`; production_methods_l_english.yml:967 `pm_worker_cooperative_building_lead_mine`.
- Vanilla, not live: 222 lines (REPLACE in mod 1, replace_paths 190, same-name overwrite 31).

#### `building_bauxite_mine`

- In the mod: **186 lines in 44 files**.
- By folder: `common/building_groups` 1, `common/buildings` 1, `common/history/buildings` 42, `common/modifier_type_definitions` 1, `common/on_actions` 7, `common/script_values` 1, `common/scripted_effects` 31, `common/scripted_triggers` 2, `gfx/map/city_data/city_types` 6, `gfx/map/spline_network/route_graphics` 1, `localization/english/cwp/buildings` 3, `map_data/state_regions` 90.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/building_groups/00_building_groups.txt | 298 | `bg_bauxite_mining` | `building_bauxite_mine` | exact |
| common/buildings/03_mines.txt | 1 | `building_bauxite_mine` | `building_bauxite_mine` | exact |
| common/modifier_type_definitions/cwp_building_modifier_types.txt | 133 | `REPLACE_OR_CREATE:building_bauxite_mine_throughput_add` | `building_bauxite_mine_throughput_add` | derived |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 20, 22, 35, 44, 53, 62, 71 | `on_yearly_pulse_resource_discovery` | `building_bauxite_mine` | exact |
| common/script_values/cwp_resource_discovery_values.txt | 15 | `bauxite_resource_discovery_add_level_value` | `building_bauxite_mine` | exact |
| common/scripted_effects/cwp_ai_effects.txt | 137 | `cwp_ai_empty_building_cleanup` | `building_bauxite_mine` | exact |
| common/scripted_effects/cwp_resource_discovery_effects.txt | 7, 14, 21, 28, 35, 42, 49, 56, 63, 70, 77, 84, ... (30 groups) | `bauxite_resource_discovery_add_levels` | `building_bauxite_mine` | exact |
| common/scripted_triggers/cwp_gfx_route_graphics_triggers.txt | 85 | `cwp_gfx_mining_train_condition_trigger` | `building_bauxite_mine` | exact |
| common/scripted_triggers/zz_vanilla_scripted_triggers.txt | 611 | `REPLACE:is_raw_industries_building` | `building_bauxite_mine` | exact |
| gfx/map/city_data/city_types/african_mine.txt | 41 | `african_mine` | `building_bauxite_mine` | exact |
| gfx/map/city_data/city_types/arabic_mine.txt | 41 | `arabic_mine` | `building_bauxite_mine` | exact |
| gfx/map/city_data/city_types/asian_mine.txt | 41 | `asian_mine` | `building_bauxite_mine` | exact |
| gfx/map/city_data/city_types/default_mine.txt | 43 | `default_mine` | `building_bauxite_mine` | exact |
| gfx/map/city_data/city_types/latin_mine.txt | 41 | `latin_mine` | `building_bauxite_mine` | exact |
| gfx/map/city_data/city_types/southasian_mine.txt | 41 | `southasian_mine` | `building_bauxite_mine` | exact |
| gfx/map/spline_network/route_graphics/cwp_railroad_vehicles.txt | 198 | `mining_train` | `building_bauxite_mine` | exact |
| localization/english/cwp/buildings/cwp_buildings_mines_l_english.yml | 6 | `building_bauxite_mine` | `building_bauxite_mine` | exact |
| localization/english/cwp/buildings/cwp_buildings_mines_l_english.yml | 7 | `building_bauxite_mine_lens_option` | `building_bauxite_mine_lens_option` | derived |
| localization/english/cwp/buildings/cwp_buildings_mines_l_english.yml | 8 | `building_bauxite_mine_discovered_resource` | `building_bauxite_mine_discovered_resource` | derived |

- `common/history/buildings/` (per-file line counts, 42 lines in 13 files): 00_west_europe.txt 7, 01_south_europe.txt 6, 04_subsaharan_africa.txt 7, 05_north_america.txt 2, 06_central_america.txt 1, 07_south_america.txt 3, 09_central_asia.txt 3, 10_india.txt 1, 11_east_asia.txt 2, 12_indonesia.txt 2, 13_australasia.txt 3, 14_siberia.txt 1, 15_russia.txt 4.
- `map_data/state_regions/` (per-file line counts, 90 lines in 14 files): 00_west_europe.txt 9, 01_south_europe.txt 13, 02_east_europe.txt 3, 04_subsaharan_africa.txt 10, 05_north_america.txt 2, 06_central_america.txt 3, 07_south_america.txt 4, 09_central_asia.txt 7, 10_india.txt 5, 11_east_asia.txt 11, 12_indonesia.txt 4, 13_australasia.txt 6, 14_siberia.txt 5, 15_russia.txt 8.

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

#### `building_sulfur_mine`

- In the mod: **273 lines in 49 files**.
- By folder: `common/building_groups` 1, `common/buildings` 1, `common/history/buildings` 73, `common/modifier_type_definitions` 1, `common/on_actions` 7, `common/script_values` 1, `common/scripted_effects` 31, `common/scripted_triggers` 4, `events` 4, `gfx/map/city_data/city_types` 7, `gfx/map/spline_network/route_graphics` 1, `map_data/state_regions` 142.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/building_groups/00_building_groups.txt | 276 | `bg_sulfur_mining` | `building_sulfur_mine` | exact |
| common/buildings/03_mines.txt | 133 | `building_sulfur_mine` | `building_sulfur_mine` | exact |
| common/modifier_type_definitions/cwp_building_modifier_types.txt | 1122 | `REPLACE_OR_CREATE:building_sulfur_mine_throughput_add` | `building_sulfur_mine_throughput_add` | derived |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 1864, 1866, 1879, 1888, 1897, 1906, 1915 | `on_yearly_pulse_resource_discovery` | `building_sulfur_mine` | exact |
| common/script_values/cwp_resource_discovery_values.txt | 85 | `sulfur_resource_discovery_add_level_value` | `building_sulfur_mine` | exact |
| common/scripted_effects/cwp_ai_effects.txt | 143 | `cwp_ai_empty_building_cleanup` | `building_sulfur_mine` | exact |
| common/scripted_effects/cwp_resource_discovery_effects.txt | 2137, 2144, 2151, 2158, 2165, 2172, 2179, 2186, 2193, 2200, 2207, 2214, ... (30 groups) | `sulfur_resource_discovery_add_levels` | `building_sulfur_mine` | exact |
| common/scripted_triggers/00_scripted_triggers.txt | 796 | `is_production_building` | `building_sulfur_mine` | exact |
| common/scripted_triggers/00_scripted_triggers.txt | 933 | `is_raw_industries_building` | `building_sulfur_mine` | exact |
| common/scripted_triggers/cwp_gfx_route_graphics_triggers.txt | 91 | `cwp_gfx_mining_train_condition_trigger` | `building_sulfur_mine` | exact |
| common/scripted_triggers/zz_vanilla_scripted_triggers.txt | 617 | `REPLACE:is_raw_industries_building` | `building_sulfur_mine` | exact |
| events/decree_events_02.txt | 518, 553 | `decree_events.104` | `building_sulfur_mine` | exact |
| events/decree_events_02.txt | 626, 663 | `decree_events.105` | `building_sulfur_mine` | exact |
| gfx/map/city_data/city_types/african_mine.txt | 50 | `african_mine` | `building_sulfur_mine` | exact |
| gfx/map/city_data/city_types/american_mining_oilrig.txt | 60 | `american_oilrig_mine` | `building_sulfur_mine` | exact |
| gfx/map/city_data/city_types/arabic_mine.txt | 50 | `arabic_mine` | `building_sulfur_mine` | exact |
| gfx/map/city_data/city_types/asian_mine.txt | 50 | `asian_mine` | `building_sulfur_mine` | exact |
| gfx/map/city_data/city_types/default_mine.txt | 52 | `default_mine` | `building_sulfur_mine` | exact |
| gfx/map/city_data/city_types/latin_mine.txt | 50 | `latin_mine` | `building_sulfur_mine` | exact |
| gfx/map/city_data/city_types/southasian_mine.txt | 50 | `southasian_mine` | `building_sulfur_mine` | exact |
| gfx/map/spline_network/route_graphics/cwp_railroad_vehicles.txt | 217 | `mining_train` | `building_sulfur_mine` | exact |

- `common/history/buildings/` (per-file line counts, 73 lines in 14 files): 00_west_europe.txt 13, 01_south_europe.txt 6, 02_east_europe.txt 3, 03_north_africa.txt 4, 04_subsaharan_africa.txt 1, 05_north_america.txt 10, 07_south_america.txt 13, 08_middle_east.txt 3, 09_central_asia.txt 1, 10_india.txt 2, 11_east_asia.txt 5, 12_indonesia.txt 5, 13_australasia.txt 2, 15_russia.txt 5.
- `map_data/state_regions/` (per-file line counts, 142 lines in 16 files): 00_west_europe.txt 19, 01_south_europe.txt 12, 02_east_europe.txt 6, 03_north_africa.txt 8, 04_subsaharan_africa.txt 3, 05_north_america.txt 11, 06_central_america.txt 3, 07_south_america.txt 12, 08_middle_east.txt 13, 09_central_asia.txt 3, 10_india.txt 4, 11_east_asia.txt 19, 12_indonesia.txt 11, 13_australasia.txt 2, 14_siberia.txt 4, 15_russia.txt 12.

- Vanilla, **live script lines: 15**.

| File | Line | Entry | Token | How to neutralise |
|---|---|---|---|---|
| common/scripted_triggers/00_gfx_route_graphics_triggers.txt | 129 | `gfx_mining_train_trigger` | `building_sulfur_mine` | REPLACE in zz_vanilla_scripted_triggers.txt |
| common/state_traits/03_north_america_traits.txt | 134 | `state_trait_bone_valley` | `building_sulfur_mine_throughput_add` | REPLACE in zz_vanilla_state_traits.txt |
| common/state_traits/04_south_america_traits.txt | 13 | `state_trait_chincha_islands` | `building_sulfur_mine_throughput_add` | REPLACE in zz_vanilla_state_traits.txt |
| common/state_traits/04_south_america_traits.txt | 57 | `state_trait_atacama_desert` | `building_sulfur_mine_throughput_add` | REPLACE in zz_vanilla_state_traits.txt |
| common/state_traits/05_western_europe_traits.txt | 46 | `state_trait_sicilian_sulfur_mines` | `building_sulfur_mine_throughput_add` | REPLACE in zz_vanilla_state_traits.txt |
| common/state_traits/05_western_europe_traits.txt | 204 | `state_trait_riotinto_basin` | `building_sulfur_mine_throughput_add` | REPLACE in zz_vanilla_state_traits.txt |
| common/state_traits/05_western_europe_traits.txt | 282 | `state_trait_riotinto_basin_upgraded` | `building_sulfur_mine_throughput_add` | REPLACE in zz_vanilla_state_traits.txt |
| common/state_traits/07_africa_traits.txt | 140 | `state_trait_khouribga_basin` | `building_sulfur_mine_throughput_add` | REPLACE in zz_vanilla_state_traits.txt |
| common/static_modifiers/02_event_modifiers.txt | 1518 | `atmospheric_engine_mining` | `building_sulfur_mine_throughput_add` | no zz_vanilla file; mod already REPLACEs entries of this folder in cwp_culture_cultural_acceptance_modifiers.txt, cwp_culture_fervor_target_modifiers.txt (+1 more) |
| common/static_modifiers/02_event_modifiers.txt | 1541 | `mining_production_modifier` | `building_sulfur_mine_throughput_add` | no zz_vanilla file; mod already REPLACEs entries of this folder in cwp_culture_cultural_acceptance_modifiers.txt, cwp_culture_fervor_target_modifiers.txt (+1 more) |
| common/static_modifiers/content_1_modifiers.txt | 940 | `siberia_mining` | `building_sulfur_mine_throughput_add` | no zz_vanilla file; mod already REPLACEs entries of this folder in cwp_culture_cultural_acceptance_modifiers.txt, cwp_culture_fervor_target_modifiers.txt (+1 more) |
| common/terrain/01_terrain.txt | 1025, 1027 | `mining` | `building_sulfur_mine` | no zz_vanilla file for this folder: REPLACE in a new zz_vanilla_ file (if the folder takes keywords) or same-name overwrite |
| events/law_events/law_events.txt | 161, 173 | `law_events.5` | `building_sulfur_mine` | events: no keywords, same-name overwrite of the file |

- Vanilla, live loc lines (inert text, key not redefined by the mod): 20: buildings_l_english.yml:89 `building_sulfur_mine`; buildings_l_english.yml:90 `building_sulfur_mine_lens_option`; modifiers_l_english.yml:2061 `building_sulfur_mine_throughput_add`; modifiers_l_english.yml:2062 `building_sulfur_mine_throughput_add_desc`; production_methods_l_english.yml:388 `pmg_mining_equipment_building_sulfur_mine`; production_methods_l_english.yml:397 `pm_picks_and_shovels_building_sulfur_mine`; production_methods_l_english.yml:404 `pm_atmospheric_engine_pump_building_sulfur_mine`; production_methods_l_english.yml:416 `pmg_explosives_building_sulfur_mine`; production_methods_l_english.yml:425 `pm_nitroglycerin_building_sulfur_mine`; production_methods_l_english.yml:432 `pm_dynamite_building_sulfur_mine`; production_methods_l_english.yml:442 `pm_condensing_engine_pump_building_sulfur_mine`; production_methods_l_english.yml:449 `pm_diesel_pump_building_sulfur_mine`; production_methods_l_english.yml:592 `pmg_steam_automation_building_sulfur_mine`; production_methods_l_english.yml:600 `pmg_train_automation_building_sulfur_mine`; production_methods_l_english.yml:791 `pmg_ownership_capital_building_sulfur_mine`; production_methods_l_english.yml:842 `pm_merchant_guilds_building_sulfur_mine`; production_methods_l_english.yml:851 `pm_privately_owned_building_sulfur_mine`; production_methods_l_english.yml:906 `pm_publicly_traded_building_sulfur_mine`; production_methods_l_english.yml:939 `pm_government_run_building_sulfur_mine`; production_methods_l_english.yml:968 `pm_worker_cooperative_building_sulfur_mine`.
- Vanilla, not live: 205 lines (REPLACE in mod 1, replace_paths 173, same-name overwrite 31).

#### `building_gold_mine`

- In the mod: **202 lines in 45 files**.
- By folder: `common/building_groups` 1, `common/buildings` 1, `common/history/buildings` 54, `common/modifier_type_definitions` 1, `common/on_actions` 7, `common/script_values` 1, `common/scripted_effects` 31, `common/scripted_triggers` 2, `events` 4, `gfx/map/city_data/city_types` 7, `gfx/map/spline_network/route_graphics` 1, `map_data/state_regions` 92.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/building_groups/00_building_groups.txt | 256 | `bg_gold_mining` | `building_gold_mine` | exact |
| common/buildings/03_mines.txt | 65 | `building_gold_mine` | `building_gold_mine` | exact |
| common/modifier_type_definitions/cwp_building_modifier_types.txt | 570 | `REPLACE_OR_CREATE:building_gold_mine_throughput_add` | `building_gold_mine_throughput_add` | derived |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 584, 586, 599, 608, 617, 626, 635 | `on_yearly_pulse_resource_discovery` | `building_gold_mine` | exact |
| common/script_values/cwp_resource_discovery_values.txt | 36 | `gold_resource_discovery_add_level_value` | `building_gold_mine` | exact |
| common/scripted_effects/cwp_ai_effects.txt | 140 | `cwp_ai_empty_building_cleanup` | `building_gold_mine` | exact |
| common/scripted_effects/cwp_resource_discovery_effects.txt | 646, 653, 660, 667, 674, 681, 688, 695, 702, 709, 716, 723, ... (30 groups) | `gold_resource_discovery_add_levels` | `building_gold_mine` | exact |
| common/scripted_triggers/cwp_gfx_route_graphics_triggers.txt | 88 | `cwp_gfx_mining_train_condition_trigger` | `building_gold_mine` | exact |
| common/scripted_triggers/zz_vanilla_scripted_triggers.txt | 614 | `REPLACE:is_raw_industries_building` | `building_gold_mine` | exact |
| events/decree_events_02.txt | 519, 554 | `decree_events.104` | `building_gold_mine` | exact |
| events/decree_events_02.txt | 627, 664 | `decree_events.105` | `building_gold_mine` | exact |
| gfx/map/city_data/city_types/african_mine.txt | 44 | `african_mine` | `building_gold_mine` | exact |
| gfx/map/city_data/city_types/american_mining_oilrig.txt | 57 | `american_oilrig_mine` | `building_gold_mine` | exact |
| gfx/map/city_data/city_types/arabic_mine.txt | 44 | `arabic_mine` | `building_gold_mine` | exact |
| gfx/map/city_data/city_types/asian_mine.txt | 44 | `asian_mine` | `building_gold_mine` | exact |
| gfx/map/city_data/city_types/default_mine.txt | 46 | `default_mine` | `building_gold_mine` | exact |
| gfx/map/city_data/city_types/latin_mine.txt | 44 | `latin_mine` | `building_gold_mine` | exact |
| gfx/map/city_data/city_types/southasian_mine.txt | 44 | `southasian_mine` | `building_gold_mine` | exact |
| gfx/map/spline_network/route_graphics/cwp_railroad_vehicles.txt | 218 | `mining_train` | `building_gold_mine` | exact |

- `common/history/buildings/` (per-file line counts, 54 lines in 13 files): 00_west_europe.txt 1, 01_south_europe.txt 1, 03_north_africa.txt 2, 04_subsaharan_africa.txt 5, 05_north_america.txt 20, 07_south_america.txt 9, 08_middle_east.txt 1, 10_india.txt 2, 11_east_asia.txt 2, 12_indonesia.txt 2, 13_australasia.txt 5, 14_siberia.txt 2, 15_russia.txt 2.
- `map_data/state_regions/` (per-file line counts, 92 lines in 14 files): 00_west_europe.txt 2, 01_south_europe.txt 6, 03_north_africa.txt 4, 04_subsaharan_africa.txt 11, 05_north_america.txt 20, 07_south_america.txt 11, 08_middle_east.txt 1, 09_central_asia.txt 1, 10_india.txt 5, 11_east_asia.txt 10, 12_indonesia.txt 2, 13_australasia.txt 6, 14_siberia.txt 4, 15_russia.txt 9.

- Vanilla, **live script lines: 2**.

| File | Line | Entry | Token | How to neutralise |
|---|---|---|---|---|
| common/terrain/01_terrain.txt | 1031, 1033 | `mining` | `building_gold_mine` | no zz_vanilla file for this folder: REPLACE in a new zz_vanilla_ file (if the folder takes keywords) or same-name overwrite |

- Vanilla, live loc lines (inert text, key not redefined by the mod): 22: buildings_l_english.yml:68 `building_gold_mine`; buildings_l_english.yml:69 `building_gold_mine_lens_option`; buildings_l_english.yml:80 `building_gold_field_lens_option`; ep2_04_l_english.yml:852 `four_gold_mines_in_hokkaido_tt`; modifiers_l_english.yml:2055 `building_gold_mine_throughput_add`; modifiers_l_english.yml:2056 `building_gold_mine_throughput_add_desc`; production_methods_l_english.yml:389 `pmg_mining_equipment_building_gold_mine`; production_methods_l_english.yml:398 `pm_picks_and_shovels_building_gold_mine`; production_methods_l_english.yml:405 `pm_atmospheric_engine_pump_building_gold_mine`; production_methods_l_english.yml:417 `pmg_explosives_building_gold_mine`; production_methods_l_english.yml:426 `pm_nitroglycerin_building_gold_mine`; production_methods_l_english.yml:433 `pm_dynamite_building_gold_mine`; production_methods_l_english.yml:443 `pm_condensing_engine_pump_building_gold_mine`; production_methods_l_english.yml:450 `pm_diesel_pump_building_gold_mine`; production_methods_l_english.yml:593 `pmg_steam_automation_building_gold_mine`; production_methods_l_english.yml:601 `pmg_train_automation_building_gold_mine`; production_methods_l_english.yml:792 `pmg_ownership_capital_building_gold_mine`; production_methods_l_english.yml:843 `pm_merchant_guilds_building_gold_mine`; production_methods_l_english.yml:852 `pm_privately_owned_building_gold_mine`; production_methods_l_english.yml:907 `pm_publicly_traded_building_gold_mine`; production_methods_l_english.yml:940 `pm_government_run_building_gold_mine`; production_methods_l_english.yml:969 `pm_worker_cooperative_building_gold_mine`.
- Vanilla, not live: 167 lines (REPLACE in mod 1, replace_paths 149, same-name overwrite 17).

### Resource caps in `map_data/state_regions`

Field: `capped_resources = { building_X_mine = N }` (keys are building keys, not building groups). Discoverable deposits use `resource = { type = "building_X" undiscovered_amount = N discovered_amount = N }`.

| Building | capped_resources entries | sum of caps | resource{} blocks | undiscovered total | discovered total |
|---|---|---|---|---|---|
| `building_iron_mine` | 342 | 8435 | 0 | 0 | 0 |
| `building_copper_mine` | 177 | 2860 | 0 | 0 | 0 |
| `building_lead_mine` | 165 | 3507 | 0 | 0 | 0 |
| `building_bauxite_mine` | 90 | 1350 | 0 | 0 | 0 |
| `building_sulfur_mine` | 142 | 3726 | 0 | 0 | 0 |
| `building_gold_mine` | 92 | 591 | 0 | 0 | 0 |

### Start-date buildings in `common/history/buildings`

Count of `create_building` blocks per building and the sum of `levels=` inside them (all ownership entries of the block).

| File | `iron_mine` blocks / levels | `copper_mine` blocks / levels | `lead_mine` blocks / levels | `bauxite_mine` blocks / levels | `sulfur_mine` blocks / levels | `gold_mine` blocks / levels |
|---|---|---|---|---|---|---|
| 00_west_europe.txt | 30 / 407 | 8 / 17 | 15 / 115 | 7 / 38 | 13 / 179 | 1 / 2 |
| 01_south_europe.txt | 14 / 125 | 6 / 19 | 8 / 23 | 6 / 12 | 6 / 83 | 1 / 2 |
| 02_east_europe.txt | 5 / 18 | 4 / 8 | 2 / 5 | - | 3 / 21 | - |
| 03_north_africa.txt | 6 / 17 | 5 / 23 | 4 / 5 | - | 4 / 7 | 2 / 21 |
| 04_subsaharan_africa.txt | 13 / 30 | 9 / 26 | 3 / 4 | 7 / 7 | 1 / 1 | 5 / 53 |
| 05_north_america.txt | 17 / 257 | 14 / 157 | 11 / 111 | 2 / 10 | 10 / 231 | 20 / 102 |
| 06_central_america.txt | 3 / 9 | 1 / 1 | - | 1 / 4 | - | - |
| 07_south_america.txt | 15 / 158 | 13 / 79 | 6 / 24 | 3 / 9 | 13 / 125 | 9 / 44 |
| 08_middle_east.txt | 7 / 32 | 7 / 25 | 8 / 14 | - | 3 / 11 | 1 / 8 |
| 09_central_asia.txt | - | 2 / 7 | 4 / 24 | 3 / 16 | 1 / 19 | - |
| 10_india.txt | 6 / 8 | 4 / 6 | 2 / 2 | 1 / 1 | 2 / 3 | 2 / 4 |
| 11_east_asia.txt | 13 / 60 | 8 / 42 | 7 / 23 | 2 / 3 | 5 / 42 | 2 / 7 |
| 12_indonesia.txt | 5 / 17 | 8 / 13 | 3 / 4 | 2 / 2 | 5 / 6 | 2 / 12 |
| 13_australasia.txt | 6 / 67 | 2 / 29 | 3 / 18 | 3 / 10 | 2 / 12 | 5 / 32 |
| 14_siberia.txt | 5 / 54 | 5 / 25 | 1 / 3 | 1 / 1 | - | 2 / 8 |
| 15_russia.txt | 10 / 71 | 10 / 44 | - | 4 / 17 | 5 / 19 | 2 / 9 |
| **Total** | **155 / 1330** | **106 / 521** | **77 / 375** | **42 / 130** | **73 / 759** | **54 / 304** |

### PMGs

#### `pmg_base_iron_mine`

- In the mod: **3 lines in 3 files**.
- By folder: `common/buildings` 1, `common/production_method_groups` 1, `localization/english/cwp/production_methods` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/buildings/03_mines.txt | 103 | `building_iron_mine` | `pmg_base_iron_mine` | exact |
| common/production_method_groups/03_mines.txt | 37 | `pmg_base_iron_mine` | `pmg_base_iron_mine` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml | 42 | `pmg_base_iron_mine` | `pmg_base_iron_mine` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

#### `pmg_mining_processes_iron_mine`

- In the mod: **3 lines in 3 files**.
- By folder: `common/buildings` 1, `common/production_method_groups` 1, `localization/english/cwp/production_methods` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/buildings/03_mines.txt | 104 | `building_iron_mine` | `pmg_mining_processes_iron_mine` | exact |
| common/production_method_groups/03_mines.txt | 48 | `pmg_mining_processes_iron_mine` | `pmg_mining_processes_iron_mine` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml | 43 | `pmg_mining_processes_iron_mine` | `pmg_mining_processes_iron_mine` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

#### `pmg_mine_transportation_iron_mine`

- In the mod: **5 lines in 3 files**.
- By folder: `common/buildings` 1, `common/production_method_groups` 1, `localization/english/cwp/production_methods` 3.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/buildings/03_mines.txt | 105 | `building_iron_mine` | `pmg_mine_transportation_iron_mine` | exact |
| common/production_method_groups/03_mines.txt | 59 | `pmg_mine_transportation_iron_mine` | `pmg_mine_transportation_iron_mine` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml | 44 | `pmg_mine_transportation_iron_mine` | `pmg_mine_transportation_iron_mine` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml | 45 | `pmg_mine_transportation_iron_mine_iron_mine` | `pmg_mine_transportation_iron_mine_iron_mine` | derived |
| localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml | 46 | `pmg_mine_transportation_iron_mine_iron_mine_iron_mine` | `pmg_mine_transportation_iron_mine_iron_mine_iron_mine` | derived |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

#### `pmg_base_copper_mine`

- In the mod: **3 lines in 3 files**.
- By folder: `common/buildings` 1, `common/production_method_groups` 1, `localization/english/cwp/production_methods` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/buildings/03_mines.txt | 56 | `building_copper_mine` | `pmg_base_copper_mine` | exact |
| common/production_method_groups/03_mines.txt | 72 | `pmg_base_copper_mine` | `pmg_base_copper_mine` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml | 26 | `pmg_base_copper_mine` | `pmg_base_copper_mine` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

#### `pmg_mining_processes_copper_mine`

- In the mod: **3 lines in 3 files**.
- By folder: `common/buildings` 1, `common/production_method_groups` 1, `localization/english/cwp/production_methods` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/buildings/03_mines.txt | 57 | `building_copper_mine` | `pmg_mining_processes_copper_mine` | exact |
| common/production_method_groups/03_mines.txt | 83 | `pmg_mining_processes_copper_mine` | `pmg_mining_processes_copper_mine` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml | 27 | `pmg_mining_processes_copper_mine` | `pmg_mining_processes_copper_mine` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

#### `pmg_mine_transportation_copper_mine`

- In the mod: **5 lines in 3 files**.
- By folder: `common/buildings` 1, `common/production_method_groups` 1, `localization/english/cwp/production_methods` 3.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/buildings/03_mines.txt | 58 | `building_copper_mine` | `pmg_mine_transportation_copper_mine` | exact |
| common/production_method_groups/03_mines.txt | 94 | `pmg_mine_transportation_copper_mine` | `pmg_mine_transportation_copper_mine` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml | 28 | `pmg_mine_transportation_copper_mine` | `pmg_mine_transportation_copper_mine` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml | 29 | `pmg_mine_transportation_copper_mine_copper_mine` | `pmg_mine_transportation_copper_mine_copper_mine` | derived |
| localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml | 30 | `pmg_mine_transportation_copper_mine_copper_mine_copper_mine` | `pmg_mine_transportation_copper_mine_copper_mine_copper_mine` | derived |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

#### `pmg_base_lead_mine`

- In the mod: **3 lines in 3 files**.
- By folder: `common/buildings` 1, `common/production_method_groups` 1, `localization/english/cwp/production_methods` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/buildings/03_mines.txt | 124 | `building_lead_mine` | `pmg_base_lead_mine` | exact |
| common/production_method_groups/03_mines.txt | 211 | `pmg_base_lead_mine` | `pmg_base_lead_mine` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml | 50 | `pmg_base_lead_mine` | `pmg_base_lead_mine` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

#### `pmg_mining_processes_lead_mine`

- In the mod: **3 lines in 3 files**.
- By folder: `common/buildings` 1, `common/production_method_groups` 1, `localization/english/cwp/production_methods` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/buildings/03_mines.txt | 125 | `building_lead_mine` | `pmg_mining_processes_lead_mine` | exact |
| common/production_method_groups/03_mines.txt | 222 | `pmg_mining_processes_lead_mine` | `pmg_mining_processes_lead_mine` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml | 51 | `pmg_mining_processes_lead_mine` | `pmg_mining_processes_lead_mine` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

#### `pmg_mine_transportation_lead_mine`

- In the mod: **5 lines in 3 files**.
- By folder: `common/buildings` 1, `common/production_method_groups` 1, `localization/english/cwp/production_methods` 3.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/buildings/03_mines.txt | 126 | `building_lead_mine` | `pmg_mine_transportation_lead_mine` | exact |
| common/production_method_groups/03_mines.txt | 233 | `pmg_mine_transportation_lead_mine` | `pmg_mine_transportation_lead_mine` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml | 52 | `pmg_mine_transportation_lead_mine` | `pmg_mine_transportation_lead_mine` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml | 53 | `pmg_mine_transportation_lead_mine_lead_mine` | `pmg_mine_transportation_lead_mine_lead_mine` | derived |
| localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml | 54 | `pmg_mine_transportation_lead_mine_lead_mine_lead_mine` | `pmg_mine_transportation_lead_mine_lead_mine_lead_mine` | derived |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

#### `pmg_base_bauxite_mine`

- In the mod: **3 lines in 3 files**.
- By folder: `common/buildings` 1, `common/production_method_groups` 1, `localization/english/cwp/production_methods` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/buildings/03_mines.txt | 13 | `building_bauxite_mine` | `pmg_base_bauxite_mine` | exact |
| common/production_method_groups/03_mines.txt | 142 | `pmg_base_bauxite_mine` | `pmg_base_bauxite_mine` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml | 10 | `pmg_base_bauxite_mine` | `pmg_base_bauxite_mine` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

#### `pmg_mining_processes_bauxite_mine`

- In the mod: **3 lines in 3 files**.
- By folder: `common/buildings` 1, `common/production_method_groups` 1, `localization/english/cwp/production_methods` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/buildings/03_mines.txt | 14 | `building_bauxite_mine` | `pmg_mining_processes_bauxite_mine` | exact |
| common/production_method_groups/03_mines.txt | 153 | `pmg_mining_processes_bauxite_mine` | `pmg_mining_processes_bauxite_mine` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml | 11 | `pmg_mining_processes_bauxite_mine` | `pmg_mining_processes_bauxite_mine` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

#### `pmg_mine_transportation_bauxite_mine`

- In the mod: **5 lines in 3 files**.
- By folder: `common/buildings` 1, `common/production_method_groups` 1, `localization/english/cwp/production_methods` 3.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/buildings/03_mines.txt | 15 | `building_bauxite_mine` | `pmg_mine_transportation_bauxite_mine` | exact |
| common/production_method_groups/03_mines.txt | 164 | `pmg_mine_transportation_bauxite_mine` | `pmg_mine_transportation_bauxite_mine` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml | 12 | `pmg_mine_transportation_bauxite_mine` | `pmg_mine_transportation_bauxite_mine` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml | 13 | `pmg_mine_transportation_bauxite_mine_bauxite_mine` | `pmg_mine_transportation_bauxite_mine_bauxite_mine` | derived |
| localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml | 14 | `pmg_mine_transportation_bauxite_mine_bauxite_mine_bauxite_mine` | `pmg_mine_transportation_bauxite_mine_bauxite_mine_bauxite_mine` | derived |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

#### `pmg_base_sulfur_mine`

- In the mod: **3 lines in 3 files**.
- By folder: `common/buildings` 1, `common/production_method_groups` 1, `localization/english/cwp/production_methods` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/buildings/03_mines.txt | 145 | `building_sulfur_mine` | `pmg_base_sulfur_mine` | exact |
| common/production_method_groups/03_mines.txt | 246 | `pmg_base_sulfur_mine` | `pmg_base_sulfur_mine` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml | 66 | `pmg_base_sulfur_mine` | `pmg_base_sulfur_mine` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

#### `pmg_mining_processes_sulfur_mine`

- In the mod: **3 lines in 3 files**.
- By folder: `common/buildings` 1, `common/production_method_groups` 1, `localization/english/cwp/production_methods` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/buildings/03_mines.txt | 146 | `building_sulfur_mine` | `pmg_mining_processes_sulfur_mine` | exact |
| common/production_method_groups/03_mines.txt | 257 | `pmg_mining_processes_sulfur_mine` | `pmg_mining_processes_sulfur_mine` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml | 67 | `pmg_mining_processes_sulfur_mine` | `pmg_mining_processes_sulfur_mine` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

#### `pmg_mine_transportation_sulfur_mine`

- In the mod: **5 lines in 3 files**.
- By folder: `common/buildings` 1, `common/production_method_groups` 1, `localization/english/cwp/production_methods` 3.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/buildings/03_mines.txt | 147 | `building_sulfur_mine` | `pmg_mine_transportation_sulfur_mine` | exact |
| common/production_method_groups/03_mines.txt | 268 | `pmg_mine_transportation_sulfur_mine` | `pmg_mine_transportation_sulfur_mine` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml | 68 | `pmg_mine_transportation_sulfur_mine` | `pmg_mine_transportation_sulfur_mine` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml | 69 | `pmg_mine_transportation_sulfur_mine_sulfur_mine` | `pmg_mine_transportation_sulfur_mine_sulfur_mine` | derived |
| localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml | 70 | `pmg_mine_transportation_sulfur_mine_sulfur_mine_sulfur_mine` | `pmg_mine_transportation_sulfur_mine_sulfur_mine_sulfur_mine` | derived |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

#### `pmg_base_gold_mine`

- In the mod: **3 lines in 3 files**.
- By folder: `common/buildings` 1, `common/production_method_groups` 1, `localization/english/cwp/production_methods` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/buildings/03_mines.txt | 81 | `building_gold_mine` | `pmg_base_gold_mine` | exact |
| common/production_method_groups/03_mines.txt | 281 | `pmg_base_gold_mine` | `pmg_base_gold_mine` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml | 34 | `pmg_base_gold_mine` | `pmg_base_gold_mine` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

#### `pmg_mining_processes_gold_mine`

- In the mod: **3 lines in 3 files**.
- By folder: `common/buildings` 1, `common/production_method_groups` 1, `localization/english/cwp/production_methods` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/buildings/03_mines.txt | 82 | `building_gold_mine` | `pmg_mining_processes_gold_mine` | exact |
| common/production_method_groups/03_mines.txt | 292 | `pmg_mining_processes_gold_mine` | `pmg_mining_processes_gold_mine` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml | 35 | `pmg_mining_processes_gold_mine` | `pmg_mining_processes_gold_mine` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

#### `pmg_mine_transportation_gold_mine`

- In the mod: **5 lines in 3 files**.
- By folder: `common/buildings` 1, `common/production_method_groups` 1, `localization/english/cwp/production_methods` 3.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/buildings/03_mines.txt | 83 | `building_gold_mine` | `pmg_mine_transportation_gold_mine` | exact |
| common/production_method_groups/03_mines.txt | 303 | `pmg_mine_transportation_gold_mine` | `pmg_mine_transportation_gold_mine` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml | 36 | `pmg_mine_transportation_gold_mine` | `pmg_mine_transportation_gold_mine` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml | 37 | `pmg_mine_transportation_gold_mine_gold_mine` | `pmg_mine_transportation_gold_mine_gold_mine` | derived |
| localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml | 38 | `pmg_mine_transportation_gold_mine_gold_mine_gold_mine` | `pmg_mine_transportation_gold_mine_gold_mine_gold_mine` | derived |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

### PMs

One row per PM. "Defs" = lines in `common/production_methods/03_mines.txt` and `common/production_method_groups/03_mines.txt`; "History" = lines in `common/history/*` (mostly `activate_production_methods`); "Other mod lines" are listed in full below the table.

| PM | Mod lines | Defs | History | Loc | Other mod lines | Vanilla live | Vanilla not live |
|---|---|---|---|---|---|---|---|
| `pm_manual_resource_extraction_iron` | 78 | 2 | 74 | 1 | 1 | 0 | 0 |
| `pm_mechanized_extraction_iron` | 69 | 2 | 65 | 1 | 1 | 0 | 0 |
| `pm_bucket_wheel_excavators_iron` | 20 | 2 | 16 | 1 | 1 | 0 | 0 |
| `pm_borehole_tunneling_iron` | 4 | 2 | 0 | 1 | 1 | 0 | 0 |
| `pm_deep_vein_mining_iron` | 4 | 2 | 0 | 1 | 1 | 0 | 0 |
| `pm_conventional_blasting_iron` | 3 | 2 | 0 | 1 | 0 | 0 | 0 |
| `pm_bulk_explosives_iron` | 50 | 2 | 47 | 1 | 0 | 0 | 0 |
| `pm_safe_mining_explosives_iron` | 3 | 2 | 0 | 1 | 0 | 0 | 0 |
| `pm_computer_aided_mine_planning_iron` | 3 | 2 | 0 | 1 | 0 | 0 | 0 |
| `pm_manual_resource_extraction_copper` | 64 | 2 | 60 | 1 | 1 | 0 | 0 |
| `pm_mechanized_extraction_copper` | 38 | 2 | 34 | 1 | 1 | 0 | 0 |
| `pm_bucket_wheel_excavators_copper` | 16 | 2 | 12 | 1 | 1 | 0 | 0 |
| `pm_borehole_tunneling_copper` | 4 | 2 | 0 | 1 | 1 | 0 | 0 |
| `pm_deep_vein_mining_copper` | 4 | 2 | 0 | 1 | 1 | 0 | 0 |
| `pm_conventional_blasting_copper` | 4 | 2 | 1 | 1 | 0 | 0 | 0 |
| `pm_bulk_explosives_copper` | 41 | 2 | 38 | 1 | 0 | 0 | 0 |
| `pm_safe_mining_explosives_copper` | 3 | 2 | 0 | 1 | 0 | 0 | 0 |
| `pm_computer_aided_mine_planning_copper` | 3 | 2 | 0 | 1 | 0 | 0 | 0 |
| `pm_manual_resource_extraction_lead` | 56 | 2 | 52 | 1 | 1 | 0 | 0 |
| `pm_mechanized_extraction_lead` | 21 | 2 | 17 | 1 | 1 | 0 | 0 |
| `pm_bucket_wheel_excavators_lead` | 12 | 2 | 8 | 1 | 1 | 0 | 0 |
| `pm_borehole_tunneling_lead` | 4 | 2 | 0 | 1 | 1 | 0 | 0 |
| `pm_deep_vein_mining_lead` | 4 | 2 | 0 | 1 | 1 | 0 | 0 |
| `pm_conventional_blasting_lead` | 3 | 2 | 0 | 1 | 0 | 0 | 0 |
| `pm_bulk_explosives_lead` | 18 | 2 | 15 | 1 | 0 | 0 | 0 |
| `pm_safe_mining_explosives_lead` | 3 | 2 | 0 | 1 | 0 | 0 | 0 |
| `pm_computer_aided_mine_planning_lead` | 3 | 2 | 0 | 1 | 0 | 0 | 0 |
| `pm_manual_resource_extraction_bauxite` | 33 | 2 | 29 | 1 | 1 | 0 | 0 |
| `pm_mechanized_extraction_bauxite` | 13 | 2 | 9 | 1 | 1 | 0 | 0 |
| `pm_bucket_wheel_excavators_bauxite` | 8 | 2 | 4 | 1 | 1 | 0 | 0 |
| `pm_borehole_tunneling_bauxite` | 4 | 2 | 0 | 1 | 1 | 0 | 0 |
| `pm_deep_vein_mining_bauxite` | 4 | 2 | 0 | 1 | 1 | 0 | 0 |
| `pm_conventional_blasting_bauxite` | 3 | 2 | 0 | 1 | 0 | 0 | 0 |
| `pm_bulk_explosives_bauxite` | 17 | 2 | 14 | 1 | 0 | 0 | 0 |
| `pm_safe_mining_explosives_bauxite` | 3 | 2 | 0 | 1 | 0 | 0 | 0 |
| `pm_computer_aided_mine_planning_bauxite` | 3 | 2 | 0 | 1 | 0 | 0 | 0 |
| `pm_manual_resource_extraction_sulfur` | 41 | 2 | 37 | 1 | 1 | 0 | 0 |
| `pm_mechanized_extraction_sulfur` | 34 | 2 | 30 | 1 | 1 | 0 | 0 |
| `pm_bucket_wheel_excavators_sulfur` | 10 | 2 | 6 | 1 | 1 | 0 | 0 |
| `pm_borehole_tunneling_sulfur` | 4 | 2 | 0 | 1 | 1 | 0 | 0 |
| `pm_deep_vein_mining_sulfur` | 4 | 2 | 0 | 1 | 1 | 0 | 0 |
| `pm_conventional_blasting_sulfur` | 3 | 2 | 0 | 1 | 0 | 0 | 0 |
| `pm_bulk_explosives_sulfur` | 31 | 2 | 28 | 1 | 0 | 0 | 0 |
| `pm_safe_mining_explosives_sulfur` | 3 | 2 | 0 | 1 | 0 | 0 | 0 |
| `pm_computer_aided_mine_planning_sulfur` | 3 | 2 | 0 | 1 | 0 | 0 | 0 |
| `pm_manual_resource_extraction_gold` | 19 | 2 | 15 | 1 | 1 | 0 | 0 |
| `pm_mechanized_extraction_gold` | 32 | 2 | 28 | 1 | 1 | 0 | 0 |
| `pm_bucket_wheel_excavators_gold` | 15 | 2 | 11 | 1 | 1 | 0 | 0 |
| `pm_borehole_tunneling_gold` | 4 | 2 | 0 | 1 | 1 | 0 | 0 |
| `pm_deep_vein_mining_gold` | 4 | 2 | 0 | 1 | 1 | 0 | 0 |
| `pm_conventional_blasting_gold` | 3 | 2 | 0 | 1 | 0 | 0 | 0 |
| `pm_bulk_explosives_gold` | 4 | 2 | 1 | 1 | 0 | 0 | 0 |
| `pm_safe_mining_explosives_gold` | 3 | 2 | 0 | 1 | 0 | 0 | 0 |
| `pm_computer_aided_mine_planning_gold` | 3 | 2 | 0 | 1 | 0 | 0 | 0 |

Other mod lines for the good-specific mine PMs:


| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/on_actions/cwp_resource_discovery_on_actions.txt | 36 | `on_yearly_pulse_resource_discovery` | `pm_manual_resource_extraction_bauxite` | exact |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 45 | `on_yearly_pulse_resource_discovery` | `pm_mechanized_extraction_bauxite` | exact |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 54 | `on_yearly_pulse_resource_discovery` | `pm_bucket_wheel_excavators_bauxite` | exact |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 63 | `on_yearly_pulse_resource_discovery` | `pm_borehole_tunneling_bauxite` | exact |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 72 | `on_yearly_pulse_resource_discovery` | `pm_deep_vein_mining_bauxite` | exact |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 412 | `on_yearly_pulse_resource_discovery` | `pm_manual_resource_extraction_copper` | exact |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 421 | `on_yearly_pulse_resource_discovery` | `pm_mechanized_extraction_copper` | exact |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 430 | `on_yearly_pulse_resource_discovery` | `pm_bucket_wheel_excavators_copper` | exact |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 439 | `on_yearly_pulse_resource_discovery` | `pm_borehole_tunneling_copper` | exact |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 448 | `on_yearly_pulse_resource_discovery` | `pm_deep_vein_mining_copper` | exact |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 600 | `on_yearly_pulse_resource_discovery` | `pm_manual_resource_extraction_gold` | exact |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 609 | `on_yearly_pulse_resource_discovery` | `pm_mechanized_extraction_gold` | exact |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 618 | `on_yearly_pulse_resource_discovery` | `pm_bucket_wheel_excavators_gold` | exact |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 627 | `on_yearly_pulse_resource_discovery` | `pm_borehole_tunneling_gold` | exact |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 636 | `on_yearly_pulse_resource_discovery` | `pm_deep_vein_mining_gold` | exact |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 788 | `on_yearly_pulse_resource_discovery` | `pm_manual_resource_extraction_iron` | exact |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 797 | `on_yearly_pulse_resource_discovery` | `pm_mechanized_extraction_iron` | exact |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 806 | `on_yearly_pulse_resource_discovery` | `pm_bucket_wheel_excavators_iron` | exact |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 815 | `on_yearly_pulse_resource_discovery` | `pm_borehole_tunneling_iron` | exact |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 824 | `on_yearly_pulse_resource_discovery` | `pm_deep_vein_mining_iron` | exact |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 976 | `on_yearly_pulse_resource_discovery` | `pm_manual_resource_extraction_lead` | exact |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 985 | `on_yearly_pulse_resource_discovery` | `pm_mechanized_extraction_lead` | exact |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 994 | `on_yearly_pulse_resource_discovery` | `pm_bucket_wheel_excavators_lead` | exact |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 1003 | `on_yearly_pulse_resource_discovery` | `pm_borehole_tunneling_lead` | exact |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 1012 | `on_yearly_pulse_resource_discovery` | `pm_deep_vein_mining_lead` | exact |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 1880 | `on_yearly_pulse_resource_discovery` | `pm_manual_resource_extraction_sulfur` | exact |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 1889 | `on_yearly_pulse_resource_discovery` | `pm_mechanized_extraction_sulfur` | exact |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 1898 | `on_yearly_pulse_resource_discovery` | `pm_bucket_wheel_excavators_sulfur` | exact |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 1907 | `on_yearly_pulse_resource_discovery` | `pm_borehole_tunneling_sulfur` | exact |
| common/on_actions/cwp_resource_discovery_on_actions.txt | 1916 | `on_yearly_pulse_resource_discovery` | `pm_deep_vein_mining_sulfur` | exact |

Start-date use of mine PMs in `common/history/buildings` (number of `create_building` blocks that activate the PM, all files):

`pm_manual_resource_extraction_iron` 74, `pm_mechanized_extraction_iron` 65, `pm_bucket_wheel_excavators_iron` 16, `pm_bulk_explosives_iron` 47, `pm_manual_resource_extraction_copper` 60, `pm_mechanized_extraction_copper` 34, `pm_bucket_wheel_excavators_copper` 12, `pm_conventional_blasting_copper` 1, `pm_bulk_explosives_copper` 38, `pm_manual_resource_extraction_lead` 52, `pm_mechanized_extraction_lead` 17, `pm_bucket_wheel_excavators_lead` 8, `pm_bulk_explosives_lead` 15, `pm_manual_resource_extraction_bauxite` 29, `pm_mechanized_extraction_bauxite` 9, `pm_bucket_wheel_excavators_bauxite` 4, `pm_bulk_explosives_bauxite` 14, `pm_manual_resource_extraction_sulfur` 37, `pm_mechanized_extraction_sulfur` 30, `pm_bucket_wheel_excavators_sulfur` 6, `pm_bulk_explosives_sulfur` 28, `pm_manual_resource_extraction_gold` 15, `pm_mechanized_extraction_gold` 28, `pm_bucket_wheel_excavators_gold` 11, `pm_bulk_explosives_gold` 1, `pm_standard_process` 436, `pm_manual_transportation_mines` 284, `pm_hauling_trucks_mines` 5, `pm_bulk_rail_transportation_mines` 362

Shared mine PMs (stay; counts only, for reference):

- `pm_standard_process`: 447 mod lines in 19 files; vanilla 0 lines.
- `pm_manual_transportation_mines`: 295 mod lines in 19 files; vanilla 0 lines.
- `pm_hauling_trucks_mines`: 25 mod lines in 6 files; vanilla 0 lines.
- `pm_bulk_rail_transportation_mines`: 382 mod lines in 19 files; vanilla 0 lines.
- `pm_intermodal_containers_mines`: 20 mod lines in 3 files; vanilla 0 lines.
- `pm_double_stack_containers_mines`: 20 mod lines in 3 files; vanilla 0 lines.

## Group A4: Urban Center PMGs (remove)

From `common/production_method_groups/06_urban.txt`: `pmg_amenities` = { pm_open_air_markets pm_enclosed_arcades pm_enclosed_shopping_malls pm_vertical_shopping_malls }; `pmg_public_transport_urban_center` = { pm_no_public_transport pm_bus_tramways_for_urban_center pm_metropolitan_railway_for_urban_center pm_integrated_metro_transport_for_urban_center }; `pmg_urban_churches` = { pm_state_churches pm_free_churches pm_anticlericalism }.

- `pm_no_public_transport` is also in `pmg_public_transport`: it is shared and cannot simply be deleted.

### `pmg_amenities`

- In the mod: **3 lines in 3 files**.
- By folder: `common/buildings` 1, `common/production_method_groups` 1, `localization/english/replace/production_methods` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/buildings/06_urban.txt | 273 | `building_urban_center` | `pmg_amenities` | exact |
| common/production_method_groups/06_urban.txt | 183 | `pmg_amenities` | `pmg_amenities` | exact |
| localization/english/replace/production_methods/cwp_production_methods_urban_center_l_english.yml | 24 | `pmg_amenities` | `pmg_amenities` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 3 lines (loc key redefined by mod 1, replace_paths 2).

### `pmg_public_transport_urban_center`

- In the mod: **3 lines in 3 files**.
- By folder: `common/buildings` 1, `common/production_method_groups` 1, `localization/english/cwp/production_methods` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/buildings/06_urban.txt | 274 | `building_urban_center` | `pmg_public_transport_urban_center` | exact |
| common/production_method_groups/06_urban.txt | 215 | `pmg_public_transport_urban_center` | `pmg_public_transport_urban_center` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_urban_l_english.yml | 46 | `pmg_public_transport_urban_center` | `pmg_public_transport_urban_center` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

### `pmg_urban_churches`

- In the mod: **3 lines in 3 files**.
- By folder: `common/buildings` 1, `common/production_method_groups` 1, `localization/english/cwp/production_methods` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/buildings/06_urban.txt | 275 | `building_urban_center` | `pmg_urban_churches` | exact |
| common/production_method_groups/06_urban.txt | 203 | `pmg_urban_churches` | `pmg_urban_churches` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_urban_l_english.yml | 45 | `pmg_urban_churches` | `pmg_urban_churches` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

### PMs of these groups

#### `pm_open_air_markets`

- In the mod: **3 lines in 3 files**.
- By folder: `common/production_method_groups` 1, `common/production_methods` 1, `localization/english/cwp/production_methods` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/production_method_groups/06_urban.txt | 186 | `pmg_amenities` | `pm_open_air_markets` | exact |
| common/production_methods/06_urban.txt | 1108 | `pm_open_air_markets` | `pm_open_air_markets` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_urban_l_english.yml | 140 | `pm_open_air_markets` | `pm_open_air_markets` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

#### `pm_enclosed_arcades`

- In the mod: **3 lines in 3 files**.
- By folder: `common/production_method_groups` 1, `common/production_methods` 1, `localization/english/cwp/production_methods` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/production_method_groups/06_urban.txt | 187 | `pmg_amenities` | `pm_enclosed_arcades` | exact |
| common/production_methods/06_urban.txt | 1124 | `pm_enclosed_arcades` | `pm_enclosed_arcades` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_urban_l_english.yml | 141 | `pm_enclosed_arcades` | `pm_enclosed_arcades` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

#### `pm_enclosed_shopping_malls`

- In the mod: **3 lines in 3 files**.
- By folder: `common/production_method_groups` 1, `common/production_methods` 1, `localization/english/cwp/production_methods` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/production_method_groups/06_urban.txt | 188 | `pmg_amenities` | `pm_enclosed_shopping_malls` | exact |
| common/production_methods/06_urban.txt | 1146 | `pm_enclosed_shopping_malls` | `pm_enclosed_shopping_malls` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_urban_l_english.yml | 142 | `pm_enclosed_shopping_malls` | `pm_enclosed_shopping_malls` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

#### `pm_vertical_shopping_malls`

- In the mod: **3 lines in 3 files**.
- By folder: `common/production_method_groups` 1, `common/production_methods` 1, `localization/english/cwp/production_methods` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/production_method_groups/06_urban.txt | 189 | `pmg_amenities` | `pm_vertical_shopping_malls` | exact |
| common/production_methods/06_urban.txt | 1169 | `pm_vertical_shopping_malls` | `pm_vertical_shopping_malls` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_urban_l_english.yml | 143 | `pm_vertical_shopping_malls` | `pm_vertical_shopping_malls` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

#### `pm_no_public_transport`

- In the mod: **4 lines in 3 files**.
- By folder: `common/production_method_groups` 2, `common/production_methods` 1, `localization/english/replace/production_methods` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/production_method_groups/06_urban.txt | 196 | `pmg_public_transport` | `pm_no_public_transport` | exact |
| common/production_method_groups/06_urban.txt | 218 | `pmg_public_transport_urban_center` | `pm_no_public_transport` | exact |
| common/production_methods/06_urban.txt | 1193 | `pm_no_public_transport` | `pm_no_public_transport` | exact |
| localization/english/replace/production_methods/cwp_production_methods_urban_center_l_english.yml | 30 | `pm_no_public_transport` | `pm_no_public_transport` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 3 lines (loc key redefined by mod 1, replace_paths 2).

#### `pm_bus_tramways_for_urban_center`

- In the mod: **3 lines in 3 files**.
- By folder: `common/production_method_groups` 1, `common/production_methods` 1, `localization/english/cwp/production_methods` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/production_method_groups/06_urban.txt | 219 | `pmg_public_transport_urban_center` | `pm_bus_tramways_for_urban_center` | exact |
| common/production_methods/06_urban.txt | 1321 | `pm_bus_tramways_for_urban_center` | `pm_bus_tramways_for_urban_center` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_urban_l_english.yml | 155 | `pm_bus_tramways_for_urban_center` | `pm_bus_tramways_for_urban_center` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

#### `pm_metropolitan_railway_for_urban_center`

- In the mod: **3 lines in 3 files**.
- By folder: `common/production_method_groups` 1, `common/production_methods` 1, `localization/english/cwp/production_methods` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/production_method_groups/06_urban.txt | 220 | `pmg_public_transport_urban_center` | `pm_metropolitan_railway_for_urban_center` | exact |
| common/production_methods/06_urban.txt | 1351 | `pm_metropolitan_railway_for_urban_center` | `pm_metropolitan_railway_for_urban_center` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_urban_l_english.yml | 157 | `pm_metropolitan_railway_for_urban_center` | `pm_metropolitan_railway_for_urban_center` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

#### `pm_integrated_metro_transport_for_urban_center`

- In the mod: **3 lines in 3 files**.
- By folder: `common/production_method_groups` 1, `common/production_methods` 1, `localization/english/cwp/production_methods` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/production_method_groups/06_urban.txt | 221 | `pmg_public_transport_urban_center` | `pm_integrated_metro_transport_for_urban_center` | exact |
| common/production_methods/06_urban.txt | 1381 | `pm_integrated_metro_transport_for_urban_center` | `pm_integrated_metro_transport_for_urban_center` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_urban_l_english.yml | 156 | `pm_integrated_metro_transport_for_urban_center` | `pm_integrated_metro_transport_for_urban_center` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

#### `pm_state_churches`

- In the mod: **3 lines in 3 files**.
- By folder: `common/production_method_groups` 1, `common/production_methods` 1, `localization/english/cwp/production_methods` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/production_method_groups/06_urban.txt | 206 | `pmg_urban_churches` | `pm_state_churches` | exact |
| common/production_methods/06_urban.txt | 1278 | `pm_state_churches` | `pm_state_churches` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_urban_l_english.yml | 151 | `pm_state_churches` | `pm_state_churches` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

#### `pm_free_churches`

- In the mod: **3 lines in 3 files**.
- By folder: `common/production_method_groups` 1, `common/production_methods` 1, `localization/english/cwp/production_methods` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/production_method_groups/06_urban.txt | 207 | `pmg_urban_churches` | `pm_free_churches` | exact |
| common/production_methods/06_urban.txt | 1290 | `pm_free_churches` | `pm_free_churches` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_urban_l_english.yml | 152 | `pm_free_churches` | `pm_free_churches` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

#### `pm_anticlericalism`

- In the mod: **3 lines in 3 files**.
- By folder: `common/production_method_groups` 1, `common/production_methods` 1, `localization/english/cwp/production_methods` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/production_method_groups/06_urban.txt | 208 | `pmg_urban_churches` | `pm_anticlericalism` | exact |
| common/production_methods/06_urban.txt | 1304 | `pm_anticlericalism` | `pm_anticlericalism` | exact |
| localization/english/cwp/production_methods/cwp_production_methods_urban_l_english.yml | 153 | `pm_anticlericalism` | `pm_anticlericalism` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, not live: 0.

## Group B: `building_skyscraper` (rename)

### `building_skyscraper`

- In the mod: **277 lines in 17 files**.
- By folder: `common/buildings` 1, `common/history/buildings` 275, `common/modifier_type_definitions` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/buildings/06_urban.txt | 212 | `building_skyscraper` | `building_skyscraper` | exact |
| common/modifier_type_definitions/cwp_building_modifier_types.txt | 1010 | `REPLACE_OR_CREATE:building_skyscraper_throughput_add` | `building_skyscraper_throughput_add` | derived |

- `common/history/buildings/` (per-file line counts, 275 lines in 15 files): 00_west_europe.txt 74, 01_south_europe.txt 17, 02_east_europe.txt 6, 03_north_africa.txt 3, 04_subsaharan_africa.txt 6, 05_north_america.txt 56, 06_central_america.txt 5, 07_south_america.txt 4, 09_central_asia.txt 10, 10_india.txt 1, 11_east_asia.txt 13, 12_indonesia.txt 2, 13_australasia.txt 8, 14_siberia.txt 11, 15_russia.txt 59.

- Vanilla, **live script lines: 10**.

| File | Line | Entry | Token | How to neutralise |
|---|---|---|---|---|
| gfx/map/city_data/city_centerpiece/cities.txt | 39, 49 | `african_skyscraper_01` | `building_skyscraper` | no keywords: same-name overwrite of the file (inert unless the engine validates the key) |
| gfx/map/city_data/city_centerpiece/cities.txt | 61, 71 | `arabic_skyscraper_01` | `building_skyscraper` | no keywords: same-name overwrite of the file (inert unless the engine validates the key) |
| gfx/map/city_data/city_centerpiece/cities.txt | 82, 92 | `asian_skyscraper_01` | `building_skyscraper` | no keywords: same-name overwrite of the file (inert unless the engine validates the key) |
| gfx/map/city_data/city_centerpiece/cities.txt | 103, 113 | `european_skyscraper_01` | `building_skyscraper` | no keywords: same-name overwrite of the file (inert unless the engine validates the key) |
| gfx/map/city_data/city_centerpiece/cities.txt | 124, 134 | `latin_skyscraper_01` | `building_skyscraper` | no keywords: same-name overwrite of the file (inert unless the engine validates the key) |

- Vanilla, live loc lines (inert text, key not redefined by the mod): 2: buildings_l_english.yml:290 `building_skyscraper`; production_methods_l_english.yml:973 `pmg_base_building_skyscraper`.
- Vanilla, not live: 18 lines (REPLACE in mod 1, replace_paths 4, same-name overwrite 13).

Start-date skyscrapers in `common/history/buildings` (`create_building` blocks / sum of levels):

| File | Blocks | Levels | Lines with `building_skyscraper` |
|---|---|---|---|
| common/history/buildings/00_west_europe.txt | 74 | 996 | 74 |
| common/history/buildings/01_south_europe.txt | 17 | 180 | 17 |
| common/history/buildings/02_east_europe.txt | 6 | 46 | 6 |
| common/history/buildings/03_north_africa.txt | 3 | 3 | 3 |
| common/history/buildings/04_subsaharan_africa.txt | 6 | 35 | 6 |
| common/history/buildings/05_north_america.txt | 56 | 1169 | 56 |
| common/history/buildings/06_central_america.txt | 5 | 43 | 5 |
| common/history/buildings/07_south_america.txt | 4 | 7 | 4 |
| common/history/buildings/09_central_asia.txt | 10 | 84 | 10 |
| common/history/buildings/10_india.txt | 1 | 1 | 1 |
| common/history/buildings/11_east_asia.txt | 13 | 197 | 13 |
| common/history/buildings/12_indonesia.txt | 2 | 3 | 2 |
| common/history/buildings/13_australasia.txt | 8 | 36 | 8 |
| common/history/buildings/14_siberia.txt | 11 | 102 | 11 |
| common/history/buildings/15_russia.txt | 59 | 578 | 59 |
| **Total** | 275 | 3480 | 275 |

Related keys containing `skyscraper` (not renamed by this inventory, but a rename may want to follow them): `bg_skyscraper`, `building_construction_skyscraper_entity`, `je_skyscraper_construction_cleanup`, `je_skyscraper_site_cleanup`, `pm_digital_fax_machines_skyscraper`, `pm_mail_couriers_skyscraper`, `pm_office_telephones_skyscraper`, `pm_world_wide_web_skyscraper`, `pmg_base_skyscraper`, `skyscraper`, `skyscraper_decision`, `skyscraper_trade_nexus`, `skyscrapers`

## Group C: law groups (change)

Laws in `lawgroup_health_system`: `law_no_health_system` (common/laws/00_health_system.txt), `law_charitable_health_system` (common/laws/00_health_system.txt), `law_private_health_insurance` (common/laws/00_health_system.txt), `law_public_health_insurance` (common/laws/00_health_system.txt).
Laws in `lawgroup_education_system`: `law_no_schools` (common/laws/00_education_system.txt), `law_religious_schools` (common/laws/00_education_system.txt), `law_private_schools` (common/laws/00_education_system.txt), `law_public_schools` (common/laws/00_education_system.txt).
Laws in `lawgroup_policing`: `law_no_police` (common/laws/00_policing.txt), `law_local_police` (common/laws/00_policing.txt), `law_dedicated_police` (common/laws/00_policing.txt), `law_militarized_police` (common/laws/00_policing.txt).

### `lawgroup_health_system`

#### `lawgroup_health_system`

- In the mod: **16 lines in 13 files**.
- By folder: `common/ideologies` 11, `common/law_groups` 1, `common/laws` 4.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/ideologies/cwp_character_ideologies.txt | 256 | `ideology_cwp_democratic_socialist` | `lawgroup_health_system` | exact |
| common/ideologies/cwp_character_ideologies_democratic.txt | 150 | `ideology_cwp_paternal_conservative` | `lawgroup_health_system` | exact |
| common/ideologies/cwp_movement_ideologies.txt | 133 | `ideology_cwp_democratic_socialist_movement` | `lawgroup_health_system` | exact |
| common/ideologies/interest_group_ideology_corporatist.txt | 5 | `ideology_corporatist` | `lawgroup_health_system` | exact |
| common/ideologies/interest_group_ideology_individualist.txt | 12 | `ideology_individualist` | `lawgroup_health_system` | exact |
| common/ideologies/interest_group_ideology_pious.txt | 5 | `ideology_pious` | `lawgroup_health_system` | exact |
| common/ideologies/interest_group_ideology_proletarian.txt | 31 | `ideology_proletarian` | `lawgroup_health_system` | exact |
| common/ideologies/interest_group_state_paternalism.txt | 12 | `ideology_state_paternalism` | `lawgroup_health_system` | exact |
| common/ideologies/movement_ideology_proletarian.txt | 31 | `ideology_proletarian_movement` | `lawgroup_health_system` | exact |
| common/ideologies/movement_ideology_traditionalist.txt | 19 | `ideology_traditionalist_movement` | `lawgroup_health_system` | exact |
| common/ideologies/movement_ideology_traditionalist_minoritarian.txt | 19 | `ideology_traditionalist_minoritarian_movement` | `lawgroup_health_system` | exact |
| common/law_groups/00_laws.txt | 132 | `lawgroup_health_system` | `lawgroup_health_system` | exact |
| common/laws/00_health_system.txt | 2 | `law_no_health_system` | `lawgroup_health_system` | exact |
| common/laws/00_health_system.txt | 25 | `law_charitable_health_system` | `lawgroup_health_system` | exact |
| common/laws/00_health_system.txt | 63 | `law_private_health_insurance` | `lawgroup_health_system` | exact |
| common/laws/00_health_system.txt | 93 | `law_public_health_insurance` | `lawgroup_health_system` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, live loc lines (inert text, key not redefined by the mod): 2: laws_l_english.yml:835 `lawgroup_health_system`; laws_l_english.yml:836 `lawgroup_health_system_desc`.
- Vanilla, not live: 14 lines (REPLACE in mod 1, replace_paths 13).

#### `law_no_health_system`

- In the mod: **68 lines in 55 files**.
- By folder: `common/history/countries` 36, `common/ideologies` 11, `common/laws` 1, `common/on_actions` 1, `common/scripted_effects` 8, `common/treaty_articles` 2, `events` 6, `events/law_events` 3.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/ideologies/cwp_character_ideologies.txt | 257 | `ideology_cwp_democratic_socialist` | `law_no_health_system` | exact |
| common/ideologies/cwp_character_ideologies_democratic.txt | 151 | `ideology_cwp_paternal_conservative` | `law_no_health_system` | exact |
| common/ideologies/cwp_movement_ideologies.txt | 134 | `ideology_cwp_democratic_socialist_movement` | `law_no_health_system` | exact |
| common/ideologies/interest_group_ideology_corporatist.txt | 8 | `ideology_corporatist` | `law_no_health_system` | exact |
| common/ideologies/interest_group_ideology_individualist.txt | 14 | `ideology_individualist` | `law_no_health_system` | exact |
| common/ideologies/interest_group_ideology_pious.txt | 8 | `ideology_pious` | `law_no_health_system` | exact |
| common/ideologies/interest_group_ideology_proletarian.txt | 33 | `ideology_proletarian` | `law_no_health_system` | exact |
| common/ideologies/interest_group_state_paternalism.txt | 13 | `ideology_state_paternalism` | `law_no_health_system` | exact |
| common/ideologies/movement_ideology_proletarian.txt | 33 | `ideology_proletarian_movement` | `law_no_health_system` | exact |
| common/ideologies/movement_ideology_traditionalist.txt | 22 | `ideology_traditionalist_movement` | `law_no_health_system` | exact |
| common/ideologies/movement_ideology_traditionalist_minoritarian.txt | 22 | `ideology_traditionalist_minoritarian_movement` | `law_no_health_system` | exact |
| common/laws/00_health_system.txt | 1 | `law_no_health_system` | `law_no_health_system` | exact |
| common/on_actions/00_code_on_actions.txt | 2109 | `on_country_released_as_company_subject` | `law_no_health_system` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 312, 341, 499, 531, 560, 592, 665, 867 | 8 entries: `effect_starting_laws_1946_latin_american_authoritarian_republic` ... `effect_starting_laws_1946_colonial_protectorate` | `law_no_health_system` | exact |
| common/treaty_articles/20_law_commitment.txt | 374 | `law_commitment` | `law_no_health_system` | exact |
| common/treaty_articles/zz_vanilla_treaty_article_law_commitment.txt | 346 | `REPLACE:law_commitment` | `law_no_health_system` | exact |
| events/decree_events.txt | 168, 200 | `decree_events.2` | `law_no_health_system` | exact |
| events/law_events/healthcare_laws.txt | 25 | `healthcare_laws.1` | `law_no_health_system` | exact |
| events/law_events/healthcare_laws.txt | 144 | `healthcare_laws.2` | `law_no_health_system` | exact |
| events/law_events/healthcare_laws.txt | 227 | `healthcare_laws.3` | `law_no_health_system` | exact |
| events/standard_of_living_events.txt | 73, 104 | `sol_events.1` | `law_no_health_system` | exact |
| events/standard_of_living_events.txt | 600, 636 | `sol_events.5` | `law_no_health_system` | exact |

- `common/history/countries/` (per-file line counts, 36 lines in 36 files): AFH - Afghanistan.txt 1, ALB - Albania.txt 1, AZR - Azerbaijan.txt 1, BHU - Bhutan.txt 1, BOL - Bolivia.txt 1, DAI - Vietnam.txt 1, DCR - Dominican Republic.txt 1, ECU - Ecuador.txt 1, EGY - Egypt.txt 1, ELS - El Salvador.txt 1, ETH - Ethiopia.txt 1, GUA - Guatemala.txt 1, HAI - Haiti.txt 1, HND - India.txt 1, HON - Honduras.txt 1, IDS - Indonesia.txt 1, IRQ - Iraq.txt 1, KUR - Kurdistan.txt 1, LIB - Liberia.txt 1, MGL - Mongolia.txt 1, MYM - Myanmar.txt 1, NEJ - Saudi Arabia.txt 1, NEP - Nepal.txt 1, NIC - Nicaragua.txt 1, NRK - North Korea.txt 1, OMA - Oman.txt 1, PER - Persia.txt 1, PNM - Panama.txt 1, PRC - Communist China.txt 1, ROC - Nationalist China.txt 1, STK - South Korea.txt 1, SYR - Syria.txt 1, THA - Thailand.txt 1, TIB - Tibet.txt 1, XIN - East Turkestan.txt 1, YEM - Yemen.txt 1.

- Vanilla, live script lines: **none**.
- Vanilla, live loc lines (inert text, key not redefined by the mod): 6: laws_l_english.yml:838 `law_no_health_system`; laws_l_english.yml:839 `law_no_health_system_desc`; modifiers_l_english.yml:3712 `state_pop_support_law_no_health_system_add`; modifiers_l_english.yml:3713 `state_pop_support_law_no_health_system_add_desc`; modifiers_l_english.yml:3714 `state_pop_support_law_no_health_system_mult`; modifiers_l_english.yml:3715 `state_pop_support_law_no_health_system_mult_desc`.
- Vanilla, not live: 30 lines (replace_paths 12, same-name overwrite 18).

#### `law_charitable_health_system`

- In the mod: **27 lines in 17 files**.
- By folder: `common/history/countries` 2, `common/ideologies` 11, `common/laws` 1, `common/scripted_effects` 5, `events/law_events` 6, `events/soi_events` 2.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/ideologies/cwp_character_ideologies.txt | 258 | `ideology_cwp_democratic_socialist` | `law_charitable_health_system` | exact |
| common/ideologies/cwp_character_ideologies_democratic.txt | 152 | `ideology_cwp_paternal_conservative` | `law_charitable_health_system` | exact |
| common/ideologies/cwp_movement_ideologies.txt | 135 | `ideology_cwp_democratic_socialist_movement` | `law_charitable_health_system` | exact |
| common/ideologies/interest_group_ideology_corporatist.txt | 6 | `ideology_corporatist` | `law_charitable_health_system` | exact |
| common/ideologies/interest_group_ideology_individualist.txt | 15 | `ideology_individualist` | `law_charitable_health_system` | exact |
| common/ideologies/interest_group_ideology_pious.txt | 6 | `ideology_pious` | `law_charitable_health_system` | exact |
| common/ideologies/interest_group_ideology_proletarian.txt | 34 | `ideology_proletarian` | `law_charitable_health_system` | exact |
| common/ideologies/interest_group_state_paternalism.txt | 15 | `ideology_state_paternalism` | `law_charitable_health_system` | exact |
| common/ideologies/movement_ideology_proletarian.txt | 34 | `ideology_proletarian_movement` | `law_charitable_health_system` | exact |
| common/ideologies/movement_ideology_traditionalist.txt | 20 | `ideology_traditionalist_movement` | `law_charitable_health_system` | exact |
| common/ideologies/movement_ideology_traditionalist_minoritarian.txt | 20 | `ideology_traditionalist_minoritarian_movement` | `law_charitable_health_system` | exact |
| common/laws/00_health_system.txt | 24 | `law_charitable_health_system` | `law_charitable_health_system` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 229 | `effect_starting_laws_1946_fascist_corporatist_state` | `law_charitable_health_system` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 272 | `effect_starting_laws_1946_latin_american_constitutional_republic` | `law_charitable_health_system` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 801 | `effect_starting_laws_1946_colonial_settler` | `law_charitable_health_system` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 834 | `effect_starting_laws_1946_colonial_plantation` | `law_charitable_health_system` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 899 | `effect_starting_laws_1946_colonial_entrepot` | `law_charitable_health_system` | exact |
| events/law_events/healthcare_laws.txt | 27 | `healthcare_laws.1` | `law_charitable_health_system` | exact |
| events/law_events/healthcare_laws.txt | 146 | `healthcare_laws.2` | `law_charitable_health_system` | exact |
| events/law_events/healthcare_laws.txt | 229 | `healthcare_laws.3` | `law_charitable_health_system` | exact |
| events/law_events/healthcare_laws.txt | 305 | `healthcare_laws.4` | `law_charitable_health_system` | exact |
| events/law_events/healthcare_laws.txt | 372 | `healthcare_laws.5` | `law_charitable_health_system` | exact |
| events/law_events/healthcare_laws.txt | 497 | `healthcare_laws.6` | `law_charitable_health_system` | exact |
| events/soi_events/00_lobbies_events_03.txt | 518, 550 | `lobby_events.32` | `law_charitable_health_system` | exact |

- `common/history/countries/` (per-file line counts, 2 lines in 2 files): IDS - Indonesia.txt 1, PHI - Philippines.txt 1.

- Vanilla, **live script lines: 5**.

| File | Line | Entry | Token | How to neutralise |
|---|---|---|---|---|
| common/amendments/00_amendments_enactment_04.txt | 134, 160 | `amendment_religious_workhouses` | `law_charitable_health_system` | REPLACE in zz_vanilla_amendments.txt, zz_vanilla_unwanted_amendments.txt |
| events/law_events/theocracy.txt | 14, 159, 176 | `theocracy.1` | `law_charitable_health_system` | events: no keywords, same-name overwrite of the file |

- Vanilla, live loc lines (inert text, key not redefined by the mod): 6: laws_l_english.yml:840 `law_charitable_health_system`; laws_l_english.yml:841 `law_charitable_health_system_desc`; modifiers_l_english.yml:3717 `state_pop_support_law_charitable_health_system_add`; modifiers_l_english.yml:3718 `state_pop_support_law_charitable_health_system_add_desc`; modifiers_l_english.yml:3719 `state_pop_support_law_charitable_health_system_mult`; modifiers_l_english.yml:3720 `state_pop_support_law_charitable_health_system_mult_desc`.
- Vanilla, not live: 24 lines (REPLACE in mod 1, replace_paths 15, same-name overwrite 8).

#### `law_private_health_insurance`

- In the mod: **25 lines in 14 files**.
- By folder: `common/ideologies` 11, `common/laws` 2, `common/scripted_effects` 5, `events/law_events` 7.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/ideologies/cwp_character_ideologies.txt | 259 | `ideology_cwp_democratic_socialist` | `law_private_health_insurance` | exact |
| common/ideologies/cwp_character_ideologies_democratic.txt | 153 | `ideology_cwp_paternal_conservative` | `law_private_health_insurance` | exact |
| common/ideologies/cwp_movement_ideologies.txt | 136 | `ideology_cwp_democratic_socialist_movement` | `law_private_health_insurance` | exact |
| common/ideologies/interest_group_ideology_corporatist.txt | 9 | `ideology_corporatist` | `law_private_health_insurance` | exact |
| common/ideologies/interest_group_ideology_individualist.txt | 13 | `ideology_individualist` | `law_private_health_insurance` | exact |
| common/ideologies/interest_group_ideology_pious.txt | 9 | `ideology_pious` | `law_private_health_insurance` | exact |
| common/ideologies/interest_group_ideology_proletarian.txt | 32 | `ideology_proletarian` | `law_private_health_insurance` | exact |
| common/ideologies/interest_group_state_paternalism.txt | 14 | `ideology_state_paternalism` | `law_private_health_insurance` | exact |
| common/ideologies/movement_ideology_proletarian.txt | 32 | `ideology_proletarian_movement` | `law_private_health_insurance` | exact |
| common/ideologies/movement_ideology_traditionalist.txt | 23 | `ideology_traditionalist_movement` | `law_private_health_insurance` | exact |
| common/ideologies/movement_ideology_traditionalist_minoritarian.txt | 23 | `ideology_traditionalist_minoritarian_movement` | `law_private_health_insurance` | exact |
| common/laws/00_health_system.txt | 47 | `law_charitable_health_system` | `law_private_health_insurance` | exact |
| common/laws/00_health_system.txt | 62 | `law_private_health_insurance` | `law_private_health_insurance` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 17 | `effect_starting_laws_1946_liberal_republic` | `law_private_health_insurance` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 59 | `effect_starting_laws_1946_parliamentary_monarchy` | `law_private_health_insurance` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 372 | `effect_starting_laws_1946_settler_dominion` | `law_private_health_insurance` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 414 | `effect_starting_laws_1946_apartheid_settler_state` | `law_private_health_insurance` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 694 | `effect_starting_laws_1946_postwar_military_occupation` | `law_private_health_insurance` | exact |
| events/law_events/healthcare_laws.txt | 28, 106 | `healthcare_laws.1` | `law_private_health_insurance` | exact |
| events/law_events/healthcare_laws.txt | 147 | `healthcare_laws.2` | `law_private_health_insurance` | exact |
| events/law_events/healthcare_laws.txt | 230 | `healthcare_laws.3` | `law_private_health_insurance` | exact |
| events/law_events/healthcare_laws.txt | 306 | `healthcare_laws.4` | `law_private_health_insurance` | exact |
| events/law_events/healthcare_laws.txt | 373 | `healthcare_laws.5` | `law_private_health_insurance` | exact |
| events/law_events/healthcare_laws.txt | 498 | `healthcare_laws.6` | `law_private_health_insurance` | exact |

- Vanilla, live script lines: **none**.
- Vanilla, live loc lines (inert text, key not redefined by the mod): 6: laws_l_english.yml:842 `law_private_health_insurance`; laws_l_english.yml:843 `law_private_health_insurance_desc`; modifiers_l_english.yml:3722 `state_pop_support_law_private_health_insurance_add`; modifiers_l_english.yml:3723 `state_pop_support_law_private_health_insurance_add_desc`; modifiers_l_english.yml:3724 `state_pop_support_law_private_health_insurance_mult`; modifiers_l_english.yml:3725 `state_pop_support_law_private_health_insurance_mult_desc`.
- Vanilla, not live: 18 lines (REPLACE in mod 1, replace_paths 10, same-name overwrite 7).

#### `law_public_health_insurance`

- In the mod: **45 lines in 26 files**.
- By folder: `common/history/countries` 3, `common/ideologies` 14, `common/journal_entries` 2, `common/laws` 2, `common/parties` 1, `common/political_movements` 4, `common/script_values` 2, `common/scripted_effects` 7, `common/scripted_triggers` 2, `events/law_events` 8.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/ideologies/cwp_character_ideologies.txt | 260, 295, 311 | `ideology_cwp_democratic_socialist` | `law_public_health_insurance` | exact |
| common/ideologies/cwp_character_ideologies_democratic.txt | 154, 185 | `ideology_cwp_paternal_conservative` | `law_public_health_insurance` | exact |
| common/ideologies/cwp_movement_ideologies.txt | 137 | `ideology_cwp_democratic_socialist_movement` | `law_public_health_insurance` | exact |
| common/ideologies/interest_group_ideology_corporatist.txt | 7 | `ideology_corporatist` | `law_public_health_insurance` | exact |
| common/ideologies/interest_group_ideology_individualist.txt | 16 | `ideology_individualist` | `law_public_health_insurance` | exact |
| common/ideologies/interest_group_ideology_pious.txt | 7 | `ideology_pious` | `law_public_health_insurance` | exact |
| common/ideologies/interest_group_ideology_proletarian.txt | 35 | `ideology_proletarian` | `law_public_health_insurance` | exact |
| common/ideologies/interest_group_state_paternalism.txt | 16 | `ideology_state_paternalism` | `law_public_health_insurance` | exact |
| common/ideologies/movement_ideology_proletarian.txt | 35 | `ideology_proletarian_movement` | `law_public_health_insurance` | exact |
| common/ideologies/movement_ideology_traditionalist.txt | 21 | `ideology_traditionalist_movement` | `law_public_health_insurance` | exact |
| common/ideologies/movement_ideology_traditionalist_minoritarian.txt | 21 | `ideology_traditionalist_minoritarian_movement` | `law_public_health_insurance` | exact |
| common/journal_entries/00_communism.txt | 865 | `je_social_revolution` | `law_public_health_insurance` | exact |
| common/journal_entries/zz_vanilla_journal_entries.txt | 964 | `REPLACE:je_social_revolution` | `law_public_health_insurance` | exact |
| common/laws/00_health_system.txt | 48 | `law_charitable_health_system` | `law_public_health_insurance` | exact |
| common/laws/00_health_system.txt | 92 | `law_public_health_insurance` | `law_public_health_insurance` | exact |
| common/parties/conservative_party.txt | 330 | `conservative_party` | `law_public_health_insurance` | exact |
| common/political_movements/00_ideological_movements.txt | 2015 | `movement_labor` | `law_public_health_insurance` | exact |
| common/political_movements/cwp_cold_war_movements.txt | 257, 267 | `movement_cwp_democratic_socialist` | `law_public_health_insurance` | exact |
| common/political_movements/zz_vanilla_ideological_political_movements.txt | 2076 | `REPLACE:movement_labor` | `law_public_health_insurance` | exact |
| common/script_values/ip5_je_values.txt | 202 | `journal_entry_public_health_institution_coverage` | `law_public_health_insurance` | exact |
| common/script_values/ip5_je_values.txt | 367 | `reform_or_revolution_map_country_contribution_value` | `law_public_health_insurance` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 102, 144, 186, 457, 622, 739, 770 | 7 entries: `effect_starting_laws_1946_social_democracy` ... `effect_starting_laws_1946_peoples_democracy_coalition` | `law_public_health_insurance` | exact |
| common/scripted_triggers/00_ai_triggers.txt | 221 | `ai_has_enact_weight_modifier_journal_entries` | `law_public_health_insurance` | exact |
| common/scripted_triggers/zz_vanilla_scripted_triggers.txt | 857 | `REPLACE:ai_has_enact_weight_modifier_journal_entries` | `law_public_health_insurance` | exact |
| events/law_events/healthcare_laws.txt | 29 | `healthcare_laws.1` | `law_public_health_insurance` | exact |
| events/law_events/healthcare_laws.txt | 148 | `healthcare_laws.2` | `law_public_health_insurance` | exact |
| events/law_events/healthcare_laws.txt | 231 | `healthcare_laws.3` | `law_public_health_insurance` | exact |
| events/law_events/healthcare_laws.txt | 308 | `healthcare_laws.4` | `law_public_health_insurance` | exact |
| events/law_events/healthcare_laws.txt | 375, 382, 404 | `healthcare_laws.5` | `law_public_health_insurance` | exact |
| events/law_events/healthcare_laws.txt | 500 | `healthcare_laws.6` | `law_public_health_insurance` | exact |

- `common/history/countries/` (per-file line counts, 3 lines in 3 files): AOZ - American Occupation Zone.txt 1, BOZ - British Occupation Zone.txt 1, FOZ - French Occupation Zone.txt 1.

- Vanilla, live script lines: **none**.
- Vanilla, live loc lines (inert text, key not redefined by the mod): 8: ip5_04_l_english.yml:53 `REFORM_OR_REVOLUTION_HEALTH_TT`; ip5_04_l_english.yml:91 `REFORM_OR_REVOLUTION_COUNTRY_HEALTH_TT`; laws_l_english.yml:844 `law_public_health_insurance`; laws_l_english.yml:845 `law_public_health_insurance_desc`; modifiers_l_english.yml:3727 `state_pop_support_law_public_health_insurance_add`; modifiers_l_english.yml:3728 `state_pop_support_law_public_health_insurance_add_desc`; modifiers_l_english.yml:3729 `state_pop_support_law_public_health_insurance_mult`; modifiers_l_english.yml:3730 `state_pop_support_law_public_health_insurance_mult_desc`.
- Vanilla, not live: 26 lines (REPLACE in mod 1, replace_paths 12, same-name overwrite 13).

### `lawgroup_education_system`

#### `lawgroup_education_system`

- In the mod: **28 lines in 21 files**.
- By folder: `common/ideologies` 20, `common/law_groups` 1, `common/laws` 7.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/ideologies/character_ideology_corporatist_leader.txt | 16 | `ideology_corporatist_leader` | `lawgroup_education_system` | exact |
| common/ideologies/character_ideology_modernizer_leader.txt | 39 | `ideology_modernizer_leader` | `lawgroup_education_system` | exact |
| common/ideologies/character_ideology_radical.txt | 41 | `ideology_radical` | `lawgroup_education_system` | exact |
| common/ideologies/character_ideology_utilitarian_leader.txt | 13 | `ideology_utilitarian_leader` | `lawgroup_education_system` | exact |
| common/ideologies/cwp_character_ideologies.txt | 672 | `ideology_cwp_african_socialist` | `lawgroup_education_system` | exact |
| common/ideologies/cwp_interest_group_ideologies.txt | 166 | `ideology_cwp_cooperative_agrarianism` | `lawgroup_education_system` | exact |
| common/ideologies/cwp_interest_group_ideologies.txt | 228 | `ideology_cwp_professional_managerial` | `lawgroup_education_system` | exact |
| common/ideologies/interest_group_ideology_anti_clerical.txt | 12 | `ideology_anti_clerical` | `lawgroup_education_system` | exact |
| common/ideologies/interest_group_ideology_corporatist.txt | 12 | `ideology_corporatist` | `lawgroup_education_system` | exact |
| common/ideologies/interest_group_ideology_individualist.txt | 19 | `ideology_individualist` | `lawgroup_education_system` | exact |
| common/ideologies/interest_group_ideology_oligarchic.txt | 28 | `ideology_oligarchic` | `lawgroup_education_system` | exact |
| common/ideologies/interest_group_ideology_pious.txt | 12 | `ideology_pious` | `lawgroup_education_system` | exact |
| common/ideologies/interest_group_state_paternalism.txt | 5 | `ideology_state_paternalism` | `lawgroup_education_system` | exact |
| common/ideologies/movement_ideology_corporatist.txt | 14 | `ideology_corporatist_movement` | `lawgroup_education_system` | exact |
| common/ideologies/movement_ideology_modernizer.txt | 55 | `ideology_modernizer_movement` | `lawgroup_education_system` | exact |
| common/ideologies/movement_ideology_national_liberal.txt | 30 | `ideology_national_liberal_movement` | `lawgroup_education_system` | exact |
| common/ideologies/movement_ideology_radical.txt | 39 | `ideology_radical_movement` | `lawgroup_education_system` | exact |
| common/ideologies/movement_ideology_traditionalist.txt | 26 | `ideology_traditionalist_movement` | `lawgroup_education_system` | exact |
| common/ideologies/movement_ideology_traditionalist_minoritarian.txt | 26 | `ideology_traditionalist_minoritarian_movement` | `lawgroup_education_system` | exact |
| common/ideologies/movement_ideology_utilitarian.txt | 11 | `ideology_utilitarian_movement` | `lawgroup_education_system` | exact |
| common/law_groups/00_laws.txt | 126 | `lawgroup_education_system` | `lawgroup_education_system` | exact |
| common/laws/00_education_system.txt | 2 | `law_no_schools` | `lawgroup_education_system` | exact |
| common/laws/00_education_system.txt | 37 | `law_religious_schools` | `lawgroup_education_system` | exact |
| common/laws/00_education_system.txt | 114 | `law_private_schools` | `lawgroup_education_system` | exact |
| common/laws/00_education_system.txt | 188 | `law_public_schools` | `lawgroup_education_system` | exact |
| common/laws/00_education_system.txt | 67 | `law_religious_schools` | `country_can_impose_same_lawgroup_education_system_in_power_bloc_bool` | derived |
| common/laws/00_education_system.txt | 141 | `law_private_schools` | `country_can_impose_same_lawgroup_education_system_in_power_bloc_bool` | derived |
| common/laws/00_education_system.txt | 216 | `law_public_schools` | `country_can_impose_same_lawgroup_education_system_in_power_bloc_bool` | derived |

- Vanilla, **live script lines: 4**.

| File | Line | Entry | Token | How to neutralise |
|---|---|---|---|---|
| common/modifier_type_definitions/02_modifier_types_rules.txt | 20 | `country_can_impose_same_lawgroup_education_system_in_power_bloc_bool` | `country_can_impose_same_lawgroup_education_system_in_power_bloc_bool` | no zz_vanilla file; mod already REPLACEs entries of this folder in cwp_building_modifier_types.txt, cwp_country_culture_cultural_acceptance_modifier_types.txt (+8 more) |
| common/power_bloc_principles/00_power_bloc_principles.txt | 308 | `principle_advanced_research_1` | `country_can_impose_same_lawgroup_education_system_in_power_bloc_bool` | REPLACE in zz_vanilla_power_bloc_principles.txt |
| common/power_bloc_principles/00_power_bloc_principles.txt | 345 | `principle_advanced_research_2` | `country_can_impose_same_lawgroup_education_system_in_power_bloc_bool` | REPLACE in zz_vanilla_power_bloc_principles.txt |
| common/power_bloc_principles/00_power_bloc_principles.txt | 373 | `principle_advanced_research_3` | `country_can_impose_same_lawgroup_education_system_in_power_bloc_bool` | REPLACE in zz_vanilla_power_bloc_principles.txt |

- Vanilla, live loc lines (inert text, key not redefined by the mod): 4: laws_l_english.yml:820 `lawgroup_education_system`; laws_l_english.yml:821 `lawgroup_education_system_desc`; modifiers_l_english.yml:2363 `country_can_impose_same_lawgroup_education_system_in_power_bloc_bool`; modifiers_l_english.yml:2364 `country_can_impose_same_lawgroup_education_system_in_power_bloc_bool_desc`.
- Vanilla, not live: 38 lines (replace_paths 38).

#### `law_no_schools`

- In the mod: **71 lines in 55 files**.
- By folder: `common/history/countries` 19, `common/ideologies` 20, `common/laws` 10, `common/on_actions` 1, `common/parties` 3, `common/script_values` 1, `common/scripted_effects` 7, `common/scripted_triggers` 3, `common/treaty_articles` 2, `events` 2, `events/agitators_events` 1, `events/law_events` 2.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/ideologies/character_ideology_corporatist_leader.txt | 20 | `ideology_corporatist_leader` | `law_no_schools` | exact |
| common/ideologies/character_ideology_modernizer_leader.txt | 43 | `ideology_modernizer_leader` | `law_no_schools` | exact |
| common/ideologies/character_ideology_radical.txt | 44 | `ideology_radical` | `law_no_schools` | exact |
| common/ideologies/character_ideology_utilitarian_leader.txt | 17 | `ideology_utilitarian_leader` | `law_no_schools` | exact |
| common/ideologies/cwp_character_ideologies.txt | 673 | `ideology_cwp_african_socialist` | `law_no_schools` | exact |
| common/ideologies/cwp_interest_group_ideologies.txt | 167 | `ideology_cwp_cooperative_agrarianism` | `law_no_schools` | exact |
| common/ideologies/cwp_interest_group_ideologies.txt | 229 | `ideology_cwp_professional_managerial` | `law_no_schools` | exact |
| common/ideologies/interest_group_ideology_anti_clerical.txt | 15 | `ideology_anti_clerical` | `law_no_schools` | exact |
| common/ideologies/interest_group_ideology_corporatist.txt | 14 | `ideology_corporatist` | `law_no_schools` | exact |
| common/ideologies/interest_group_ideology_individualist.txt | 23 | `ideology_individualist` | `law_no_schools` | exact |
| common/ideologies/interest_group_ideology_oligarchic.txt | 30 | `ideology_oligarchic` | `law_no_schools` | exact |
| common/ideologies/interest_group_ideology_pious.txt | 14 | `ideology_pious` | `law_no_schools` | exact |
| common/ideologies/interest_group_state_paternalism.txt | 6 | `ideology_state_paternalism` | `law_no_schools` | exact |
| common/ideologies/movement_ideology_corporatist.txt | 18 | `ideology_corporatist_movement` | `law_no_schools` | exact |
| common/ideologies/movement_ideology_modernizer.txt | 59 | `ideology_modernizer_movement` | `law_no_schools` | exact |
| common/ideologies/movement_ideology_national_liberal.txt | 33 | `ideology_national_liberal_movement` | `law_no_schools` | exact |
| common/ideologies/movement_ideology_radical.txt | 42 | `ideology_radical_movement` | `law_no_schools` | exact |
| common/ideologies/movement_ideology_traditionalist.txt | 28 | `ideology_traditionalist_movement` | `law_no_schools` | exact |
| common/ideologies/movement_ideology_traditionalist_minoritarian.txt | 28 | `ideology_traditionalist_minoritarian_movement` | `law_no_schools` | exact |
| common/ideologies/movement_ideology_utilitarian.txt | 15 | `ideology_utilitarian_movement` | `law_no_schools` | exact |
| common/laws/00_childrens_rights.txt | 82 | `law_compulsory_primary_school` | `law_no_schools` | exact |
| common/laws/00_education_system.txt | 1 | `law_no_schools` | `law_no_schools` | exact |
| common/laws/00_education_system.txt | 84, 104 | `law_religious_schools` | `law_no_schools` | exact |
| common/laws/00_education_system.txt | 158, 178 | `law_private_schools` | `law_no_schools` | exact |
| common/laws/00_education_system.txt | 233, 253 | `law_public_schools` | `law_no_schools` | exact |
| common/laws/00_education_system.txt | 16 | `law_no_schools` | `country_disallow_law_no_schools_bool` | derived |
| common/laws/00_education_system.txt | 17 | `law_no_schools` | `disallow_law_no_schools_tt` | derived |
| common/on_actions/00_code_on_actions.txt | 2108 | `on_country_released_as_company_subject` | `law_no_schools` | exact |
| common/parties/free_trade_party.txt | 301 | `free_trade_party` | `law_no_schools` | exact |
| common/parties/liberal_party.txt | 364 | `liberal_party` | `law_no_schools` | exact |
| common/parties/social_democrats_party.txt | 456 | `social_democrat_party` | `law_no_schools` | exact |
| common/script_values/zz_vanilla_script_values.txt | 1068 | `REPLACE:ideology_radical_disfavoured_laws` | `law_no_schools` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 311, 340, 498, 530, 559, 591, 664 | 7 entries: `effect_starting_laws_1946_latin_american_authoritarian_republic` ... `effect_starting_laws_1946_south_asian_dominion` | `law_no_schools` | exact |
| common/scripted_triggers/00_ip4_victoria_scripted_triggers.txt | 317 | `country_has_laws_in_need_of_modernization` | `law_no_schools` | exact |
| common/scripted_triggers/05_tsarpoints_scripted_triggers.txt | 731 | `je_tsarpoints_ai_wants_law` | `law_no_schools` | exact |
| common/scripted_triggers/zz_vanilla_scripted_triggers.txt | 140 | `REPLACE:country_has_laws_in_need_of_modernization` | `law_no_schools` | exact |
| common/treaty_articles/20_law_commitment.txt | 373 | `law_commitment` | `law_no_schools` | exact |
| common/treaty_articles/zz_vanilla_treaty_article_law_commitment.txt | 345 | `REPLACE:law_commitment` | `law_no_schools` | exact |
| events/agitators_events/revolution_events_02.txt | 5782 | `revolution_pulse_events.34` | `law_no_schools` | exact |
| events/cwp_red_scare_events.txt | 101 | `cwp_rs.3` | `law_no_schools` | exact |
| events/ig_petitions.txt | 400 | `ig_petitions.13` | `law_no_schools` | exact |
| events/law_events/children_rights_events.txt | 494 | `children_rights_events.5` | `law_no_schools` | exact |
| events/law_events/children_rights_events.txt | 591 | `children_rights_events.6` | `law_no_schools` | exact |

- `common/history/countries/` (per-file line counts, 19 lines in 19 files): AFH - Afghanistan.txt 1, BHU - Bhutan.txt 1, BOL - Bolivia.txt 1, DAI - Vietnam.txt 1, ELS - El Salvador.txt 1, ETH - Ethiopia.txt 1, GUA - Guatemala.txt 1, HAI - Haiti.txt 1, HON - Honduras.txt 1, IDS - Indonesia.txt 1, KUR - Kurdistan.txt 1, LIB - Liberia.txt 1, NEJ - Saudi Arabia.txt 1, NEP - Nepal.txt 1, NIC - Nicaragua.txt 1, OMA - Oman.txt 1, TIB - Tibet.txt 1, XIN - East Turkestan.txt 1, YEM - Yemen.txt 1.

- Vanilla, **live script lines: 6**.

| File | Line | Entry | Token | How to neutralise |
|---|---|---|---|---|
| common/modifier_type_definitions/02_modifier_types_rules.txt | 45 | `country_disallow_law_no_schools_bool` | `country_disallow_law_no_schools_bool` | no zz_vanilla file; mod already REPLACEs entries of this folder in cwp_building_modifier_types.txt, cwp_country_culture_cultural_acceptance_modifier_types.txt (+8 more) |
| common/power_bloc_principles/00_power_bloc_principles.txt | 304 | `principle_advanced_research_1` | `country_disallow_law_no_schools_bool` | REPLACE in zz_vanilla_power_bloc_principles.txt |
| common/power_bloc_principles/00_power_bloc_principles.txt | 341 | `principle_advanced_research_2` | `country_disallow_law_no_schools_bool` | REPLACE in zz_vanilla_power_bloc_principles.txt |
| common/power_bloc_principles/00_power_bloc_principles.txt | 369 | `principle_advanced_research_3` | `country_disallow_law_no_schools_bool` | REPLACE in zz_vanilla_power_bloc_principles.txt |
| common/script_values/ideology_values.txt | 1477 | `ideology_corporatist_leader_disfavoured_laws` | `law_no_schools` | REPLACE in zz_vanilla_script_values.txt |
| common/scripted_buttons/06_philippines_buttons.txt | 29 | `je_philippines_main_ilustrado_button` | `law_no_schools` | REPLACE in zz_vanilla_scripted_buttons.txt |

- Vanilla, live loc lines (inert text, key not redefined by the mod): 10: laws_l_english.yml:823 `law_no_schools`; laws_l_english.yml:824 `law_no_schools_desc`; modifiers_l_english.yml:2374 `country_disallow_law_no_schools_bool`; modifiers_l_english.yml:2375 `country_disallow_law_no_schools_bool_desc`; modifiers_l_english.yml:2381 `disallow_law_no_schools_tt`; modifiers_l_english.yml:2382 `disallow_law_no_schools_breakdown_tt`; modifiers_l_english.yml:3642 `state_pop_support_law_no_schools_add`; modifiers_l_english.yml:3643 `state_pop_support_law_no_schools_add_desc`; modifiers_l_english.yml:3644 `state_pop_support_law_no_schools_mult`; modifiers_l_english.yml:3645 `state_pop_support_law_no_schools_mult_desc`.
- Vanilla, not live: 75 lines (REPLACE in mod 1, replace_paths 61, same-name overwrite 13).

#### `law_religious_schools`

- In the mod: **46 lines in 32 files**.
- By folder: `common/ideologies` 22, `common/interest_groups` 1, `common/laws` 3, `common/on_actions` 1, `common/parties` 3, `common/script_values` 2, `common/scripted_buttons` 2, `common/scripted_effects` 5, `common/scripted_triggers` 2, `events` 1, `events/law_events` 2, `events/soi_events` 2.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/ideologies/character_ideology_corporatist_leader.txt | 18, 44, 59 | `ideology_corporatist_leader` | `law_religious_schools` | exact |
| common/ideologies/character_ideology_modernizer_leader.txt | 42 | `ideology_modernizer_leader` | `law_religious_schools` | exact |
| common/ideologies/character_ideology_radical.txt | 45 | `ideology_radical` | `law_religious_schools` | exact |
| common/ideologies/character_ideology_utilitarian_leader.txt | 16 | `ideology_utilitarian_leader` | `law_religious_schools` | exact |
| common/ideologies/cwp_character_ideologies.txt | 674 | `ideology_cwp_african_socialist` | `law_religious_schools` | exact |
| common/ideologies/cwp_interest_group_ideologies.txt | 168 | `ideology_cwp_cooperative_agrarianism` | `law_religious_schools` | exact |
| common/ideologies/cwp_interest_group_ideologies.txt | 230 | `ideology_cwp_professional_managerial` | `law_religious_schools` | exact |
| common/ideologies/interest_group_ideology_anti_clerical.txt | 16 | `ideology_anti_clerical` | `law_religious_schools` | exact |
| common/ideologies/interest_group_ideology_corporatist.txt | 13 | `ideology_corporatist` | `law_religious_schools` | exact |
| common/ideologies/interest_group_ideology_individualist.txt | 22 | `ideology_individualist` | `law_religious_schools` | exact |
| common/ideologies/interest_group_ideology_oligarchic.txt | 29 | `ideology_oligarchic` | `law_religious_schools` | exact |
| common/ideologies/interest_group_ideology_pious.txt | 13 | `ideology_pious` | `law_religious_schools` | exact |
| common/ideologies/interest_group_state_paternalism.txt | 8 | `ideology_state_paternalism` | `law_religious_schools` | exact |
| common/ideologies/movement_ideology_corporatist.txt | 16 | `ideology_corporatist_movement` | `law_religious_schools` | exact |
| common/ideologies/movement_ideology_modernizer.txt | 58 | `ideology_modernizer_movement` | `law_religious_schools` | exact |
| common/ideologies/movement_ideology_national_liberal.txt | 34 | `ideology_national_liberal_movement` | `law_religious_schools` | exact |
| common/ideologies/movement_ideology_radical.txt | 43 | `ideology_radical_movement` | `law_religious_schools` | exact |
| common/ideologies/movement_ideology_traditionalist.txt | 27 | `ideology_traditionalist_movement` | `law_religious_schools` | exact |
| common/ideologies/movement_ideology_traditionalist_minoritarian.txt | 27 | `ideology_traditionalist_minoritarian_movement` | `law_religious_schools` | exact |
| common/ideologies/movement_ideology_utilitarian.txt | 14 | `ideology_utilitarian_movement` | `law_religious_schools` | exact |
| common/interest_groups/cwp_devout.txt | 150 | `ig_devout` | `law_religious_schools` | exact |
| common/laws/00_education_system.txt | 36, 94, 102 | `law_religious_schools` | `law_religious_schools` | exact |
| common/on_actions/00_code_on_actions.txt | 2940 | `on_law_enactment_pass` | `law_religious_schools` | exact |
| common/parties/free_trade_party.txt | 302 | `free_trade_party` | `law_religious_schools` | exact |
| common/parties/liberal_party.txt | 363 | `liberal_party` | `law_religious_schools` | exact |
| common/parties/social_democrats_party.txt | 455 | `social_democrat_party` | `law_religious_schools` | exact |
| common/script_values/zz_vanilla_script_values.txt | 884 | `REPLACE:ideology_corporatist_leader_favoured_laws` | `law_religious_schools` | exact |
| common/script_values/zz_vanilla_script_values.txt | 1067 | `REPLACE:ideology_radical_disfavoured_laws` | `law_religious_schools` | exact |
| common/scripted_buttons/05_austria_buttons.txt | 351, 354 | `austrian_neo_absolutism_papal_concordat_button` | `law_religious_schools` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 228 | `effect_starting_laws_1946_fascist_corporatist_state` | `law_religious_schools` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 413 | `effect_starting_laws_1946_apartheid_settler_state` | `law_religious_schools` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 800 | `effect_starting_laws_1946_colonial_settler` | `law_religious_schools` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 833 | `effect_starting_laws_1946_colonial_plantation` | `law_religious_schools` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 866 | `effect_starting_laws_1946_colonial_protectorate` | `law_religious_schools` | exact |
| common/scripted_triggers/00_scripted_triggers.txt | 104 | `country_has_education_system` | `law_religious_schools` | exact |
| common/scripted_triggers/00_scripted_triggers.txt | 897 | `law_can_hurt_minorities` | `law_religious_schools` | exact |
| events/ig_petitions.txt | 401 | `ig_petitions.13` | `law_religious_schools` | exact |
| events/law_events/children_rights_events.txt | 488 | `children_rights_events.5` | `law_religious_schools` | exact |
| events/law_events/children_rights_events.txt | 586 | `children_rights_events.6` | `law_religious_schools` | exact |
| events/soi_events/00_lobbies_events_03.txt | 519, 551 | `lobby_events.32` | `law_religious_schools` | exact |

- Vanilla, **live script lines: 15**.

| File | Line | Entry | Token | How to neutralise |
|---|---|---|---|---|
| common/amendments/00_amendments_enactment_04.txt | 93, 119 | `amendment_ragged_schools` | `law_religious_schools` | REPLACE in zz_vanilla_amendments.txt, zz_vanilla_unwanted_amendments.txt |
| common/amendments/00_amendments_enactment_04.txt | 739 | `amendment_prussian_education` | `law_religious_schools` | REPLACE in zz_vanilla_amendments.txt, zz_vanilla_unwanted_amendments.txt |
| common/amendments/00_amendments_enactment_04.txt | 818 | `amendment_single_sex_education` | `law_religious_schools` | REPLACE in zz_vanilla_amendments.txt, zz_vanilla_unwanted_amendments.txt |
| common/amendments/00_amendments_enactment_04.txt | 1477 | `amendment_provided_school_supplies` | `law_religious_schools` | REPLACE in zz_vanilla_amendments.txt, zz_vanilla_unwanted_amendments.txt |
| common/amendments/00_amendments_enactment_04.txt | 1521 | `amendment_unfunded_school_supplies` | `law_religious_schools` | REPLACE in zz_vanilla_amendments.txt, zz_vanilla_unwanted_amendments.txt |
| common/amendments/00_amendments_enactment_04.txt | 1711, 1738 | `amendment_church_organised_schools` | `law_religious_schools` | REPLACE in zz_vanilla_amendments.txt, zz_vanilla_unwanted_amendments.txt |
| common/scripted_effects/00_political_setup.txt | 33 | `effect_starting_politics_conservative` | `law_religious_schools` | REPLACE in zz_vanilla_scripted_effects.txt |
| events/law_events/education_laws.txt | 28 | `education_laws.1` | `law_religious_schools` | events: no keywords, same-name overwrite of the file |
| events/law_events/education_laws.txt | 99 | `education_laws.2` | `law_religious_schools` | events: no keywords, same-name overwrite of the file |
| events/law_events/education_laws.txt | 182 | `education_laws.3` | `law_religious_schools` | events: no keywords, same-name overwrite of the file |
| events/law_events/law_events.txt | 254 | `law_events.6` | `law_religious_schools` | events: no keywords, same-name overwrite of the file |
| events/law_events/theocracy.txt | 24, 166 | `theocracy.1` | `law_religious_schools` | events: no keywords, same-name overwrite of the file |

- Vanilla, live loc lines (inert text, key not redefined by the mod): 7: interfaces_l_english.yml:5466 `RELIGIOUS_SCHOOLS_LAW`; laws_l_english.yml:825 `law_religious_schools`; laws_l_english.yml:826 `law_religious_schools_desc`; modifiers_l_english.yml:3647 `state_pop_support_law_religious_schools_add`; modifiers_l_english.yml:3648 `state_pop_support_law_religious_schools_add_desc`; modifiers_l_english.yml:3649 `state_pop_support_law_religious_schools_mult`; modifiers_l_english.yml:3650 `state_pop_support_law_religious_schools_mult_desc`.
- Vanilla, not live: 78 lines (REPLACE in mod 2, replace_paths 63, same-name overwrite 13).

#### `law_private_schools`

- In the mod: **28 lines in 24 files**.
- By folder: `common/ideologies` 20, `common/laws` 3, `common/on_actions` 1, `common/scripted_effects` 1, `common/scripted_triggers` 2, `events` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/ideologies/character_ideology_corporatist_leader.txt | 19 | `ideology_corporatist_leader` | `law_private_schools` | exact |
| common/ideologies/character_ideology_modernizer_leader.txt | 41 | `ideology_modernizer_leader` | `law_private_schools` | exact |
| common/ideologies/character_ideology_radical.txt | 43 | `ideology_radical` | `law_private_schools` | exact |
| common/ideologies/character_ideology_utilitarian_leader.txt | 15 | `ideology_utilitarian_leader` | `law_private_schools` | exact |
| common/ideologies/cwp_character_ideologies.txt | 675 | `ideology_cwp_african_socialist` | `law_private_schools` | exact |
| common/ideologies/cwp_interest_group_ideologies.txt | 169 | `ideology_cwp_cooperative_agrarianism` | `law_private_schools` | exact |
| common/ideologies/cwp_interest_group_ideologies.txt | 231 | `ideology_cwp_professional_managerial` | `law_private_schools` | exact |
| common/ideologies/interest_group_ideology_anti_clerical.txt | 14 | `ideology_anti_clerical` | `law_private_schools` | exact |
| common/ideologies/interest_group_ideology_corporatist.txt | 16 | `ideology_corporatist` | `law_private_schools` | exact |
| common/ideologies/interest_group_ideology_individualist.txt | 20 | `ideology_individualist` | `law_private_schools` | exact |
| common/ideologies/interest_group_ideology_oligarchic.txt | 32 | `ideology_oligarchic` | `law_private_schools` | exact |
| common/ideologies/interest_group_ideology_pious.txt | 16 | `ideology_pious` | `law_private_schools` | exact |
| common/ideologies/interest_group_state_paternalism.txt | 7 | `ideology_state_paternalism` | `law_private_schools` | exact |
| common/ideologies/movement_ideology_corporatist.txt | 17 | `ideology_corporatist_movement` | `law_private_schools` | exact |
| common/ideologies/movement_ideology_modernizer.txt | 57 | `ideology_modernizer_movement` | `law_private_schools` | exact |
| common/ideologies/movement_ideology_national_liberal.txt | 32 | `ideology_national_liberal_movement` | `law_private_schools` | exact |
| common/ideologies/movement_ideology_radical.txt | 41 | `ideology_radical_movement` | `law_private_schools` | exact |
| common/ideologies/movement_ideology_traditionalist.txt | 30 | `ideology_traditionalist_movement` | `law_private_schools` | exact |
| common/ideologies/movement_ideology_traditionalist_minoritarian.txt | 30 | `ideology_traditionalist_minoritarian_movement` | `law_private_schools` | exact |
| common/ideologies/movement_ideology_utilitarian.txt | 13 | `ideology_utilitarian_movement` | `law_private_schools` | exact |
| common/laws/00_education_system.txt | 113, 168, 176 | `law_private_schools` | `law_private_schools` | exact |
| common/on_actions/00_code_on_actions.txt | 2942 | `on_law_enactment_pass` | `law_private_schools` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 898 | `effect_starting_laws_1946_colonial_entrepot` | `law_private_schools` | exact |
| common/scripted_triggers/00_scripted_triggers.txt | 106 | `country_has_education_system` | `law_private_schools` | exact |
| common/scripted_triggers/00_scripted_triggers.txt | 896 | `law_can_hurt_minorities` | `law_private_schools` | exact |
| events/ig_petitions.txt | 402 | `ig_petitions.13` | `law_private_schools` | exact |

- Vanilla, **live script lines: 6**.

| File | Line | Entry | Token | How to neutralise |
|---|---|---|---|---|
| common/amendments/00_amendments_enactment_04.txt | 740 | `amendment_prussian_education` | `law_private_schools` | REPLACE in zz_vanilla_amendments.txt, zz_vanilla_unwanted_amendments.txt |
| common/amendments/00_amendments_enactment_04.txt | 1517 | `amendment_unfunded_school_supplies` | `law_private_schools` | REPLACE in zz_vanilla_amendments.txt, zz_vanilla_unwanted_amendments.txt |
| common/scripted_effects/00_political_setup.txt | 9 | `effect_starting_politics_liberal` | `law_private_schools` | REPLACE in zz_vanilla_scripted_effects.txt |
| events/law_events/education_laws.txt | 29 | `education_laws.1` | `law_private_schools` | events: no keywords, same-name overwrite of the file |
| events/law_events/education_laws.txt | 100 | `education_laws.2` | `law_private_schools` | events: no keywords, same-name overwrite of the file |
| events/law_events/education_laws.txt | 183 | `education_laws.3` | `law_private_schools` | events: no keywords, same-name overwrite of the file |

- Vanilla, live loc lines (inert text, key not redefined by the mod): 6: laws_l_english.yml:827 `law_private_schools`; laws_l_english.yml:828 `law_private_schools_desc`; modifiers_l_english.yml:3652 `state_pop_support_law_private_schools_add`; modifiers_l_english.yml:3653 `state_pop_support_law_private_schools_add_desc`; modifiers_l_english.yml:3654 `state_pop_support_law_private_schools_mult`; modifiers_l_english.yml:3655 `state_pop_support_law_private_schools_mult_desc`.
- Vanilla, not live: 37 lines (replace_paths 33, same-name overwrite 4).

#### `law_public_schools`

- In the mod: **58 lines in 37 files**.
- By folder: `common/ideologies` 23, `common/journal_entries` 3, `common/laws` 3, `common/on_actions` 1, `common/parties` 1, `common/political_movements` 2, `common/script_values` 2, `common/scripted_effects` 15, `common/scripted_triggers` 6, `events/law_events` 2.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/ideologies/character_ideology_corporatist_leader.txt | 17 | `ideology_corporatist_leader` | `law_public_schools` | exact |
| common/ideologies/character_ideology_modernizer_leader.txt | 40, 59 | `ideology_modernizer_leader` | `law_public_schools` | exact |
| common/ideologies/character_ideology_radical.txt | 42 | `ideology_radical` | `law_public_schools` | exact |
| common/ideologies/character_ideology_utilitarian_leader.txt | 14, 62 | `ideology_utilitarian_leader` | `law_public_schools` | exact |
| common/ideologies/cwp_character_ideologies.txt | 676, 711 | `ideology_cwp_african_socialist` | `law_public_schools` | exact |
| common/ideologies/cwp_interest_group_ideologies.txt | 170 | `ideology_cwp_cooperative_agrarianism` | `law_public_schools` | exact |
| common/ideologies/cwp_interest_group_ideologies.txt | 232 | `ideology_cwp_professional_managerial` | `law_public_schools` | exact |
| common/ideologies/interest_group_ideology_anti_clerical.txt | 13 | `ideology_anti_clerical` | `law_public_schools` | exact |
| common/ideologies/interest_group_ideology_corporatist.txt | 15 | `ideology_corporatist` | `law_public_schools` | exact |
| common/ideologies/interest_group_ideology_individualist.txt | 21 | `ideology_individualist` | `law_public_schools` | exact |
| common/ideologies/interest_group_ideology_oligarchic.txt | 31 | `ideology_oligarchic` | `law_public_schools` | exact |
| common/ideologies/interest_group_ideology_pious.txt | 15 | `ideology_pious` | `law_public_schools` | exact |
| common/ideologies/interest_group_state_paternalism.txt | 9 | `ideology_state_paternalism` | `law_public_schools` | exact |
| common/ideologies/movement_ideology_corporatist.txt | 15 | `ideology_corporatist_movement` | `law_public_schools` | exact |
| common/ideologies/movement_ideology_modernizer.txt | 56 | `ideology_modernizer_movement` | `law_public_schools` | exact |
| common/ideologies/movement_ideology_national_liberal.txt | 31 | `ideology_national_liberal_movement` | `law_public_schools` | exact |
| common/ideologies/movement_ideology_radical.txt | 40 | `ideology_radical_movement` | `law_public_schools` | exact |
| common/ideologies/movement_ideology_traditionalist.txt | 29 | `ideology_traditionalist_movement` | `law_public_schools` | exact |
| common/ideologies/movement_ideology_traditionalist_minoritarian.txt | 29 | `ideology_traditionalist_minoritarian_movement` | `law_public_schools` | exact |
| common/ideologies/movement_ideology_utilitarian.txt | 12 | `ideology_utilitarian_movement` | `law_public_schools` | exact |
| common/journal_entries/00_communism.txt | 858 | `je_social_revolution` | `law_public_schools` | exact |
| common/journal_entries/04_imperialism_of_promise.txt | 63 | `je_imperialism_of_promise` | `law_public_schools` | exact |
| common/journal_entries/zz_vanilla_journal_entries.txt | 957 | `REPLACE:je_social_revolution` | `law_public_schools` | exact |
| common/laws/00_education_system.txt | 187, 243, 251 | `law_public_schools` | `law_public_schools` | exact |
| common/on_actions/00_code_on_actions.txt | 2941 | `on_law_enactment_pass` | `law_public_schools` | exact |
| common/parties/conservative_party.txt | 344 | `conservative_party` | `law_public_schools` | exact |
| common/political_movements/00_ideological_movements.txt | 2007 | `movement_labor` | `law_public_schools` | exact |
| common/political_movements/zz_vanilla_ideological_political_movements.txt | 2071 | `REPLACE:movement_labor` | `law_public_schools` | exact |
| common/script_values/zz_vanilla_script_values.txt | 885 | `REPLACE:ideology_corporatist_leader_favoured_laws` | `law_public_schools` | exact |
| common/script_values/zz_vanilla_script_values.txt | 1111 | `REPLACE:ideology_radical_favoured_laws` | `law_public_schools` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 16, 58, 101, 143, 185, 271, 371, 456, 621, 693, 738, 769 | 12 entries: `effect_starting_laws_1946_liberal_republic` ... `effect_starting_laws_1946_peoples_democracy_coalition` | `law_public_schools` | exact |
| common/scripted_effects/00_victoria_scripted_effects.txt | 1354 | `adopt_random_antigovernment_ideology` | `law_public_schools` | exact |
| common/scripted_effects/05_tsarpoints_scripted_effects.txt | 281 | `je_tsarpoints_draw_random_pool_mission` | `law_public_schools` | exact |
| common/scripted_effects/zz_vanilla_scripted_effects.txt | 742 | `REPLACE:adopt_random_antigovernment_ideology` | `law_public_schools` | exact |
| common/scripted_triggers/00_ai_triggers.txt | 220 | `ai_has_enact_weight_modifier_journal_entries` | `law_public_schools` | exact |
| common/scripted_triggers/00_scripted_triggers.txt | 105 | `country_has_education_system` | `law_public_schools` | exact |
| common/scripted_triggers/05_tsarpoints_scripted_triggers.txt | 673, 678 | `je_tsarpoints_has_law_agenda` | `law_public_schools` | exact |
| common/scripted_triggers/05_tsarpoints_scripted_triggers.txt | 929 | `je_tsarpoints_ai_wants_law` | `law_public_schools` | exact |
| common/scripted_triggers/zz_vanilla_scripted_triggers.txt | 856 | `REPLACE:ai_has_enact_weight_modifier_journal_entries` | `law_public_schools` | exact |
| events/law_events/children_rights_events.txt | 489 | `children_rights_events.5` | `law_public_schools` | exact |
| events/law_events/children_rights_events.txt | 585 | `children_rights_events.6` | `law_public_schools` | exact |

- Vanilla, **live script lines: 18**.

| File | Line | Entry | Token | How to neutralise |
|---|---|---|---|---|
| common/amendments/00_amendments_enactment_04.txt | 736, 741 | `amendment_prussian_education` | `law_public_schools` | REPLACE in zz_vanilla_amendments.txt, zz_vanilla_unwanted_amendments.txt |
| common/amendments/00_amendments_enactment_04.txt | 780 | `amendment_co_ed_schools` | `law_public_schools` | REPLACE in zz_vanilla_amendments.txt, zz_vanilla_unwanted_amendments.txt |
| common/amendments/00_amendments_enactment_04.txt | 821 | `amendment_single_sex_education` | `law_public_schools` | REPLACE in zz_vanilla_amendments.txt, zz_vanilla_unwanted_amendments.txt |
| common/amendments/00_amendments_enactment_04.txt | 1478 | `amendment_provided_school_supplies` | `law_public_schools` | REPLACE in zz_vanilla_amendments.txt, zz_vanilla_unwanted_amendments.txt |
| common/amendments/00_amendments_enactment_04.txt | 1522 | `amendment_unfunded_school_supplies` | `law_public_schools` | REPLACE in zz_vanilla_amendments.txt, zz_vanilla_unwanted_amendments.txt |
| common/amendments/00_amendments_enactment_04.txt | 1714 | `amendment_church_organised_schools` | `law_public_schools` | REPLACE in zz_vanilla_amendments.txt, zz_vanilla_unwanted_amendments.txt |
| common/amendments/00_amendments_enactment_04.txt | 1753, 1756, 1784 | `amendment_secular_school_system` | `law_public_schools` | REPLACE in zz_vanilla_amendments.txt, zz_vanilla_unwanted_amendments.txt |
| common/modifier_type_definitions/06_country_modifier_types.txt | 22 | `country_enactment_success_chance_law_public_schools_add` | `country_enactment_success_chance_law_public_schools_add` | no zz_vanilla file; mod already REPLACEs entries of this folder in cwp_building_modifier_types.txt, cwp_country_culture_cultural_acceptance_modifier_types.txt (+8 more) |
| common/modifier_type_definitions/06_country_modifier_types.txt | 40 | `country_enactment_speed_law_public_schools_mult` | `country_enactment_speed_law_public_schools_mult` | no zz_vanilla file; mod already REPLACEs entries of this folder in cwp_building_modifier_types.txt, cwp_country_culture_cultural_acceptance_modifier_types.txt (+8 more) |
| events/law_events/education_laws.txt | 30 | `education_laws.1` | `law_public_schools` | events: no keywords, same-name overwrite of the file |
| events/law_events/education_laws.txt | 101 | `education_laws.2` | `law_public_schools` | events: no keywords, same-name overwrite of the file |
| events/law_events/education_laws.txt | 184 | `education_laws.3` | `law_public_schools` | events: no keywords, same-name overwrite of the file |
| events/law_events/education_laws.txt | 260 | `education_laws.4` | `law_public_schools` | events: no keywords, same-name overwrite of the file |
| events/law_events/education_laws.txt | 467 | `education_laws.5` | `law_public_schools` | events: no keywords, same-name overwrite of the file |
| events/law_events/education_laws.txt | 657 | `education_laws.6` | `law_public_schools` | events: no keywords, same-name overwrite of the file |

- Vanilla, live loc lines (inert text, key not redefined by the mod): 13: laws_l_english.yml:829 `law_public_schools`; laws_l_english.yml:830 `law_public_schools_desc`; modifiers_l_english.yml:2409 `country_enactment_success_chance_law_public_schools_add`; modifiers_l_english.yml:2410 `country_enactment_success_chance_law_public_schools_add_desc`; modifiers_l_english.yml:2424 `country_enactment_speed_law_public_schools_mult`; modifiers_l_english.yml:2425 `country_enactment_speed_law_public_schools_mult_desc`; modifiers_l_english.yml:3657 `state_pop_support_law_public_schools_add`; modifiers_l_english.yml:3658 `state_pop_support_law_public_schools_add_desc`; modifiers_l_english.yml:3659 `state_pop_support_law_public_schools_mult`; modifiers_l_english.yml:3660 `state_pop_support_law_public_schools_mult_desc`; objectives_l_english.yml:149 `je_public_services_activation_2_tt`; objectives_l_english.yml:159 `je_women_and_children_activation_2_tt`; objectives_l_english.yml:166 `je_egalitarian_society_activation_3_tt`.
- Vanilla, not live: 73 lines (REPLACE in mod 8, replace_paths 45, same-name overwrite 20).

### `lawgroup_policing`

#### `lawgroup_policing`

- In the mod: **23 lines in 17 files**.
- By folder: `common/ideologies` 15, `common/law_groups` 1, `common/laws` 7.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/ideologies/character_ideology_anarchist.txt | 52 | `ideology_anarchist` | `lawgroup_policing` | exact |
| common/ideologies/character_ideology_fascist.txt | 41 | `ideology_fascist` | `lawgroup_policing` | exact |
| common/ideologies/character_ideology_integralist.txt | 7 | `ideology_integralist` | `lawgroup_policing` | exact |
| common/ideologies/character_ideology_radical.txt | 48 | `ideology_radical` | `lawgroup_policing` | exact |
| common/ideologies/character_ideology_sovereignist_leader.txt | 7 | `ideology_sovereignist_leader` | `lawgroup_policing` | exact |
| common/ideologies/interest_group_ideology_liberal.txt | 14 | `ideology_liberal` | `lawgroup_policing` | exact |
| common/ideologies/interest_group_ideology_particularist.txt | 5 | `ideology_particularist` | `lawgroup_policing` | exact |
| common/ideologies/interest_group_ideology_paternalistic.txt | 32 | `ideology_paternalistic` | `lawgroup_policing` | exact |
| common/ideologies/interest_group_ideology_patriotic.txt | 5 | `ideology_patriotic` | `lawgroup_policing` | exact |
| common/ideologies/interest_group_ideology_republican_paternalistic.txt | 32 | `ideology_republican_paternalistic` | `lawgroup_policing` | exact |
| common/ideologies/interest_group_ideology_statist.txt | 21 | `ideology_statist` | `lawgroup_policing` | exact |
| common/ideologies/movement_ideology_anarchist.txt | 53 | `ideology_anarchist_movement` | `lawgroup_policing` | exact |
| common/ideologies/movement_ideology_fascist.txt | 40 | `ideology_fascist_movement` | `lawgroup_policing` | exact |
| common/ideologies/movement_ideology_integralist.txt | 5 | `ideology_integralist_movement` | `lawgroup_policing` | exact |
| common/ideologies/movement_ideology_sovereignist.txt | 4 | `ideology_sovereignist_movement` | `lawgroup_policing` | exact |
| common/law_groups/00_laws.txt | 120 | `lawgroup_policing` | `lawgroup_policing` | exact |
| common/laws/00_policing.txt | 2 | `law_no_police` | `lawgroup_policing` | exact |
| common/laws/00_policing.txt | 31 | `law_local_police` | `lawgroup_policing` | exact |
| common/laws/00_policing.txt | 108 | `law_dedicated_police` | `lawgroup_policing` | exact |
| common/laws/00_policing.txt | 177 | `law_militarized_police` | `lawgroup_policing` | exact |
| common/laws/00_policing.txt | 53 | `law_local_police` | `country_can_impose_same_lawgroup_policing_in_power_bloc_bool` | derived |
| common/laws/00_policing.txt | 130 | `law_dedicated_police` | `country_can_impose_same_lawgroup_policing_in_power_bloc_bool` | derived |
| common/laws/00_policing.txt | 204 | `law_militarized_police` | `country_can_impose_same_lawgroup_policing_in_power_bloc_bool` | derived |

- Vanilla, **live script lines: 4**.

| File | Line | Entry | Token | How to neutralise |
|---|---|---|---|---|
| common/modifier_type_definitions/02_modifier_types_rules.txt | 25 | `country_can_impose_same_lawgroup_policing_in_power_bloc_bool` | `country_can_impose_same_lawgroup_policing_in_power_bloc_bool` | no zz_vanilla file; mod already REPLACEs entries of this folder in cwp_building_modifier_types.txt, cwp_country_culture_cultural_acceptance_modifier_types.txt (+8 more) |
| common/power_bloc_principles/00_power_bloc_principles.txt | 730 | `principle_police_coordination_1` | `country_can_impose_same_lawgroup_policing_in_power_bloc_bool` | REPLACE in zz_vanilla_power_bloc_principles.txt |
| common/power_bloc_principles/00_power_bloc_principles.txt | 770 | `principle_police_coordination_2` | `country_can_impose_same_lawgroup_policing_in_power_bloc_bool` | REPLACE in zz_vanilla_power_bloc_principles.txt |
| common/power_bloc_principles/00_power_bloc_principles.txt | 796 | `principle_police_coordination_3` | `country_can_impose_same_lawgroup_policing_in_power_bloc_bool` | REPLACE in zz_vanilla_power_bloc_principles.txt |

- Vanilla, live loc lines (inert text, key not redefined by the mod): 5: ip3_montenegro_l_english.yml:199 `has_police_law_tt`; laws_l_english.yml:876 `lawgroup_policing`; laws_l_english.yml:877 `lawgroup_policing_desc`; modifiers_l_english.yml:2365 `country_can_impose_same_lawgroup_policing_in_power_bloc_bool`; modifiers_l_english.yml:2366 `country_can_impose_same_lawgroup_policing_in_power_bloc_bool_desc`.
- Vanilla, not live: 43 lines (replace_paths 43).

#### `law_no_police`

- In the mod: **56 lines in 37 files**.
- By folder: `common/ideologies` 16, `common/journal_entries` 2, `common/laws` 9, `common/parties` 3, `common/script_values` 2, `common/scripted_buttons` 2, `common/scripted_effects` 5, `common/scripted_triggers` 1, `common/treaty_articles` 2, `events` 5, `events/agitators_events` 5, `events/law_events` 3, `events/soi_events` 1.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/ideologies/character_ideology_anarchist.txt | 53, 82 | `ideology_anarchist` | `law_no_police` | exact |
| common/ideologies/character_ideology_fascist.txt | 45 | `ideology_fascist` | `law_no_police` | exact |
| common/ideologies/character_ideology_integralist.txt | 11 | `ideology_integralist` | `law_no_police` | exact |
| common/ideologies/character_ideology_radical.txt | 49 | `ideology_radical` | `law_no_police` | exact |
| common/ideologies/character_ideology_sovereignist_leader.txt | 9 | `ideology_sovereignist_leader` | `law_no_police` | exact |
| common/ideologies/interest_group_ideology_liberal.txt | 15 | `ideology_liberal` | `law_no_police` | exact |
| common/ideologies/interest_group_ideology_particularist.txt | 9 | `ideology_particularist` | `law_no_police` | exact |
| common/ideologies/interest_group_ideology_paternalistic.txt | 36 | `ideology_paternalistic` | `law_no_police` | exact |
| common/ideologies/interest_group_ideology_patriotic.txt | 9 | `ideology_patriotic` | `law_no_police` | exact |
| common/ideologies/interest_group_ideology_republican_paternalistic.txt | 36 | `ideology_republican_paternalistic` | `law_no_police` | exact |
| common/ideologies/interest_group_ideology_statist.txt | 22 | `ideology_statist` | `law_no_police` | exact |
| common/ideologies/movement_ideology_anarchist.txt | 54 | `ideology_anarchist_movement` | `law_no_police` | exact |
| common/ideologies/movement_ideology_fascist.txt | 44 | `ideology_fascist_movement` | `law_no_police` | exact |
| common/ideologies/movement_ideology_integralist.txt | 9 | `ideology_integralist_movement` | `law_no_police` | exact |
| common/ideologies/movement_ideology_sovereignist.txt | 6 | `ideology_sovereignist_movement` | `law_no_police` | exact |
| common/journal_entries/00_hawaii.txt | 43 | `je_hawaii` | `law_no_police` | exact |
| common/journal_entries/05_montenegro_je.txt | 415 | `je_mon_state_formation` | `law_no_police` | exact |
| common/laws/00_policing.txt | 1 | `law_no_police` | `law_no_police` | exact |
| common/laws/00_policing.txt | 73, 98 | `law_local_police` | `law_no_police` | exact |
| common/laws/00_policing.txt | 142, 167 | `law_dedicated_police` | `law_no_police` | exact |
| common/laws/00_policing.txt | 216, 241 | `law_militarized_police` | `law_no_police` | exact |
| common/laws/00_policing.txt | 10 | `law_no_police` | `country_disallow_law_no_police_bool` | derived |
| common/laws/00_policing.txt | 11 | `law_no_police` | `disallow_law_no_police_tt` | derived |
| common/parties/conservative_party.txt | 503 | `conservative_party` | `law_no_police` | exact |
| common/parties/fascist_party.txt | 247 | `fascist_party` | `law_no_police` | exact |
| common/parties/military_party.txt | 95 | `military_party` | `law_no_police` | exact |
| common/script_values/zz_vanilla_script_values.txt | 3584 | `REPLACE:ideology_anarchist_favoured_laws` | `law_no_police` | exact |
| common/script_values/zz_vanilla_script_values.txt | 3795 | `REPLACE:ideology_integralist_disfavoured_laws` | `law_no_police` | exact |
| common/scripted_buttons/08_tsarpoints_buttons.txt | 1445 | `je_tp_tsar_unshakable_autocracy_button_1` | `law_no_police` | exact |
| common/scripted_buttons/zz_vanilla_scripted_buttons.txt | 1720 | `REPLACE:je_tp_tsar_unshakable_autocracy_button_1` | `law_no_police` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 303 | `effect_starting_laws_1946_latin_american_authoritarian_republic` | `law_no_police` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 522 | `effect_starting_laws_1946_islamic_absolute_monarchy` | `law_no_police` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 583 | `effect_starting_laws_1946_chinese_communist_base_area` | `law_no_police` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 656 | `effect_starting_laws_1946_south_asian_dominion` | `law_no_police` | exact |
| common/scripted_effects/00_victoria_scripted_effects.txt | 2457 | `calculate_populism_progress` | `law_no_police` | exact |
| common/scripted_triggers/05_tsarpoints_scripted_triggers.txt | 878 | `je_tsarpoints_ai_wants_law` | `law_no_police` | exact |
| common/treaty_articles/20_law_commitment.txt | 377 | `law_commitment` | `law_no_police` | exact |
| common/treaty_articles/zz_vanilla_treaty_article_law_commitment.txt | 349 | `REPLACE:law_commitment` | `law_no_police` | exact |
| events/agitators_events/agitators_election_events.txt | 2265 | `agitators_election_events.14` | `law_no_police` | exact |
| events/agitators_events/agitators_law_events.txt | 1857 | `agitators_law_events.18` | `law_no_police` | exact |
| events/agitators_events/revolution_events_01.txt | 32 | `revolution_pulse1_events.1` | `law_no_police` | exact |
| events/agitators_events/revolution_events_01.txt | 1312 | `revolution_pulse1_events.11` | `law_no_police` | exact |
| events/agitators_events/revolution_events_02.txt | 6446 | `revolution_pulse_events.38` | `law_no_police` | exact |
| events/crime_events.txt | 242 | `crime_events.10` | `law_no_police` | exact |
| events/law_events/laws_police.txt | 28 | `laws_police.1` | `law_no_police` | exact |
| events/law_events/laws_police.txt | 141 | `laws_police.2` | `law_no_police` | exact |
| events/law_events/laws_police.txt | 229 | `laws_police.3` | `law_no_police` | exact |
| events/movement_events.txt | 1474, 1482, 1540, 1571 | `movement_events.10` | `law_no_police` | exact |
| events/soi_events/00_lobbies_events_03.txt | 1979 | `lobby_events.55` | `law_no_police` | exact |

- Vanilla, **live script lines: 6**.

| File | Line | Entry | Token | How to neutralise |
|---|---|---|---|---|
| common/modifier_type_definitions/02_modifier_types_rules.txt | 50 | `country_disallow_law_no_police_bool` | `country_disallow_law_no_police_bool` | no zz_vanilla file; mod already REPLACEs entries of this folder in cwp_building_modifier_types.txt, cwp_country_culture_cultural_acceptance_modifier_types.txt (+8 more) |
| common/power_bloc_principles/00_power_bloc_principles.txt | 726 | `principle_police_coordination_1` | `country_disallow_law_no_police_bool` | REPLACE in zz_vanilla_power_bloc_principles.txt |
| common/power_bloc_principles/00_power_bloc_principles.txt | 766 | `principle_police_coordination_2` | `country_disallow_law_no_police_bool` | REPLACE in zz_vanilla_power_bloc_principles.txt |
| common/power_bloc_principles/00_power_bloc_principles.txt | 792 | `principle_police_coordination_3` | `country_disallow_law_no_police_bool` | REPLACE in zz_vanilla_power_bloc_principles.txt |
| events/law_events/welfare_laws_events.txt | 552, 578 | `welfare_laws.6` | `law_no_police` | events: no keywords, same-name overwrite of the file |

- Vanilla, live loc lines (inert text, key not redefined by the mod): 10: laws_l_english.yml:879 `law_no_police`; laws_l_english.yml:880 `law_no_police_desc`; modifiers_l_english.yml:2376 `country_disallow_law_no_police_bool`; modifiers_l_english.yml:2377 `country_disallow_law_no_police_bool_desc`; modifiers_l_english.yml:2383 `disallow_law_no_police_tt`; modifiers_l_english.yml:2384 `disallow_law_no_police_breakdown_tt`; modifiers_l_english.yml:3787 `state_pop_support_law_no_police_add`; modifiers_l_english.yml:3788 `state_pop_support_law_no_police_add_desc`; modifiers_l_english.yml:3789 `state_pop_support_law_no_police_mult`; modifiers_l_english.yml:3790 `state_pop_support_law_no_police_mult_desc`.
- Vanilla, not live: 100 lines (REPLACE in mod 2, replace_paths 73, same-name overwrite 25).

#### `law_local_police`

- In the mod: **33 lines in 24 files**.
- By folder: `common/ideologies` 15, `common/laws` 3, `common/parties` 2, `common/scripted_effects` 8, `common/scripted_triggers` 1, `events` 1, `events/law_events` 3.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/ideologies/character_ideology_anarchist.txt | 54 | `ideology_anarchist` | `law_local_police` | exact |
| common/ideologies/character_ideology_fascist.txt | 42 | `ideology_fascist` | `law_local_police` | exact |
| common/ideologies/character_ideology_integralist.txt | 9 | `ideology_integralist` | `law_local_police` | exact |
| common/ideologies/character_ideology_radical.txt | 51 | `ideology_radical` | `law_local_police` | exact |
| common/ideologies/character_ideology_sovereignist_leader.txt | 8 | `ideology_sovereignist_leader` | `law_local_police` | exact |
| common/ideologies/interest_group_ideology_liberal.txt | 17 | `ideology_liberal` | `law_local_police` | exact |
| common/ideologies/interest_group_ideology_particularist.txt | 7 | `ideology_particularist` | `law_local_police` | exact |
| common/ideologies/interest_group_ideology_paternalistic.txt | 33 | `ideology_paternalistic` | `law_local_police` | exact |
| common/ideologies/interest_group_ideology_patriotic.txt | 8 | `ideology_patriotic` | `law_local_police` | exact |
| common/ideologies/interest_group_ideology_republican_paternalistic.txt | 33 | `ideology_republican_paternalistic` | `law_local_police` | exact |
| common/ideologies/interest_group_ideology_statist.txt | 23 | `ideology_statist` | `law_local_police` | exact |
| common/ideologies/movement_ideology_anarchist.txt | 55 | `ideology_anarchist_movement` | `law_local_police` | exact |
| common/ideologies/movement_ideology_fascist.txt | 41 | `ideology_fascist_movement` | `law_local_police` | exact |
| common/ideologies/movement_ideology_integralist.txt | 7 | `ideology_integralist_movement` | `law_local_police` | exact |
| common/ideologies/movement_ideology_sovereignist.txt | 5 | `ideology_sovereignist_movement` | `law_local_police` | exact |
| common/laws/00_policing.txt | 30, 88, 96 | `law_local_police` | `law_local_police` | exact |
| common/parties/agrarian_party.txt | 194 | `agrarian_party` | `law_local_police` | exact |
| common/parties/liberal_party.txt | 441 | `liberal_party` | `law_local_police` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 332 | `effect_starting_laws_1946_colonial_administration` | `law_local_police` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 490 | `effect_starting_laws_1946_middle_eastern_constitutional_monarchy` | `law_local_police` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 792 | `effect_starting_laws_1946_colonial_settler` | `law_local_police` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 825 | `effect_starting_laws_1946_colonial_plantation` | `law_local_police` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 858 | `effect_starting_laws_1946_colonial_protectorate` | `law_local_police` | exact |
| common/scripted_effects/00_victoria_scripted_effects.txt | 2463 | `calculate_populism_progress` | `law_local_police` | exact |
| common/scripted_effects/00_victoria_scripted_effects.txt | 2531 | `calculate_communism_progress` | `law_local_police` | exact |
| common/scripted_effects/zz_vanilla_scripted_effects.txt | 786 | `REPLACE:calculate_communism_progress` | `law_local_police` | exact |
| common/scripted_triggers/05_tsarpoints_scripted_triggers.txt | 880 | `je_tsarpoints_ai_wants_law` | `law_local_police` | exact |
| events/law_events/laws_police.txt | 30 | `laws_police.1` | `law_local_police` | exact |
| events/law_events/laws_police.txt | 143 | `laws_police.2` | `law_local_police` | exact |
| events/law_events/laws_police.txt | 231 | `laws_police.3` | `law_local_police` | exact |
| events/standard_of_living_events.txt | 150 | `sol_events.1` | `law_local_police` | exact |

- Vanilla, **live script lines: 1**.

| File | Line | Entry | Token | How to neutralise |
|---|---|---|---|---|
| common/scripted_effects/00_political_setup.txt | 34 | `effect_starting_politics_conservative` | `law_local_police` | REPLACE in zz_vanilla_scripted_effects.txt |

- Vanilla, live loc lines (inert text, key not redefined by the mod): 6: laws_l_english.yml:881 `law_local_police`; laws_l_english.yml:882 `law_local_police_desc`; modifiers_l_english.yml:3792 `state_pop_support_law_local_police_add`; modifiers_l_english.yml:3793 `state_pop_support_law_local_police_add_desc`; modifiers_l_english.yml:3794 `state_pop_support_law_local_police_mult`; modifiers_l_english.yml:3795 `state_pop_support_law_local_police_mult_desc`.
- Vanilla, not live: 63 lines (REPLACE in mod 1, replace_paths 54, same-name overwrite 8).

#### `law_dedicated_police`

- In the mod: **51 lines in 26 files**.
- By folder: `common/ideologies` 15, `common/journal_entries` 1, `common/laws` 4, `common/scripted_effects` 14, `common/scripted_triggers` 1, `events` 9, `events/law_events` 7.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/ideologies/character_ideology_anarchist.txt | 55 | `ideology_anarchist` | `law_dedicated_police` | exact |
| common/ideologies/character_ideology_fascist.txt | 43 | `ideology_fascist` | `law_dedicated_police` | exact |
| common/ideologies/character_ideology_integralist.txt | 10 | `ideology_integralist` | `law_dedicated_police` | exact |
| common/ideologies/character_ideology_radical.txt | 50 | `ideology_radical` | `law_dedicated_police` | exact |
| common/ideologies/character_ideology_sovereignist_leader.txt | 10 | `ideology_sovereignist_leader` | `law_dedicated_police` | exact |
| common/ideologies/interest_group_ideology_liberal.txt | 16 | `ideology_liberal` | `law_dedicated_police` | exact |
| common/ideologies/interest_group_ideology_particularist.txt | 8 | `ideology_particularist` | `law_dedicated_police` | exact |
| common/ideologies/interest_group_ideology_paternalistic.txt | 34 | `ideology_paternalistic` | `law_dedicated_police` | exact |
| common/ideologies/interest_group_ideology_patriotic.txt | 7 | `ideology_patriotic` | `law_dedicated_police` | exact |
| common/ideologies/interest_group_ideology_republican_paternalistic.txt | 34 | `ideology_republican_paternalistic` | `law_dedicated_police` | exact |
| common/ideologies/interest_group_ideology_statist.txt | 24 | `ideology_statist` | `law_dedicated_police` | exact |
| common/ideologies/movement_ideology_anarchist.txt | 56 | `ideology_anarchist_movement` | `law_dedicated_police` | exact |
| common/ideologies/movement_ideology_fascist.txt | 42 | `ideology_fascist_movement` | `law_dedicated_police` | exact |
| common/ideologies/movement_ideology_integralist.txt | 8 | `ideology_integralist_movement` | `law_dedicated_police` | exact |
| common/ideologies/movement_ideology_sovereignist.txt | 7 | `ideology_sovereignist_movement` | `law_dedicated_police` | exact |
| common/journal_entries/zz_vanilla_journal_entries.txt | 233 | `REPLACE:je_assassination` | `law_dedicated_police` | exact |
| common/laws/00_policing.txt | 64 | `law_local_police` | `law_dedicated_police` | exact |
| common/laws/00_policing.txt | 107, 157, 165 | `law_dedicated_police` | `law_dedicated_police` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 8, 50, 93, 263, 363, 448, 551, 613, 685, 730, 890 | 11 entries: `effect_starting_laws_1946_liberal_republic` ... `effect_starting_laws_1946_colonial_entrepot` | `law_dedicated_police` | exact |
| common/scripted_effects/00_victoria_scripted_effects.txt | 2469 | `calculate_populism_progress` | `law_dedicated_police` | exact |
| common/scripted_effects/00_victoria_scripted_effects.txt | 2537 | `calculate_communism_progress` | `law_dedicated_police` | exact |
| common/scripted_effects/zz_vanilla_scripted_effects.txt | 790 | `REPLACE:calculate_communism_progress` | `law_dedicated_police` | exact |
| common/scripted_triggers/05_tsarpoints_scripted_triggers.txt | 881 | `je_tsarpoints_ai_wants_law` | `law_dedicated_police` | exact |
| events/ig_revolutions.txt | 200, 324, 442, 560, 684, 808, 932, 1050 | 8 entries: `ig_revolutions.2` ... `ig_revolutions.9` | `law_dedicated_police` | exact |
| events/law_events/anarchy_law.txt | 206, 215 | `anarchy.2` | `law_dedicated_police` | exact |
| events/law_events/internal_security_events.txt | 426 | `internal_security_events.4` | `law_dedicated_police` | exact |
| events/law_events/internal_security_events.txt | 598 | `internal_security_events.6` | `law_dedicated_police` | exact |
| events/law_events/laws_police.txt | 31 | `laws_police.1` | `law_dedicated_police` | exact |
| events/law_events/laws_police.txt | 144 | `laws_police.2` | `law_dedicated_police` | exact |
| events/law_events/laws_police.txt | 232 | `laws_police.3` | `law_dedicated_police` | exact |
| events/standard_of_living_events.txt | 146 | `sol_events.1` | `law_dedicated_police` | exact |

- Vanilla, **live script lines: 1**.

| File | Line | Entry | Token | How to neutralise |
|---|---|---|---|---|
| common/journal_entries/00_fascism.txt | 331 | `je_fascism_2` | `law_dedicated_police` | REPLACE in zz_vanilla_journal_entries.txt |

- Vanilla, live loc lines (inert text, key not redefined by the mod): 6: laws_l_english.yml:883 `law_dedicated_police`; laws_l_english.yml:884 `law_dedicated_police_desc`; modifiers_l_english.yml:3797 `state_pop_support_law_dedicated_police_add`; modifiers_l_english.yml:3798 `state_pop_support_law_dedicated_police_add_desc`; modifiers_l_english.yml:3799 `state_pop_support_law_dedicated_police_mult`; modifiers_l_english.yml:3800 `state_pop_support_law_dedicated_police_mult_desc`.
- Vanilla, not live: 69 lines (REPLACE in mod 3, replace_paths 45, same-name overwrite 21).

#### `law_militarized_police`

- In the mod: **58 lines in 31 files**.
- By folder: `common/ideologies` 17, `common/laws` 4, `common/parties` 2, `common/script_values` 2, `common/scripted_effects` 8, `common/scripted_triggers` 1, `events` 15, `events/agitators_events` 1, `events/election_events` 3, `events/law_events` 5.

| File | Line(s) | Entry | Token | Kind |
|---|---|---|---|---|
| common/ideologies/character_ideology_anarchist.txt | 56 | `ideology_anarchist` | `law_militarized_police` | exact |
| common/ideologies/character_ideology_fascist.txt | 44, 71 | `ideology_fascist` | `law_militarized_police` | exact |
| common/ideologies/character_ideology_integralist.txt | 8, 72 | `ideology_integralist` | `law_militarized_police` | exact |
| common/ideologies/character_ideology_radical.txt | 52 | `ideology_radical` | `law_militarized_police` | exact |
| common/ideologies/character_ideology_sovereignist_leader.txt | 11 | `ideology_sovereignist_leader` | `law_militarized_police` | exact |
| common/ideologies/interest_group_ideology_liberal.txt | 18 | `ideology_liberal` | `law_militarized_police` | exact |
| common/ideologies/interest_group_ideology_particularist.txt | 6 | `ideology_particularist` | `law_militarized_police` | exact |
| common/ideologies/interest_group_ideology_paternalistic.txt | 35 | `ideology_paternalistic` | `law_militarized_police` | exact |
| common/ideologies/interest_group_ideology_patriotic.txt | 6 | `ideology_patriotic` | `law_militarized_police` | exact |
| common/ideologies/interest_group_ideology_republican_paternalistic.txt | 35 | `ideology_republican_paternalistic` | `law_militarized_police` | exact |
| common/ideologies/interest_group_ideology_statist.txt | 25 | `ideology_statist` | `law_militarized_police` | exact |
| common/ideologies/movement_ideology_anarchist.txt | 57 | `ideology_anarchist_movement` | `law_militarized_police` | exact |
| common/ideologies/movement_ideology_fascist.txt | 43 | `ideology_fascist_movement` | `law_militarized_police` | exact |
| common/ideologies/movement_ideology_integralist.txt | 6 | `ideology_integralist_movement` | `law_militarized_police` | exact |
| common/ideologies/movement_ideology_sovereignist.txt | 8 | `ideology_sovereignist_movement` | `law_militarized_police` | exact |
| common/laws/00_policing.txt | 65 | `law_local_police` | `law_militarized_police` | exact |
| common/laws/00_policing.txt | 176, 231, 239 | `law_militarized_police` | `law_militarized_police` | exact |
| common/parties/agrarian_party.txt | 195 | `agrarian_party` | `law_militarized_police` | exact |
| common/parties/liberal_party.txt | 442 | `liberal_party` | `law_militarized_police` | exact |
| common/script_values/zz_vanilla_script_values.txt | 849 | `REPLACE:ideology_anarchist_disfavoured_laws` | `law_militarized_police` | exact |
| common/script_values/zz_vanilla_script_values.txt | 3844 | `REPLACE:ideology_integralist_favoured_laws` | `law_militarized_police` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 135 | `effect_starting_laws_1946_soviet_socialist_republic` | `law_militarized_police` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 177 | `effect_starting_laws_1946_peoples_democracy` | `law_militarized_police` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 220 | `effect_starting_laws_1946_fascist_corporatist_state` | `law_militarized_police` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 405 | `effect_starting_laws_1946_apartheid_settler_state` | `law_militarized_police` | exact |
| common/scripted_effects/00_starting_law_packages.txt | 761 | `effect_starting_laws_1946_peoples_democracy_coalition` | `law_militarized_police` | exact |
| common/scripted_effects/00_victoria_scripted_effects.txt | 2475 | `calculate_populism_progress` | `law_militarized_police` | exact |
| common/scripted_effects/00_victoria_scripted_effects.txt | 2543 | `calculate_communism_progress` | `law_militarized_police` | exact |
| common/scripted_effects/zz_vanilla_scripted_effects.txt | 794 | `REPLACE:calculate_communism_progress` | `law_militarized_police` | exact |
| common/scripted_triggers/05_tsarpoints_scripted_triggers.txt | 882 | `je_tsarpoints_ai_wants_law` | `law_militarized_police` | exact |
| events/agitators_events/revolution_events_01.txt | 2104 | `revolution_pulse1_events.17` | `law_militarized_police` | exact |
| events/election_events/communist_fascist_election_events.txt | 640, 658, 672 | `communist_elections.4` | `law_militarized_police` | exact |
| events/ig_revolutions.txt | 201, 325, 443, 561, 685, 809, 933, 1051 | 8 entries: `ig_revolutions.2` ... `ig_revolutions.9` | `law_militarized_police` | exact |
| events/ig_suppression_events.txt | 426 | `ig_suppression_events.4` | `law_militarized_police` | exact |
| events/ig_suppression_events.txt | 517, 573 | `ig_suppression_events.5` | `law_militarized_police` | exact |
| events/ig_suppression_events.txt | 665 | `ig_suppression_events.6` | `law_militarized_police` | exact |
| events/law_events/internal_security_events.txt | 427 | `internal_security_events.4` | `law_militarized_police` | exact |
| events/law_events/internal_security_events.txt | 599 | `internal_security_events.6` | `law_militarized_police` | exact |
| events/law_events/laws_police.txt | 32 | `laws_police.1` | `law_militarized_police` | exact |
| events/law_events/laws_police.txt | 145 | `laws_police.2` | `law_militarized_police` | exact |
| events/law_events/laws_police.txt | 233 | `laws_police.3` | `law_militarized_police` | exact |
| events/standard_of_living_events.txt | 142 | `sol_events.1` | `law_militarized_police` | exact |
| events/strike_events.txt | 361 | `strike.4` | `law_militarized_police` | exact |
| events/strike_events.txt | 565 | `strike.6` | `law_militarized_police` | exact |

- Vanilla, **live script lines: 1**.

| File | Line | Entry | Token | How to neutralise |
|---|---|---|---|---|
| common/journal_entries/00_fascism.txt | 332 | `je_fascism_2` | `law_militarized_police` | REPLACE in zz_vanilla_journal_entries.txt |

- Vanilla, live loc lines (inert text, key not redefined by the mod): 6: laws_l_english.yml:885 `law_militarized_police`; laws_l_english.yml:886 `law_militarized_police_desc`; modifiers_l_english.yml:3802 `state_pop_support_law_militarized_police_add`; modifiers_l_english.yml:3803 `state_pop_support_law_militarized_police_add_desc`; modifiers_l_english.yml:3804 `state_pop_support_law_militarized_police_mult`; modifiers_l_english.yml:3805 `state_pop_support_law_militarized_police_mult_desc`.
- Vanilla, not live: 78 lines (REPLACE in mod 2, replace_paths 45, same-name overwrite 31).

## Group D: production methods with mined-goods or `deposits` inputs/outputs

Every `goods_input_<g>_*` / `goods_output_<g>_*` line inside a PM in `common/production_methods/` for g in iron, copper, lead, bauxite, sulfur, gold, deposits. "Scope" is the enclosing block path. "Buildings" = buildings whose PMGs list the PM.

### `iron`

26 lines in 26 PMs (inputs 17, outputs 9).

| PM | File:line | In/Out | Amount | Scope | Buildings |
|---|---|---|---|---|---|
| `pm_pre_war_chemicals` | 01_industry.txt:1596 | input (add) | 5 | building_modifiers > workforce_scaled | building_chemical_plants |
| `pm_inorganic_synthesis` | 01_industry.txt:1622 | input (add) | 5 | building_modifiers > workforce_scaled | building_chemical_plants |
| `pm_bulk_petrochemical_production` | 01_industry.txt:1650 | input (add) | 5 | building_modifiers > workforce_scaled | building_chemical_plants |
| `pm_canned_food` | 01_industry.txt:2717 | input (add) | 2 | building_modifiers > workforce_scaled | building_food_industry |
| `pm_oxygen_concentrators_glass` | 01_industry.txt:3016 | input (add) | 5 | building_modifiers > workforce_scaled | building_glassworks |
| `pm_bottom_blown_converters_glass` | 01_industry.txt:3042 | input (add) | 5 | building_modifiers > workforce_scaled | building_glassworks |
| `pm_early_steelmaking` | 01_industry.txt:4516 | input (add) | 10 | building_modifiers > workforce_scaled | building_steelworks |
| `pm_basic_oxygen_steelmaking` | 01_industry.txt:4541 | input (add) | 15 | building_modifiers > workforce_scaled | building_steelworks |
| `pm_oxygen_concentrators_steelmaking` | 01_industry.txt:4568 | input (add) | 20 | building_modifiers > workforce_scaled | building_steelworks |
| `pm_bottom_blown_converters` | 01_industry.txt:4596 | input (add) | 25 | building_modifiers > workforce_scaled | building_steelworks |
| `pm_vacuum_arc_remelting` | 01_industry.txt:4623 | input (add) | 35 | building_modifiers > workforce_scaled | building_steelworks |
| `pm_basic_tools` | 01_industry.txt:5106 | input (add) | 5 | building_modifiers > workforce_scaled | building_tool_manufactories |
| `pm_barbed_wire_fences` | 02_agro.txt:924 | input (add) | 2 | building_modifiers > workforce_scaled | building_livestock_ranch |
| `pm_electric_fencing` | 02_agro.txt:940 | input (add) | 3 | building_modifiers > workforce_scaled | building_livestock_ranch |
| `pm_manual_resource_extraction_iron` | 03_mines.txt:245 | output (add) | 25 | building_modifiers > workforce_scaled | building_iron_mine |
| `pm_mechanized_extraction_iron` | 03_mines.txt:270 | output (add) | 45 | building_modifiers > workforce_scaled | building_iron_mine |
| `pm_bucket_wheel_excavators_iron` | 03_mines.txt:297 | output (add) | 60 | building_modifiers > workforce_scaled | building_iron_mine |
| `pm_borehole_tunneling_iron` | 03_mines.txt:326 | output (add) | 80 | building_modifiers > workforce_scaled | building_iron_mine |
| `pm_deep_vein_mining_iron` | 03_mines.txt:355 | output (add) | 180 | building_modifiers > workforce_scaled | building_iron_mine |
| `pm_conventional_blasting_iron` | 03_mines.txt:381 | output (add) | 5 | building_modifiers > workforce_scaled | building_iron_mine |
| `pm_bulk_explosives_iron` | 03_mines.txt:405 | output (add) | 15 | building_modifiers > workforce_scaled | building_iron_mine |
| `pm_safe_mining_explosives_iron` | 03_mines.txt:431 | output (add) | 25 | building_modifiers > workforce_scaled | building_iron_mine |
| `pm_computer_aided_mine_planning_iron` | 03_mines.txt:457 | output (add) | 35 | building_modifiers > workforce_scaled | building_iron_mine |
| `pm_naval_fortification_basic` | 05_military.txt:322 | input (add) | 5 | building_modifiers > workforce_scaled | building_naval_fortification |
| `pm_basic_rolling_stock` | 11_private_infrastructure.txt:461 | input (add) | 5 | building_modifiers > workforce_scaled | building_railway |
| `pm_brick_wood_construction` | 13_construction.txt:17 | input (add) | 25 | building_modifiers > workforce_scaled | building_construction_sector |

### `copper`

37 lines in 37 PMs (inputs 28, outputs 9).

| PM | File:line | In/Out | Amount | Scope | Buildings |
|---|---|---|---|---|---|
| `pm_hoopes_process` | 01_industry.txt:1104 | input (add) | 5 | building_modifiers > workforce_scaled | building_aluminum_refinery |
| `pm_prebaked_carbon_anodes` | 01_industry.txt:1131 | input (add) | 5 | building_modifiers > workforce_scaled | building_aluminum_refinery |
| `pm_high_amperage_cells` | 01_industry.txt:1158 | input (add) | 5 | building_modifiers > workforce_scaled | building_aluminum_refinery |
| `pm_vacuum_tube_assemblies` | 01_industry.txt:2188 | input (add) | 5 | building_modifiers > workforce_scaled | building_electronic_components_manufactories |
| `pm_printed_circuit_boards` | 01_industry.txt:2213 | input (add) | 5 | building_modifiers > workforce_scaled | building_electronic_components_manufactories |
| `pm_solid_state_components` | 01_industry.txt:2239 | input (add) | 10 | building_modifiers > workforce_scaled | building_electronic_components_manufactories |
| `pm_integrated_electronic_modules` | 01_industry.txt:2266 | input (add) | 15 | building_modifiers > workforce_scaled | building_electronic_components_manufactories |
| `pm_high_density_electronic_assemblies` | 01_industry.txt:2293 | input (add) | 20 | building_modifiers > workforce_scaled | building_electronic_components_manufactories |
| `pm_microprocessor_boards` | 01_industry.txt:2352 | input (add) | 5 | building_modifiers > workforce_scaled | building_electronic_components_manufactories |
| `pm_manual_resource_extraction_copper` | 03_mines.txt:476 | output (add) | 20 | building_modifiers > workforce_scaled | building_copper_mine |
| `pm_mechanized_extraction_copper` | 03_mines.txt:501 | output (add) | 30 | building_modifiers > workforce_scaled | building_copper_mine |
| `pm_bucket_wheel_excavators_copper` | 03_mines.txt:528 | output (add) | 45 | building_modifiers > workforce_scaled | building_copper_mine |
| `pm_borehole_tunneling_copper` | 03_mines.txt:557 | output (add) | 80 | building_modifiers > workforce_scaled | building_copper_mine |
| `pm_deep_vein_mining_copper` | 03_mines.txt:586 | output (add) | 180 | building_modifiers > workforce_scaled | building_copper_mine |
| `pm_conventional_blasting_copper` | 03_mines.txt:612 | output (add) | 5 | building_modifiers > workforce_scaled | building_copper_mine |
| `pm_bulk_explosives_copper` | 03_mines.txt:636 | output (add) | 15 | building_modifiers > workforce_scaled | building_copper_mine |
| `pm_safe_mining_explosives_copper` | 03_mines.txt:662 | output (add) | 25 | building_modifiers > workforce_scaled | building_copper_mine |
| `pm_computer_aided_mine_planning_copper` | 03_mines.txt:688 | output (add) | 30 | building_modifiers > workforce_scaled | building_copper_mine |
| `pm_coal_fired_plant` | 06_urban.txt:123 | input (add) | 5 | building_modifiers > workforce_scaled | building_combustion_plant |
| `pm_crude_oil_fired_plant` | 06_urban.txt:149 | input (add) | 5 | building_modifiers > workforce_scaled | building_combustion_plant |
| `pm_oil_fired_plant` | 06_urban.txt:175 | input (add) | 5 | building_modifiers > workforce_scaled | building_combustion_plant |
| `pm_natural_gas_plant` | 06_urban.txt:201 | input (add) | 5 | building_modifiers > workforce_scaled | building_combustion_plant |
| `pm_utility_scale_solar` | 06_urban.txt:224 | input (add) | 5 | building_modifiers > workforce_scaled | building_solar_farm |
| `pm_solar_battery_storage` | 06_urban.txt:247 | input (add) | 5 | building_modifiers > workforce_scaled | building_solar_farm |
| `pm_advanced_solar_storage` | 06_urban.txt:270 | input (add) | 5 | building_modifiers > workforce_scaled | building_solar_farm |
| `pm_utility_scale_wind` | 06_urban.txt:293 | input (add) | 5 | building_modifiers > workforce_scaled | building_wind_farm |
| `pm_composite_wind_turbines` | 06_urban.txt:316 | input (add) | 5 | building_modifiers > workforce_scaled | building_wind_farm |
| `pm_smart_wind_farms` | 06_urban.txt:340 | input (add) | 5 | building_modifiers > workforce_scaled | building_wind_farm |
| `pm_hydroelectric_dam` | 06_urban.txt:363 | input (add) | 6 | building_modifiers > workforce_scaled | building_hydroelectric_power_plant |
| `pm_modern_hydroelectric_turbines` | 06_urban.txt:387 | input (add) | 6 | building_modifiers > workforce_scaled | building_hydroelectric_power_plant |
| `pm_pumped_storage_hydroelectricity` | 06_urban.txt:411 | input (add) | 5 | building_modifiers > workforce_scaled | building_hydroelectric_power_plant |
| `pm_nuclear_plant` | 06_urban.txt:752 | input (add) | 5 | building_modifiers > workforce_scaled | building_nuclear_power_plant |
| `pm_copper_lines` | 06_urban.txt:932 | input (add) | 5 | building_modifiers > workforce_scaled | building_telecommunications |
| `pm_galvanic_cables` | 06_urban.txt:952 | input (add) | 10 | building_modifiers > workforce_scaled | building_telecommunications |
| `pm_microwave_transmission_towers` | 06_urban.txt:973 | input (add) | 15 | building_modifiers > workforce_scaled | building_telecommunications |
| `pm_satellite_based_networks` | 06_urban.txt:995 | input (add) | 20 | building_modifiers > workforce_scaled | building_telecommunications |
| `pm_third_generation_broadband` | 06_urban.txt:1018 | input (add) | 20 | building_modifiers > workforce_scaled | building_telecommunications |

### `lead`

30 lines in 30 PMs (inputs 21, outputs 9).

| PM | File:line | In/Out | Amount | Scope | Buildings |
|---|---|---|---|---|---|
| `pm_hoopes_process` | 01_industry.txt:1103 | input (add) | 5 | building_modifiers > workforce_scaled | building_aluminum_refinery |
| `pm_prebaked_carbon_anodes` | 01_industry.txt:1130 | input (add) | 5 | building_modifiers > workforce_scaled | building_aluminum_refinery |
| `pm_high_amperage_cells` | 01_industry.txt:1157 | input (add) | 5 | building_modifiers > workforce_scaled | building_aluminum_refinery |
| `pm_float_glass_process` | 01_industry.txt:2993 | input (add) | 20 | building_modifiers > workforce_scaled | building_glassworks |
| `pm_oxygen_concentrators_glass` | 01_industry.txt:3017 | input (add) | 50 | building_modifiers > workforce_scaled | building_glassworks |
| `pm_bottom_blown_converters_glass` | 01_industry.txt:3043 | input (add) | 30 | building_modifiers > workforce_scaled | building_glassworks |
| `pm_composite_glass` | 01_industry.txt:3069 | input (add) | 40 | building_modifiers > workforce_scaled | building_glassworks |
| `pm_pre_war_ammunition` | 01_industry.txt:3273 | input (add) | 10 | building_modifiers > workforce_scaled | building_munitions_plants |
| `pm_standardized_cartridges` | 01_industry.txt:3301 | input (add) | 15 | building_modifiers > workforce_scaled | building_munitions_plants |
| `pm_polymer_coatings` | 01_industry.txt:3329 | input (add) | 20 | building_modifiers > workforce_scaled | building_munitions_plants |
| `pm_depleted_uranium_projectiles` | 01_industry.txt:3358 | input (add) | 20 | building_modifiers > workforce_scaled | building_munitions_plants |
| `pm_polyester` | 01_industry.txt:4732 | input (add) | 5 | building_modifiers > workforce_scaled | building_synthetics_plant |
| `pm_manual_resource_extraction_lead` | 03_mines.txt:1400 | output (add) | 15 | building_modifiers > workforce_scaled | building_lead_mine |
| `pm_mechanized_extraction_lead` | 03_mines.txt:1425 | output (add) | 30 | building_modifiers > workforce_scaled | building_lead_mine |
| `pm_bucket_wheel_excavators_lead` | 03_mines.txt:1452 | output (add) | 45 | building_modifiers > workforce_scaled | building_lead_mine |
| `pm_borehole_tunneling_lead` | 03_mines.txt:1481 | output (add) | 80 | building_modifiers > workforce_scaled | building_lead_mine |
| `pm_deep_vein_mining_lead` | 03_mines.txt:1510 | output (add) | 180 | building_modifiers > workforce_scaled | building_lead_mine |
| `pm_conventional_blasting_lead` | 03_mines.txt:1536 | output (add) | 5 | building_modifiers > workforce_scaled | building_lead_mine |
| `pm_bulk_explosives_lead` | 03_mines.txt:1560 | output (add) | 15 | building_modifiers > workforce_scaled | building_lead_mine |
| `pm_safe_mining_explosives_lead` | 03_mines.txt:1586 | output (add) | 25 | building_modifiers > workforce_scaled | building_lead_mine |
| `pm_computer_aided_mine_planning_lead` | 03_mines.txt:1612 | output (add) | 30 | building_modifiers > workforce_scaled | building_lead_mine |
| `pm_utility_scale_solar` | 06_urban.txt:223 | input (add) | 5 | building_modifiers > workforce_scaled | building_solar_farm |
| `pm_solar_battery_storage` | 06_urban.txt:246 | input (add) | 5 | building_modifiers > workforce_scaled | building_solar_farm |
| `pm_advanced_solar_storage` | 06_urban.txt:269 | input (add) | 5 | building_modifiers > workforce_scaled | building_solar_farm |
| `pm_utility_scale_wind` | 06_urban.txt:292 | input (add) | 5 | building_modifiers > workforce_scaled | building_wind_farm |
| `pm_composite_wind_turbines` | 06_urban.txt:315 | input (add) | 5 | building_modifiers > workforce_scaled | building_wind_farm |
| `pm_smart_wind_farms` | 06_urban.txt:339 | input (add) | 5 | building_modifiers > workforce_scaled | building_wind_farm |
| `pm_hydroelectric_dam` | 06_urban.txt:362 | input (add) | 5 | building_modifiers > workforce_scaled | building_hydroelectric_power_plant |
| `pm_modern_hydroelectric_turbines` | 06_urban.txt:386 | input (add) | 5 | building_modifiers > workforce_scaled | building_hydroelectric_power_plant |
| `pm_pumped_storage_hydroelectricity` | 06_urban.txt:410 | input (add) | 5 | building_modifiers > workforce_scaled | building_hydroelectric_power_plant |

### `bauxite`

17 lines in 17 PMs (inputs 8, outputs 9).

| PM | File:line | In/Out | Amount | Scope | Buildings |
|---|---|---|---|---|---|
| `pm_hall_heroult_process` | 01_industry.txt:1076 | input (add) | 10 | building_modifiers > workforce_scaled | building_aluminum_refinery |
| `pm_hoopes_process` | 01_industry.txt:1101 | input (add) | 20 | building_modifiers > workforce_scaled | building_aluminum_refinery |
| `pm_prebaked_carbon_anodes` | 01_industry.txt:1128 | input (add) | 30 | building_modifiers > workforce_scaled | building_aluminum_refinery |
| `pm_high_amperage_cells` | 01_industry.txt:1155 | input (add) | 40 | building_modifiers > workforce_scaled | building_aluminum_refinery |
| `pm_primary_aluminum_scrap_recovery` | 01_industry.txt:1182 | input (add) | -5 | building_modifiers > workforce_scaled | building_aluminum_refinery |
| `pm_secondary_aluminum_recycling` | 01_industry.txt:1196 | input (add) | -15 | building_modifiers > workforce_scaled | building_aluminum_refinery |
| `pm_closed_loop_aluminum_recycling` | 01_industry.txt:1210 | input (add) | -25 | building_modifiers > workforce_scaled | building_aluminum_refinery |
| `pm_electrolytic_aluminum_recycling` | 01_industry.txt:1224 | input (add) | -35 | building_modifiers > workforce_scaled | building_aluminum_refinery |
| `pm_manual_resource_extraction_bauxite` | 03_mines.txt:938 | output (add) | 35 | building_modifiers > workforce_scaled | building_bauxite_mine |
| `pm_mechanized_extraction_bauxite` | 03_mines.txt:963 | output (add) | 45 | building_modifiers > workforce_scaled | building_bauxite_mine |
| `pm_bucket_wheel_excavators_bauxite` | 03_mines.txt:990 | output (add) | 60 | building_modifiers > workforce_scaled | building_bauxite_mine |
| `pm_borehole_tunneling_bauxite` | 03_mines.txt:1019 | output (add) | 80 | building_modifiers > workforce_scaled | building_bauxite_mine |
| `pm_deep_vein_mining_bauxite` | 03_mines.txt:1048 | output (add) | 180 | building_modifiers > workforce_scaled | building_bauxite_mine |
| `pm_conventional_blasting_bauxite` | 03_mines.txt:1074 | output (add) | 5 | building_modifiers > workforce_scaled | building_bauxite_mine |
| `pm_bulk_explosives_bauxite` | 03_mines.txt:1098 | output (add) | 15 | building_modifiers > workforce_scaled | building_bauxite_mine |
| `pm_safe_mining_explosives_bauxite` | 03_mines.txt:1124 | output (add) | 25 | building_modifiers > workforce_scaled | building_bauxite_mine |
| `pm_computer_aided_mine_planning_bauxite` | 03_mines.txt:1150 | output (add) | 30 | building_modifiers > workforce_scaled | building_bauxite_mine |

### `sulfur`

26 lines in 26 PMs (inputs 17, outputs 9).

| PM | File:line | In/Out | Amount | Scope | Buildings |
|---|---|---|---|---|---|
| `pm_pre_war_chemicals` | 01_industry.txt:1597 | input (add) | 5 | building_modifiers > workforce_scaled | building_chemical_plants |
| `pm_inorganic_synthesis` | 01_industry.txt:1623 | input (add) | 5 | building_modifiers > workforce_scaled | building_chemical_plants |
| `pm_bulk_petrochemical_production` | 01_industry.txt:1651 | input (add) | 5 | building_modifiers > workforce_scaled | building_chemical_plants |
| `pm_advanced_catalytic_synthesis` | 01_industry.txt:1679 | input (add) | 5 | building_modifiers > workforce_scaled | building_chemical_plants |
| `pm_integrated_specialty_production` | 01_industry.txt:1707 | input (add) | 10 | building_modifiers > workforce_scaled | building_chemical_plants |
| `pm_plastic_explosives` | 01_industry.txt:2549 | input (add) | 10 | building_modifiers > workforce_scaled | building_explosives_industry |
| `pm_polymer_bonded_explosives` | 01_industry.txt:2579 | input (add) | 20 | building_modifiers > workforce_scaled | building_explosives_industry |
| `pm_insensitive_high_explosives` | 01_industry.txt:2608 | input (add) | 25 | building_modifiers > workforce_scaled | building_explosives_industry |
| `pm_pre_war_paper` | 01_industry.txt:3852 | input (add) | 5 | building_modifiers > workforce_scaled | building_paper_manufactories |
| `pm_kraft_pulping` | 01_industry.txt:3875 | input (add) | 10 | building_modifiers > workforce_scaled | building_paper_manufactories |
| `pm_alkaline_papermaking` | 01_industry.txt:3902 | input (add) | 5 | building_modifiers > workforce_scaled | building_paper_manufactories |
| `pm_twin_wiring_forming` | 01_industry.txt:3929 | input (add) | 5 | building_modifiers > workforce_scaled | building_paper_manufactories |
| `pm_chemithermomechanical_pulping` | 01_industry.txt:3957 | input (add) | 5 | building_modifiers > workforce_scaled | building_paper_manufactories |
| `pm_antibiotics` | 01_industry.txt:3984 | input (add) | 5 | building_modifiers > workforce_scaled | building_pharmaceutical_industry |
| `pm_painkillers` | 01_industry.txt:4011 | input (add) | 5 | building_modifiers > workforce_scaled | building_pharmaceutical_industry |
| `pm_anxiolytic_drugs` | 01_industry.txt:4040 | input (add) | 5 | building_modifiers > workforce_scaled | building_pharmaceutical_industry |
| `pm_antiviral_drugs` | 01_industry.txt:4072 | input (add) | 5 | building_modifiers > workforce_scaled | building_pharmaceutical_industry |
| `pm_manual_resource_extraction_sulfur` | 03_mines.txt:1630 | output (add) | 15 | building_modifiers > workforce_scaled | building_sulfur_mine |
| `pm_mechanized_extraction_sulfur` | 03_mines.txt:1655 | output (add) | 30 | building_modifiers > workforce_scaled | building_sulfur_mine |
| `pm_bucket_wheel_excavators_sulfur` | 03_mines.txt:1682 | output (add) | 45 | building_modifiers > workforce_scaled | building_sulfur_mine |
| `pm_borehole_tunneling_sulfur` | 03_mines.txt:1711 | output (add) | 80 | building_modifiers > workforce_scaled | building_sulfur_mine |
| `pm_deep_vein_mining_sulfur` | 03_mines.txt:1740 | output (add) | 180 | building_modifiers > workforce_scaled | building_sulfur_mine |
| `pm_conventional_blasting_sulfur` | 03_mines.txt:1766 | output (add) | 5 | building_modifiers > workforce_scaled | building_sulfur_mine |
| `pm_bulk_explosives_sulfur` | 03_mines.txt:1790 | output (add) | 15 | building_modifiers > workforce_scaled | building_sulfur_mine |
| `pm_safe_mining_explosives_sulfur` | 03_mines.txt:1816 | output (add) | 25 | building_modifiers > workforce_scaled | building_sulfur_mine |
| `pm_computer_aided_mine_planning_sulfur` | 03_mines.txt:1842 | output (add) | 35 | building_modifiers > workforce_scaled | building_sulfur_mine |

### `gold`

9 lines in 9 PMs (inputs 0, outputs 9).

| PM | File:line | In/Out | Amount | Scope | Buildings |
|---|---|---|---|---|---|
| `pm_manual_resource_extraction_gold` | 03_mines.txt:1861 | output (add) | 15 | building_modifiers > workforce_scaled | building_gold_mine |
| `pm_mechanized_extraction_gold` | 03_mines.txt:1886 | output (add) | 30 | building_modifiers > workforce_scaled | building_gold_mine |
| `pm_bucket_wheel_excavators_gold` | 03_mines.txt:1913 | output (add) | 45 | building_modifiers > workforce_scaled | building_gold_mine |
| `pm_borehole_tunneling_gold` | 03_mines.txt:1942 | output (add) | 80 | building_modifiers > workforce_scaled | building_gold_mine |
| `pm_deep_vein_mining_gold` | 03_mines.txt:1971 | output (add) | 180 | building_modifiers > workforce_scaled | building_gold_mine |
| `pm_conventional_blasting_gold` | 03_mines.txt:1997 | output (add) | 5 | building_modifiers > workforce_scaled | building_gold_mine |
| `pm_bulk_explosives_gold` | 03_mines.txt:2020 | output (add) | 5 | building_modifiers > workforce_scaled | building_gold_mine |
| `pm_safe_mining_explosives_gold` | 03_mines.txt:2046 | output (add) | 40 | building_modifiers > workforce_scaled | building_gold_mine |
| `pm_computer_aided_mine_planning_gold` | 03_mines.txt:2072 | output (add) | 60 | building_modifiers > workforce_scaled | building_gold_mine |

### `deposits`

13 lines in 13 PMs (inputs 4, outputs 9).

| PM | File:line | In/Out | Amount | Scope | Buildings |
|---|---|---|---|---|---|
| `pm_post_war_commercial_services` | 06_urban.txt:25 | input (add) | 25 | building_modifiers > workforce_scaled | building_banks |
| `pm_automated_teller_machines` | 06_urban.txt:44 | input (add) | 25 | building_modifiers > workforce_scaled | building_banks |
| `pm_computerized_banking` | 06_urban.txt:66 | input (add) | 35 | building_modifiers > workforce_scaled | building_banks |
| `pm_online_banking` | 06_urban.txt:89 | input (add) | 50 | building_modifiers > workforce_scaled | building_banks |
| `pm_open_air_markets` | 06_urban.txt:1113 | output (add) | 25 | building_modifiers > workforce_scaled | building_urban_center |
| `pm_enclosed_arcades` | 06_urban.txt:1135 | output (add) | 50 | building_modifiers > workforce_scaled | building_urban_center |
| `pm_enclosed_shopping_malls` | 06_urban.txt:1158 | output (add) | 75 | building_modifiers > workforce_scaled | building_urban_center |
| `pm_vertical_shopping_malls` | 06_urban.txt:1181 | output (add) | 150 | building_modifiers > workforce_scaled | building_urban_center |
| `pm_company_headquarter_privately_owned` | 11_private_infrastructure.txt:9 | output (add) | 25 | building_modifiers > workforce_scaled | building_company_headquarter, building_company_regional_headquarter |
| `pm_company_headquarter_government_run` | 11_private_infrastructure.txt:33 | output (add) | 25 | building_modifiers > workforce_scaled | building_company_headquarter, building_company_regional_headquarter |
| `pm_company_headquarter_worker_cooperative` | 11_private_infrastructure.txt:57 | output (add) | 25 | building_modifiers > workforce_scaled | building_company_headquarter, building_company_regional_headquarter |
| `pm_privately_owned` | 11_private_infrastructure.txt:79 | output (add) | 25 | building_modifiers > workforce_scaled | building_financial_district |
| `pm_publicly_traded` | 11_private_infrastructure.txt:104 | output (add) | 25 | building_modifiers > workforce_scaled | building_financial_district |

## Notable findings

- **Vanilla files outside `replace_paths` that name mine buildings and stay live**: `common/terrain/01_terrain.txt` (terrain manipulator `mining`: `state.b:building_iron_mine` and the other mines), `common/scripted_triggers/00_gfx_route_graphics_triggers.txt` (`gfx_mining_train_trigger`), many `common/state_traits/*` entries (`building_<x>_mine_throughput_add`), several `common/static_modifiers/*` entries, one vanilla modifier type in `common/modifier_type_definitions/01_building_modifier_types.txt`, and `events/law_events/law_events.txt` (`law_events.5`). That is 55 live script lines in 15 vanilla files. After removal these need `REPLACE` entries (state traits: `zz_vanilla_state_traits.txt`; scripted triggers: `zz_vanilla_scripted_triggers.txt`; static modifiers: the mod has no `zz_vanilla_` file there but already uses `REPLACE` in its own static-modifier files) or same-name overwrites (terrain, the events file). The vanilla decree events that name mines are already covered by the same-name mod file `events/decree_events_02.txt`.
- **`building_skyscraper` has no live mod loc**: the mod loc lines for it are commented out in `localization/english/cwp/buildings/cwp_buildings_urban_center_l_english.yml` (lines 40-41), so the name shown in game comes from vanilla `buildings_l_english.yml`. A rename needs new loc. Vanilla `gfx/map/city_data/city_centerpiece/cities.txt` (live, not overwritten) names `building_skyscraper` for the skyscraper centrepiece meshes: a renamed key loses those graphics unless that file is overwritten.
- **`pm_no_public_transport` is shared** between `pmg_public_transport_urban_center` and `pmg_public_transport`: it must survive the removal of the Urban Center group.
- **The Urban Center amenities PMs are deposit producers** (`pm_open_air_markets` ... `pm_vertical_shopping_malls` output 25/50/75/150 `deposits`): removing `pmg_amenities` removes four of the nine `deposits` sources (Group D).
- **Orphan mine loc keys** in `localization/english/cwp/production_methods/cwp_production_methods_mines_l_english.yml`: `pm_<transport>_mines_for_<good>_mine` and `pmg_mine_transportation_<good>_mine_<good>_mine(_<good>_mine)` name no existing PM or PMG (listed under "Other tokens" per good).
- **Goods `iron`, `copper`, `lead`, `sulfur` have no mod loc key**; their names come from vanilla `goods_l_english.yml` (live, inert). `bauxite` and `media` have mod loc in `localization/english/cwp/interface/cwp_missing_modifier_loc_l_english.yml`.
- **`media` is produced by `building_media_industry`** (4 PMs in `common/production_methods/06_urban.txt`, lines 431-493) and consumed through `popneed_media` (pop needs, buy packages) and a culture obsession (`common/cultures/cwp_black_american_cultures.txt` line 15). `building_media_industry` (317 mod lines, mostly history), `bg_media`, `pmg_base_media_industry`, `pmg_news_media_industry` and `pm_home_media_devices` are not in this inventory's key list.
- **Vanilla `gui/goods_texticons.gui` and `common/named_colors/00_goods_colors.txt`** still define texticons and colours for iron, copper, lead and sulfur; both are live and inert unless the engine validates the goods name.
- **Institutions and the three law groups live on in vanilla `modifier_type_definitions`** (`country_institution_cost_institution_<x>_mult`, `..._max_investment_add`, `..._size_change_speed_..._mult`, `..._impact_..._mult`, `country_can_impose_same_lawgroup_<x>_in_power_bloc_bool`, `country_disallow_law_no_<x>_bool`, `country_enactment_*_law_public_schools_*`) and in vanilla amendments, power-bloc principles, `common/script_values/movement_values.txt` and events (`events/law_events/theocracy.txt`, `education_laws.txt`, `welfare_laws_events.txt`, `discrimination_events.txt`). The mod has `zz_vanilla_` files for amendments, power-bloc principles, script values, scripted effects and journal entries; modifier type definitions have no `zz_vanilla_` file but the mod already `REPLACE`s entries there.

## Assumed or not confirmed

- `replace_paths` is treated as non-recursive (only the exact folder). The mod lists `map_data` and `map_data/state_regions` separately, which fits that reading; not tested in game.
- Liveness is decided per top-level entry and folder. A vanilla entry that the mod redefines with the same key but **without** a keyword is reported as live, with the note "mod also defines ... without keyword" where it happens; which copy wins depends on the folder and was not checked.
- Vanilla `.gui`, `.gfx`, `gfx/` text and `common/named_colors` lines are reported as live; whether the engine validates a goods or building name inside them (and logs an error once the key is gone) is not known.
- Vanilla loc lines are counted as live when the mod does not define the same loc key; they are inert text and listed compactly. Only `localization/english` was scanned in vanilla; other languages carry the same keys.
- Modifier types that the engine may build from database keys (for example `building_group_bg_<x>_mining_tax_mult`, `goods_<x>_output_mult`) appear in vanilla only as loc; whether they vanish with the key or need explicit cleanup was not checked.
- Goods detection is token-based. Bare goods words were counted in script (`.txt`, `.gui`, `.gfx`) outside comments; inside `.yml` only in loc keys, `@good!`, `$...$` and `[...]`. Tokens that merely contain the word (`pm_copper_lines`, `state_trait_ural_iron`, mesh and cargo entity names, `je_cwp_obj_nam_lead_the_movement`, media-industry keys) are listed per good under "Other tokens" and not counted; judge them by hand.
- The "derived" matches (key followed or preceded by `_` inside a longer token) include loc keys such as `<key>_desc` and modifier types; a few may name unrelated things and were not reviewed one by one.
- `.asset`, `.shader`, `.settings` and binary files were not scanned (mesh and entity names such as `train_cargo_iron_01_entity` live there and in `.gfx`).
- History level sums add every `levels=` inside a `create_building` block (all ownership entries); a block without explicit levels counts 0.
- Line numbers are those of commit `16f95f818` (see Snapshot); files changed since then by the conversion have moved.
- Group D covers `common/production_methods/` only; `goods_input/output_<g>_*` modifiers elsewhere (ship modifications, static modifiers, technologies) are listed under Group A2.

