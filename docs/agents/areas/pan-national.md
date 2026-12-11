# Pan-national movements (`cwp_pannat_`): the tracker, its registry and the flavor hook

Owner: the pan-national area (core files below); the Latin American current `latin` is owned by the Latin America area. Branch `feat/pannat-movement` (11 December 2026), stacked on the formables rule ([formables.md](formables.md)).

## Why

Jack (11 December 2026): differences from history should be visible. A union such as Patria Grande may form, but the player must be told that "there's a pan-nationalist movement" first, through toasts and the journal, not necessarily events. The formables rule ([formables.md](formables.md)) already requires a live pan-national current in every state a union takes in (`cwp_pan_national_union_open`); this tracker makes those currents visible. It **reports and tracks only**: it never forms a union, starts a play or changes a law, an interest group or a movement.

## Design

- **One contextless journal entry per current**, `je_cwp_pannat_<current>` (`arab`, `african`, `german`, `latin`), in the group `je_group_cwp_pan_national`. It shows to every country (`should_show_when_not_involved = { always = yes }`) while the current is **live**: it governs somewhere and is organized in at least one other state, or one of its unification plays is running. It goes quiet (`can_deactivate = yes`) after a year below that rule and returns when the current revives. Involved countries (their flags in the panel) are those where the movement is organized (tier 1 or 2). Status line: a play under way / governs in several states / governs in one state / out of government. A map mode colors each state by its owner's tier. No buttons (the levers are elections, interest groups, laws and movements), no events (no choice), no modifiers, no outcome. Pattern: a reporting tracker with a map mode (je-design-patterns.md pattern 8 without the goal), modeled on `je_cwp_cold_war` (map mode) and `je_cwp_un_admission` (activation and involvement).
- The brief named the entry `je_cwp_pannat_movement`; the key carries the current instead because a contextless entry is a single instance.
- **No native progress bar** (deviation from the plan): the engine evaluates `goal_add_value` once, when the entry activates (vanilla `common/journal_entries/journal_entries.md`, "when the journal entry is activated current_value and goal_add_value are evaluated and added together to determine the goal value"), so a bar of "governments out of states organized" would show a stale goal. The counts are readable as `cwp_pannat_<current>_n2` / `_n1`.
- **Tiers per country and current:** 2 = the current governs (`_in_power`), 1 = organized but not governing (`_active`), 0 = in the sphere (`_reach`) but neither. Rises are reported at once; a fall below the reported tier is reported only after three months in a row (hysteresis).
- **Eight notifications** (`common/messages/cwp_pannat_messages.txt`, all toasts, posted to every player with `every_country = { limit = { is_player = yes } post_notification = ... }`): `rise`, `fall`, `open`, `momentum`, `quiet`, `play`, `failed`, `formed` (contract point 3). Anti-spam: the first monthly pass is silent (`cwp_pannat_<current>_seeded`; the 1946 situation is background), `rise`/`fall` share a one-year cooldown per country and current, `open` and `momentum` a five-year cooldown per current, 0 to 1 and 1 to 0 are silent (map only), `momentum` ends silently after three months below two governments. No popup: a popup needs a `popup_name` GUI in `gui/popups.gui` (vanilla `00_messages.txt` header).
- **Monthly cost:** per current one `every_country` with a culture test, political triggers only for countries in the sphere, up to two `any_diplomatic_play` scans, a few `exists` tests and two variable-only loops for involvement. No journal-entry pulse and no per-country on_action.

## Files

