# The worldwide coup system (`ip4_coup.*`, `cwp_coup.*`)

Branch `feat/cold-war-coups` (stacked on `feat/latam-cold-war-content`), worktree `~/forge/worktrees/coups`, prefix `cwp_coup_`. Built 2 December 2026 from a judged plan (two plans, one judge). Jack's decisions (2 Dec 2026): coups work globally, and the player's own country can be couped, as in vanilla.

The mod revives vanilla's coup pipeline (`je_ip4_coup`, the `ip4_coup.*` events, `create_coup_*`, Orchestrate Coup) as the one coup system in the mod. The former Latin American chain `cwp_latam_coup.1`-`.6` is migrated into it; Latin America supplies regional text through the flavor hook. Outcomes come from game values only: the plotter's `commander_coup_strength` against the country's `country_coup_resistance` (bar and roll), the officers' grievance (`cwp_coup_pressure`), and the choices of the government and the new rulers. Nothing is gated by date, tag or region.

## Flow

```
on_monthly_pulse_country
  -> cwp_coup_pulse_base / cwp_coup_pulse_high   (cwp_coup_on_actions.txt; trigger = gate + pressure tier; weighted roll)
       -> ip4_coup.1  plot              [flavor 1]  officers into the cabinet | raise military pay | garrisons on alert -> je_ip4_coup
Orchestrate Coup / JE7 covert button
  -> var:coup_sponsor on the target -> cwp_coup_begin_sponsored_plot -> create_coup_event_from_character
       -> ip4_coup.11 foreign-backed plot           stand firm -> JE | denounce the sponsor -> JE + exposure
Europe cwp_eur_tr.3, vanilla callers
  -> create_coup_from_character -> je_ip4_coup directly
je_ip4_coup (vanilla bar, weekly; coup_pulse_events; ip4_coup.4 when the plotter loses units;
             exile/retire/accident interactions -> character_execute_immediate_coup -> ip4_coup.2)
  bar 120 -> ip4_coup.2 the officers move [flavor 2]  loyal garrisons | workers' militias | step down
               -> cwp_coup.2 (hidden roll, 7 days) -> cwp_coup_succeed -> cwp_coup.1 new rulers [flavor 4]
                                                  -> cwp_coup_fail    -> cwp_coup.3 crushed     [flavor 5]
                                                                         + sponsor: cwp_coup.4 exposed
  bar 0 / timeout -> ip4_coup.3 plotters give up: retire quietly | put on trial (exposes sponsor) | security services
```

