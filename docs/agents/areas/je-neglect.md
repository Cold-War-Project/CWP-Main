# Area notes: what an ignored journal entry costs

Jack, 24 December 2026: "Lets make sure that journal entries have proper consequences if not addressed", and the national development plan is simply void under laissez-faire. Not run in game yet.

**The rule.** For every journal entry, answer: what happens to a player who never presses a button and never works on its conditions? A problem that is ignored must cost something through a game system. An entry that only informs, records a membership or a vote, or offers a voluntary opportunity may cost nothing. The `_reason` text ends with one sentence that says what neglect leads to, without numbers.

## The shared mechanism

`cwp_neglect = { X = <key> GRACE = <months> }` (`common/scripted_effects/cwp_neglect_effects.txt`), called from the entry's monthly pulse in the scope of the country that pays. While `cwp_neglect_<key>_when` (`common/scripted_triggers/cwp_neglect_triggers.txt`) holds, months are counted. After the grace period `cwp_neglect_<key>` applies, twice as strong after another year and three times after two. Acting, or ending the condition, removes it that month. Modifier and count are renewed monthly and lapse within two or three months when the entry closes, so outcomes need no cleanup. It applies to the AI as well.

A new one needs: the trigger, a small modifier in `cwp_neglect_modifiers.txt` (it is multiplied by up to 3), its name and `_desc` in `localization/english/cwp/journal/cwp_neglect_l_english.yml` and `cwp_neglect_<key>_now`, plus `[AddLocalizationIf(GetPlayer.HasTimedModifier('cwp_neglect_<key>'), 'cwp_neglect_<key>_now')]` at the end of the entry's `_reason` (the `_desc` says what ends it, naming the buttons; the game's tooltip of a timed modifier never shows a `_desc`, so the entry itself shows it while the cost applies), the call in the pulse and the sentence in `_reason`. The trigger must turn false when the player does what the entry asks, and must be false while the country has no step open to it (button gates, lockouts, an answer that is still pending or belongs to someone else). One false month resets the count.

| Entry | Who pays | Condition | Grace (months) | Base cost |
|---|---|---|---|---|
| `je_cwp_japan_postwar_constitution` | the owner | `cwp_neglect_jap_constitution_when` | 12 | legitimacy -3 |
| `je_cwp_saar` | FRA, GER | `cwp_neglect_saar_when` | 12 | influence -5% |
| `je_cwp_die_wende` | USA, GBR, FRA, RUS | `cwp_neglect_die_wende_when` | 6 | influence -10% |
| `je_cwp_ending_the_occupation` | the owner | `cwp_neglect_occupation_when` | 12 | legitimacy -3 |
| `je_cwp_energy_crisis` | the owner | `cwp_neglect_fuel_when` | 6 | legitimacy -3 |
| `je_cwp_indonesian_revolution` | NET | `cwp_neglect_indonesia_when` | 12 | legitimacy -3 |
| `je_cwp_gold_coast` | GBR | `cwp_neglect_gold_coast_when` | 12 | legitimacy -2 |
| `je_cwp_kenya` | GBR | `cwp_neglect_kenya_when` | 12 | legitimacy -2 |
| `je_cwp_katanga` | CNG | `cwp_neglect_katanga_when` | 12 | legitimacy -2 |
| `je_cwp_newfoundland_future` | the owner | `cwp_neglect_newfoundland_when` | 18 | legitimacy -3 |
| `je_cwp_royal_question` | the owner | `cwp_neglect_royal_question_when` | 30 | legitimacy -3 |
| `je_cwp_fra_constituent_assembly` | the owner | `cwp_neglect_fra_constitution_when` | 1 | legitimacy -3 |
| `je_cwp_ebloc_succession` | the owner | `cwp_neglect_succession_when` | 36 | authority -5% |
| `je_cwp_ebloc_labour_unrest` | the owner | `cwp_neglect_labour_unrest_when` | 6 | throughput -2% |
| `je_cwp_ebloc_stagnation` | the owner | `cwp_neglect_stagnation_when` | 36 | legitimacy -2 |
| `je_cwp_ebloc_perestroika` | the owner | `cwp_neglect_perestroika_when` | 24 | authority -5% |
| `je_cwp_eur_government_instability` | the owner | `cwp_neglect_instability_when` | 1 | bureaucracy -5% |
| `je_cwp_eur_transition` | the owner | `cwp_neglect_transition_when` | 36 | authority -5% |
| `je_cwp_german_question` | USA, GBR, FRA | `cwp_neglect_german_settlement_when` | 24 | influence -5% |
| `je_cwp_tmpl_communist_schism` | the owner | `cwp_neglect_schism_when` | 48 | influence -5% |
| `je_cwp_ostpolitik` | GER | `cwp_neglect_ostpolitik_when` | 36 | influence -5% |
| `je_cwp_tmpl_army_vs_communists` | the owner | `cwp_neglect_polarization_when` | 24 | authority -5% |
| `je_cwp_tmpl_disputed_territory` | the owner | `cwp_neglect_frontier_when` | 24 | prestige -5% |
| `je_cwp_tmpl_divided_nation` | the owner | `cwp_neglect_division_when` | 12 | legitimacy -2 |
| `je_cwp_usa_civil_rights` | the owner | `cwp_neglect_civil_rights_when` | 24 | legitimacy -2, turmoil effects +5% |
| `je_cwp_usa_great_society` | the owner | `cwp_neglect_great_society_when` | 48 | legitimacy -2 |
| `je_cwp_usa_arms_control` | the owner | `cwp_neglect_arms_race_when` | 36 | military goods cost +5% |
| `je_cwp_sh_backsliding` | the owner | `cwp_neglect_sh_backsliding_when` | 12 | legitimacy -2; the populist's interest group gains 10% strength and 5% attraction |
| `je_cwp_sh_power_transition` | the leading power | `cwp_neglect_sh_power_transition_when` | 24 | influence -5%, and +5% for the challenger |
| `je_cwp_sh_ageing` | the owner | `cwp_neglect_sh_ageing_when` | 24 | standard of living -0.25, legitimacy -1 |
| `je_cwp_sh_greens` | the owner | `cwp_neglect_sh_greens_when` | 24 | turmoil effects +3% |
| `je_cwp_sh_state_building` | the owner | `cwp_neglect_sh_state_building_when` | 24 | taxation capacity -3% |
| `je_cwp_sh_ai` | the owner | `cwp_neglect_sh_ai_when` | 24 | legitimacy -2 |
| `je_cwp_sh_dividend` | the owner | `cwp_neglect_sh_dividend_when` | 36 | radicals from movements +5% |
| `je_cwp_sh_after_oil` | the owner | `cwp_neglect_sh_after_oil_when` | 36 | legitimacy -2 |
| `je_cwp_sh_climate` | the owner | `cwp_neglect_sh_climate_when` | 24 | infrastructure -3%, legitimacy -1 |