| File | Owner | Content |
|---|---|---|
| `common/scripted_triggers/cwp_pannat_triggers.txt` | core | `cwp_pannat_tier_at_least = { CUR N }`, `cwp_pannat_live_rule = { CUR }` |
| `common/scripted_effects/cwp_pannat_effects.txt` | core | `cwp_pannat_pulse = { CUR }`, `cwp_pannat_update_country`, `cwp_pannat_save_strongest`, `cwp_pannat_watch_play = { CUR PLAY }`, `cwp_pannat_watch_union = { CUR TAG }`, `cwp_pannat_notify = { KIND CUR }` |
| `common/scripted_triggers/cwp_pannat_registry.txt` | core (data) | `cwp_pannat_{arab,african,german}_{reach,in_power,active}` |
| `common/scripted_effects/cwp_pannat_registry_effects.txt` | core (data) | `cwp_pannat_{arab,african,german}_watch`, `cwp_pannat_registry_pulse`, `cwp_pannat_declare_counters` (never runs; declares the counters for the variable checker) |
| `common/journal_entries/cwp_pannat_movements.txt` | core (data) | `je_cwp_pannat_arab`, `_african`, `_german` |
| `common/journal_entry_groups/cwp_pannat_groups.txt` | core | `je_group_cwp_pan_national` |
| `common/on_actions/cwp_pannat_on_actions.txt` | core | `on_monthly_pulse` -> `cwp_pannat_monthly` -> `cwp_pannat_registry_pulse` |
| `common/messages/cwp_pannat_messages.txt` | core | the eight message types (first file in the mod's `common/messages`) |
| `common/customizable_localization/cwp_pannat_flavor.txt` | core; regions add one block each | selector `cwp_pannat_flavor` + 16 suffix entries `cwp_pannat_flavor_<kind>_<t\|d>`; selector `cwp_pannat_name` |
| `common/named_colors/cwp_pannat_colors.txt` | core | `cwp_pannat_in_power`, `cwp_pannat_active`, `cwp_pannat_reach` |
| `localization/english/cwp/pannat/cwp_pannat_l_english.yml` | core | notification shells, generic fields, names, statuses, map keys, the three core entries |
| `common/scripted_triggers/cwp_latam_pan_latin_hook.txt` | Latin America | `cwp_latam_pan_latin_current` (the only definition; read by `PAN_LATIN` in `cwp_pan_national_union_open`) |
| `common/scripted_triggers/cwp_latam_pannat_triggers.txt` | Latin America | `cwp_pannat_latin_reach`, `_in_power`, `_active` |
| `common/scripted_effects/cwp_latam_pannat_effects.txt` | Latin America | `cwp_pannat_latin_watch` |
| `common/journal_entries/cwp_latam_pannat.txt` | Latin America | `je_cwp_pannat_latin` |
| `common/on_actions/cwp_latam_pannat_on_actions.txt` | Latin America | sets `cwp_pannat_flavor_latam`, runs `cwp_pannat_pulse = { CUR = latin }` |
| `localization/english/cwp/latam/cwp_latam_pannat_l_english.yml` | Latin America | 16 fields + stem, `cwp_pannat_name_latin`, title, reason, entry keys |

Not touched: `common/country_formation/*`, `cwp_formation_triggers.txt`, `common/diplomatic_plays/*`, `formables.md`.

## Registry

| Current | Owner | `_reach` (primary cultures; not a subject, not decentralized) | `_in_power` (tier 2) | `_active` (tier 1) | Watched unions / plays |
|---|---|---|---|---|---|
| `arab` | core | arab, maghrebi | PAN_ARAB body: a powerful governing IG led by `ideology_cwp_baathist` or `ideology_cwp_arab_socialist` | a non-marginal IG led by either | ARA, LEV, MAG / `dp_unify_arabia` |
| `african` | core | WAU: maghrebi fulani akan mossi hausa yoruba; EAU: shona chewa hutu luba mongo kongo nilotes | PAN_AFRICAN body: a powerful governing IG led by `ideology_cwp_pan_africanist` | a non-marginal IG led by one | WAU, EAU, MAL, SGA / `dp_unify_west_africa`, `dp_unify_east_africa` |
| `german` | core | north_german, south_german | PAN_GERMAN body: `movement_german_national` at 10% or more | the same movement at 5% or more | SGF / none |
| `latin` | Latin America | north_andean, andean, south_andean, platinean, patagonian (PTG `possible`) | `cwp_latam_pan_latin_current = yes` (below) | `movement_cwp_national_populist` at 5% or more | PTG / `dp_unify_latin_america` |

Culture lists are copies of the formables' lists; keep them in sync with `common/country_formation`. The tracker does not call `cwp_pan_national_union_open` itself: under the `all_formable_nations` rule it is true for every country. Maghrebi states lie in two spheres (arab, african) and are tracked in both.

**Duplicated gate bodies (R1).** The arab, african and german `_in_power` triggers are verbatim copies of the PAN_ARAB, PAN_AFRICAN and PAN_GERMAN branches of `cwp_pan_national_union_open`, with a comment on our side. Proposed to the formables owner (their file): replace those three inline bodies with `cwp_pannat_arab_in_power = yes`, `cwp_pannat_african_in_power = yes`, `cwp_pannat_german_in_power = yes`, as PAN_LATIN already calls `cwp_latam_pan_latin_current`. Until then, diff both sides when either changes. Optional later: a `cwp_pan_national_union_open_current = { CURRENT = <cur> }` form whose non-rule branch is `cwp_pannat_$CURRENT$_in_power = yes`, so a new current needs no gate edit.

### The Latin American current (`cwp_latam_pan_latin_current`)

Country scope, three legs from game state, no tags or dates: (1) Third Position, not in a Cold War camp leader's own power bloc (`NOT has_variable = cwp_cw_core`, cached monthly by the Cold War pass); (2) a powerful interest group in government led by a jingoist (`ideology_jingoist_leader`, the National Popular Movement's own character ideology) or corporatist (`ideology_corporatist_leader`) leader; (3) a mass base: `movement_cwp_national_populist` at 10% or more, or, once its program is law (which disbands the movement), `law_corporatized_unions` with the Trade Unions powerful in government. A union needs it in the initiator and each target of `dp_unify_latin_america`, so Patria Grande needs two or more national-popular regimes outside the US bloc at once (Perón, Ibáñez and Vargas in 1953 were the historical high-water mark, and they produced only a treaty). Thresholds live only in that file. Calibration: [latin-america.md](latin-america.md), "Patria Grande".

