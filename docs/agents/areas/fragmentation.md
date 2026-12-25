# Area notes: national integration and the break-up of multinational states (`cwp_frag_`)

Two entries on one engine since 12 December 2026: `je_cwp_frag_integration` (third-party states: borders drawn by a metropole, or a coalition of primary partners) and `je_cwp_frag_nations` "The National Question" (imperial states: a core nation ruling other nations' homelands). The first sections below describe the engine and the third-party entry; "Two entries" at the end describes the split, the imperial entry and the retirement of the union crisis.

Branch `feat/frag-integration` (local), off CWP2. Built 10 December 2026 at Jack's request ("add from vanilla events where multicultural colonial nations may collapse as India does in the base game if things go really wrong"). Review fixes applied the same day (see "After review"). Two plans and a judge (plan B base: systemic collapse into data-built successors; from plan A: engine pressure before the collapse, the emergency-rule freeze, communist states excluded, the core culture never removed). Not yet run in game: see "Launch checks".

Prefix: `cwp_frag_`. No tag, date or state-key checks anywhere.

## Rule it follows

Jack, 2 and 10 December 2026: outcomes come from game systems; journal entries guide or track. Everything before the collapse goes through the engine (fervor, national awakenings, movement radicalism, secession progress, primary cultures). The scripted outcome effects are the collapse (`cwp_frag_collapse_effect`) and, for one nation of an imperial state, `cwp_frag_single_departure` (see "The ladder"), as vanilla's own `collapse_india_effect`, `collapse_dei_effect` and the Russian civil war create countries: the collapse runs only when game-system signals (a loss of control plus three signs of state failure) have held for six months, still hold when the owner answers, and the owner chooses it in `cwp_frag.4`, and its geography is computed from homelands, culture shares and contiguity. The engine cannot do this split itself: `movement_cultural_minority` disbands for primary cultures, needs fervor 10, and runs one culture at a time; most 1946 textbook cases (Nigeria's Hausa/Igbo/Yoruba, Congo's Kongo/Luba/Mongo, Indonesia, India) are primary cultures. Vanilla's tag-list `collapse_india_effect` and `bic_breakup` stay stubbed.

## Files

| File | Holds |
|---|---|
| `common/journal_entries/cwp_frag.txt` | `je_cwp_frag_integration` "National Integration", `je_cwp_frag_nations` "The National Question" |
| `common/scripted_triggers/cwp_frag_triggers.txt` | `cwp_frag_is_bloc`, `_multicultural`, `_gate`, `_crisis`, `_candidate`, `_signal_1..8`, `_control_lost`, `_breakdown`, `_frozen`, `_calm`, `_engine_deciding`, `_is_sr_culture`, collapse and secession helpers |
| `common/scripted_effects/cwp_frag_effects.txt` | `cwp_frag_yearly`, `_measure`, `_flood_fill`, `_mark_blocs`, `_open`, `_monthly`, `_engine_push`, `_cleanup`, `_collapse_effect`, `_make_successor`, `_hand_leftovers`, `_successor_setup`, `_ask_neighbors`; the variable contract is in its header |
| `common/scripted_buttons/cwp_frag_buttons.txt` | two stage checkboxes, the two forks, revenue sharing |
| `common/static_modifiers/cwp_frag_modifiers.txt` | one modifier per act, price and benefit together, for buttons and event options (only the money cost is separate); `cwp_frag_breakaway`, `cwp_frag_integrated` |
| `common/diplomatic_plays/cwp_frag_plays.txt`, `common/war_goal_types/cwp_frag_war_goals.txt` | the war of `cwp_frag.25` b |
| `common/on_actions/cwp_frag_on_actions.txt` | `on_yearly_pulse_country` chained to `cwp_frag_yearly_pulse`; the coup hooks `cwp_coup_on_succeeded` / `_failed` chained to `cwp_frag_on_coup_succeeded` / `_failed` |
| `events/cwp_frag/cwp_frag_events.txt` | `cwp_frag.1`-`.6`, `.21`, `.24`-`.26`, the hidden follow-ups `.7`-`.9` and `.27`-`.29`, debug-only console events `.80`-`.83`, `.85`-`.87` and `.90`-`.98` |
| `localization/english/cwp/frag/cwp_frag_l_english.yml` | all text |
| `gui/cwp_nations_board.gui`, `cwp_nq_*` | the window "The National Question" ([screens.md](screens.md)): reads the stages, grievances and signs of the imperial entry. Its texts repeat their numbers |

Other threads' files edited: only the union-crisis retirement (see "Two entries"). Read only: `cwp_former_colony` (decolonization), `recently_lost_war` (`on_lost_war`), `cwp_tmpl_er_active`, `cwp_tmpl_sr_opened`, `cwp_tmpl_sr_state`, `cwp_tmpl_in_civil_war`, `cwp_tmpl_ai_cap` (templates), `cwp_cw_is_communist_state`, `cwp_in_unresolved_civil_war`; called: `cwp_recognition_set_recognized`, `cwp_recognition_mark_unrecognized`, `cwp_recognition_extend` (recognition), `cwp_new_nation`.

## Who qualifies

- **Core culture** (`var:cwp_frag_core`, yearly): the largest culture in the capital state with a homeland there; fallback the largest culture there.
- **Bloc culture** (`cwp_frag_is_bloc`): not the core, 5% or more of the country, and 50% or more of a non-capital state of its own homeland that the country owns and that is large enough (`cwp_frag_sizable_state`, see "Treaty ports and tiny states"), and not a regional people of the core nation (`cwp_frag_not_core_region`, below). Primary status is ignored.
- **Multicultural:** two bloc cultures, or one at 20% or more.
- **Detached region** (signal S8): a yearly flood fill from the capital over owned land neighbors; a bloc state never reached that borders a foreign-owned state by land. Islands do not count (no foreign land neighbor).
- **Opening** (`cwp_frag_candidate`, yearly): independent (any multinational state, not only former colonies: Jack 12 Dec 2026), above decentralized rank, three or more states (communist or not, since 12 Dec), not measured imperial (`cwp_frag_kind` 2), no `je_cwp_partition`, not involved in `je_cwp_chinese_civil_war`, not involved in the India, Indonesia, Indochina, Belgian Congo or Katanga JEs, no 20/30-year cooldown, multicultural, and a crisis: legitimacy under 40 plus one of turmoil 15%+, a cultural-minority movement at 15%, a growing secession, a war lost in five years, default or a foreign debt crisis, or a civil war. AI cap: 6 open worldwide (players uncapped). `cwp_frag_open` also needs a bloc region it can record (`cwp_frag_state_1`); otherwise it undoes the opened flag and the map marks and does not open.
- **Self-heal** (yearly): `cwp_frag_opened` without the journal entry runs `cwp_frag_cleanup` (20-year cooldown); never in the 30 days after opening (`cwp_frag_just_opened`).

Eligible once independent (planners' 1946 parses, not re-run here): India, Pakistan (detached Bengal), Nigeria, Congo, French Equatorial Africa, Angola, Burma, Indonesia, Mozambique, Malaya. Ceylon and Cyprus fail the non-capital homeland test.

## The journal entry

Pattern: competing checklists (2) plus territory (8), no bar; modelled on vanilla's `je_danubian_federation_observer` (lists) and `09_forest_of_bayonets.txt` (map colors, whose named colors it reuses). Bloc states are painted orange, red where in revolt (`cwp_frag_bloc`). Twist: "really wrong" is a visible checklist of eight state-failure signals in two groups, plus one irreversible constitutional fork. `can_revolution_inherit = no`.

| # | Signal | Trigger | Group |
|---|---|---|---|
| S1 | Legitimacy collapse | `government_legitimacy < 25` | sign of failure |
| S2 | Turmoil | `country_turmoil >= 0.25` | sign of failure |
| S3 | A secession is fought | `has_any_secessionists_broken_out`, or a secessionist country from us at war with us | loss of control |
| S4 | Territory lost | `enemy_occupation >= 0.25`, or the capital's controller is another country | loss of control |
| S5 | War lost | `recently_lost_war` (1825 days) | sign of failure |
| S6 | Default, at home or abroad | `cwp_in_debt_crisis` | sign of failure |
| S7 | Revolution or army revolt | `has_revolution`, or the armed forces insurrectionary | loss of control |
| S8 | A region beyond foreign territory | `cwp_frag_detached` | sign of failure |

**Breakdown** (`cwp_frag_breakdown`): at least one loss-of-control signal (S3, S4, S7) **and** at least three of the five signs of failure (S1, S2, S5, S6, S8), for six consecutive months (`cwp_frag_breakdown_months`, reset when the condition fails). The groups do not overlap, so one ordinary civil war (S3 with S7, plus low legitimacy) is not enough. The outcome box shows the three control lines under an OR and the five signs under "three of". **Freeze:** the counter does not advance under emergency rule (`cwp_tmpl_er_active`) with the armed forces in government and loyal, during mediation (`cwp_frag.3` a, 6 months), or while `cwp_frag.4` waits for an answer (`cwp_frag_pending`, a permanent flag removed by every `.4` option and by cleanup). Status (first valid): "Breakdown paused at N of 6 months", "Provinces beyond central control: N of 6 months", "Control lost; signs of state failure: N of 5", "Signs of state failure: N of 5" (`cwp_frag_signals` counts the five signs only).

**Endings** (in this order): Balkanization (blue: `cwp_frag_collapsed`, set only by a collapse that created a successor; its box also shows the signal lines, a display branch that is only true once the collapse has run), Secession (blue: a country that broke away from us, `cwp_frag_successor` = us or `civil_war_origin_country` = us, of a bloc culture recorded at opening, not at war with us, holds one of up to four recorded bloc regions), National integration (gold: 60 calm months: legitimacy 50+, turmoil under 10%, no cultural-minority movement at 10%, no secession growing or fought; 10 years of +5 legitimacy), hidden invalid (no longer multicultural, or a subject; the communist line was dropped on 12 Dec). Every ending sets a 20-year cooldown.

**Buttons:** the two stage checkboxes ("No Region in Open Revolt", shown once a state of ours was in revolt; "Legitimacy Restored", 40+), then the fork, then revenue sharing.

| Button | Condition | Price | Benefit | JE line |
|---|---|---|---|---|
| Reorganize the States | a bloc culture is not primary; no fork yet; legitimacy 30+ | bureaucracy -5%, 60 months | every bloc culture becomes primary (its minority movement disbands under the engine's rule); secession progress -25%, 60 months | blocs still count toward a break-up |
| Adopt a National Language | a bloc culture is primary; no fork yet; legitimacy 40+ | bureaucracy -5%, 60 months | legitimacy +5, 60 months; primary bloc cultures lose primary status, never the core or the last primary culture | speakers of these languages can now form secession movements |
| Share Revenue with the Regions (standing stance, toggle button) | not in default; a cultural-minority movement at 10% to adopt; it lapses with the journal entry or default | `cwp_cost_m`, renewed monthly while in force (`cwp_frag_stance_pulse`) | standard of living +1 in bloc states while in force (`cwp_frag_revenue_sync` follows the bloc marks and strips the modifier from states the holder no longer owns) | none |

AI: Reorganize 10 (+15 established democracy, +10 multicultural or cultural-exclusion citizenship); National language 2 (+10 ethnostate or national supremacy, +10 single-party state); Revenue sharing 10 times `cwp_ai_money_factor`.

## Events

| Event | When | Options |
|---|---|---|
| `.1` Regional Parties Gain Ground | opening (trigger: `cwp_frag_opened`, since the entry is not visible on its opening tick) | coalition (price authority -5%, benefit legitimacy +5, both 36 months); public order (authority +5%, 24 months; fervor +2 for every bloc culture unless a scripted civil war is unresolved) |
| `.2` Demands for Regional Autonomy | monthly: a bloc culture's minority movement at 25%, at most every 24 months; skips the culture of an open `sr` case | concede (secession progress -25% 60 months, legitimacy -5 24 months); refuse (legitimacy +3 12 months, fervor +3 for that culture) |
| `.3` Breakdown of Central Authority | the first month the breakdown condition holds (once per entry) | immediate engine push: a 24-month national awakening for each non-primary bloc culture below fervor 10, and `cwp_frag_breakaway` (radicalism +0.15, 24 months) on bloc minority movements. Mediation (influence -10% 6 months, as long as the counter is frozen); army (price authority -10%, benefit secession progress -25%, both 12 months; radicals +10% of the bloc culture in its homeland states) |
| `.4` Balkanization | the counter reaches 6 | a and b re-check `cwp_frag_breakdown` and `cwp_frag_collapsed`: if the crisis has eased, nothing breaks up and the counter resets ("The crisis has eased"). Accept the regional governments (collapse, recognized; legitimacy +5 24 months, only if a successor was created); refuse to recognize (collapse, unrecognized with our claims; neighbors get `.5` only if a successor was created); martial law (once per entry; loyal army, capital held, no emergency rule: no collapse, counter reset, authority -10% and legitimacy -10 for 24 months; two cost lines, no benefit modifier). AI: b 50, a 25 (+20 established democracy), c 25 (+30 armed forces in government) |
| `.5` The Break-up of [rump] | neighbors (minor power or above, not at war with the rump, not its successors, not subjects the collapse freed) after `.4` b | recognize (`cwp_recognition_extend` for each unrecognized successor; relations with the rump -30); stand by the rump (relations +20) |
| `.6` Independence Proclaimed | each successor | one option (formalizes) |

War support is never changed.

## The collapse (`cwp_frag_collapse_effect = { RECOGNIZED = yes|no }`)

0. The total population before the collapse is stored (`cwp_frag_pre_pop`) for the size floor.
1. Subjects whose capital is outside the core culture's homeland go free (`make_independent`), marked `cwp_frag_freed_by` for 60 days.
2. Core states (`cwp_frag_core_state`): the capital, every owned state in the core culture's homeland, and every owned state where the core culture is the largest.
3. Bloc cultures whose secession the engine is already fighting (a country with `civil_war_origin_country` = root, at war with root, and that primary culture) are skipped.
4. For every bloc culture (any order; pockets are disjoint since each needs 50% of its culture): the most populous non-core homeland state where the culture holds 50% is the seed; the RCW pocket loop adds contiguous owned states that pass the same test (a pocket beyond foreign land stays a leftover); a pocket under 500,000 people or 2% of the pre-collapse population is dropped; otherwise `create_dynamic_country` (origin root, the culture and its religion, capital the seed, `color = random`, `cede_state_trigger` on the pocket variable). Laws, tier and type are inherited; no regime is imposed. The new country is read as the seed's new owner (the RCW pattern), so a failed creation does nothing.
5. Leftover non-core states next to a new successor whose culture holds 20% or more there go to it, repeated until none is left. Between several such successors, the owner of the neighboring state with the most people takes it (24 Dec 2026; it was a random pick). Each state is handled once (`cwp_frag_done_state`) and changes owner inside the neighbor iterator, so the loop always ends. Nothing goes to countries that existed before: that would be conquest without war. Then the rump claims every state of each unrecognized successor (leftovers included), and `cwp_frag_bloc` is cleared on the successors' states.
6. The rump keeps its primary cultures. Only if a successor exists is `cwp_frag_collapsed` set, which ends the entry (Balkanization) with a 20-year cooldown; otherwise the counter resets and the entry runs on.
7. On a real collapse, `global_var:cwp_frag_collapses` and the global list `cwp_frag_collapse_list` record it for observer dumps.

**Successors** (`cwp_frag_successor_setup`): `cwp_former_colony` if the rump had it, `cwp_frag_successor` = the rump, 30-year cooldown, `cwp_new_nation` (10 years, decaying), recognized (`.4` a) or unrecognized with the rump's claims and the Diplomatic Recognition JE (`.4` b); `cwp_frag.6` a day later.

## Interlocks

- **`sr`:** one state against the whole country; both can run. `.2` skips the `sr` culture; a collapse that takes the `sr` state ends `sr` by its own ownership outcome.
- **Partition:** owns dependencies; `frag` waits while `je_cwp_partition` is open. Optional one-line request to MENA: read `cwp_frag_opened` next to `cwp_tmpl_sr_opened` in its hand-off.
- **`er`:** the strongman pull-back: loyal military emergency rule freezes the counter; `.4` c is hidden while `er` runs.
- **Decolonization:** excluded while the India, Indonesia, Indochina, Belgian Congo or Katanga JEs run (and, for any country, while its own `je_cwp_afr_minority_rule` is open); afterwards India and Pakistan are ordinary candidates. `cwp_india_partition_effect` stays decolonization's (the one remaining tag-scripted partition).
- **ebloc:** the union crisis is retired; the imperial entry reads perestroika (an opening sign, AI weights), ebloc's failed putsch and economic decay (opening signs, S10) and the ruler triggers, and listens on the coup hooks. Perestroika is not edited.
- **Movement hold:** fervor pushes respect `cwp_in_unresolved_civil_war`. If the hold is ever generalized to all movements, cultural-minority secession must stay exempt, or the engine route cannot run (note for the politics thread).

## Open calls for Jack (built on the defaults)

1. **Gate beyond former colonies**: decided by Jack, 12 Dec 2026: yes, any multinational state (Yugoslavia, the USSR and others named), communist states included, split into two entries (see "Two entries"). Superseded text: communist states waited on his call whether `je_cwp_ebloc_union_crisis` folds in as a regional variant; until then they stay excluded. Structural qualifiers now include e.g. GBR, BEL, CAN, ETH, IRQ (each still needs the crisis to open and the full breakdown to collapse). The entry moved to `je_group_cwp_cold_war`.
2. **AI response to a collapse:** refuse recognition 50, accept 25 (+20 established democracy), martial law 25 (+30 armed forces in government). **Default: as listed** (raised from 60/25/15 after review).
3. **If launch check 2 shows that dynamic countries need definitions:** add `common/country_definitions/cwp_dynamic_countries.txt` (about 40 D-tags with `dynamic_country_definition = yes`), a shared file for the main session and the countries thread, which would also fix any engine secession failing silently. **Default: yes.**

## Launch checks

1. error.log: no new lines over the baseline.
2. Console on a 1946 save: `event cwp_frag.93 SOK` (frees SOK, sets `cwp_former_colony`, measures, logs its bloc cultures), then `event cwp_frag.90 SOK` (unrecognized; `.91` recognized). Countries are created (else open call 3); the Igbo, Yoruba and Kanuri pockets split off and the Hausa core stays; names, flags and coats of arms readable; colors distinct; laws inherited; successors unrecognized with the rump's claims and the Recognition JE; `.6` fires for each.
3. The same with a state of a pocket occupied (creation mid-war).
4. `event cwp_frag.94 HND` (frees India, runs decolonization's `cwp_india_partition_effect` so Pakistan exists, marks Pakistan and fires `.92` on it, which needs a day of game time): debug.log should say "detached region (S8)". `.92 TAG` re-measures any country later.
5. GUI screenshot of the JE with the eight signal lines in two groups (`cwp-gui-batch`), and the status line in the outliner.

Then a shared observer run to 1991 counting openings and `cwp_frag_collapses`. Target per run: 2-6 openings, 0-2 collapses. Too many: count 5, then 9 months. None in three runs: drop the control requirement for S8 states first. Watch radical spikes after `remove_primary_culture`, and a rump attacking every successor at once.

## Known limits and unverified items

- Unverified until a launch: the local variable holding a `"scope:<state>.culture_percent_state(scope:<culture>)"` value and `local_var > local_var` in `cwp_frag_largest_culture` / `cwp_frag_save_top_bloc`; whether `on_become_independent` fires for a created country (the recognition classifier is skipped anyway by `cwp_recognition_classified`); `controller` on a state scope (S4 and martial law); `any_neighbouring_state` counting only land neighbors (S8 and pockets); `always = $RECOGNIZED$` parameter substitution; `map_color` named colors from `forest_of_bayonets` (also used by the partition tracker); the outcome box drawing an `OR` of three and a `calc_true_if` of five `custom_tooltip` lines; `show_as_tooltip` for the `.4` a legitimacy line; `has_claim_by` (claims on leftovers).
- The JE `_reason` names the largest bloc state only; cultures are named in events (no verified loc accessor for a culture stored in a variable).
- Successor names come from the engine; if they read badly, add a `DEFAULT` dynamic name keyed on `cwp_frag_successor`.
- The test events `.90`-`.92` are debug only: no trigger, `orphan = yes`, nothing in the mod fires them, and they skip every check of the journal entry.
- `.2` a (concede autonomy): price (legitimacy -5) and benefit (secession -25%) both last 24 months (equalized after the second review).

## After review (10 December 2026)

Three fresh reviews (code, scripted history, loc). Changed:

- **Signal rule** (M5): one control signal plus three of the five signs of failure, not "four of eight with one control". Status lines, outcome box and `cwp_frag_signals` follow.
- **Collapse safety** (H1, L2): `cwp_frag_pending` is permanent until answered; `.4` a/b re-check the breakdown and `cwp_frag_collapsed`; a collapse that creates no successor does not end the entry, give legitimacy or ask neighbors.
- **Collapse geography** (M1, M7, M8, L3, L6, L7): claims on leftovers of unrecognized successors; size floor against pre-collapse population; terminating leftover loop; bloc marks cleared on successor states (on the successors' own states, not on every state in the world, so other open cases keep theirs); freed subjects not asked in `.5`; only a secession at war with us counts as "engine deciding".
- **Opening and lifecycle** (M2, M3, L1, L4): yearly self-heal; `.1` keyed on the opened flag; `can_revolution_inherit = no`; no opening without a recordable bloc region.
- **Prices** (M4, M6): both forks bureaucracy -5% for 60 months with 60-month benefits; mediation price 6 months; coalition and army split into price and benefit modifiers (joined again 24 December 2026); National language legitimacy 40+ and AI 2/+10/+10.
- **Secession ending** (L5): only a country that broke away from us counts.
- **Dead code** (L8): `cwp_frag_bloc_movement`, `cwp_frag_in_recorded_region` removed.
- **Text**: no personification in the reason, outcome headers, stage button, button and modifier descriptions; `.3` retitled "Breakdown of Central Authority"; the failing status line is "Provinces beyond central control: N of 6 months" (the reviewer's longer wording exceeds the 60-character status limit in `docs/agents/loc-style.md`).

## Hand check 1 (12 December 2026)

Staging fired `.90` on SOK (1946.3.1 save): no errors and no successors. The SOK data is fine (1946 save: Yoruba States 100% Yoruba, 6.0M; Niger Delta 100% Igbo, 7.0M; Bornu 63% Kanuri, 2.2M; each its culture's homeland; country 34.6M), so three pockets passed every test. Cause: `create_dynamic_country` needs dynamic tags, and the mod had none (vanilla's `99_dynamic.txt`, D00-D99 with only `dynamic_country_definition = yes`, is not loaded because `country_definitions` is in replace_paths). It fails silently. Fix: `common/country_definitions/cwp_dynamic_countries.txt` (D00-D99, same form). The debug events now set the global `cwp_frag_debug` for one day, and the collapse logs each step to debug.log while it is set (core culture, each bloc culture, seed state, size floor, creation failure).

Recipe (debug.log needs the game's `-debug_mode`; error.log is checked as usual):

1. New 1946 game as any country; open the console.
2. `event cwp_frag.93 SOK`: debug.log shows "prepared", "multicultural" and bloc cultures Yoruba, Igbo, Kanuri.
3. `event cwp_frag.90 SOK` (or `.91` for recognized successors): debug.log shows the core culture, one "bloc culture" line per culture, a "seed" and "passes the size floor, creating" line each, and no "made no country" line. On the map: three new countries in the Yoruba States, Niger Delta and Bornu; SOK keeps Hausaland, East Hausaland, Benin and Nigeria (Benin is a Hausa homeland, so it counts as core and stays).
4. Check names, flags, colors, laws, the unrecognized status and the Recognition JE, and that `cwp_frag.6` fired for each.
5. Separately: `event cwp_frag.94 HND`, unpause for a day or two (it fires `.92` on Pakistan), then read debug.log for "cwp_frag measure Pakistan" and "detached region (S8)".

Side findings for other threads: the save has `kongo` pops in Bornu (34%) and STATE_NIGERIA (8%), and `kongo` is a homeland of Niger Delta and Hausaland (history data error). A freed SOK keeps `gov_colonial_administration_fallback`.

## Hand check 2 (12 December 2026)

Staging (staging/frag-integration-v2 009972453): the collapse created D00 (Yoruba States + Benin) and D01 (East Hausaland), and left Niger Delta and Bornu with SOK. Cause: the core culture came out as `kongo` (8% of the capital state, not a culture of SOK) instead of Hausa (48%). The ordered iterator `ordered_scope_culture` with `order_by = "scope:<state>.culture_percent_state(this)"` did not pick the largest culture; with Kongo as the core, Niger Delta and Hausaland (Kongo homelands) counted as core, and Hausa became a bloc. Fixes:
- `cwp_frag_largest_culture` (state scope) compares shares one by one (`"scope:<state>.culture_percent_state(scope:<culture>)"` into a local variable, as vanilla's `culture_percent_country(scope:culture)` values do). The core is the largest of our primary cultures with a homeland in the capital, then the largest primary culture there, then the largest culture. The same helper marks states where the core culture is largest.
- `cwp_frag_save_top_bloc` replaces the events' ordered pick of the largest bloc.
- The collapse loops over every bloc culture (no ordered cap of 8; at most 20 can exist at 5% each).
- debug_log strings no longer use `[ROOT...]`/`[SCOPE...]` (ROOT is null there: "Promote 'ROOT' returned nullptr"); each line is followed by `debug_log_scopes = no` to name the scope.
- `.92` is no longer `orphan` (`.94` fires it).
- Console: `event cwp_frag.93 SOK` failed ("Scoped object is not valid"); switch to the country first with `tag SOK`, then `event cwp_frag.93`.

Recipe 2: `tag SOK`, `event cwp_frag.93` (debug.log: core culture hausa; blocs yoruba, igbo, kanuri), `event cwp_frag.90`: three successors (Yoruba States; Niger Delta; Bornu), SOK keeps Nigeria, Hausaland, East Hausaland, Benin. Then `tag HND`, `event cwp_frag.94`, unpause two days: debug.log "cwp_frag measure", core and bloc scopes for Pakistan, "detached region (S8)".

## Widened gate (12 December 2026)

Jack: the entry applies beyond post-colonial states (any multinational state; he named Yugoslavia and the USSR). Communist states stay excluded until he decides whether `je_cwp_ebloc_union_crisis` folds in as a regional variant. Rough 1946 structural check (fresh review): multicultural now includes CAN (French Canadian 21%), SPA (Catalan 29%), FRA (Maghrebi in Algeria, Breton), BEL (Walloon 33%, exactly 3 states), TUR (Kurdish), SAF, ETH (the core comes out Oromo: data question for the history thread), HND; GBR has one bloc under 20% (Scottish) and PRC one (Mongol), so neither is multicultural; USA and ITA have none. Each still needs the crisis to open and the full breakdown to collapse. Known quirk: an unrecognized successor of a colonial metropole (a Catalan or Walloon state, say) scores the recognition thread's anti-colonial bonus (`cwp_former_sovereign` read against `cwp_is_colonial_metropole_tag` in cwp_recognition_actions.txt); a fix belongs to that thread (gate the bonus on `cwp_former_colony`). RUS shows Han 15% in 1946 pops (Manchuria/Port Arthur area?), which matters if the USSR folds in.

## Two entries: third-party and imperial states (12 December 2026)

Jack (12 Dec 2026): two separate entries, divided not by communism but by "imperial power versus invented nation via a third party"; the USSR starts with Russian as its only primary culture and gains the others if reformed. Two plans and a judge (`split-judged`: plan B's imperial entry, with plan A's single engine, core-state fix, coups through the existing hooks and the "subsides" ending). The union crisis is folded in and deleted.

### Classification (`cwp_frag_measure`, yearly; frozen while `cwp_frag_opened`)

1. `cwp_former_colony` → `cwp_frag_kind = 1` (third-party: a metropole drew the borders).
2. Else imperial-multinational (`cwp_frag_imperial_multi`: two nations, or one at 10%+) → kind 2 (imperial).
3. Else kind 1 (a coalition of primary partners; the 5% bloc test still decides eligibility).

**Nation** (`cwp_frag_is_nation`, culture scope, root = country): not the core, **not a primary culture**, 0.3%+ of the country, and 50%+ of an owned non-capital state of its homeland that the capital reaches overland (`cwp_frag_reached`, which the flood fill now keeps until the next measurement), and not a regional people of the core nation (`cwp_frag_not_core_region`, 13 Dec). No tags, no communism; a reformed state (nations made primary) later measures as kind 1. Successors are measured fresh.

1946 results (the planners' parses, not re-run here): imperial: USSR (about 10 nations with today's ten primaries, 16 with H1), YUG, ROC (Cantonese without H3; excluded while in the Chinese civil war), SPA (Catalan), TUR and IRQ (Kurdish), POL if independent; PRC becomes imperial with Tibet or Xinjiang. Third-party: the former colonies, and CAN, BEL, CZH, ETH as coalitions. Neither: GBR, FRA, PER, ITA.

### Engine parameters by kind

| | Kind 1 (`je_cwp_frag_integration`) | Kind 2 (`je_cwp_frag_nations`) |
|---|---|---|
| Who leaves in a collapse | bloc cultures (`cwp_frag_is_bloc`) | recorded nations that still hold a republic (`cwp_frag_breakaway_culture`) |
| Core states | capital, core homeland, states where the core is largest | capital and states where the core is largest (the Russian and Serb homelands cover their conquests) |
| Pocket floor | 500,000 and 2% of the country | 500,000 |
| Signs of failure (3 needed) | S1, S2, S5, S6, S8 | S1, S2, S5, S6, S9, S10 |
| Loss of control | S3, S4, S7 | same |
| After a collapse | rump keeps its primaries | rump drops primary status of every nation that got a successor (never the core, never the last primary) |
| AI cap | 6 | 3 |
| Own events | `.2` | `.21`, `.24` |

S9 "Most of our nations have declared sovereignty": `cwp_frag_sov_count` 2+ and at least half of `cwp_frag_nation_count`. S10 "A coup has shaken the central government": `cwp_frag_putsch_failed` (5 years, our hook), `cwp_coup_recent` or the timed ebloc modifier `cwp_ebloc_putsch_defeated` (5 years; not the permanent `cwp_ebloc_putsch_failed_var`). `cwp_frag_has_entry` replaces the six `has_journal_entry = je_cwp_frag_integration` checks; `cwp_frag_gate` lost the communist and union-crisis lines and gained `NOT is_involved_in_journal_entry je_cwp_chinese_civil_war`. `.1`, `.3` and `.4` use imperial text (`triggered_desc` on `cwp_frag_is_imperial`; `.4` title "Dissolution of the Union" for communist states); `.1` b, `.3` b, the engine push and the events' named culture (`cwp_frag_save_top_bloc`) act on the case cultures (`cwp_frag_case_culture`: blocs, or recorded nations that still hold a republic). `.4` c also sets `cwp_frag_force_used`, and with a hardline ruler in the imperial kind gets AI +20.

### The imperial entry `je_cwp_frag_nations` "The National Question"

Pattern: a per-nation tally plus territory (8), competing endings, no bar. Twist: the centre against named nations, and a double-edged reform. Map: republics of recorded nations orange, those of sovereign nations pink (`cwp_cw_red_movement`, defined in `cwp_cold_war_colors.txt`), red in revolt.

- **Opening** (`cwp_frag_imp_candidate`, yearly): the gate, kind 2, shared cooldown, legitimacy under 40, plus a crisis sign, `scaled_debt >= 0.25`, the timed ebloc modifiers `cwp_ebloc_putsch_defeated` (5 years) or `cwp_ebloc_stagnation_decay` (10 years), or `je_cwp_ebloc_perestroika` (the ebloc legs are commented as the Soviet-bloc regional variant); AI cap 3. Records `cwp_frag_nations` (frozen) and up to four regions.
- **Status** (first valid): negotiation months, breakdown paused, breakdown months, "New union treaty in force: N of 36 months", control lost (N of 6), "Sovereignty declared: N of M nations", "National movements in the republics".
- **Buttons:** the two stage checkboxes and revenue sharing (shared), then:

| Button | Condition | Price | Benefit | Effect |
|---|---|---|---|---|
| Adopt a Federal Constitution (irreversible; hidden once taken) | legitimacy 30+; a recorded nation non-primary; no republic in revolt | bureaucracy -10%, 60 months | legitimacy +5, 60 months | every recorded nation that still holds a republic becomes primary; `cwp_frag_reformed`. AI 5, +15 reformer ruler, +10 perestroika, +10 established democracy, ×0 hardline ruler or Armed Forces in government |
| Sign a New Union Treaty (after reform) | legitimacy 40+; a nation sovereign; no secession fought (S3); no coup under way | authority -10%, 36 months | legitimacy +5, 36 months | sovereign nations whose largest republic has under 20% radicals of the nation withdraw; `cwp_frag_treaty_opposed` (approval -3, 36 months) on Armed Forces and Bureaucratic Apparatus. AI 50, +20 reformer |

- **`.21` Declaration of Sovereignty** (monthly, at most one per 6 months, never while `.4`/`.24` waits): a recorded nation that still holds a republic, not sovereign, not voided, not the open `sr` culture, and at stage 2 of the ladder for 12 counted months (since 24 Dec 2026; a movement at 20%, 20% radicals or a revolt are grievances there, not a declaration of their own). a) Recognize: on `cwp_frag_sovereign`; its republics get `cwp_frag_war_of_laws` (tax collection -30%, conscription -50%, while the nation is at stage 3 or 4) and loyalists +5% of the nation. AI 10, +15 reformed, +10 democracy. b) Declare it void: authority -10% 12 months; on `cwp_frag_voided` (cleared 5 years after the first void); radicals +10% of the nation in its republics; fervor +3 unless a scripted civil war is unresolved; force used; stage 2 of the ladder. AI 10, +15 hardline or army in government.
- **`.24` The Republican Leaders Negotiate** (counter `cwp_frag_negotiation_months`, freezes as the breakdown counter; at 3; at least 12 months between two firings, `cwp_frag_neg_gap`): reformed, S9, legitimacy under 30 or S10. a) Accept the dissolution (fresh check; collapse, recognized; successors +30 relations). AI 20, +20 democracy. b) Preserve the state by force (authority -10% and secession -25% for 24 months, the `.3` b modifiers; radicals +10% of each sovereign nation; force used; the counter does not advance for 24 months, `cwp_frag_force_pause`). AI 40, +30 hardline or army in government. c) Hold a referendum (once; bureaucracy -5% 12 months; low-radical sovereign nations withdraw). AI 40. Every option resets the counter.
- **Coups:** only through systems. The treaty's IG malus feeds perestroika's putsch bridge and the worldwide pulse; our chain on `cwp_coup_on_succeeded` clears the treaty and sets force, on `cwp_coup_on_failed` sets `cwp_frag_putsch_failed` (S10).
- **Endings** (in order; every one but Dissolution also needs no nation at stage 2 or above): Dissolution (blue; `cwp_frag_collapsed` by either route; 20 years), Secession (blue; `cwp_frag_has_split` on a recorded nation, then 12 months with no nation sovereign and no nation movement at 15%; 15 years), A New Union Treaty (gold; treaty, then 36 months with legitimacy 50+, no nation sovereign, no republic at 20% radicals of its nation, no secession; `cwp_frag_union_preserved` legitimacy +10 for 10 years; 20 years), Held by Force (blue; force used, `law_outlawed_dissent`, Armed Forces powerful and not insurrectionary, 24 months with no nation movement at 10%, none sovereign, no secession, radicals under 15%, the months counted only while the law and the army conditions hold too; **10 years**), The National Question Subsides (gold; 60 calm months and no nation sovereign; `cwp_frag_integrated`; 20 years), hidden invalid (no recorded nation still holds a republic, or a subject).

### Retired: the union crisis (ebloc and templates files, rule-10 approval: Jack's fold-in)

Deleted: `je_cwp_ebloc_union_crisis` (and its line in the `cwp_ebloc.txt` header), `cwp_ebloc.70`, the modifiers `cwp_ebloc_union_crisis`, `_union_treaty`, `_force_in_the_republics`, `_union_preserved` (now `cwp_frag_union_preserved`), the trigger `cwp_ebloc_separatist_movement`, and their text (`je_cwp_ebloc_union_crisis*`, `cwp_ebloc.70.*`, the four modifier names, and the tooltips `cwp_ebloc_separatists_20_tt`, `_separatists_below_10_tt`, `_union_force_used_tt`, `_union_treaty_signed_tt`, `_secession_war_tt`, `_tt_army_powerful`, `_tt_no_recent_union`, `_tt_union_pressure`). Kept: `cwp_ebloc_renewed_union`, `cwp_ebloc_tt_communist`, `cwp_ebloc_no_longer_communist_tt`, `cwp_ebloc_union_registered*`. `cwp_tmpl_territory_triggers.txt`: the `sr` exclusion line and its comment removed (sr and the imperial entry coexist as sr and the third-party entry do: `.21` skips the sr culture, a collapse ends sr by ownership). Notes in ebloc.md and cold-war-templates.md. Check: `grep -rn "union_crisis\|ebloc\.70\|separatist_movement\|cwp_ebloc_union_preserved\|force_in_the_republics\|cwp_ebloc_union_treaty" common events localization gui` finds nothing.

### Requests to the history thread (not done here; the feature works without them)

| # | Request | Fallback |
|---|---|---|
| H1 | RUS `cultures = { russian }` | the USSR is still imperial through the Balts, Caucasus, Han, Mongols, Turkmen and Tajiks; declarations fire through (ii) and (iii); Ukraine and Byelorussia never leave |
| H2 | RUS owns Manchuria (Han about 15% of the USSR): intended after 1946? | a Han nation and a Manchurian successor |
| H3 | `cantonese` primary for ROC and PRC | a seven-state Cantonese nation |
| H4 | YUG: Skopia 74% `bulgarian`; Montenegro 66% Albanian | a "Bulgarian" Skopia; Montenegro goes with Kosovo |
| H5 | ETH: Amhara-only primary? | stays a coalition with Oromo as its core |
| H6 | Uzbekia 57% Kazakh, Uralsk 45% Uzbek; `siberian` majorities in Kolyma and Okhotsk; Galicia a `portuguese` homeland; Poland's `north_german` majorities; Kongo homelands cover Congo | odd but valid pockets |

Knock-ons of H1: Ukrainian and Baltic fervor is 15 (movements possible from 1946; target no engine secession before 1960, else tune fervor); `cwp_tmpl_` irredentist claims read primary cultures (`cwp_tmpl_territory_effects.txt:202`); if USSR legitimacy falls under 40 in the 1940s, move RUS to `law_cultural_exclusion` (history thread).

### Departures from the judged design

- **Treaty benefit:** the union treaty also gives legitimacy +5 for 36 months (`cwp_frag_union_treaty`), because the house cost rule pairs every price with a benefit outside the JE. The void option of `.21` keeps a price only (its effect is the benefit, as martial law).
- **`.24` b** reuses `.3` b's modifier (`cwp_frag_army_in_provinces`) for 24 months instead of a new price key.
- **"Largest republic" in withdrawals** is chosen with `ordered_scope_state` by population (effect side only).
- **Variable names:** the nations list is `cwp_frag_nations` (the bloc list stays `cwp_frag_blocs`; each opening clears the other, and `cwp_frag_region_split` reads both). Counters `cwp_frag_sov_count` and `cwp_frag_nation_count` carry S9 and the status line.
- **Cleanup** clears the imperial state, including `cwp_frag_reformed`, so a later entry can reform again; ending cooldowns other than 20 years go through `cwp_frag_cleanup_cooldown`.
- A negotiated collapse that creates no successor resets the negotiation counter too.
- **Treaty button** is hidden (not greyed) before the federal constitution, as the federal button is hidden after it.
- **Debug `.98`** sets the country variable `cwp_frag_debug_dissolve` for 30 days (and the global `cwp_frag_debug` for the logs); `.24` a skips its fresh check while the country has it, so the console recipe can dissolve the state without first making half the nations sovereign.

### Console recipe (`-debug_mode`; `tag X` first, then `event <id>`)

1. Regression: `tag SOK`, `event cwp_frag.93`, `event cwp_frag.90`: kind 1 (debug.log), two successors (Yoruba States, Niger Delta). Kanuri is not a bloc: about 1.4M of 34.6M people (4%) is under the kind-1 bloc floor of 5% of the country, so Bornu stays (hand check v5 confirmed).
2. `tag YUG`, `event cwp_frag.95`: "kind 2 (imperial)", core serb, four nations (croat, slovene, albanian in Kosovo, and bulgarian in Skopia, which becomes macedonian with the history branch). `event cwp_frag.90`: five successors, the four nations plus Bosnia as a Bosniak-led country (a mixed state: CWP2's 1948-census pops give Serb 45%, Bosniak 31%, Croat 23%; see "Mixed states" below). `.95` logs (imperial kind only), for every culture other than the core that holds 50%+ of a non-capital homeland state but is not a nation, one "reason:" line per failed test.
3. `tag RUS`: `.95`, `.96` (opens the entry; screenshot the JE: "0 of N nations"). Then the federal path one event at a time, with no popups to click: `.85` (recognizes a declaration, as `.21` a: the largest recorded nation, else another not yet sovereign; status "1 of N", then "2 of N" on a second run), `.86` (adopts the federal constitution, as the button but without its price or its conditions: legitimacy 30+, a nation not yet primary, no republic in revolt; nations primary, their movements gone), `.87` (accepts the negotiated dissolution, as `.24` a without the fresh check): the recorded nations leave (with H1: Ukraine with Kiev, Kharkov, Cherson, Chernihiv, East Galicia; without H1: the Balts, Caucasus, Central Asia, Bessarabia, Manchuria); Russia keeps Crimea and Rostov and drops those primaries. Each logs a line to debug.log. The popup tests `.97`/`.98` remain for checking the event windows. Without H1 the largest recorded Soviet nation is Han (Southern Manchuria, about 15% of the USSR in 1946, Soviet-held by the history thread's design), so `.1`, `.21` and `.85` name the Han republic: a data outcome, not a scope bug.
4. New game, `tag RUS`, `.96`: the treaty button is hidden before reform; after reform, `.97` a and the treaty give the IG modifiers and withdrawals. Then `event ip4_coup.1` (RUS is communist, so the coup gate refuses it; test on a non-communist imperial state such as SPA or TUR, or through perestroika's putsch): a crushed coup sets `cwp_frag_putsch_failed`, a successful one clears the treaty and sets force.
5. `.95` on SPA, TUR, IRQ (2); PER (2 in staging's v5 log with Kurdish and Baluchi nations; by the 1946 files Urmia is KUR's and Tabriz AZR's, so Iran is imperial once it holds those states again); CAN, BEL, CZH (1); ETH (1 before the history branch; neither entry with Amhara as its only primary culture); GBR not multicultural; FRA not multicultural and not imperial (Bretons are a regional people of the French nation; Algeria is the only bloc left and is not reached overland). SPA's nations are catalan and portuguese (Galicia) until the history branch makes Galicia Spanish.
6. error.log clean; three observer runs to 1995 against the targets below.

### Targets and tuning

| | Per observer run to 1991 | Over 3 runs to 1995 |
|---|---|---|
| Third-party | 2-6 openings, 0-2 collapses | |
| Imperial | 1-4 openings, 0-1 dissolution or secession | at least one, none before 1960; USSR about 1 in 3-4 runs, YUG similar, China under 1 in 10 |

Too many dissolutions: S9 at two-thirds, then a 6-month negotiation counter. None: clause (ii) at 15%. Declaration spam: a longer wait than 6 months.

### Unverified until a launch

`add_modifier` re-adding a state modifier (worked around: removed first); `variable list` iteration with `limit` inside `every_in_list`/`random_in_list`; `culture ?= scope:x` on a political movement; `var:x >= { value = var:y multiply = 0.5 }` in S9; `scope:x = { cwp_frag_is_sovereign = no }` inside `limit`; the `triggered_desc` titles of `.1` and `.4`; that `create_dynamic_country` successors of an imperial state get the nation as primary culture (the rump's primary removal reads it); the JE GUI with six endings and five buttons (screenshot); status line lengths.

## After review of the split (12 December 2026)

Code, scripted-history and text reviews of the two-entry build (the reviewers' fixes2 note). Changed:

- **Expired ebloc signs** (code 1): the imperial opening and S10 read the timed modifiers `cwp_ebloc_putsch_defeated` (5 years) and `cwp_ebloc_stagnation_decay` (10 years), not their permanent variables, so a putsch of 1975 no longer counts in 1990. The ebloc legs in the opening, S10 and the AI ruler terms carry the comment "Soviet-bloc regional variant (lean levers harder)".
- **`.24` pacing** (code 2): b stops the negotiation counter for 24 months (`cwp_frag_force_pause`), and `.24` fires at most once every 12 months (`cwp_frag_neg_gap`, set when it fires). AI weights: a 20 (+20 established democracy), b 40 (+30 hardline ruler or army in government), c 40 (once). Share of accept for a hardline USSR: 15% at the first firing (20 of 130, c still open), 22% later (20 of 90); without a hardline ruler or the army in government 20% and 33%; with a b at least 27 months apart and the negotiated route itself needing reform, most nations sovereign and a weak or shaken centre, the target stays USSR dissolution by negotiation in about 1 run in 3-4. Observer runs decide; next lever: a to 15.
- **Nations without a homeland** (code 3, 7, 10): a recorded nation that no longer holds a republic of its own cannot declare sovereignty, is not made primary by the federal constitution, and is not used by the engine push, `.1` b, `.3` b or the events' text (`cwp_frag_case_culture` now needs `cwp_frag_holds_homeland` in the imperial kind).
- **Held by force** (code 5): `cwp_frag_force_calm` also needs `law_outlawed_dissent` and a powerful, loyal Armed Forces, so the 24-month count fills only under those conditions.
- **Debug bypass** (code 6): `.24` a reads the tested country's `cwp_frag_debug_dissolve` (set by `.98`), not the global `cwp_frag_debug`, so another country's `.24` in the same 30 days keeps its fresh check.
- **War of laws** (code 8): each state with the modifier records who applied it (`cwp_frag_wol_owner`); the imperial monthly pass removes the modifier from states that another country now owns (one `every_state` with a `has_modifier` limit per open imperial entry, at most 3).
- **Map color** (code 9): sovereign republics use `cwp_cw_red_movement` (the mod's own named color) instead of the unverified `rcw_separatist`.
- **History comments**: names dropped from the code comments; the named-JE exclusion list stays.
- **Text** (loc review 1-27): the reason and outcomes use "our government", "we may lose the state", "the state is dissolved", "republican leaders sign", "the national unrest ends", "nationalist unrest can return within N years"; the button descriptions are one sentence; `.24` is titled "The Republican Leaders Negotiate", option c "Hold a referendum."; `.21` officials "obey their own laws before ours". `.4` gained `d_union` to match its `t_union`. The dissolution description says "are now separate states" (not "recognized", since `.4` b dissolves without recognition); the `.24` a tooltip, which is recognized, says so. `.1.d_imp` had no "If this goes on" sentence, so only `.3.d_imp` changed; `.1.d_imp` says "our government". `.1` and `.3` save `cwp_frag_bloc_culture` (and `.1` the state) in `immediate` before their text reads them.

Unverified until a launch: `var:cwp_frag_wol_owner ?= root` on a state (the same form as `var:cwp_frag_successor ?= root` elsewhere in the entry); whether a ceded state keeps its state modifiers at all (if not, the new pass is a no-op).

## History requests answered (12 December 2026)

The history thread's local/history-primary-cultures (4cd4d742c, under review): RUS `{ russian }` (H1), ETH `{ amhara }` (H5: Ethiopia then matches neither entry until it holds a non-capital Oromo-majority homeland state, per the judged design), ROC/PRC `{ han cantonese min }` (H3), a new `macedonian` culture for Skopia, Galicia's pops Spanish, 22 stand-in homelands removed (kongo, hutu, akan...). Not changed: their history pop files show Uzbekia 68% Uzbek, Uralsk 62% Kazakh, Kolyma/Okhotsk ~90% Russian, Montenegro 95% Serb (our figures came from a different read; recheck in game); Poland's north_german homelands are expellee homelands with no majority; Soviet-held Manchuria is intended (a Manchurian successor remains possible). With that branch, recipe step 3 should show Ukraine and Byelorussia among the RUS nations.

## Regional peoples of the core nation (13 December 2026)

Jack: France must not qualify on the Bretons alone, "the logic there being that it's both a French and Breton homeland." General rule `cwp_frag_not_core_region` (culture scope, root = country), required by both `cwp_frag_is_nation` and `cwp_frag_is_bloc`: a culture whose **every** homeland is also a homeland of the core culture is a regional people of the core nation and counts only at 8%+ of the country (Jack, 13 Dec: first proposed at 10%, the imperial one-nation test; Jack set 8% so Bosnia can break away). The state-region scan runs only under 8%.

Why not the literal "a shared homeland state doesn't count": the 1946 homeland data shares Croatia, Dalmatia and Slavonia with serb, Catalonia and Valencia with spanish, and Urmia, Luristan and Persian Kurdistan with persian, so that version would also drop Croats (YUG), Catalans (SPA) and Iran's Kurds, and Jack wants Iran in scope. Under this rule a shared state still counts as a republic of a people that has a homeland of its own anywhere in the world, owned or not (Kiev for Ukrainians, who also have Ruthenia; Urmia for Kurds, who also have Diyarbakir and Mosul), or of a people at 8%+ (Croats at 19% of YUG, whose only unshared homeland is a stand-in in Venetia; Catalans at 29% of SPA, who have none). For blocs the 8% sits between the 5% bloc floor and the 20% one-bloc test. Bretons (7.0%) are close to the bar: if their share grows past 8%, France counts them again.

1946 effect (static parse of history pops and 00_states.txt): out are Breton in FRA (7%), Welsh in GBR (5%, primary anyway), No Tatar-majority state exists in 1946 (Tambov 46%), but Tatars would fall under the rule too. Unchanged: Catalan in SPA (29%), Cantonese in ROC (30%), Karen in MYM (18%), Oromo in ETH (45%), Afro-Brazilian in BRZ (31%), Bosniak in YUG (9.9%), and every people with a homeland outside the core's. FRA leaves both entries in 1946 (Maghrebi in Algeria is its one bloc, under 20%); it can still qualify if it comes to rule other nations' homelands.

## Mixed states (13 December 2026)

Jack (decision card, 13 Dec): a mixed state like Bosnia can leave as its own country. CWP2 c1161e73c set Bosnia to the 1948 census (Serb 45%, Bosniak 31%, Croat 23%), so no people holds the 50% a republic needs and Serbs, the largest group, made it a core state.

Rule (imperial kind, collapse only; nothing about qualification or the entry changes): in `cwp_frag_collapse_effect` step 2, a non-capital state where the core culture is the largest group but under 50%, and the largest other culture with a homeland there (`cwp_frag_largest_other_people`) holds 25%+ and is not a primary culture (unless it is a recorded nation, as after the federal constitution), is not a core state; it gets state variable `cwp_frag_mixed` = that people. `cwp_frag_pocket_state` accepts it into that people's pocket (step 3: a recorded nation's successor next to it takes it). Step 4b: mixed states left over become countries of their people; only mixed states of that people join (country flag `cwp_frag_mixed_only`), contiguous ones together, size floor 500,000, each tried once (`cwp_frag_mixed_untried`), a people whose secession war is under way skipped as in step 3. A mixed state that makes no country becomes a core state again, so no other people's successor takes it as a leftover. A successor's capital is a majority state if it has one, else its largest mixed state. The regional-people rule does not apply here (it governs nations, not pockets).

1946 effect (static parse, CWP2 4489ce4c7 pops; this branch's older pop file still has Bosnia 52% Bosniak, so test on CWP2 plus this branch): Bosnia only (own Bosniak country). Kazak is a Soviet primary culture today, so Akmolinsk stays Russian until the history branch. With the history branch's Russian-only USSR, Akmolinsk (Russian 41%, Kazakh 30%) goes to Kazakhstan. States where a non-core people is already the largest group were leftovers before and stay so (Istria to Croatia, Vilnius to Lithuania).


## Cause before a minority secession (19 December 2026)

Observer runs (7) showed the same small secession wars again and again: Loango/Kongo 7/7, Antilles 6/7, Puerto Rico 5/7, Georgians 5/7, New Caledonia 4/7, Swazi/Zulu 4/7. All come from the engine's `movement_cultural_minority` in directly held colonies or split-ownership states, which the subject-based decolonization system never reaches, so secession was their only exit. Real odds are about 1-10% a run each (target: none above ~15% of runs; `sys_repeat_insurgencies`).

Rule (`common/political_movements/zz_vanilla_cultural_political_movements.txt`, `secession.possible`, scripted trigger `cwp_minority_secession_has_cause` in `common/scripted_triggers/cwp_movement_cause_triggers.txt`, thresholds in `common/script_values/cwp_movement_cause_values.txt`): the movement still forms and presses its laws, but it can only secede when one of these holds, for any country and culture:

- the culture's fervor is 15 or more (the armed-struggle level of [fervor-1946.md](fervor-1946.md): Kurds, Ukrainians, Baltics, Uighurs qualify from the start);
- the movement's radicalism is 0.6 or more and its support 0.2 or more;
- a kin backer holds a `support_separatism` pact against the owner;
- the owner is weak: in default or a foreign debt crisis, legitimacy under 30, or under enemy occupation.

Start data (b): the six cultures (`kongo`, `afro_antillean`, `caribeno`, `georgian`, `melanesian`, `zulu`) have no seed in `cwp_culture_fervor.txt`, so they start at the baseline 5 as the fervor rule requires; nothing contradicts the rule, and no homeland, pop or acceptance value was changed. They reached the movement threshold (fervor 10) by engine drift, and, with the old rule, secession had no further test.

Not verified (no game here): how fast fervor drifts, and the radicalism scale (read as 0-1, as `cwp_mr_movement_pressure` does; if it is really 0-100, a threshold of 0.6 is almost always true and the radicalism clause stops discriminating, so only fervor, backer and weak owner would be doing the work). Check with one dump of fervor, `political_movement_radicalism` and support for the six cultures in 1950, 1960, 1970. If the six still recur, tighten the `cwp_msc_` thresholds, not tags. Autonomy or incorporation as the "press instead" outcome is left to the movement's own law agenda (vanilla); a decolonization exit for directly held colonies stays a follow-up (diag-recurring finding 4, option 1).

## Popup dry runs (2026-12-21)

The break-up runs in hidden follow-up events (`cwp_frag.7` for `.4` a, `.8` for `.4` b, `.9` for `.24` a), not in the option: the popup's tooltip evaluates an option's effects without running them, so the variables the collapse sets and reads back do not exist there. Keep it that way when adding options.

## Treaty ports and tiny states (24 December 2026)

Jack: the national question must not fire for treaty ports or tiny micro-state areas. `cwp_frag_sizable_state` (state scope: not a treaty port, 250,000 people or more) is now part of these tests of a homeland state in both entries: `cwp_frag_is_nation`, `cwp_frag_is_bloc`, `cwp_frag_nation_state` (republics, declarations, the void ending), the map marks, the detached region (S8) and the radicals of `cwp_frag.3` b. In a collapse it decides which peoples leave (`cwp_frag_breakaway_culture`), but not their territory (`cwp_frag_pocket_state`, leftovers, mixed states): a small state next to a successor still leaves with its people, and the 500,000 floor on a new country is unchanged.

Why 250,000 per state and not the 500,000 of a new country: Mauritania's 449,000 people under French West Africa and Montenegro's 451,000 are real homelands; Aland, Yukon and Tuva are not large enough to raise the question alone.

1946 effect (static parse of history pops, overland reach not modeled). No longer nations: Swedes in Finland (32,000 people on Aland, 10% of the country through Finland's other Swedes, so Finland counted as imperial), Marathi (Goa, treaty port) and Cape Verdeans in Portugal, Icelanders in Denmark, Dene in Canada, Melanesians in Australia (6,500 people) and Britain, Kongo in Spain (Rio Muni), Tajiks in Afghanistan (one province, 84,000 people; the country still qualifies as imperial through the Hazara, but is no longer multicultural, which only the third-party entry reads). No longer blocs: Kongo in Angola (OVM; Cabinda, 103,000), and peoples of countries that are tiny throughout. Unchanged: the USSR, Yugoslavia, China, Iran, Iraq, Turkey, Spain (Catalans).

An entry that is already open in a running save over such an area ends by its hidden void ending. A homeland state that falls under 250,000 people stops counting, and a declaration made there lapses; there is no margin around the threshold. Console: `tag FIN`, `event cwp_frag.95` logs kind 1 and no nation; the "reason:" lines, printed for an imperial state only, now include treaty ports and small states (`tag AFH`: Tajiks).

## Who would leave (24 December 2026)

Jack: a tooltip should explain which countries will leave if the national question fires. `cwp_frag_forecast` (country scope) runs the break-up without creating anything and records the result; `cwp_frag_list_leavers` prints it, one line for each new country (its people, capital state, up to five more states, population) and one for each subject that goes free.

- **Same rules, same code.** Steps 2 to 5 of the collapse moved into `cwp_frag_split_states`, which both the collapse and the forecast call. With the country flag `cwp_frag_forecasting` set, `cwp_frag_make_successor` marks the pocket (`cwp_frag_fc` = the new capital state) instead of calling `create_dynamic_country`, and `cwp_frag_hand_leftovers` marks instead of ceding. Change the geography there and both change.
- Two small changes make the two agree: the leaving peoples are listed (`cwp_frag_leaving`) before the first one leaves, so shares are read from the whole country (a small rule change), and a leftover state between two takers goes by the most populous neighbor instead of at random. A chain of leftovers between two takers can still resolve differently if the engine visits the states in another order.
- **When:** at opening, monthly while an entry is open, and in the `immediate` of `cwp_frag.4` and `.24` after a fresh `cwp_frag_measure_core` (the core culture only: the other flags of the measurement stay yearly). A save from before this change shows no list until the next monthly pulse (`cwp_frag_fc_ready`).
- **Where:** the effect box of the Balkanization and Dissolution endings, and options `.4` a, `.4` b and `.24` a. States that would leave with a neighbor are orange on the entry's map too; homelands too small to leave are orange as well, so the list is the exact answer. A people already in a secession war with us is not listed; a line says so (`cwp_frag_fc_at_war`).
- Launch checks: `tag YUG` with the entry open: the Dissolution box lists the new countries, no line reads NULL or is empty, and long lines (six states or more, on `RUS`) wrap cleanly. Then hover `.4` a, note the list, choose it, and compare with the countries created. Unverified until then: `[THIS.Var('x').GetCulture.GetName]` on a state scope (vanilla uses `THIS.GetCulture` and `THIS.Var('x').GetCountry`).

## The ladder (24 December 2026)

Jack, 24 Dec 2026: "National question seems a little toothless". Built on the tooltip branch (`claude/project-thread-webztr`), which already changes the same files. **Untested in game.**

**Evidence** (nine observer runs to 1991): the entry opened 4 to 7 times a run and then did nothing. Of 556 snapshots of an open National Question, 436 (78%) showed no sign of state failure and the breakdown counter ran in one; 391 (70%) had a single recorded nation, while a dissolution needs two sovereign ones; the AI had adopted the federal constitution in 482 (87%), which disbands the movements that would otherwise secede. Entries stayed open 10 to 40 years; one state broke up in nine runs. Both faults: weak costs and endings nearly out of reach.

**Rule.** Each recorded nation has a stage from 0 to 4, kept on its **seat** (its most populous republic when first chosen; a new one takes over the stage if the seat stops being a republic, `cwp_frag_seat_of`; `cwp_frag_rung`, `_up`, `_down`, `_grievances`). `cwp_frag_ladder` runs monthly. Twelve counted months with three or more grievances move it up (five or more count twice), twelve with one or none move it down, two hold it. Loyal military emergency rule stops climbs (`cwp_frag_frozen`). A nation already fighting its own war of secession is skipped.

| Stage | Cost in its republics | At the center | How it is reached |
|---|---|---|---|
| 1 National agitation | taxes -10% | none | 12 months |
| 2 Parallel institutions | taxes -20%, conscription -25% | authority -5% for each nation at stage 2+, five at most | 12 months; `cwp_frag.26` |
| 3 Sovereignty | taxes -30%, conscription -50% | same | 12 months, `cwp_frag.21` a (the only way to a declaration now) |
| 4 Independence demanded | same | same | 12 months, and the forecast lists it (500,000 people in connected republics); `cwp_frag.25`, one in 12 months for the whole country |

A nation we used force against skips stage 3.

**Grievances** (seven): 10% radicals of the nation in the seat; open discontent (20% radicals in a republic, a revolt, or a movement at 20%); average acceptance under 60; force used against it (`cwp_frag_voided`); another nation sovereign or gone by `.25` within five years, only if 10% of its own people are radicals (so one departure does not carry off content nations); legitimacy under 40; default or a lost war. Language rights and special status each take one away. A well-run country sits at one or none, so its nations stay at stage 0 or step down.

**Events.** `.26` Parallel Institutions: language rights (one grievance fewer, 60 months; bureaucracy -5%, 24 months), arrests (stage 1, but the force grievance and 10% radicals; authority -10%, 12 months), or tolerate. `.25` A Demand for Independence: let go (recognized, +30 relations, legitimacy -10 for 24 months), refuse (the country leaves unrecognized and a war starts three days later, play `dp_cwp_frag_secession_war`, goal `cwp_frag_restore_country`), or special status (once per nation: stage 2, its taxes -25% for 10 years, one grievance fewer). Countries are created in the hidden `.27` / `.28`, the war in `.29`, never in a popup option. One nation leaves by `cwp_frag_single_departure`, which reuses `cwp_frag_make_successor`. The war counts as a loss of control (S3) and holds that nation's other republics where they are. The modifiers have no duration: the monthly pass, cleanup and, for states that changed hands, `cwp_frag_yearly` remove them. A popup answered after the entry has closed does nothing.

**Counting.** `cwp_frag_nation_count` is now the nations still with us, not the number at opening, so departures do not put a dissolution out of reach.

**Endings.** A departure leads to Secession once no nation is at stage 2 or above for a year; "National unrest ends" also needs that.

**Tuning levers**, first to last: the 3-grievance threshold, the 12 months, the 60 acceptance line, the AI weights of `.25`. Too many break-ups: raise the climb to 18 months. Still toothless: count two grievances as a half month.

**Launch checks**
1. error.log: no new lines, above all from `cwp_frag_ladder`, the play and the war goal.
2. As Yugoslavia: `tag YUG`, `event cwp_frag.96` (opens the entry), then `event cwp_frag.80` three times, a day apart: the largest nation climbs, its states carry one ladder modifier each, authority falls 5% at stage 2.
3. `event cwp_frag.81`: the `.25` popup; read every tooltip; take c, then again (c is gone).
4. `event cwp_frag.82` (leaves in peace) and, in a fresh game, `event cwp_frag.83`: the country exists, has an army, and a war starts three days later with our goal to annex and its goal to end our claims.
5. Screenshots: the Secession box with the list of nations (length), the status line "Parallel institutions: N of M nations", `.25` and `.26`.
6. A country with the entry open is annexed or loses a revolution: its states lose the ladder's modifiers within a year.
7. An old save with the entry open: seats appear within a month.
8. Observer run to 1991: count stages, `.25` and endings against `outcome-targets.tsv` (more secessions are likely now, so its shares need another look after the first run); the USSR should not climb while its radicals stay near zero.
