# Vanilla game updates

How the mod follows Paradox patches, and what each patch needed. The mod was built on 1.15.1; Steam auto-updated Forge to **1.15.2** (build 26763837, "Ivan-Chai") on 20 Nov 2026, and to **1.15.3** (build 27028128) on 2 Dec 2026.

## Vanilla snapshots: `~/forge/vanilla`

A local git repo (not part of CWP-Main) holding the text files of the installed `game/` folder (`.txt`, `.yml`, `.gui`, `.md`, shaders, settings; no textures, meshes or binaries), one commit and tag per version: `v1.15.2`, `v1.15.3`. There is no 1.15.1 snapshot: no copy existed on Forge when 1.15.2 arrived, so the 1.15.1 side was reconstructed from the mod's same-name copies (taken from 1.15.1), their git history, and the 1.15.1-generated references (`Claude-Vic3-Modding-Guide/reference/vanilla/*.md`, `.claude/reference/vanilla-fields.md`).

**Getting an update onto Forge.** Since 1 Dec 2026 Forge's Steam runs in offline mode (Jack: runs died when his account signed in elsewhere; `~/forge/admin/steam-offline.sh`), so it never updates the game by itself. `~/forge/admin/steam-update-online.sh` waits for the game lock, brings Steam online until the new build is installed, and returns it to offline mode. Going online signs Forge into Jack's account, so run it only with Jack's own go-ahead. Snapshot the new version right after it installs: Steam overwrites the game folder in place.

## Procedure for a new patch

1. Snapshot the new version into `~/forge/vanilla` (copy the text files of `game/` over `game/`, commit, tag `v<version>`). `git -C ~/forge/vanilla diff --stat v<old> v<new>` is then the list of changed files. Without a snapshot, the update's changed files share one mtime in the game folder (`find game -newermt ...`).
2. Find the mod files at the same path as a changed vanilla file. For each:
   - in a `replace_paths` folder, only format changes matter (fields removed, renamed or with a new default): compare field sets with `.claude/tools/vanilla_census.py --game ~/forge/vanilla/game`.
   - a same-name overwrite: port the vanilla changes, keep the mod's edits (`always = no` stubs, stripped Victorian references, Cold War changes). A key that exists only in the new vanilla copy is usually a new scripted trigger/effect that other, non-overridden vanilla files now call.
   - `REPLACE:` entries in `zz_vanilla_*.txt`: compare entry by entry; they keep the old logic silently.
3. Check the non-overridden changed vanilla files for references to database keys the mod's `replace_paths` removed (technologies, party types, laws); stub them with `REPLACE:` in the matching `zz_vanilla_*.txt`.
4. Compare error.log of the same CWP2 commit before and after the update, then smoke-test the port through `cwp-runs`.
5. Rebuild the list of vanilla text keys: `python3 .claude/tools/check_loc.py --build-vanilla ~/forge/vanilla/game`, then run `check_loc.py`: it lists texts the patch removed or newly needs. Likewise the list of portrait templates: `python3 .claude/tools/check_portraits.py --update ~/forge/vanilla/game`, then `check_portraits.py`.
6. Update the version in `AGENTS.md`, `CLAUDE.md` and `forge-testing.md`.

## 1.15.2 (ported 21 Nov 2026, branch `feat/vanilla-1.15.2`)

