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
- Giving way (own move, vanilla back-down, the engine's AI back-down, or leaving the side one supports, through `on_diplo_play_back_down` and `on_diplo_play_abandon_side`) sets `cwp_nw_broken_word`: one level less protection for every ally for five years (none, if there was only one). Six months of rest follow every crisis.
- "Armistice" ends a war with `end_play` on it: no land changes hands. The game has no known way to end a war on the present front line.

## Use in war

- Two acts: **release** (`cwp_nw_release_button`, public, 5% of revenue, two weeks, at once from readiness 3), then an **order** (`cwp_nw_strike_button`: country, state, size in events `cwp_nw_use.2` to `.4`; one a month; a general strike once a year). Release ends when no foreign enemy is left in reach, and for an AI when its homeland is no longer overrun. The target is picked in events because it is not known whether a diplomatic action with a target state is offered against a country at war with us.
- Damage: `cwp_nw_hit_percent` in `cwp_nw_use_values.txt`. The dead are taken in fixed steps (`cwp_nw_hit_state`), because `kill_population_percent_in_state` is documented with a plain decimal only.
- Answers after 3, 6 and 9 days (`cwp_nw_use.5` to `.7`), three rounds at most.
- AI first use only when a foreign enemy holds a quarter of the country, by `cwp_nw_ai_war_monthly`; game rules `cwp_nw_ai_first_use` and `cwp_nw_hunger`.
- War support: `cwp_nw_war_support`, one line in `war_support_from_journal_entries`.
- Thermonuclear weapons: event `cwp_nw_use.11`, once, with `guided_missiles`, five years of the bomb and a goal above minimum.

## Check in game

1. After a month: both entries exist for the USA, numbers show, the map mode colors and its tooltip read well.
2. A long observer run: arsenal sizes against the table in the design, and `cwp_nw_peak_arsenal`, `cwp_nw_power_count` in saves.
3. Do the dampers stop an AI from opening plays, and from adding the same goal later in one?
4. The Korean war still happens at its target rate.
5. Crises (needs a player as one side, `debug_mode`): does an ultimatum open a humiliation play at escalation 30; do `end_play`, `resolve_play_for` and `add_escalation` work on a running play; does `leave_plays_supporting` also pull the country out of an unrelated war beside the same ally?
6. Strikes: do the dead shown match the fall in the state's population; does `percent = 0.0006` work; how long does a general strike on about 100 states take?
7. Screens: both entries, the crisis bar, every event window with four or more options, the war support tooltip, the two game rules.
