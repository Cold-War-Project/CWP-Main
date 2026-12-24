# Area notes: colonial minority rule (`cwp_mr_`)

Branch `local/colonial-minority-rule`, on CWP2 `5aad2f34f`. Built 11 December 2026 from Jack's design: minority rule in a colonial administration is legal and can be chosen (vanilla `da_change_culture`, AI weights restored to vanilla by the AI thread), but it is unstable, movements make it costly, both directions stay open, and the balance drifts toward limited self-governance. Two plans, a judge and an independent review; the build follows the judged design as amended by the review and the final build spec. Three build reviews (script, loc, no-scripted-history) are applied in the commit "Colonial minority rule: review fixes". Not yet run in game.

## Rule it follows

No scripted history. Every test reads laws, cultures, homelands, population shares, movements, turmoil, liberty desire and the decolonization tide; no tag, date, character or state-key check. One documented exception to vanilla logic (MR-1, liberty desire).

## Definitions

- **Colonial administration** (`cwp_mr_is_colonial_administration`): `is_subject = yes` and `law_colonial_administration` (the target condition of `da_change_culture`). Dominions and the settler packages on other laws are out by construction.
- **Local culture** (`cwp_mr_is_local_culture = { COUNTRY = ... }`, culture scope): has a homeland in a state region where the colony owns a state.
- **Minority rule** (`cwp_mr_is_minority_rule`): colonial administration, primary cultures under half the people (`cwp_afr_ruling_cultures_are_minority`, shared with the Africa thread), no local rulers (`cwp_mr_has_local_rulers`: a primary culture that is local and not also a primary culture of the overlord), and a local candidate exists (`cwp_mr_has_local_candidate`). It reads state, never "was changed". In 1946 no colonial administration qualifies (review: all 40 checked).
- **Local candidate** (`cwp_mr_has_local_candidate`): a culture the culture rule could seat: one on `cwp_mr_local_primaries` that is still local and not the stored partition minority, or a non-primary local culture of 10% or more of the people that is neither the stored nor a would-be partition minority; neither may be an overlord primary. A colony with no candidate (an immigrant-majority island, a colony whose large groups are all would-be partition minorities) is **not** minority rule for this feature: no badge, no liberty desire exception, no fervor push, no crisis, no grant button, since no grant could change its government (script review B2). Such colonies are left to vanilla and to the other threads.
- **Limited self-governance**: a colonial administration not under minority rule. While local rulers govern, the monthly pulse keeps its primaries in the list `cwp_mr_local_primaries` (only then, so a colony outside minority rule for want of a candidate does not overwrite the list).

- **Settler self-government** (`cwp_afr_settler_self_government`, `common/scripted_triggers/cwp_afr_triggers.txt`; Jack, 18 Dec 2026): not a colonial administration, a colour bar with primary cultures under half the people (`cwp_afr_is_minority_rule`), and those cultures at least 0.5% of the people, so an imposed culture without settlers does not count. Subject or independent does not matter. In 1946: SAF, MTB, NAM (each logs "cwp_afr settler state begins in X" at game start; any other name there is a bug).
- **Settler state** (`cwp_settler_state_var`): set and cleared by that rule at game start, monthly and as the first step of `cwp_handover_check` (`cwp_afr_settler_state_update`, `common/scripted_effects/cwp_afr_effects.txt`); no law package sets it. It stays through the aftermath of majority rule (`cwp_afr_settler_aftermath`: the colour bar is gone, the primary cultures are still under half), so independence does not seat the majority's culture for free. `cwp_afr_mr_majority_reached` marks an aftermath that has universal suffrage. A colony leaving colonial administration at independence is not newly marked in that month: it takes its local cultures first, even with settlers there.

## The culture rule: `cwp_mr_take_local_culture`

The single rule for self-government and for independence (`cwp_handover_take_local_culture` calls it since 24 Dec 2026). Country scope; pass the country whose cultures are dropped as `scope:cwp_mr_former_overlord`.