## Variables

Country: `cwp_pannat_tier_<cur>` (0/1/2; only on countries in the sphere), `cwp_pannat_fall_<cur>` (months below the reported tier), `cwp_pannat_cd_<cur>` (365 days, rise/fall cooldown), `cwp_pannat_msg_cur` (`flag:<cur>`, the current of the last notification naming this country; read by the selectors), `cwp_pannat_flavor_<region>` (text switch, set by the region).

Global per current: `cwp_pannat_<cur>_seeded`, `_n2` (countries at tier 2), `_n1` (tier 1 or more), `_live`, `_idle` (months live while the rule fails), `_momentum`, `_mlow`, `_momentum_cd` / `_open_cd` (5 years), `_lead` (country: strongest government at the last `open`), `_play_on`, `_formed_now` (25 days). Per watched key: `cwp_pannat_play_<dp key>`, `cwp_pannat_play_init_<dp key>` (country), `cwp_pannat_formed_<TAG>`. Run counters: `cwp_pannat_count_<kind>` (+1 per notification sent, or that would have been sent with no player present), save-readable for tools/aar.

## Journal entry template

Copy for a new current; only the ids (`latin`) change. Loc: `je_cwp_pannat_<current>` and `_reason` (contract point 2); the status and map keys are generic.

```
je_cwp_pannat_latin = {
	icon = "gfx/interface/icons/event_icons/waving_flag.dds"
	group = je_group_cwp_pan_national
	context = none
	activation_description = { always = yes }

	# A contextless JE activates only when is_shown_when_inactive and possible both hold; it goes quiet when the
	# current is no longer live and returns when it revives.
	is_shown_when_inactive = { has_global_variable = cwp_pannat_latin_live }
	possible = { has_global_variable = cwp_pannat_latin_live }
	can_deactivate = yes

	should_be_involved = { cwp_pannat_tier_at_least = { CUR = latin N = 1 } }
	should_show_when_not_involved = { always = yes }
	should_be_pinned_by_default_involved = no
	should_be_pinned_by_default_uninvolved_or_context = no
	transferable = no
	weight = 40

	status_desc = {
		first_valid = {
			triggered_desc = {
				desc = cwp_pannat_status_play
				trigger = { has_global_variable = cwp_pannat_latin_play_on }
			}
			triggered_desc = {
				desc = cwp_pannat_status_momentum
				trigger = { has_global_variable = cwp_pannat_latin_momentum }
			}
			triggered_desc = {
				desc = cwp_pannat_status_one
				trigger = { global_var:cwp_pannat_latin_n2 ?= 1 }
			}
			triggered_desc = {
				desc = cwp_pannat_status_opposition
			}
		}
	}

	map_color = {
		if = {
			limit = { owner ?= { cwp_pannat_tier_at_least = { CUR = latin N = 2 } } }
			value = "cwp_pannat_in_power"
		}
		else_if = {
			limit = { owner ?= { cwp_pannat_tier_at_least = { CUR = latin N = 1 } } }
			value = "cwp_pannat_active"
		}
		else_if = {
			limit = { owner ?= { has_variable = cwp_pannat_tier_latin } }
			value = "cwp_pannat_reach"
		}
	}

	map_tooltip = {
		owner ?= {
			if = {
				limit = { has_variable = cwp_pannat_tier_latin }
				save_scope_as = cwp_pannat_map_country
				if = {
					limit = { cwp_pannat_tier_at_least = { CUR = latin N = 2 } }
					custom_tooltip_no_bullet = cwp_pannat_map_in_power
				}
				else_if = {
					limit = { cwp_pannat_tier_at_least = { CUR = latin N = 1 } }
					custom_tooltip_no_bullet = cwp_pannat_map_active
				}
				else = {
					custom_tooltip_no_bullet = cwp_pannat_map_absent
				}
			}
		}
	}
}
```

