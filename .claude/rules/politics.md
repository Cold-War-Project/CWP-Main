---
paths:
  - "common/laws/**"
  - "common/law_groups/**"
  - "common/amendments/**"
  - "common/institutions/**"
  - "common/interest_groups/**"
  - "common/interest_group_traits/**"
  - "common/ideologies/**"
  - "common/parties/**"
  - "common/political_movements/**"
  - "common/political_movement_categories/**"
  - "common/political_movement_pop_support/**"
  - "common/political_lobbies/**"
  - "common/political_lobby_appeasement/**"
  - "common/government_types/**"
  - "common/legitimacy_levels/**"
  - "common/social_classes/**"
  - "common/social_hierarchies/**"
  - "common/acceptance_statuses/**"
  - "common/decrees/**"
---

# Politics: laws, interest groups, ideologies, movements, governments

Replaced folders (mod defines everything, no keywords): `laws`, `law_groups`, `institutions`, `interest_groups`, `ideologies`, `parties`, `government_types`. Vanilla still loads in: `amendments`, `interest_group_traits`, `political_movements` and its helpers, `political_lobbies`, `legitimacy_levels`, `social_classes`, `social_hierarchies`, `acceptance_statuses`, `decrees`; the mod changes those through `zz_vanilla_*.txt` keyword files and same-name overwrites (`political_movements/00_*`..`05_*`, three `amendments/00_amendments_*_04.txt`, `decrees/00_decree.txt`). `legitimacy_levels`, `social_classes`, `acceptance_statuses`, `political_movement_categories` and `political_lobby_appeasement` have no mod files: pure vanilla.

The dependency that causes most errors: **every ideology lists a stance for laws by law group**, so a law or law group added, renamed or removed must be reflected in `common/ideologies`, and in every vanilla movement, amendment, journal entry and event that still mentions it.

## Law groups (`common/law_groups/00_laws.txt`)

```
lawgroup_judiciary = {
	law_group_category = power_structure     # power_structure / economy / human_rights
	base_enactment_days = 150                # optional
	enactment_approval_mult = 2.0            # optional
	ideological_opinion_impact = 1.0
	regime_change_min_progressiveness_difference = 50   # optional (1.15.2; replaced affected_by_regime_change): a regime change imposes the holder's law in this group if progressiveness differs by at least this; absent or 0 = never
	change_allowed_trigger = { }             # optional, country scope
	linked_social_hierarchy = x              # optional
}
```
Mod groups (24): `governance_principles distribution_of_power citizenship caste_hegemony church_and_state bureaucracy army_model internal_security judiciary economic_system trade_policy corporate_affairs taxation land_reform policing education_system health_system free_speech labor_rights childrens_rights rights_of_women welfare migration labour_associations` (prefix `lawgroup_`). Vanilla groups the mod dropped (e.g. navy model, colonization, slavery) may still be named by vanilla files that load: check before assuming. The mod keeps such vanilla law keys as empty, group-less stubs (`laws/00_slavery.txt`, `laws/00_colonial_affairs_compatibility.txt`); do not delete them or give them a group.

A new law group also needs: `country_can_impose_same_<lawgroup>_in_power_bloc_bool` modifier type if power bloc law imposition should cover it, loc, a starting law for every country in `history/countries`, and stance blocks in ideologies.

## Laws (`common/laws/00_<group>.txt`)