1. Restore each culture on `cwp_mr_local_primaries` that is still local (so a round trip does not narrow the ruling group: review B2, Congo, Nigeria, Equatorial Africa).
2. Add each culture with a homeland in the capital state and at least 20% of that state's people (the handover rule).
3. Add the largest local culture if no primary culture is larger, ignoring the primaries of `scope:cwp_mr_former_overlord` in the comparison (step 4 may drop them, so an overlord plurality must not block the seat: script review B2) and skipping one that would be a partition minority if it were not primary (review S5; the test drops the tracker's second-community clause, so it excludes more than the tracker would pick: for example a Nigeria-type colony whose largest group is rooted away from the capital loses that group as a step-3 candidate, and gets the capital's communities from step 2 instead). Edge: a seated primary that is neither local nor the overlord's (a third-country immigrant culture) still counts in the comparison; then the grant can change nothing, and the grant effect charges nothing (below).
4. Drop each primary culture of `scope:cwp_mr_former_overlord` with no homeland in the capital state and under half the people; at least one primary stays.
5. Never add, in any step, the minority stored by an open partition case (`cwp_partition_minority` while `cwp_partition_opened`): MENA constraint 2. Then `recalculate_pop_ig_support`.

Palestine made English: its list holds Arab only, the capital state is an Arab homeland, the Jews (stored minority, or a would-be minority before the tracker opens) are never added.

## Pressures (numbers)

- **MR-1, liberty desire** (`REPLACE:liberty_desire_weekly_change`, `common/script_values/zz_vanilla_script_values.txt`, marked `CWP MR-1`, noted in the file header). Before the excluded organize, vanilla is unchanged: an English-primary colony gets the shared-culture loyalty (-0.05 a week at English fervor 5), so minority rule is a real short-term choice. Once `cwp_mr_organized` is set (minority rule and either a local cultural-minority or civil rights movement at 5% support, or 120 months of minority rule in total), the two shared-culture branches are skipped and two lines are added:
  - "Minority rule" +0.10 a week;
  - "Organized movements of the excluded communities": `cwp_mr_movement_pressure`, stored monthly as `cwp_mr_pressure`: per local cultural-minority movement support x 0.3 + radicalism x 0.1 (radicalism on a 0-1 scale, as vanilla's slave-revolt term reads it); civil rights movement support x 0.2 + the same radicalism term; capped +0.25. A movement at 15% support and radicalism 0.4 gives 0.045 + 0.04 = +0.085, so about +0.19 a week, about +10 a year with the flat term (the tide's +0.2 per tier on tracked colonies comes on top).
- **Fervor** (yearly): each non-primary local culture of 20% or more of a colony under minority rule gets `add_fervor_target_modifier` x2 for 365 days (partition pattern), unless an independent country has that culture as a non-primary culture of 10% or more (where a push would raise a movement instead: review S4, Fulani and Liberia).
- **Badge** `cwp_mr_minority_rule` on the colony (bureaucracy -5%) while under minority rule; it and the transient variables go when the spell ends or colonial rule ends.
- Vanilla unchanged: the action's radicals, acceptance under subjecthood, `modifier_changed_administrative_language`.

## The crisis and the levers