| Change in 1.15.2 | What the mod does |
|---|---|
| Law groups: `affected_by_regime_change = yes` replaced by `regime_change_min_progressiveness_difference = <n>` (0 or absent: regime change does not impose that group) | `common/law_groups/00_laws.txt`: first ported with vanilla's values, then retuned per law group (22 Nov 2026, [regime-change.md](regime-change.md)) |
| Subject types: `breaks_if_subject_not_protected` removed | Removed from the three mod subject-type files |
| Single-party state: enacting `law_single_party_state` now designates a dominant party (event `single_party_state.8`, cancellation `single_party_state.9`, on_action `sps_law_checkpoint_cancellation`, scripted triggers `party_has_insurrectionary_member` and `ig_is_member_of_dominant_party`, effect `set_sps_dominant_party_effect`, amendments `amendment_<party>_party_dominance`, party `available_for_interest_group`/`join_weight` hooks) | Ported into the same-name copies of `00_code_on_actions.txt`, `00_victoria_scripted_triggers.txt` and `00_victoria_scripted_effects.txt`, and into all eleven mod parties. The event file is a same-name overwrite: the socialist option uses `social_democrat_party` but keeps vanilla's `socialist` scope, amendment and text names (`amendment_socialist_party_dominance` exists in vanilla), and the `revolutionary_party` exclusion is dropped (the mod has no such party). `social_democrats_party.txt` inlines the dominant-party check for that reason. The mod's `law_single_party_state` `on_activate` now makes the chosen party the only legal one (vanilla's `var:sps_dominant_party_ig_var` branch, the mod's ruler-IG fallback kept). Unlike vanilla, the mod lets a country without voting franchise (no parties) enact the law, so `sps_law_checkpoint_cancellation` only cancels when parties exist. |
| Force regime change: possible block now `can_regime_change` + new scripted trigger `regime_change_target_allowed_trigger` (no regime change while the target has traditionalism); static modifier `installed_regime` and its relations hit removed | `31_power_bloc_force_regime_change.txt` rebased on 1.15.2 (keeps the two Hungarian stubs); trigger added to `00_scripted_triggers.txt`; the vanilla war goal `20_regime_change.txt` uses it too |
| `on_diplo_play_subject_released(_overlord)` and their notifications removed | Removed from `00_code_on_actions.txt` |
| Released countries copy the releaser's laws (`copy_laws = ROOT` in `on_country_released_common_effect`) | Ported into `00_victoria_on_actions_effects.txt`. The decolonization effects create states with `create_country` / `make_independent`, which are not expected to go through the release on_actions (not checked in game) |
| New alert `naval_mission_no_area_alert` | Ported into `00_alert_types.txt` |
| New modifier `country_can_conscript_protected_subsistence_employment_bool`: conscription centres skip subsistence jobs protected by `building_minimum_incorporated_subsistence_employment_add` unless the country has it | Added to `law_peasant_levies` as in vanilla (the mod's `law_serfdom` sets that protection) |
| `russian_socialist_laws_value` now reads the vanilla tech `socialism` | Stubbed in `zz_vanilla_script_values.txt` |
| `provinces.png`: 17 sea pixels moved from Baltic Entrances to Southern Baltic Sea | Taken on Jack's call (22 Nov 2026, branch `feat/vanilla-1.15.2-baltic-map`): the mod's file is vanilla 1.15.2's again. Both sea provinces remain, and the state regions and adjacencies are unchanged |

**Regime-change thresholds:** retuned per law group on Jack's call of 22 Nov 2026, with four progressiveness changes; see [regime-change.md](regime-change.md).

**Palestine split overwrites (3 Dec 2026, [palestine-map.md](palestine-map.md)):** re-diff `common/strategic_regions/west_south_asia_strategic_regions.txt`, `common/geographic_regions/06_old_strategic_regions.txt` and `gfx/map/map_object_data/generated_map_object_locators_{city,farm,mine,wood}.txt` against each new vanilla version (the only changes: `STATE_COASTAL_PLAIN` in two region lists, and the hub locator entries for ids 406 and 2011).

**All copies of vanilla windows:** `git grep -il "same-name overwrite" -- gui` lists them. Compare every one with the new vanilla file after a patch.

**Companies panel overwrite (24 Dec 2026, [companies.md](companies.md)):** `gui/companies_panel.gui` is vanilla's 1.15.3 file plus the prestige goods filter fix and the faster lists. After a patch, take the new vanilla file and put back every piece marked `CWP` (and the constants at the top; the Global tab's rows sit in a fixed-size widget).
**Refresh limits (26 Dec 2026, [window-speed.md](window-speed.md)):** `gui/block_windows.gui` and `gui/politics_panel.gui` are vanilla's 1.15.3 files plus lines marked `CWP`. After a patch take the new vanilla files and put the lines back. `gui/map_list_panel.gui` holds one marked block of the same kind; `tools/gdp_display/make.py` no longer rebuilds that file from vanilla because of it, so take the new vanilla file there too, put the block back, then run the script.
**Construction panel (26 Dec 2026, [automatic-building.md](automatic-building.md)):** `gui/00_cwp_construction_panel.gui` replaces one type of vanilla's `gui/construction_panel.gui`, `construction_panel`, and copies the file's `@` constants. After each game update compare that type with vanilla's (everything except the line after "Cold War Project addition" must match).