## Hook contract

Published verbatim from the judged plan.

### Pan-national flavor-hook and registry contract (v1, 11 December 2026)

The pan-national tracker (`cwp_pannat_`; owner: the pan-national area) shows each pan-national current as one
contextless journal entry, `je_cwp_pannat_<current>`, visible to every country, with a map mode, and sends
notifications to every player. It reports what the game's systems do; it never forms a union, starts a play or
changes a law, an interest group or a movement. Currents in use: `arab`, `african`, `german` (held by the core
until a region takes them over) and `latin` (Latin America area).

1. **Regional text.** (a) From your own script, set `cwp_pannat_flavor_<region>` on each country that should read
   your text (`latam`, `mena`, `afr`, `eur`, ...); remove it if your text stops fitting. (b) Add one block to the
   selector `cwp_pannat_flavor` (`common/customizable_localization/cwp_pannat_flavor.txt`), directly above the
   generic fallback: `text = { trigger = { has_variable = cwp_pannat_flavor_<region> var:cwp_pannat_msg_cur ?= flag:<current> } localization_key = cwp_<region>_pannat_ }`.
   The `cwp_pannat_msg_cur` test is required: a country can lie in two currents (a Maghrebi state is in the
   pan-Arab and the Pan-African sphere). (c) In your own loc file write all sixteen notification keys
   `cwp_<region>_pannat_<kind>_t` and `_d` for kind in `rise, fall, open, momentum, quiet, play, failed, formed`,
   plus the stem `cwp_<region>_pannat_: "template"`. A missing key shows raw; countries without your switch read
   `cwp_pannat_generic_<kind>_t|_d`.
2. **Journal text** (if you own a current). Write `cwp_<region>_pannat_title` and `cwp_<region>_pannat_reason` and
   point the entry at them: `je_cwp_pannat_<current>: "$cwp_<region>_pannat_title$"`,
   `je_cwp_pannat_<current>_reason: "$cwp_<region>_pannat_reason$"`. The entry is shared by every country, so the
   reason is third person.
3. **When each notification fires and whom it names** (`scope:cwp_pannat_country`, written
   `[SCOPE.sCountry('cwp_pannat_country').GetNameNoFlag]`): `rise`, the current takes power in this country;
   `fall`, it has been out of power here for three months; `open`, the movement becomes visible across borders
   (governs one state, organized in another), naming its strongest government; `momentum`, it governs two or more
   states, naming the largest; `quiet`, a year without that, naming the government named at `open`; `play`, a
   unification play starts, naming the initiator, with the target as `scope:cwp_pannat_other`; `failed`, the
   play ended without a union, naming the initiator; `formed`, a union the current backs is proclaimed, naming the
   new state. The movement's name: `GetCustom('cwp_pannat_name')` on the same scope, or write it yourself.