- **Signals** (`cwp_mr_signal_*`): S1 a local cultural-minority or civil rights movement at 5%; S2 turmoil 20% in the capital state or 25% in any state; S3 liberty desire 50; S4 120 months of minority rule in total (never reset). The superpower signal was dropped (review N4).
- **Needed** (`cwp_mr_signals_needed`): 3 below tide tier 2, 2 at tier 2, 1 from tier 3, minus `cwp_mr_emergencies`, at least 1.
- Met for 6 consecutive months -> `cwp_mr.1` to the overlord. Limits: 24 months per colony (`cwp_mr_crisis_cd`), one per overlord per month (`cwp_mr_crisis_sent`), not at war with the overlord, not while `cwp_partition_escalation_cd` is set (no stacking with `cwp_partition.3`).
- **`cwp_mr.1` a, admit local leaders**: the culture rule. Only if local rulers then govern (minority rule has ended) does the grant set `cwp_mr_self_governed`, charge the grant cost and send the toast; a grant that seats nobody costs nothing and changes nothing. **Grant cost** `cwp_mr_concession` on the overlord (domestic administration): bureaucracy -5% x the number of its direct subjects admitted in the last 12 months. Each grant sets a 12-month timed flag `cwp_mr_granted` on the colony; the overlord recounts them monthly (`cwp_mr_update_grant_cost`, while `cwp_mr_concession_payer`), so each grant expires on its own; the multiplier is capped at 4 (`cwp_mr_concession_mult`, at most -20%). The option tooltip gives the price in words (`cwp_mr_grant_cost_tt`), since the count is known only after the grant has run. A colony that leaves the overlord (independence) stops counting at once. AI 40, +20 per tide tier from 2, +20 per earlier emergency, +30 anticolonial-leaning government, x0.5 imperialist-leaning. The `cwp_mr.2` toast goes to a player colony only; the overlord took the decision itself.
- **`cwp_mr.1` b, state of emergency**: colony `cwp_mr_emergency_rule` (liberty desire -0.2 a week, 24 months); `cwp_mr_emergencies` +1; infamy +2; one tide step at most once per overlord per 12 months; the overlord pays `cwp_mr_emergency_cost`, a weekly expense equal to the sum of its active emergencies' prices (2% of weekly revenue for a colony's first emergency, 5% for its second, 10% after: `cwp_cost_s/m/l`), recomputed monthly so several emergencies stack and each expires on its own. The price ladder counts states of emergency only (`cwp_mr_emergencies_declared`); re-impositions raise the ratchet `cwp_mr_emergencies` but not the price. The Kenya Emergency (`cwp_kenya_emergency_stance_start`) counts on the same price ladder while Kenya is under minority rule, and pays by it (24 Dec 2026); it does not touch the ratchet, and in a Kenya that keeps its local primaries (the 1946 start) it costs 2% as before. Money, not authority: an emergency means paying for police and troops (review N6). AI 40, +20 imperialist, x0.5 at tier 3, x0.25 at tier 4, x0.5 per earlier emergency (up to two), x0.5 if the overlord already pays for an emergency in another colony and x0.5 again from two, and the `cwp_ai_money_factor` levels written out as three exclusive modifiers (0.05 in default, else 0.25 over 0.75 scaled debt, else 0.5 on a deficit), since an event AI factor takes no script value (staging 84a7: "Malformed token").
- **Diplomatic action `cwp_mr_grant_self_government`** ("Admit Local Leaders", overlord group, no DLC gate): same effect and same price as option a, so there is one price for one act (review S2). AI `will_propose` needs the colony at liberty desire 25 or more (`WAR_GOAL_INFAMY_LOW_LIBERTY_DESIRE_THRESHOLD`, which is 25 in 1.15.3), no domineering attitude toward it, no grant to it in the last 60 months (`cwp_mr_grant_ai_cd`, set by every grant, even one that changed nothing), AND one of: tide tier 2, an anticolonial-leaning government, an earlier emergency, liberty desire 40. The liberty desire and attitude conditions mean the AI only grants colonies the vanilla AI cannot re-impose on by either vanilla route (review B1, script review S1); a domineering overlord gives way only through the crisis, which has its 24-month cooldown. The action's `potential` holds the minority rule test (with its local candidate clause), so the button shows only when a grant can seat local leaders.
- **Back to minority rule**: vanilla `da_change_culture`, unchanged. A first imposition has no extra price (Jack). On a colony with `cwp_mr_self_governed` whose new spell has an overlord culture among its primaries (`cwp_mr_overlord_culture_is_primary`: the signature of an imposition; a spell that starts because the local culture stopped being local, e.g. after the loss of its homeland state or a transfer, is just a spell: script review S4), the monthly pulse applies `cwp_mr_reimposed_effect`: `cwp_mr_emergencies` +1, `cwp_nationalist_campaign` for 24 months (or `cwp_mr_reimposed`, the same +0.15, when the colony already runs its own campaign, so that is not shortened), one tide step per colony ever (`cwp_mr_reimposed_tide`), toast `cwp_mr.3` ("Local Leaders Removed", to both if players; the player text never calls it an emergency). It is not an emergency: no repression, no price (review S7). The toast can come up to a month late (monthly detection, review N8).
- **Drift**: organized minority rule costs liberty desire; the fervor push forms movements; the tide and each emergency cut the signals needed; S4 never resets; AI grant weight rises and emergency weight falls with tide and past emergencies. Nothing forces the grant.
- Rare: if the seated local culture shares a language trait with an overlord primary, vanilla's `possible` blocks `da_change_culture` for good (review N7).

## Legibility