The `je_cwp_sh_` entries keep their triggers, modifiers and texts in the `cwp_sh_` files ([second-half.md](second-half.md)).

While the Gold Coast or Kenya cost applies, the colony also gains 0.5 liberty desire a month.

## Costs added once by an ending

| Entry | When | Cost |
|---|---|---|
| `je_cwp_tmpl_developmental_state` | GDP up less than 15% after five years, or target missed after ten | legitimacy -5 for 5 years, Business Interests -2 for 2 years |
| `je_cwp_sh_power_transition` | standoff after 15 years | both powers: military goods cost +5%, influence -5% for 10 years |
| `je_cwp_eur_csce` | conference lapses | influence -5% for 2 years for a camp leader who never tabled its demand; nothing once the Cold War has ended |
| `je_cwp_eur_cold_war_election` | stalemate after three elections | legitimacy -5 for 3 years |
| `je_cwp_eur_prec` | stalemate after four years | legitimacy -5 for 5 years |
| `je_cwp_tmpl_nonaligned_leader` | the country takes a side | legitimacy -5 for 2 years |
| `je_cwp_latam_intervention` | times out with the threat still there and we never acted | prestige -5% for 3 years, Defense Establishment -2 for 5 years |
| `je_cwp_latam_debt_crisis` | times out with debt still at 60% or more | capital flight for 5 years |
| `je_cwp_latam_populism` | the founder goes and the unions are out of government or the vote is gone | Organized Labor -2 for 5 years |
| `je_cwp_mena_reform` | abandoned | Educated Professionals and Agrarian Communities -2 for 5 years, on top of legitimacy -5 |
| `je_cwp_usa_watergate` | the ruler goes and no prosecutor was appointed | the credibility gap (3 years) instead of the reforms |

## Laissez-faire

`je_cwp_tmpl_developmental_state` cannot be adopted under laissez-faire, and a running plan ends the moment the law is in force through the entry's hidden invalid outcome (`cwp_tmpl_ds_void`; the engine allows one invalid outcome per entry, so a subject's plan ends in the same one): no reward, no penalty, its industry bonus and policies go, and a later government may adopt a new plan at once. The National Plan from the government instability entry also ends (`common/on_actions/cwp_neglect_on_actions.txt`), with its cost.

## Left without a cost, on purpose

- Informs or records: `cold_war`, `winds_of_change`, `afr_proxy_war`, the pan-national entries, `atomic_monopoly`, `tmpl_dominant_party`.
- Membership and votes: IMF, NATO and Warsaw Pact founding and admission, UN and its resolutions, `eur_communities`, `eur_erp`.
- Voluntary: `sh_climate_engineering`, `civil_nuclear_programme`, `bureaucratic_authoritarianism`, `mena_cartel`, `union_*`, `isr_ingathering`, the interstate highways, the `obj_*` objectives.
- Already costly when ignored: the remaining `je_cwp_*` entries (the wars, coups, secessions, `afr_minority_rule`, `belgian_congo`, `ebloc_bloc_crisis`, `imf_programme`, `new_left`, `usa_stagflation` and others).
- Elsewhere: `je_cwp_nato` (staying out of an attacked ally's war: branch of the alliance breach rules, `docs/agents/areas/intl-orgs.md` there); `red_scare` and `usa_mccarthyism` (own branch, 24 December); `austrian_state_treaty` (replaced by the Austria redesign, which should add its own).

## Check in game

- error.log: the parameter in the trigger name (`cwp_neglect_$X$_when`), the renewed variable with `months`, and `is_goal_complete = no`.
- The `_reason` text of the entries above still fits the panel; the longest are the Portuguese revolution, the Royal Question and Ending the Occupation.
- Outcome shares: Kenya, Gold Coast, `usa_civil_rights`, `ebloc_stagnation` and `tmpl_army_vs_communists` now lose legitimacy, authority or liberty desire when the AI is slow. Compare the next observer runs with `outcome-targets.tsv`.
- `check_content.py` lists `cwp_neglect_$X$` as undefined and the `cwp_neglect_*` modifiers as unused: false positives from the parameter.
- The plan's Infrastructure Program raises construction points by about 15% of what the sectors produce when switched on.
- How often the AI misses its development plan at 15% in five years and 75% in ten.