4. **Lengths and voice.** `_t` 39 characters or fewer; `_d` 40 words or fewer; `_reason` 100 words or fewer.
   No dates and no outcome stated as fact (notifications fire from game state at any time; `formed` must fit a
   union made by war or by treaty); dynamic names; real quotations only; Wikipedia-style present-tense period
   voice per `docs/agents/loc-style.md`; no personified objects or ideas.
5. **Adding or taking over a current.** Provide, in your own files: country triggers `cwp_pannat_<current>_reach`
   (not a subject, not decentralized, primary culture in the formables' lists; no politics),
   `cwp_pannat_<current>_in_power` (the current governs: **the same condition `cwp_pan_national_union_open`
   uses for it**; if you define a new current, AAR's gate calls your trigger) and `cwp_pannat_<current>_active`
   (organized, not governing); the effect `cwp_pannat_<current>_watch` with one
   `cwp_pannat_watch_union = { CUR = <current> TAG = <TAG> }` per union the current backs, then one
   `cwp_pannat_watch_play = { CUR = <current> PLAY = <dp key> }` per unification play (the only place tags and
   play keys appear); the entry `je_cwp_pannat_<current>` copied from the template in this document (only ids
   change); the name key `cwp_pannat_name_<current>` and its block in the selector `cwp_pannat_name`; and one line
   in your own monthly on_action: `cwp_pannat_pulse = { CUR = <current> }`. To take over a core-held current,
   ask the owner to move its lines out of `cwp_pannat_registry*.txt` in the same commit.
6. **Touch only your own block, triggers, effects and keys.** Do not edit core files, another region's block, the
   suffix entries or the generic keys; ask the owner.
7. **Readable state for other content (do not set):** country `var:cwp_pannat_tier_<current>` (0 organized nowhere
   here / 1 organized / 2 governing; present only on countries in the sphere); global `cwp_pannat_<current>_live`,
   `_momentum`, `_play_on`, `_n2`, `_n1`, `_lead` (country), `cwp_pannat_formed_<TAG>`, and the counters
   `cwp_pannat_count_<kind>`.

## Tests and open checks

Static checks (11 December 2026): `check_mod.py` clean on every touched file; `check_content.py` shows only artefacts of `$CUR$`/`$PLAY$`/`$KIND$` parameters and of the notification/selector naming conventions (keys reached by `GetCustom` and `notification_<key>_name`); `check_doc_facts.py` current. **Not yet run in game** (no launch in this pass). To do on Forge, in this order:

1. **Load:** no new error.log lines over the branch baseline. Watch: the new `common/messages` folder, `$CUR$`/`$PLAY$`/`c:$TAG$` substitution, both selectors, the named colors, the variable checker on parameter-built names.
2. **Start probe (1946.1.1):** tiers per current and which currents are live; zero notifications and zero counter movement on the first pulse.
3. **Forced rise** (console, test save): a Bolivian or Peruvian IG led by a corporatist leader powerful in government with the National Popular Movement at 10%+: `rise` toast as a player, the entry appears for an uninvolved player (USA), map colors and tooltip, involved flags. A second country: `momentum` once; no repeats. Remove one: `fall` after three months only.
4. **U1:** nested `GetCustom` (notification shell -> selector -> key that reads `SCOPE.sCountry(...)` and `GetCustom('cwp_pannat_name')`) resolves in a notification. Fallback if not: `cwp_pannat_notify` picks regional message types in script (`cwp_<region>_pannat_<kind>`), contract point 1 becomes "add your message types".
5. **U2:** whether notification text re-renders later from live state (matters only for `cwp_pannat_msg_cur` on Maghrebi states). Fallback: per-current message types.
6. **Play and formation** with `all_formable_nations`: start `dp_unify_latin_america` by console: `play`; white peace: `failed`; again and annex to form PTG: `formed`, no `failed`.
7. **Observer run 1946-1966** (cwp-runs): counters per kind (target about 10 per decade worldwide at most); monthly pulse cost. If all four entries stay live for decades, raise the live rule to `_n1 >= 3` (R7).
8. **Drift check:** diff the arab/african/german `_in_power` bodies against `cwp_pan_national_union_open`.
9. **GUI screenshots** (Jack's rule): the panel, outliner line, map mode, one toast; title and status widths.
10. `formables.md` (formables owner) still says PTG is closed until the stub is replaced; it now is.