The liberty desire breakdown lines; the colony's "Minority Rule" modifier; `cwp_mr.1` with text chosen by the strongest signal (movement, unrest, demands, a decade); toasts `cwp_mr.2` (local leaders join the government, to a player colony) and `cwp_mr.3` (local leaders removed, to a player colony or overlord); the action's tooltip line on re-imposition ("Imposing the overlord's culture here again starts a nationalist campaign and brings the next crisis sooner"). The crisis flavor line quotes the UN Charter, Article 73(b) only when the overlord is a UN member (`cwp_io_is_member = { ORG = un }`); otherwise a generic line (no-scripted-history review). A `debug_log` line "cwp_mr minority rule begins in X" marks each spell (the start check: it should print nothing in the first month).

## Files

`common/scripted_triggers/cwp_mr_triggers.txt`, `common/script_values/cwp_mr_values.txt`, `common/scripted_effects/cwp_mr_effects.txt` (variable contract in its header), `common/on_actions/cwp_mr_on_actions.txt` (chained into `on_monthly_pulse_country` and `on_yearly_pulse_country`), `common/diplomatic_actions/cwp_mr_diplomatic_actions.txt`, `common/static_modifiers/cwp_mr_modifiers.txt`, `events/cwp_mr_events.txt`, `localization/english/cwp/decolonization/cwp_mr_l_english.yml`; edited `common/script_values/zz_vanilla_script_values.txt` (MR-1 only).

## Interactions

- **Decolonization**: reads `cwp_tide_tier` and the leaning triggers. The tide's `add_progress` needs the Winds of Change entry scope, so steps go into the global `cwp_mr_tide_pending` (and `cwp_mr_tide_total` for run metrics). This branch adds the hook itself (the decolonization thread is resolved; coordinator, 11 Dec): a progress condition on `cwp_tide_bar` adds `cwp_mr_tide_pending` (+1 a step, loc `cwp_tide_bar_minority_rule`), and `cwp_decolonization_monthly_update` resets it with the other counters and counts `cwp_mr_colonies` (countries with `cwp_mr_minority_rule`) for the Winds of Change status line (`je_cwp_winds_of_change_status_N_mr`, shown while the count is above 0).
- **Partition**: no partition variable is written; the culture rule never seats the stored minority, nor a would-be minority by the largest-culture step; no crisis while the partition escalation cooldown runs. Edge (script review S7): step 1 (restore) guards only the *stored* minority, so a grant made before the yearly partition opener has run can bring back a pre-imposition primary that the tracker would later have stored. That returns the colony to its own baseline (the culture was primary while it governed itself), so it does not breach MENA constraint 2; Palestine is safe on the current map (1946 primary Arab only). MENA to confirm this restore-before-partition-opens edge.
- **Handover**: one culture rule (above), applied 24 Dec 2026.
- **Settler minority rule** (`je_cwp_afr_minority_rule`): the definition reuses `cwp_afr_ruling_cultures_are_minority`; nothing else shared.
- **Fragmentation**: `cwp_frag_gate` keeps both of its entries closed while `je_cwp_afr_minority_rule` is open (24 Dec 2026); an entry already open stays open. Regional groups not seated stay non-primary and keep their engine secession movements.

## Asks to other threads