```
law_cwp_example = {
	group = lawgroup_judiciary
	icon = "gfx/interface/icons/law_icons/x.dds"
	progressiveness = 50                     # -100 .. 100
	parent = law_other                       # optional: a variant; inherits ideological stances of the parent
	unlocking_technologies = { tech }
	unlocking_laws = { law_a }               # need one of
	disallowing_laws = { law_b }
	requires_law_or = { law_c law_d }
	is_visible = { }   can_enact = { }       # country scope; scope:law available in can_enact
	can_impose = { }                         # root = target, scope:initiator available
	on_enact = { }  on_activate = { }  on_deactivate = { }
	modifier = { country_authority_add = 100 }
	institution = institution_judiciary      # optional pair
	institution_modifier = { }
	tax_modifier_very_low = { } ... tax_modifier_very_high = { }   # taxation laws
	acceptance_modifier = { }
	ai_will_do = { }
	ai_enact_weight_modifier = { value = 0 }  # added to a base weight in the low hundreds; root = country, scope:law
	ai_impose_chance = { value = 0 }
}
```
- Exactly one law per group is active per country. Every country must start with one law from every group (set in `history/countries` via `activate_law = law_type:law_x` or the starting law package effects).
- `has_law = law_type:x` matches that exact law; `has_law_or_variant = law_type:x` also matches variants (`parent`). Prefer the latter unless the variant must be excluded.
- Some laws drive engine behaviour through boolean modifier types (`country_..._bool`), not through their key. Copy the modifier block of the vanilla law that has the behaviour you want.
- Some law keys are referenced in defines and vanilla scripted triggers (`country_has_voting_franchise`, monarchy checks, slavery checks). The mod's same-name overwrites `scripted_triggers/00_scripted_triggers.txt` (`country_has_voting_franchise`) and `00_ep2_victoria_scripted_triggers.txt` (`country_has_monarchy_law`) remap those (grep `common/scripted_triggers` for others); update them when a governing law is renamed.

- **Subjecthood needs a sovereign** (`unlocking_laws`: monarchy, theocracy, chiefdom, colonial administration, as vanilla). A republic or corporate state has its variant `law_cwp_formal_citizenship` (same modifiers, no institution). Script that gives a republic `law_subjecthood` calls `cwp_citizenship_fit_republic` afterwards, and a test for either law uses `has_law_or_variant = law_type:law_subjecthood`.

## Institutions

`institution_x = { icon = "..." background_texture = "..." modifier = { } dynamic_name = { } }`. An institution only gains levels through a law that names it (`institution = `). Mod set: `voting citizenship church_and_state home_affairs economic_system land_reform police corporate_affairs free_speech workplace_safety social_security border_control health_system schools administration judiciary` (prefix `institution_`).

## Amendments

`amendment_x = { parent = law_x  allowed_laws = { }  modifier = { }  possible = { }  would_sponsor = { }  can_repeal = { }  ai_will_revoke = { }  amendment_activism_multiplier = 1.0  on_activate = { }  on_deactivate = { } }`. `parent` and `allowed_laws` must name laws that exist in the mod; vanilla amendments pointing at removed laws are neutralised in `zz_vanilla_amendments.txt` / `zz_vanilla_unwanted_amendments.txt`.

## Interest groups (`common/interest_groups/cwp_<ig>.txt`)

The mod has **nine**: the vanilla eight plus `ig_bureaucrats`. (The engine logs `Additional Interest Group Types database objects added` because of the ninth; that line is on the ignore list.)

The eight vanilla-derived IG files carry the full key set; `cwp_bureaucrats.txt` lacks the leader/character weights and reuses the petty bourgeoisie revolution `layer`. Copy a vanilla-derived file, not the bureaucrats one. Key points:
- `index` must be unique and contiguous; `layer` names the revolution map layer.
- `ideologies = { }` are the IG's base ideologies; `character_ideologies = { }` the pool for its leaders.
- `enable = { }`, `on_enable = { }` (vanilla handles IG traits only here, with `set_ig_trait = ig_trait:x`), `on_disable = { }`, `on_character_ig_membership = { }`.
- `pop_potential = { }` (which pops may join at all), `pop_weight = { }` (attraction script value, pop scope).
- Leader/character weights: `monarch_weight`, `agitator_weight`, `commander_weight`, `executive_weight`, `magnate_weight`, their `*_leader_weight` twins, `noble_chance`, `female_*_chance`, `priority_cultures`.
- `traits = { }` is marked deprecated by Paradox but still present.

IG traits (`interest_group_traits`): `{ icon = "..." min_approval = loyal/happy  (or max_approval = unhappy)  modifier = { } }`.