**Monarch portrait (23 Dec 2026, [constitutional-monarchy.md](constitutional-monarchy.md)):** `gui/00_cwp_head_of_state.gui` replaces one type of vanilla's `gui/character_panel.gui`, `heir_and_favorite_character_portraits`. After each game update compare that type with vanilla's (everything except the block marked "Cold War Project addition" must match), and check that `gui/politics_panel_overview.gui` still uses it. Neither vanilla file is copied into the mod.
**Companies panel overwrite (24 Dec 2026, [companies.md](companies.md)):** `gui/companies_panel.gui` is vanilla's 1.15.3 file plus the prestige goods filter fix and the faster lists. After a patch, take the new vanilla file and put back every piece marked `CWP` (and the constants at the top; the Global tab's rows sit in a fixed-size widget).

**Great Lakes overwrites (31 Dec 2026, [great-lakes.md](great-lakes.md)):** `common/travel_network/naval_network.txt`, `gfx/map/spline_network/spline_network.splnet` and `gfx/map/map_object_data/generated_map_object_locators_port.txt` are vanilla plus the lakes. Do not merge them by hand: run `tools/great_lakes/build_trees.py --vanilla DIR` for the tree files (`gfx/map/map_object_data/*_generator_*.bin`) and `tools/great_lakes/build_map.py --vanilla DIR` on the new version's files.

**Coup overwrites (2 Dec 2026, DLC-free rebuild 3 Dec 2026, [coups.md](coups.md)):** the coup system edits these same-name copies, so re-diff them against each new vanilla version, but **do not restore vanilla bodies**: four are retired stubs since the DLC-free rebuild. Stubs: `events/iberia_events/ip4_coup_events.txt` (five hidden forwarders: `.1` to `cwp_coup.10`, `.2` to `cwp_coup_strike_now`, `.3` to `cwp_coup.12`, `.11` to `cwp_coup.11`, `.4` retired), `common/journal_entries/01_coup.txt` (`je_ip4_coup` adoption stub, one hidden outcome), `common/diplomatic_actions/57_orchestrate_coup.txt` (`orchestrate_coup` dead key, `potential = { always = no }`), `common/scripted_effects/00_victoria_ip4_scripted_effects.txt` (`create_coup_from_character`, `create_coup_event_from_character`, `character_execute_immediate_coup` and `ip4_coup_cleanup_effects` routed to `cwp_coup_*`; the victory effects stay vanilla). Edited, still live: `events/agitators_events/coup_events.txt` (`coup_pulse_events.1`-`.10` marked `orphan = yes`, no longer fired), `common/scripted_effects/00_victoria_ep2_scripted_effects.txt` (`character_get_and_save_coup_reason`), `common/customizable_localization/victoria_ip4_custom_loc.txt` (`get_coup_je_text`), the `REPLACE` blocks `ip4_coup_victory_effect_interaction_display` / `ip4_coup_victory_government_effects` in `zz_vanilla_scripted_effects.txt`, and one token (`je_ip4_coup` to `je_cwp_coup`, or `cwp_coup_is_under_way`) in `common/character_interactions/00_character_interactions.txt`, `01_additional_interactions.txt`, `zz_vanilla_character_interactions.txt`, `common/scripted_buttons/08_tsarpoints_buttons.txt`, `zz_vanilla_scripted_buttons.txt` and `common/decisions/ip4_portugal_decisions.txt`. After a patch, `git grep -n je_ip4_coup -- common events` should list only `01_coup.txt`, `je_ip4_coup_cleanup`, `coup_events.txt` and Europe's `cwp_eur_south*` until `fix/eur-coup-gate` lands. Vanilla's `coup_monthly_events` is no longer called from `on_monthly_pulse_country` in `00_code_on_actions.txt`.

**Money signs (24 Dec 2026, [money-signs.md](money-signs.md)):** `gui/topbar.gui` and `localization/english/replace/interface/cwp_money_sign_replace_l_english.yml` are written from vanilla's files. After every game patch run `python3 tools/money_signs/make.py "<game>"`, then `prices.py` beside it in the same way (23 windows and their texts); the tool stops if the top bar's money icon has changed.