- **Handover**: done (24 Dec 2026). To check in a run, Congo at independence: with the plain capital rule Luba (57%) is left out; the restore step keeps it.
- **MENA (partition)**: confirm that the capital-homeland seat, the stored-minority guard and the would-be-minority skip meet constraints 1-3, and that skipping the crisis during `cwp_partition_escalation_cd` is the right de-stacking.
- **Africa (usa-africa)**: add `is_subject = no` to `je_cwp_afr_minority_rule` (`is_shown_when_inactive` and `possible`), so a segregation colony made minority-ruled does not open both entries.
- **Decolonization**: done on this branch (tide hook and status line, see Interactions). Watch the 1962 count of colonial subjects (15 or more).
- **AI**: done on this branch (AI thread's fix/ai-change-culture-selfgov, folded in): `da_change_culture`'s `will_propose` starts with `NOT = { scope:target_country = { has_variable = cwp_mr_self_governed } }`, covering the domineering-attitude path that skips the vanilla liberty desire gate.

## Observer-run checks

Before the run: nothing outstanding from other threads except the Africa thread's `is_subject = no` on `je_cwp_afr_minority_rule`.

Colonies under minority rule (count `debug_log` lines and `cwp_mr_minority_rule` holders): 25 or fewer in 1950, 10 or fewer in 1955, 3 or fewer in 1962; re-impositions per colony under 0.2; `cwp_mr_tide_total`; never a stored partition minority made primary; colonial subjects in 1962 at 15 or more.

## Verify on Forge

- `has_variable` and `var:` on `root.second_country` inside `liberty_desire_weekly_change`, and the breakdown showing the two new lines.
- `political_movement_radicalism` scale: the formula assumes 0-1 (x0.1), as vanilla's slave-revolt liberty desire term, `ip5_je_values.txt` and `04_india_buttons.txt` read it; only `03_political_strategies.txt` compares it with 75 (likely legacy). If it is 0-100, change 0.1 to 0.001 in `cwp_mr_movement_pressure`.
- `culture ?=` from a movement scope with a parameterized scripted trigger, and `root` inside `cwp_mr_movement_pressure` when set from the monthly pulse.
- `ordered_scope_culture` with `order_by = "scope:cwp_mr_col.culture_percent_country(this)"` (vanilla uses `root.` and `scope:...culture_percent_state(this)`).
- `every_in_list` with `limit` over a culture list; `scope:cwp_mr_tc.overlord ?= { }` in a trigger.
- `add_primary_culture` / `remove_primary_culture` on a subject from a diplomatic action, an event and the handover pulse; the Arab movement disbanding when it becomes primary.
- `add_fervor_target_modifier`: the docs say "in the scoped country for the given culture": whether the push is global per culture or per country, and how two colonies' pushes stack.
- `on_yearly_pulse_country` firing for subjects (also open for partition).
- The new diplomatic action showing in the subject panel's overlord group with no `selectable` block and the vanilla `change_culture.dds` texture.
- `add_modifier` without a duration followed by `remove_modifier` each month (the emergency cost) and `multiplier = var:...` of a large money value.
- `set_variable` with `value = scope:<saved value>` and `months` (the emergency price).
- `trigger_event` popups for toasts reading `var:cwp_mr_toast_colony` when two toasts reach one country in the same tick (the second could name the wrong colony; the events now remove the variable, which narrows but does not close this).
- `triggered_desc` triggers reading `scope:cwp_mr_col` saved in `immediate`; removing `cwp_mr_crisis_colony` / `cwp_mr_toast_colony` in `immediate` after saving the scope (the event `trigger` is not re-checked after that).
- `has_attitude = { who = scope:target_country attitude = domineering }` in a diplomatic action's `will_propose` (precedent: `01_expel_diplomats.txt`).
- `multiplier = cwp_mr_concession_mult` (a script value) on `add_modifier`, as `cwp_cost_*` are used.
- The grant effect's tooltip: the cost and warning lines sit in an `if` on `cwp_mr_has_local_rulers`, which is false before the culture rule runs; check that the action and option a still show the cost line.
- The start check: no `cwp_mr minority rule begins` line in the first month of a 1946 start.

## Kept on purpose

- When colonial rule ends, `cwp_mr_months` and the transient state go, but `cwp_mr_emergencies`, `cwp_mr_emergencies_declared`, `cwp_mr_self_governed`, `cwp_mr_reimposed_tide` and `cwp_mr_local_primaries` stay: a former colony that becomes a colonial administration again keeps its history, and a new imposition there counts as a re-imposition.

## Console test shortcuts (staging GUI check, 13 Dec 2026)

Play as a colonial overlord. `event cwp_mr.93` picks a direct subject under minority rule, or imposes the overlord's cultures on one colonial administration, and opens the crisis `cwp_mr.1` for it; `event cwp_mr.94` and `event cwp_mr.95` then show the toasts `cwp_mr.2` and `cwp_mr.3` for that colony. Setting `cwp_mr_crisis_colony` by hand opens nothing unless the colony passes `cwp_mr_is_minority_rule` (the event's trigger); `.93` logs when its pick does not pass, so run it again. The subject panel's "Admit Local Leaders" action shows on that colony once `.93` has run.

## The price in the popup (2026-12-21)

`cwp_mr_emergency` works out which emergency this is (`scope:cwp_mr_emergency_nth`) before it moves `cwp_mr_emergencies_declared`, so the tooltip of `cwp_mr.1` b shows the price charged (2%, 5%, then 10%). A popup's tooltip cannot read back a variable the same effect sets.
