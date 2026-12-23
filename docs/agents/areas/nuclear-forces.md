# Nuclear forces: arsenals, deterrence, crises, use

Design: project files `sprint-designs/nuclear-weapons/design.md`. Prefix `cwp_nw_` (the weapons programme keeps `cwp_nuc_`). Built on its own branch, one commit per part. **Untested in game.**

## Arsenals and deterrence

- `je_cwp_nw_balance` (contextless, opened by `cwp_nw_monthly_pulse`) runs everything once a month through `cwp_nw_world_monthly`: rival, AI goal, growth, survival, level, then protection. AI terms only read stored numbers.
- Country variables: `cwp_nw_warheads`, `cwp_nw_goal` (1 to 3), `cwp_nw_survivors`, `cwp_nw_tier` (own level 1 to 3), `cwp_nw_rival`, `cwp_nw_cap`; on any country `cwp_nw_shield` (protection level), `cwp_nw_guarantor`, `cwp_nw_shield_doubted`, `cwp_nw_host`.
- Levels by surviving warheads: under 10, 10 to 199, 200 and more.
- AI terms in `common/ai_strategies`: `cwp_nw_aggression_factor` closes each of the 13 `aggression` blocks (aggression adds across strategies); `cwp_nw_survival_factor` and `cwp_nw_limited_factor` follow the caps in `wargoal_scores`; `CWP_NW_PLAY_DETERRED` in `diplomatic_play_support`. A new strategy with an `aggression` block needs the same line.
- Exempt (`cwp_nw_deterrence_exempt`): the halves of a divided nation, and rebels against their government. Without this the American guarantee would switch off the Korean War.
- Nothing may depend on Cold War camp leaders alone: `cwp_cw_*_leader` freeze when `je_cwp_cold_war` closes. Use `cwp_nw_rival`.
- Aircraft reach is read from neighbors, subjects, bloc partners and hosts (`cwp_nw_can_reach`), not from `military_reach`, which measures an army's route.
- Old saves: a nuclear power without `cwp_nw_warheads` gets a stock from `cwp_nw_setup` on the first pulse.
- Technology `intercontinental_missiles` (era 3) is shared with the space design.

## Agreements

- Signing in `je_cwp_usa_arms_control` also writes a common ceiling (`cwp_nw_sign_ceiling`, called by `cwp_usa_arms_sign_pending`): SALT I 1.2 times the larger arsenal, SALT II 1.0, INF 0.8 and the weapons next to the other's core leave. It never raises an older ceiling.
- `je_cwp_nw_reductions`: two arsenals above 1,000, relations neutral or better, both with `satellite_communication`; halves the larger arsenal, floor 1,500, once in eight years.
- A ceiling ends in war, or a year after notice (`cwp_nw_notice_button`; the collapse ending of the limitation entry counts as notice).

## Crises

- A crisis is an ordinary diplomatic play with a nuclear power on each side, both in reach of each other, one of them with a stake of 2 or 3. `cwp_nw_crises_weekly` (weekly pulse of the world entry) finds it, saves the two principals and runs the turns; the target's side drives (`cwp_nw_cr_turn`). The variables are listed at the top of `cwp_nw_crisis_effects.txt`.
- AI moves are a `random_list` over `cwp_nw_crisis_values.txt`; events 1 to 4 are for players, whose silence for a week is a hold.
- Two things open a play of their own (`cwp_nw_open_ultimatum`, `dp_humiliation` at escalation 30): weapons stationed next to a rival (`cwp_nw_crisis.5`) and a protected ally losing a war (`cwp_nw_clients_monthly`).
- `escalation` is documented as a test, so `cwp_nw_measure` reads it by testing steps of five.
- Giving way (own move, vanilla back-down, the engine's AI back-down through `on_diplo_play_back_down`) sets `cwp_nw_broken_word`: one level less protection for every ally for five years.
- "Armistice" ends a war with `end_play` on it: no land changes hands. The game has no known way to end a war on the present front line.

## Check in game

1. After a month: both entries exist for the USA, numbers show, the map mode colors and its tooltip read well.
2. A long observer run: arsenal sizes against the table in the design, and `cwp_nw_peak_arsenal`, `cwp_nw_power_count` in saves.
3. Do the dampers stop an AI from opening plays, and from adding the same goal later in one?
4. The Korean war still happens at its target rate.