- **Plot start.** `cwp_coup_can_start_plot`: at peace, no caretaker promise running (`cwp_coup_caretaker`), eligible (`cwp_coup_country_eligible`: not a subject, not revolutionary, not decentralized, not a communist state, player switch), no plot under way, no cooldown, no government reform in its free period (`has_free_government_reform`: a newly reformed government not yet open to radical pressure), an Armed Forces grievance (Armed Forces approval -5 or lower, or the Armed Forces insurrectionary), pressure 3 or more, and a plotter candidate. The grievance is required for every domestic plot; the pressure score only sets the rate. `ip4_coup.1` re-checks the trigger, so any module can fire the event.
- **Plotter** (`cwp_coup_is_plotter_candidate`, character): a general, an admiral or the Armed Forces IG leader (IG not marginal); alive, free, not the ruler; loyalty below `LOYALTY_UNCERTAIN_THRESHOLD` or his IG's approval -5 or lower; `commander_coup_strength` at least 0.9 times the government's resistance. The strongest candidate leads (`cwp_coup_begin_plot`). Sponsored plots use `cwp_coup_is_sponsored_candidate` (loyalty below neutral or IG approval below 0, ratio 0.75).
- **Pressure** (`cwp_coup_pressure`, `common/script_values/cwp_coup_values.txt`): Armed Forces approval -5 (+2) and -10 (+1), insurrectionary (+2), powerful (+1); legitimacy below 40 (+1) and 20 (+1); default (+2) or debt at 75% of the ceiling (+1); a lost war (`recently_lost_war`, +2); the left in power (`cwp_coup_left_in_power`, +2); the army opposes the bill being enacted (+1); a foreign sponsor (+2).
- **Success** (`cwp_coup_succeed`): vanilla's `ip4_coup_victory_effect` (government effects through the `REPLACE` in `zz_vanilla_scripted_effects.txt`: the plotting IG's leader becomes ruler in republics and corporate states, the IG governs, an election in 3 months under a franchise; law effects: the enacting bill is cancelled if the IG opposes it and the IG's top preferred law is enacted; technical effects: notifications, the sponsor's catalyst, obligation and leverage under a pact, `successful_coups` +1). Then `cwp_coup.1`: the new rulers choose a caretaker government (`cwp_coup_caretaker`, 3 years), a junta (`law_oligarchy`) or a strongman (`law_autocracy`, the coup leader becomes ruler outside monarchies). The mod's government types `gov_junta` and `gov_military_dictatorship` follow from the law and the Armed Forces leading the government.
- **Failure** (`cwp_coup_fail`): vanilla's crushed branch (notifications, radicals in the rising's state and among soldiers and officers, `failed_coups` +1, the IG's `failed_coup`), cooldown 3 years, the sponsor exposed, then `cwp_coup.3` (purge or amnesty).
- **Exposure** (`cwp_coup_expose_sponsor`, once per plot): the sponsor gets `cwp_coup.4`: deny (infamy by the target's rank, vanilla's old start-of-pact table, with the mod's superpower rank counted as major; relations -30) or acknowledge (prestige modifier, relations -10, the orchestrate_coup pact broken). Triggered by a crushed coup, the "denounce" option of `ip4_coup.11` and the "trial" option of `ip4_coup.3`.

## Orchestrate Coup (`common/diplomatic_actions/57_orchestrate_coup.txt`)

A covert lever for both camps. Influence only: the pact keeps vanilla's `cost = 100`; the money transfer to the target's pops is gone. The pro-country lobby requirement is gone from `possible` and from `requirement_to_maintain` (most countries have no lobby). `possible`: the target is open (`cwp_coup_can_be_sponsored`, tooltip `cwp_coup_target_open_tt`). While the pact runs the target has `country_coup_resistance_mult` -0.25. Infamy is charged only on exposure. The DLC gate `has_dlc_feature = ep2_content` stays (vanilla parity, Jack's call below). AI: only countries in a camp propose (camp leaders evaluate at 0.05, major powers in a camp at 0.02); the West against left-led governments, the East against Western-aligned governments not led by the left, or anyone against an ideological opposite; one sponsorship per 4 years (`cwp_coup_ai_sponsor_cd`); `max_influence_spending_fraction = 0.15`. Players outside the camps can still use it.

JE7's covert action button (`cwp_latam_int_covert_button`) is the DLC-free lever: it keeps its money cost (cash to officers) and calls `cwp_coup_begin_sponsored_plot`.

## Stable API

| Kind | Names |
|---|---|
| Events | `ip4_coup.1` (fire it to start a plot; re-checks `cwp_coup_can_start_plot`), `ip4_coup.11`, `ip4_coup.2`, `ip4_coup.3`, `ip4_coup.4`, `cwp_coup.1` (new rulers), `cwp_coup.2` (hidden roll), `cwp_coup.3` (crushed), `cwp_coup.4` (sponsor exposed) |
| Triggers | `cwp_coup_player_allowed` (the player switch, default `always = yes`), `cwp_coup_country_eligible`, `cwp_coup_is_under_way`, `cwp_coup_on_cooldown`, `cwp_coup_left_in_power`, `cwp_coup_army_opposes_bill`, `cwp_coup_is_plotter_candidate` / `cwp_coup_is_sponsored_candidate` (character), `cwp_coup_has_plotter`, `cwp_coup_can_start_plot`, `cwp_coup_can_be_sponsored` |
| Effects | `cwp_coup_begin_sponsored_plot` (set `coup_sponsor` on the target first, with `years = 3` as a backstop expiry), `cwp_coup_succeed`, `cwp_coup_fail`, `cwp_coup_save_scopes` (`scope:golpista_general`, `scope:golpista_ig`), `cwp_coup_clear_vars`, `cwp_coup_defuse = { YEARS = n }`, `cwp_coup_expose_sponsor`, `cwp_coup_save_cold_war_reason`; vanilla `create_coup_from_character = { CHARACTER = scope:x }` for a plot led by a given character. `create_coup_from_character` itself does nothing while `cwp_coup_is_under_way` is true (guard added in our overwrite, so Europe's `cwp_eur_tr.3` and the Portugal decision cannot start a second plot); callers should still check `cwp_coup_is_under_way = no` (and usually `cwp_coup_on_cooldown = no`) so their own text and effects match: a plot can be pending in an `ip4_coup.1` / `.11` popup or in the seven-day roll without the JE |
| on_actions (hooks) | `cwp_coup_on_succeeded`, `cwp_coup_on_failed` (root = the country) |
| Variables (country) | `cwp_coup_recent` (2 years after a success), `cwp_coup_caretaker` (3 years after the caretaker promise; no new domestic plot while it runs), `cwp_coup_cooldown` (5 years after success, 3 after failure, 2-3 after a defused plot), `coup_sponsor` (vanilla's, the sponsor country; 3-year backstop expiry, removed by the cleanup), `cwp_coup_rolling` (14 days, roll pending), `cwp_coup_plotter` / `cwp_coup_leader` (30 days, the plotter for the roll and the new rulers' event) |
| Script values | `cwp_coup_pressure`, `cwp_coup_strength_ratio` (0.9), `cwp_coup_sponsored_ratio` (0.75) |
| Coup reasons (JE text) | vanilla 1-7 where they apply, else 10 economic crisis, 11 defeat in war, 12 the left in government, 13 a government without authority, 14 the army's grievances (`cwp_coup_reason_<n>`, through `get_coup_je_text` in `victoria_ip4_custom_loc.txt`) |

### Migration from `cwp_latam_coup.*` (2 December 2026)

| Old | New |
|---|---|
| event `cwp_latam_coup.1` | live forwarder (hidden, orphan): fires `ip4_coup.1`. `cwp_latam_coup_sponsor` is no longer read: set `coup_sponsor` and call `cwp_coup_begin_sponsored_plot` |
| events `cwp_latam_coup.2`-`.6` | hidden orphan stubs (.2 -> `ip4_coup.2`, .3 -> `cwp_coup.2`, .4 -> `cwp_coup.1`, .5 -> `cwp_coup.3`, .6 -> `cwp_coup.4`) |
| triggers `cwp_latam_coup_conditions`, `cwp_latam_golpista_available`, `cwp_latam_coup_player_allowed` | wrappers of `cwp_coup_can_start_plot`, `cwp_coup_has_plotter`, `cwp_coup_player_allowed` |
| effects `cwp_latam_execute_coup`, `cwp_latam_coup_failed`, `cwp_latam_coup_save_scopes`, `cwp_latam_coup_clear_vars` | wrappers of `cwp_coup_succeed`, `cwp_coup_fail`, `cwp_coup_save_scopes`, `cwp_coup_clear_vars` |
| vars `cwp_latam_couped_recently`, `cwp_latam_coup_under_way`, `cwp_latam_coup_cooldown`, `cwp_latam_coup_sponsor`, `cwp_latam_golpista` | `cwp_coup_recent`, trigger `cwp_coup_is_under_way`, `cwp_coup_cooldown`, `coup_sponsor`, vanilla `golpista_var` / `scope:golpista_general` |
| selector `cwp_latam_coup_flavor` | `cwp_coup_flavor` |
| modifiers `cwp_latam_military_pay_cost`, `_loyal_garrisons`, `_workers_militias`, `_caretaker_government`, `_military_junta`, `_purged_officers`, `_covert_exposed`, `_covert_success` | the same with `cwp_coup_` (`common/static_modifiers/cwp_coup_modifiers.txt`) |

Every reader inside the LatAm module has moved; the wrappers and stubs are for other threads for one cycle. LatAm chains its prior-coup bookkeeping to `cwp_coup_on_succeeded` (`cwp_latam_on_coup_succeeded`).

## Frequency target

Successful coups per year, from Powell & Thyne-type counts. Untested; tune from an observer run counting the vanilla globals `num_coups` (journal entries started), `successful_coups` and `failed_coups`.

| Period or region | Target |
|---|---|
| Worldwide, 1946-59 | 2-4 |
| Worldwide, 1960-79 | 4-7 |
| Latin America, 1960s | 1-2 |
| Africa, 1965-80 | 2-4 |
| Communist states | about 0 (excluded by rule) |
| Stable Western democracies | about 0 (low pressure) |
| After 1990 | 1-3 (falls only through game state) |

Failed plus abandoned plots run at about 1.5-2 times the successes. Arithmetic (untested): a plot succeeds with probability about 0.45 (not defused) x 0.35 (bar reaches 120) x 0.5 (roll), plus the step-down option, about 0.1, so the target needs 30-60 plots a year worldwide. Starting weights: base tier (pressure 3-5) `100 = 0` / `5 = ip4_coup.1`, about 4.8% a month; high tier (6 or more) `100 = 0` / `15 = ip4_coup.1`, about 13% a month. With about 25 qualifying countries that gives roughly 20-35 plots a year.

## Knobs, in order

1. The two tier weights (`common/on_actions/cwp_coup_on_actions.txt`).
2. The tier thresholds 3 and 6 (`cwp_coup_can_start_plot`, the two pulse triggers).
3. `cwp_coup_strength_ratio` (and `cwp_coup_sponsored_ratio`).
4. The defuse options' `ai_chance` in `ip4_coup.1`.
5. The pact's `second_modifier` (`country_coup_resistance_mult = -0.25`).
6. Optional later: `chance_of_no_event = <script value>` in one pulse instead of two tiers, only after a test run shows it parses (no vanilla file uses a script value there).

## Files

New: `common/on_actions/cwp_coup_on_actions.txt`, `common/scripted_triggers/cwp_coup_triggers.txt`, `common/script_values/cwp_coup_values.txt`, `common/scripted_effects/cwp_coup_effects.txt`, `common/static_modifiers/cwp_coup_modifiers.txt`, `events/cwp_coup/cwp_coup_events.txt`, `common/customizable_localization/cwp_coup_flavor.txt` (moved from `cwp_latam_coup_flavor.txt`), `localization/english/cwp/coup/cwp_coup_l_english.yml`.

Same-name overwrites edited (re-diff after each patch, listed in [vanilla-updates.md](vanilla-updates.md)): `events/iberia_events/ip4_coup_events.txt`, `common/journal_entries/01_coup.txt`, `common/diplomatic_actions/57_orchestrate_coup.txt`, `common/scripted_effects/00_victoria_ip4_scripted_effects.txt` (`monthly_cached_units_share` restored in both `create_coup_*`, `coup_event_active` removed again in `ip4_coup_cleanup_effects`, `who = ROOT`), `common/scripted_effects/00_victoria_ep2_scripted_effects.txt` (`character_get_and_save_coup_reason`: case 6 reads `coup_sponsor`, the fallback calls `cwp_coup_save_cold_war_reason`), `common/customizable_localization/victoria_ip4_custom_loc.txt` (reasons 10-14).

Shared edits: `common/on_actions/00_code_on_actions.txt` (the `coup_monthly_events` line removed from `on_monthly_pulse_country`: vanilla's 50% a month roll is off. Should a merge bring the line back, vanilla's path would also fire `ip4_coup.1` and only add rate, because the event re-checks the full gate); `common/scripted_effects/zz_vanilla_scripted_effects.txt` (in the `REPLACE` blocks `ip4_coup_victory_effect_interaction_display` and `ip4_coup_victory_government_effects`, `law_corporatized_unions`, a labor law, became `law_corporate_state`, vanilla's governance law).

## Notes

- `ip4_coup.2` options a and b defer the outcome to the hidden roll `cwp_coup.2` seven days later, so the loyal-garrisons and militia modifiers count in it. The plotter is also kept in `cwp_coup_plotter`, because the journal entry's invalid outcome (a plotter who strikes after an exile or retirement attempt) cleans up `golpista_var` before the roll.
- **Cleanup backstops.** The JE's timeout outcome cleans up when the plotter is gone (`ip4_coup.3` cannot fire then). A per-plot marker `cwp_coup_resolved` (30 days) is set when a plot ends in `cwp_coup_succeed`, `cwp_coup_fail` or an aborted roll, and removed when a new plot starts (`cwp_coup_begin_plot`, `create_coup_from_character`, `create_coup_event_from_character`); the JE's hidden invalid outcome tests it, so a JE that outlives an immediate coup (one started more than 180 days into the JE) closes and cannot fire `ip4_coup.2` a second time. A new plot first removes stale `golpista_var` / `golpista_ig_var` markers left by cancelled events, and `coup_sponsor` expires after 3 years if nothing removes it. The roll `cwp_coup.2` aborts if the real plotter is gone: cleanup, the resolved marker and a one-year `cwp_coup_cooldown` (unless a longer one runs), no coup; it never falls back to another officer.
- **Guard in `create_coup_from_character`** (same-name copy of `00_victoria_ip4_scripted_effects.txt`): the body runs only if `cwp_coup_is_under_way = no`. A refused call starts nothing and clears the caller's markers on the character (`commander_doing_coup_on_player_behalf`, `modifier_dynastic_coup`, set by vanilla's Portugal dynastic coup decision), so nothing stale is left.
- **Dependency (Europe's thread, not changed here):** `cwp_eur_tr.3` should add `cwp_coup_is_under_way = no` to its trigger. Today it checks only `NOT has_journal_entry je_ip4_coup`, so while an `ip4_coup.1` / `.11` popup or a roll is pending its coup option is shown but does nothing (the guard refuses it).
- **Reason 6 (foreign-backed):** `get_coup_je_text` shows `cwp_coup_reason_6` ("with the promise of foreign backing") instead of vanilla's line that names the sponsor, so the sponsor stays covert until exposed.
- `cwp_coup_fail` leaves out vanilla's `exile_golpista_var` / `retire_golpista_var` branches: the mod's overwrite of `00_character_interactions.txt` no longer sets them.
- `ip4_coup.1`, `.11` and `.4` do not generate the two random names vanilla used for its flavor quotes; the Cold War text does not use them.
- Vanilla's `coup_pulse_events.1`-`.10` (monthly, while the JE runs) and the JE's own text (`je_ip4_coup`, "Coup!") load as vanilla and have not been audited for period voice.

## Open checks (in game, not yet run)

- `event ip4_coup.1 <TAG>` with low Armed Forces approval: all three options; the plotter portrait and the flavor title resolve (`GetCustom` in a title, `SCOPE.sCharacter('golpista_general')` inside a selected key; fallback if not: generic keys with the country name only).
- Force the bar to 120: each `ip4_coup.2` option and both roll results; `cwp_coup.1` b and c change the government type to junta or military dictatorship; `set_character_as_ruler` on a commander in the strongman option leaves no role clash.
- The victory effect's `call_election` after a junta or strongman law removes the franchise (if error.log complains, add `set_next_election_date` in `cwp_coup.1` b and c).
- Orchestrate Coup as the USA against a left-led minor: the pact holds, no money transfer, exposure on a crushed coup.
- Europe's `cwp_eur_tr.3` reaching `ip4_coup.2`.
- An observer run counting `successful_coups` per year against the target above.

## Pending Jack decisions

- **DLC gate:** Orchestrate Coup keeps `has_dlc_feature = ep2_content`. Drop it so players without the DLC can sponsor coups through diplomacy? (JE7's covert button needs no DLC.)
- **Subjects:** `cwp_coup_country_eligible` excludes every subject (puppets, protectorates). Allow coups in client states and exclude only colonial and chartered subject types?
- **Old LatAm ids:** removing the `cwp_latam_coup.1`-`.6` stubs and forwarder and the `cwp_latam_` wrappers once no other thread uses them (CLAUDE.md rule 10).

## Flavor hook

Published verbatim from the judged plan. The selector ships with the `latam` block and the fallback `cwp_coup_generic_`; the 8 suffix entries are `cwp_coup_flavor_1_t` ... `cwp_coup_flavor_5_d` (`parent = cwp_coup_flavor`).

### Coup flavor-hook contract (v2, 2 December 2026)

The worldwide coup system (`ip4_coup.*`, `cwp_coup.*`; owner: the coup system, `docs/agents/areas/coups.md`) reads regional text for four of its events through the selector `cwp_coup_flavor` (`common/customizable_localization/cwp_coup_flavor.txt`). Version 1 lived in `latin-america.md` under the selector `cwp_latam_coup_flavor`; the switch and key names are unchanged.

1. **Add your region in one commit:** (a) set the switch from your own script (your own on_action or effect) on each country that should read your text: `set_variable = cwp_coup_flavor_<region>` (e.g. `asia`, `eur`, `ebloc`, `mena`, `usa`, `afr`); (b) add your block to the selector, directly before the generic fallback: `text = { trigger = { has_variable = cwp_coup_flavor_<region> } localization_key = cwp_<region>_coup_ }`; (c) write your keys (point 2). Nothing reads a region variable before something sets it. Remove your switch if your text stops fitting.
2. **Write all eight keys** in your own loc file (a missing key shows raw): `cwp_<region>_coup_1_t`, `_1_d`, `_2_t`, `_2_d`, `_4_t`, `_4_d`, `_5_t`, `_5_d`, plus the stem `cwp_<region>_coup_: "template"` (vanilla defines selector stems as loc keys).
3. **Event mapping:** `_1` = `ip4_coup.1` (the government learns of a plot; options: officers into the cabinet, raise military pay, put the garrisons on alert); `_2` = `ip4_coup.2` (the officers move; options: loyal garrisons, workers' militias, step down); `_4` = `cwp_coup.1` (the armed forces have taken power; the next choice is caretaker government, junta or strongman, so `_4_t` must fit all three); `_5` = `cwp_coup.3` (the coup has been crushed; options: purge or amnesty). `ip4_coup.11` (foreign-backed plot), `ip4_coup.3` (plot collapses), `ip4_coup.4` and `cwp_coup.4` (sponsor exposed) are generic only.
4. **Scopes:** `ROOT` is the couped country (`[ROOT.GetCountry.GetNameNoFlag]`). In `_1_d` and `_2_d` the plotter is `[SCOPE.sCharacter('golpista_general').GetFullName]` (v1 used `cwp_latam_golpista`, which is no longer saved). In `_4_d` the new leader is `[SCOPE.sCharacter('cwp_coup_leader').GetFullName]`. Do not use the plotter in `_5_d`: he may already be dead or in exile. For several countries in your region with different text, make each key call your own country selector, ending in a fallback to `cwp_coup_generic_<n>_<t|d>`.
5. **Rules:** titles 39 characters or fewer, descriptions 80 words or fewer; no dates and no later outcome stated as fact (coups fire from game state at any time); dynamic names; no invented quotations; Wikipedia-style period voice per `docs/agents/loc-style.md`; no personified objects.
6. **In the selector, touch only your own block.** Regions are listed in the order they land; the generic fallback stays last. Do not edit another region's block, the suffix entries or the generic keys (`localization/english/cwp/coup/cwp_coup_l_english.yml`); ask the coup system's owner.
7. **Hooks for game logic (not text):** after a successful coup the system fires the on_action `cwp_coup_on_succeeded`, and after a crushed coup `cwp_coup_on_failed` (root = the country). Append to them from your own on_action file: `cwp_coup_on_succeeded = { on_actions = { cwp_<region>_on_coup_succeeded } }`. Never add an `effect` or `trigger` block to them. Readable state: `cwp_coup_recent` (2 years after a success), `cwp_coup_caretaker` (3 years after the new rulers promised civilian rule), `cwp_coup_is_under_way = yes` (trigger), `cwp_coup_has_plotter = yes` (trigger). To start a plot, fire `ip4_coup.1` (it re-checks `cwp_coup_can_start_plot`). For a foreign-backed plot, set `coup_sponsor` on the target to the sponsor country, then call `cwp_coup_begin_sponsored_plot = yes` in the target's scope. For a plot led by a given character, call vanilla's `create_coup_from_character = { CHARACTER = scope:x }`.