Per-IG modifier types (`interest_group_<ig>_pol_str_mult`, `_approval_add`) come from vanilla for the eight vanilla IGs. None exist for `ig_bureaucrats`: define them in `cwp_country_modifier_types.txt` before using them.

## Politics paradigm

- Interest groups are blocs with a shared material base and method of power (unions: mass action; the apparatus: the machinery of state). Their ideologies are mostly fixed; change them only through a JE or event that tracks a lasting structural shift (a revolutionary vanguard replacing the army, a command economy remaking the bureaucracy, the end of a monarchy weakening landowners' ties to the crown).
- An IG leader is whoever draws power from that IG, whatever their background, education or ideology; their ideology is a temporary pull on the bloc. Agitators head movements, and their IG is the base where they find the most purchase. Movements are ideological forces that act on one or many IGs. Foreign powers act through lobbies, events and JEs where that is historically sensible.
- So CWP character ideologies carry no IG allowlist, only a blocklist where interests are diametrically opposed ("only in the negative direction", e.g. a land reformer never leads Rural Landowners): communist currents and democratic socialists never lead Business Interests or Rural Landowners; land-reform currents (agrarian reformer, liberation theologist, Arab/African socialist, market socialist) never lead Rural Landowners; Kemalists and Ba'athists never lead Religious Groups; libertarians never lead the Bureaucratic Apparatus or Organized Labor; dissident democrats never lead the Bureaucratic Apparatus. The same `NOR` sits in both triggers (agitators too). Everything else is weights: both leader weights multiply by 0.25 outside the current's usual bases (the `NOR` list, which `docs/ideologies/validate.py` reads as the usual bases). Decision 11 still limits the Bureaucratic Apparatus to communist/party-state laws for the currents that had it. Figure-pool `ig` follows the same rule (`tools/figure_pool/figures.tsv`).
- Goal: a stable, legitimate ruling coalition emerges from these forces without scripting. Anti-goal: a historical leader starting at 0.5% clout because they sit in the "correct" IG.

## Ideologies

- IG/movement ideology: `ideology_x = { icon = "..."  lawgroup_x = { law_a = strongly_approve law_b = neutral ... } ... }`. Stances: `strongly_approve`, `approve`, `neutral`, `disapprove`, `strongly_disapprove`. A law missing from a listed group counts as neutral; list every law of a group you include so the intent is explicit.
- Character ideology: add `character_ideology = yes`, plus `interest_group_leader_trigger`/`_weight`, `non_interest_group_leader_trigger`/`_weight`, optional `country_trigger`, `priority`, `show_in_list = no`.
- Only law keys and group keys that exist in the mod may appear. After changing laws, grep `common/ideologies` for the old key.

## Ideology tech gates

No ideology, and no movement that serves one, is gated on `game_date`: a political current becomes available when the country researches a tech that plausibly lets it form as an organized movement. Put `has_technology_researched = <tech>` in the block the date sat in (`country_trigger` for character ideologies, `creation_trigger` for movements), pick a society tech timed near the current's historical emergence, never one country's event. A 1946 character who holds an ideology keeps it whatever the country has researched (the `country_trigger` only steers new leaders), but prefer a tech every start holder has.

| Ideology / movement | Old gate | Tech (era) | Why |
|---|---|---|---|
| `ideology_cwp_civil_rights_reformer` | 1955.1.1 | `terrestrial_broadcasting` (1) | National radio and television carry protest campaigns to a national audience. Start holder A. Philip Randolph (USA) has it |
| `ideology_cwp_liberation_theologist` | 1971.1.1 | `mass_higher_education` (4) | Grew from seminary and university-trained clergy and the literacy movements of the 1960s |
| `ideology_cwp_green` | 1980.1.1 | `clean_air_measures` (4) | Green politics grew out of the pollution and anti-nuclear fights; first green parties 1972 |
| `ideology_cwp_libertarian` | 1962.1.1 | `floated_exchange_rates` (5) | The organized libertarian movement (Libertarian Party 1971) rose with the monetarist critique of Bretton Woods |
| `ideology_cwp_dissident_democrat` | 1977.1.1 | `detente_politics` (4) | Helsinki-process human-rights commitments gave dissident groups their platform |
| `ideology_cwp_agrarian_reformer` | 1951.1.1 | `economic_science` (1) | Smallholder land-reform parties predate 1946; start holders in POL, YUG, GUA. A formal gate every country has |
| `ideology_cwp_baathist` | 1947.4.7 | `academia` (1) | Founded by university-educated teachers; active in 1946 (start holder in SYR). A formal gate every country has |
| `ideology_cwp_pan_africanist` | 1957.3.6 | `academia` (1) | Led by graduates of Western universities; the 1945 Manchester congress predates the start (holder in GLC) |
| `ideology_cwp_islamic_democrat` | 1949.12.1 | `academia` (1) for Southeast Asian Sunni states; `mass_higher_education` (4) for other Muslim states (`cwp_islamic_democrat_country`) | Western-educated Muslim intellectuals; Masyumi founded 1945 (holder in IDS). Elsewhere the current grew from the Islamist student and professional movements (National Salvation Party 1972, MTI 1981) |
| `ideology_cwp_monarchic_modernizer` | 1963.1.26 | `management_cybernetics` (4) | State-led modernization through planning agencies and technocrats |
| `ideology_cwp_neocommunist` | 1975.1.1 | `detente_politics` (4) | Détente loosened bloc discipline, letting western communist parties distance themselves from Moscow |
| `ideology_cwp_market_socialist` | 1978.12.18 | `management_cybernetics` (4) | The planning-reform debates of the 1960s (Liberman, the Kosygin reform, Hungary's New Economic Mechanism) that let socialist economists argue for prices and markets; Yugoslav self-management predates it but runs as its own system |
| `ideology_cwp_maoist` (non-Han) | 1960.1.1 | `mass_higher_education` (4) | Maoism abroad was carried by student and university movements |
| `ideology_cwp_arab_socialist` | 1952.1.1 | `technical_assistance` (2) | Development planning with foreign aid and advisers |
| `ideology_cwp_african_socialist` | 1961.1.1 | `technical_assistance` (2) | Cooperative development planning with foreign aid and advisers |
| `movement_cwp_peasant_revolutionary` | 1949.1.1 (Han), 1960.1.1 (others) | `economic_science` (1, every country at start) | Peasant movements predate 1946, as for the agrarian reformer; moved (Dec 2026) off `technical_assistance` / `mass_higher_education`, which kept it from forming at all by 1960 in the A/B. China is held back only by `cwp_in_unresolved_civil_war` (below) |
| `movement_cwp_market_reform` | 1975.1.1 | `floated_exchange_rates` (5) | Stagflation and the end of fixed exchange rates opened market reform |
| `movement_cwp_reform_communist` | none (new 10 Dec 2026) | `electronic_data_processing` (3) | The New Course 1953, the Thaw and the Polish October 1956, the first planning-reform debates; its neocommunist and market-socialist leaders keep their later gates |

`game_date >= 1946.1.1` lines were always true and were removed. `docs/ideologies/validate.py` now fails any `game_date` gate in a character ideology's `country_trigger` or a movement's `creation_trigger` (its old per-ideology date table was stale). The `economic_science` and `academia` gates are formal on purpose: every 1946 country holds them, and they keep each current on the tech-gate pattern. Green leaders have their own party, `green_party` (`common/parties/green_party.txt`, `unlocking_technologies = { clean_air_measures }`); one party type serves every country, with country names in its `name` block, as the other parties do.

`movement_cwp_peasant_revolutionary` cannot form, or start a revolution, while its country is in an unresolved civil war (`cwp_in_unresolved_civil_war`, `common/scripted_triggers/cwp_movement_civil_war_triggers.txt`: an engine civil war, a `dp_revolution` or `dp_cwp_chinese_civil_war` play the country is in, or the Chinese Civil War JE still running for a belligerent; the movement returns when that JE concludes, whatever the outcome). Held back in China until the Chinese Civil War is over; with the `economic_science` gate this hold is the only thing keeping it out of China during the war. `ideology_cwp_green` was taken out of `cwp_social_democrat_party_character` (`common/scripted_triggers/cwp_cold_war_party_triggers.txt`), so green-led IGs no longer count as social-democrat-led in the join weights of the seven parties that read that trigger; in the USA, where `green_party` is not valid, green-led IGs therefore lose their pull toward the Democrats.

## Parties, movements, lobbies

- `parties`: `{ color = { }  name = { first_valid = { triggered_desc = { desc = key trigger = { } } desc = fallback } }  icon = { }  unlocking_technologies = { }  valid_for_country = { }  available_for_interest_group = { }  join_weight = { } }`. Party names are the place for country flavour.
- `political_movements`: see vanilla `political_movements.md` (complete and current). Required in practice: `category`, `ideology`, `character_ideologies`, `creation_trigger`, `creation_weight`, `pop_support_trigger`, `pop_support_weight`, `pop_support_factors`, `character_support_trigger`/`_weight`, optional `revolution = { }` / `secession = { }` blocks, `disband_trigger`, `on_created`, `on_disbanded`. Mod overrides are split over five `zz_vanilla_*political_movements.txt` files by family. A movement whose name is one country's organization is gated to that country by condition (`common/scripted_triggers/cwp_movement_country_triggers.txt`: the All-India Muslim League and the Hindu Mahasabha need five states of the Indian subcontinent), in `creation_trigger` and, negated, in `disband_trigger`.
- `political_lobbies`: `category = foreign_pro_country/foreign_anti_country/foreign`, `can_create`, `on_created`, `requirement_to_maintain = { trigger = { } on_failed = { } swap_type_on_failed = x }`, `appeasement_factors_pro/anti`, `available_for_interest_group`, `join_weight`. Root is the interest group; `scope:country`, `scope:target_country`, `scope:political_lobby`.

## Government types (`common/government_types`)

```
gov_cwp_example = {
	transfer_of_power = presidential_elective   # hereditary / dictatorial / presidential_elective / parliamentary_elective
	male_ruler = "RULER_TITLE_PRESIDENT"   female_ruler = "RULER_TITLE_PRESIDENT"
	male_heir = "..."  female_heir = "..."      # hereditary ones
	possible = { has_law_or_variant = law_type:law_presidential_republic }
	on_government_type_change = { change_to_presidential_elective = yes }
	on_post_government_type_change = { post_change_to_presidential_elective = yes }
	new_leader_on_reform_government = no        # presidential: no (a cabinet change keeps the president); parliamentary: yes
	uses_regnal_numbers = yes                   # optional
}
```
- A country takes the **first** government type whose `possible` is true, in file load order: put specific ones before generic fallbacks and make sure every combination of governance/distribution laws lands somewhere. It keeps the type it has for as long as that type's own `possible` holds, even when an earlier type becomes valid or its law is re-activated (seen in game, Dec 2026): to move it, the old type's `possible` must fail.
- The `change_to_*` / `post_change_to_*` scripted effects must match `transfer_of_power`. Ruler title keys need loc.

## Social structure

- `social_hierarchies`: one must have `is_default = yes`. `social_classes`: each names `social_hierarchy`, `strata` (lower/middle/upper), `allowed_professions = { pop types }`, optional `pop_criteria`. Every pop must match exactly one class of its hierarchy and each hierarchy needs at least one class per strata. If a pop type is added, add it to a class or the game can crash or corrupt saves (vanilla readme says so explicitly).
- `acceptance_statuses`: thresholds must be unique, one must equal the `MIN_ACCEPTANCE_VALUE` define.
- `legitimacy_levels` (vanilla only): keys `legitimacy_level_illegitimate/unacceptable/contested/legitimate/righteous` with `threshold` and `modifier`.

## Decrees (`common/decrees`)

`decree_x = { texture = "..." modifier = { state_ modifiers } cost = 100 unlocking_technologies = { } unlocking_laws = { } country_trigger = { } state_trigger = { } ai_weight = { } }`. Mod overrides: same-name overwrite `00_decree.txt` plus `zz_vanilla_decrees.txt`.