**Budget panel overwrite (4 Dec 2026, [currency.md](currency.md)):** the Currency tab needs a same-name overwrite of `gui/budget_panel.gui`. It is generated, not edited: after every game patch run `python3 .claude/tools/make_budget_tab_override.py --check "<game>/gui/budget_panel.gui"`. A non-empty diff (exit code 1) means Paradox changed the panel: regenerate with `--force`, check again, and re-shoot the vanilla budget tabs and the Currency tab. Exit code 2 means the tool no longer finds its two anchors (the third tab's blocks, the `assets` container) exactly once: read the new vanilla file and adjust the tool, do not edit the overwrite by hand. The two test alerts of the currency prototype sit at the end of the same-name copy `common/alert_types/00_alert_types.txt`.

Not ported, on purpose: the `favorite_can_be_appointed_alert` rewording (`is_character_interaction_available = appoint_favorite`; the mod's 1.15.1 form still works), changes to Victorian content the mod has stubbed or replaced (tsarpoints decrees and `tsarpoints_update_subject_decrees`, the communism and populism journal entries and their bars, which 1.15.2 moved off `calculate_communism_progress`/`calculate_populism_progress`; the mod keeps those effects in its own copy, Russian decisions and buttons, decree variants, favourite interactions, the "white" journal-entry map colours, the autocracy and Congress Poland one-liners). The six overwritten Victorian event files stay hidden stubs. If one of those systems is re-enabled, port its 1.15.2 version first.

## 1.15.3 (ported 2 Dec 2026, branch `feat/vanilla-1.15.3`)

Build 27028128, installed with `~/forge/admin/steam-update-online.sh` (Steam is offline on Forge). 553 vanilla text files changed. Nothing that the regime-change guard, monarchy tradition, crown dynasties, the single-party-state port or the law-group thresholds rely on changed: no war goal, diplomatic action, single-party-state event, amendment the mod uses, party or subject type file.

| Change in 1.15.3 | What the mod does |
|---|---|
| New treaty articles `establish_protectorate` and `establish_tributary` (`37_`/`38_` files). They call the new scripted effect `acquire_subject_through_treaty` and scripted trigger `ai_is_threatening_neighbor`, and the alliance, defensive pact and guarantee independence articles now exclude them | The effect is ported into the same-name copy of `00_scripted_effects.txt` and the trigger into `00_ai_triggers.txt`. The two exclusions are added to the `REPLACE:` blocks in `zz_vanilla_treaty_article_{alliance,defensive_pact,guarantee_independence}.txt` (which win) and to the same-name copies. Their script values live in vanilla `00_infamy_values.txt`, which loads |
| `base_values` (`00_code_static_modifiers.txt`) drops officers' x3 and soldiers' x1.5 political strength; vanilla moves that power into flat `country_*_pol_str_add` modifiers on its army, bureaucracy and other laws | Taken over in the flat style on 24 Dec 2026, with the mod's own numbers: +800 and +30 in `base_values`, negative terms on laws and institutions ([army-weight.md](army-weight.md)) |
| 16 mountain state traits get `technology_modifier = { technologies = { dynamite } ... }` | The mod has no `dynamite` technology: the 16 traits are `REPLACE:`d in `zz_vanilla_state_traits.txt` without that block (as in 1.15.2) |
| `on_state_owner_change` chains `separatist_arms_caches_remove_on_state_lost` | Ported into `00_code_on_actions.txt` (harmless: nothing in the mod applies the modifier) |
| `@usa_canton_height = 0.542` in the US flag | Ported into `01_flag_definitions_usa.txt` |

**Treaty articles (Jack, 2 Dec 2026):** `establish_protectorate` stays live (from 1946, AI and players can make protectorates by treaty), but since 10 Dec 2026 only over unrecognized states (`REPLACE:` copy in `zz_vanilla_treaty_article_establish_protectorate.txt`; Jack's rule that recognized states are hard to subjugate, see subject-types.md). `establish_tributary` is disabled, because a tributary is a Victorian, Qing-style status: `REPLACE:` in `common/treaty_articles/zz_vanilla_treaty_article_establish_tributary.txt` with `visible`, `possible` and `can_ratify` set to `always = no`. The key stays because alliance, defensive pact, guarantee independence and the protectorate article list it as a mutual exclusion.

**Treaty Articles tab of the diplomatic lens (24 Dec 2026):** it lists only articles with the flag `show_in_lens` (and no required inputs). The `zz_vanilla_treaty_article_*.txt` copies lacked the flag and win over the same-name copies that have it, so 15 of vanilla's 18 lens articles were missing; it is added back to those 15. After a patch, compare the `flags` of every `REPLACE:` copy with vanilla's. Flags still different from vanilla: `take_on_debt` lacks `is_one_time`.

Accepted as is (vanilla files that load unchanged in the mod; no errors expected):
- `interest_tier_types` gain `neighbor_involvement` and the define `INTEREST_CAPITAL_NEIGHBOR_TARGET_INVOLVEMENT` is gone, so interest involvement in neighbouring regions is computed the new way.
- `amendment_farmers_cooperatives` also allows `law_peasant_proprietorship` (the mod has that law).
- New defines `INCORPORATION_TIME_SAME_TRADITION` and the bulk construction-queue sizes; the `in_election_campaign` condition on political lobbies; the USA exclusion in `je_liberalism_1`.
- `REPLACE:base_values` is the mod's first REPLACE of an engine static modifier: check error.log for a database error on it and the officers' clout early in a run.

Not ported, on purpose:
- Vanilla content in replace_paths folders: the political-strength rebalance in laws, institutions and ideologies; new per-law subject-type rules on governance principles (and the governance law group no longer forbidding personal unions); trade-center downsizing (auto-expand was ported on 23 December 2026, [economy-overhaul-trade.md](economy-overhaul-trade.md) section D); country, culture and history tweaks; banana plantations moved in `map_data/state_regions` 01 and 03 (no province changes; the mod's own resource lists stay).
- Victorian same-name copies: five stubbed event files, and the People's Springtime journal entry (a full copy, unreachable in the mod; its line 543 still uses `springtime_of_the_peoples_timer_dummy_tt`, which 1.15.3 removed from vanilla loc).
- The ship panel and ship designer GUI entries for Victorian ship types the mod does not have.
- New modifier types (`*_pol_str_add`, `country_liberate_without_secession_movement_bool`): available to the mod, nothing to port.

## Economy parity with 1.15.3 (branch `econ/p0-parity`, 3 Dec 2026)

- `common/pop_types/*` are the 1.15.3 files plus three documented CWP deviations (no `political_agitation` x1.5 and
  `labor_movement` x0.75 engagement gates: 1840s techs absent from the CWP tree; no `law_warrior_caste` officer
  qualification). This restored `pays_land_tax` on peasants and farmers, `ignores_employment_proportionality` on
  officers and soldiers, laborer `unemployment_wealth = 10`, machinist engagement 0.25, the factory-councils and
  proprietorship/homesteading engagement multipliers. Open: whether to count political agitation as researched
  everywhere (x1.5 lower-strata engagement), as the nationalism rule in `.claude/rules/technology.md` would.
- `self_investment_chance_modifier` is on the CWP roots matching vanilla's flagged groups (manufacturing, agriculture,
  plantations, extraction, power, infrastructure) and on `bg_fossil_fuels` (vanilla's oil sits under extraction).
  The flag inherits to child groups. Vanilla's `law_traditionalism` / `law_guild_system`
  `building_self_investment_chance_add` is not ported.
- Subsistence land-law PMs: every land law has a PM in `pmg_serfdom_*` (vanilla coverage), converted to CWP scale
  (grain x2.5, farmer share halved). With the subsistence ceiling (`subsistence.md`) the land-law PM carries the
  whole subsistence income, absolute: serfdom/corvee 3, peasant proprietorship and homesteading 4, every other law 3.

**Panel of No Man's Land (25 Dec 2026, [fallout.md](fallout.md)):** `gui/00_cwp_empty_land_panel.gui` replaces two types of vanilla's `gui/country_panel.gui`, `country_panel` and `country_panel_information_content`, and one of `gui/right_click_menu.gui`, `country_right_click_menu_items`. After each game update copy all three again and put back the lines marked "Cold War Project" (no ruler and no treaty button on colonizable land).
