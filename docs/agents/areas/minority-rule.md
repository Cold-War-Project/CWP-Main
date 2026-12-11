# Area notes: colonial minority rule (`cwp_mr_`)

Branch `local/colonial-minority-rule`, on CWP2 `5aad2f34f`. Built 11 December 2026 from Jack's design: minority rule in a colonial administration is legal and can be chosen (vanilla `da_change_culture`, AI weights restored to vanilla by the AI thread), but it is unstable, movements make it costly, both directions stay open, and the balance drifts toward limited self-governance. Two plans, a judge and an independent review; the build follows the judged design as amended by the review and the final build spec. Not yet run in game.

## Rule it follows

No scripted history. Every test reads laws, cultures, homelands, population shares, movements, turmoil, liberty desire and the decolonization tide; no tag, date, character or state-key check. One documented exception to vanilla logic (MR-1, liberty desire).

## Definitions

- **Colonial administration** (`cwp_mr_is_colonial_administration`): `is_subject = yes` and `law_colonial_administration` (the target condition of `da_change_culture`). Dominions and the settler packages on other laws are out by construction.
- **Local culture** (`cwp_mr_is_local_culture = { COUNTRY = ... }`, culture scope): has a homeland in a state region where the colony owns a state.
- **Minority rule** (`cwp_mr_is_minority_rule`): colonial administration, primary cultures under half the people (`cwp_afr_ruling_cultures_are_minority`, shared with the Africa thread), and no primary culture that is local and not also a primary culture of the overlord. It reads state, never "was changed". In 1946 no colonial administration qualifies (review: all 40 checked).
- **Limited self-governance**: a colonial administration not under minority rule. While in this state the monthly pulse keeps its primaries in the list `cwp_mr_local_primaries`.

## The culture rule: `cwp_mr_take_local_culture`

The single rule for self-government now and for independence once the handover thread calls it (a follow-up for their v3, kept with the design notes outside the repo, makes their effect call this one). Country scope; pass the country whose cultures are dropped as `scope:cwp_mr_former_overlord`.

1. Restore each culture on `cwp_mr_local_primaries` that is still local (so a round trip does not narrow the ruling group: review B2, Congo, Nigeria, Equatorial Africa).
2. Add each culture with a homeland in the capital state and at least 20% of that state's people (the handover rule).
3. Add the largest local culture if no primary culture is larger, skipping one that would be a partition minority if it were not primary (review S5; the test drops the tracker's second-community clause, so it excludes slightly more than the tracker).
4. Drop each primary culture of `scope:cwp_mr_former_overlord` with no homeland in the capital state and under half the people; at least one primary stays.
5. Never add, in any step, the minority stored by an open partition case (`cwp_partition_minority` while `cwp_partition_opened`): MENA constraint 2. Then `recalculate_pop_ig_support`.

Palestine made English: its list holds Arab only, the capital state is an Arab homeland, the Jews (stored minority, or a would-be minority before the tracker opens) are never added.

## Pressures (numbers)

- **MR-1, liberty desire** (`REPLACE:liberty_desire_weekly_change`, `common/script_values/zz_vanilla_script_values.txt`, marked `CWP MR-1`, noted in the file header). Before the excluded organize, vanilla is unchanged: an English-primary colony gets the shared-culture loyalty (-0.05 a week at English fervor 5), so minority rule is a real short-term choice. Once `cwp_mr_organized` is set (minority rule and either a local cultural-minority or civil rights movement at 5% support, or 120 months of minority rule in total), the two shared-culture branches are skipped and two lines are added:
  - "Minority rule" +0.10 a week;
  - "Organized movements of the excluded communities": `cwp_mr_movement_pressure`, stored monthly as `cwp_mr_pressure`: per local cultural-minority movement support x 0.3 + radicalism x 0.001 a point; civil rights movement support x 0.2 + the same radicalism term; capped +0.25. A movement at 15% support and radicalism 40 gives about +0.085, so about +0.19 a week, about +10 a year with the flat term (the tide's +0.2 per tier on tracked colonies comes on top).
- **Fervor** (yearly): each non-primary local culture of 20% or more of a colony under minority rule gets `add_fervor_target_modifier` x2 for 365 days (partition pattern), unless an independent country has that culture as a non-primary culture of 10% or more (where a push would raise a movement instead: review S4, Fulani and Liberia).
- **Badge** `cwp_mr_minority_rule` on the colony (bureaucracy -5%) while under minority rule; it and the transient variables go when the spell ends or colonial rule ends.
- Vanilla unchanged: the action's radicals, acceptance under subjecthood, `modifier_changed_administrative_language`.

## The crisis and the levers

- **Signals** (`cwp_mr_signal_*`): S1 a local cultural-minority or civil rights movement at 5%; S2 turmoil 20% in the capital state or 25% in any state; S3 liberty desire 50; S4 120 months of minority rule in total (never reset). The superpower signal was dropped (review N4).
- **Needed** (`cwp_mr_signals_needed`): 3 below tide tier 2, 2 at tier 2, 1 from tier 3, minus `cwp_mr_emergencies`, at least 1.
- Met for 6 consecutive months -> `cwp_mr.1` to the overlord. Limits: 24 months per colony (`cwp_mr_crisis_cd`), one per overlord per month (`cwp_mr_crisis_sent`), not at war with the overlord, not while `cwp_partition_escalation_cd` is set (no stacking with `cwp_partition.3`).
- **`cwp_mr.1` a, admit local leaders**: the culture rule; overlord `cwp_mr_concession` (bureaucracy -5% x grants in the current 12-month window, `cwp_mr_grants_recent`, 12 months: domestic administration). AI 40, +20 per tide tier from 2, +20 per earlier emergency, +30 anticolonial-leaning government, x0.5 imperialist-leaning.
- **`cwp_mr.1` b, state of emergency**: colony `cwp_mr_emergency_rule` (liberty desire -0.2 a week, 24 months); `cwp_mr_emergencies` +1; infamy +2; one tide step at most once per overlord per 12 months; the overlord pays `cwp_mr_emergency_cost`, a weekly expense equal to the sum of its active emergencies' prices (2% of weekly revenue for a colony's first emergency, 5% for its second, 10% after: `cwp_cost_s/m/l`), recomputed monthly so several emergencies stack and each expires on its own. Money, not authority: an emergency means paying for police and troops (review N6). AI 40, +20 imperialist, x0.5 at tier 3, x0.25 at tier 4, x0.5 per earlier emergency (up to two), and the money factors of `cwp_ai_money_factor` written out as event modifiers.
- **Diplomatic action `cwp_mr_grant_self_government`** ("Admit Local Leaders", overlord group, no DLC gate): same effect and same price as option a, so there is one price for one act (review S2). AI `will_propose` needs the colony at liberty desire 25 or more (`WAR_GOAL_INFAMY_LOW_LIBERTY_DESIRE_THRESHOLD`, which is 25 in 1.15.3) AND one of: tide tier 2, an anticolonial-leaning government, an earlier emergency, liberty desire 40. The first condition means the AI only grants colonies the vanilla AI cannot re-impose on by the liberty desire route (review B1).
- **Back to minority rule**: vanilla `da_change_culture`, unchanged. A first imposition has no extra price (Jack). On a colony with `cwp_mr_self_governed`, the monthly pulse sees the new spell and applies `cwp_mr_reimposed_effect`: `cwp_mr_emergencies` +1, `cwp_nationalist_campaign` for 24 months (or `cwp_mr_reimposed`, the same +0.15, when the colony already runs its own campaign, so that is not shortened), one tide step per colony ever (`cwp_mr_reimposed_tide`), toast `cwp_mr.3`. It is not an emergency: no repression, no price (review S7). The toast can come up to a month late (monthly detection, review N8).
- **Drift**: organized minority rule costs liberty desire; the fervor push forms movements; the tide and each emergency cut the signals needed; S4 never resets; AI grant weight rises and emergency weight falls with tide and past emergencies. Nothing forces the grant.
- Rare: if the seated local culture shares a language trait with an overlord primary, vanilla's `possible` blocks `da_change_culture` for good (review N7).

## Legibility

The liberty desire breakdown lines; the colony's "Minority Rule" modifier; `cwp_mr.1` with text chosen by the strongest signal (movement, unrest, demands, a decade); toasts `cwp_mr.2` (local leaders join the government) and `cwp_mr.3` (constitution suspended), shown only to a player colony or overlord; the action's tooltip line on re-imposition. A `debug_log` line "cwp_mr minority rule begins in X" marks each spell (the start check: it should print nothing in the first month).

## Files

`common/scripted_triggers/cwp_mr_triggers.txt`, `common/script_values/cwp_mr_values.txt`, `common/scripted_effects/cwp_mr_effects.txt` (variable contract in its header), `common/on_actions/cwp_mr_on_actions.txt` (chained into `on_monthly_pulse_country` and `on_yearly_pulse_country`), `common/diplomatic_actions/cwp_mr_diplomatic_actions.txt`, `common/static_modifiers/cwp_mr_modifiers.txt`, `events/cwp_mr_events.txt`, `localization/english/cwp/decolonization/cwp_mr_l_english.yml`; edited `common/script_values/zz_vanilla_script_values.txt` (MR-1 only).

## Interactions

- **Decolonization**: read only (`cwp_tide_tier`, the leaning triggers). The tide's `add_progress` needs the Winds of Change journal entry scope (hold the line uses `scope:journal_entry`), which this feature cannot reach, so tide steps go into the global counter `cwp_mr_tide_pending` (and `cwp_mr_tide_total` for run metrics), which the bar does **not** read yet. Until the ask below lands, emergencies and re-impositions do not move the tide.
- **Partition**: no partition variable is written; the culture rule never seats the stored minority, nor a would-be minority by the largest-culture step; no crisis while the partition escalation cooldown runs.
- **Handover**: one culture rule (above); the follow-up is ready.
- **Settler minority rule** (`je_cwp_afr_minority_rule`): the definition reuses `cwp_afr_ruling_cultures_are_minority`; nothing else shared.
- **Fragmentation**: regional groups not seated stay non-primary and keep their engine secession movements.

## Asks to other threads

- **Handover**: apply the prepared follow-up once v3 lands (their effect calls `cwp_mr_take_local_culture`). Note Congo at independence: with the plain capital rule Luba (57%) is left out; the restore step keeps it.
- **MENA (partition)**: confirm that the capital-homeland seat, the stored-minority guard and the would-be-minority skip meet constraints 1-3, and that skipping the crisis during `cwp_partition_escalation_cd` is the right de-stacking.
- **Africa (usa-africa)**: add `is_subject = no` to `je_cwp_afr_minority_rule` (`is_shown_when_inactive` and `possible`), so a segregation colony made minority-ruled does not open both entries.
- **Decolonization**: (1) a progress condition on `cwp_tide_bar` reading `global_var:cwp_mr_tide_pending` (+1 per step) and resetting it in `cwp_decolonization_monthly_update` with the other counters; (2) one status line on the Winds of Change entry, "Colonies under minority rule: N" (count of countries with `cwp_mr_minority_rule`); (3) watch the 1962 count of colonial subjects (15 or more).
- **AI (firm)**: in `da_change_culture`'s `will_propose` only, add `NOT = { scope:target_country = { has_variable = cwp_mr_self_governed } }`. It covers the domineering-attitude path, which skips the vanilla liberty desire gate (review B1).

## Observer-run checks

Colonies under minority rule (count `debug_log` lines and `cwp_mr_minority_rule` holders): 25 or fewer in 1950, 10 or fewer in 1955, 3 or fewer in 1962; re-impositions per colony under 0.2; `cwp_mr_tide_total`; never a stored partition minority made primary; colonial subjects in 1962 at 15 or more.

## Verify on Forge

- `has_variable` and `var:` on `root.second_country` inside `liberty_desire_weekly_change`, and the breakdown showing the two new lines.
- `political_movement_radicalism` scale: the trigger docs and `03_political_strategies.txt` compare it with 50-75 (0-100), vanilla `ip5_je_values.txt` adds it to -0.25 (0-1). The formula assumes 0-100 (x0.001 a point, the spec's x0.1 on a 0-1 scale); if it is 0-1, change 0.001 to 0.1 in `cwp_mr_movement_pressure`.
- `culture ?=` from a movement scope with a parameterized scripted trigger, and `root` inside `cwp_mr_movement_pressure` when set from the monthly pulse.
- `ordered_scope_culture` with `order_by = "scope:cwp_mr_col.culture_percent_country(this)"` (vanilla uses `root.` and `scope:...culture_percent_state(this)`).
- `every_in_list` with `limit` over a culture list; `scope:cwp_mr_tc.overlord ?= { }` in a trigger.
- `add_primary_culture` / `remove_primary_culture` on a subject from a diplomatic action, an event and the handover pulse; the Arab movement disbanding when it becomes primary.
- `add_fervor_target_modifier`: the docs say "in the scoped country for the given culture": whether the push is global per culture or per country, and how two colonies' pushes stack.
- `on_yearly_pulse_country` firing for subjects (also open for partition).
- The new diplomatic action showing in the subject panel's overlord group with no `selectable` block and the vanilla `change_culture.dds` texture.
- `add_modifier` without a duration followed by `remove_modifier` each month (the emergency cost) and `multiplier = var:...` of a large money value.
- `set_variable` with `value = scope:<saved value>` and `months` (the emergency price).
- `trigger_event` popups for toasts reading `var:cwp_mr_toast_colony` when two toasts reach one country in the same tick (the second could name the wrong colony).
- `triggered_desc` triggers reading `scope:cwp_mr_col` saved in `immediate`.
- The start check: no `cwp_mr minority rule begins` line in the first month of a 1946 start.
