# Space programs

Branch `Matti-96/space-programme`. Prefix `cwp_spc_`, event namespace `cwp_spc` (no events yet). Work in progress: the first slice ("first rocket") is planned in eleven steps, and **steps 1 to 4 are built and tested in game** (1.15.3). Nothing here changes a shared content file; the 1946 Agencies come from the start effect, not from history.

The slice: one Space Agency building, the Launch track to rung 3 (sounding rockets, small-lift, medium-lift), Launch Heritage, one development project at a time, flights as events with a forecast and rolls, and one world First (the first artificial satellite). Crew, deep space, orbital operations, spaceports, the Race and the other Firsts are later slices.

## What is built (steps 1 to 4)

| Piece | File | What it does |
|---|---|---|
| Group `bg_space_agency` | `common/building_groups/cwp_space_groups.txt` | Under `bg_government`, so government-funded by inheritance (like `bg_technology`). `bg_space` is left for a later Spaceport |
| Building `building_cwp_space_agency` | `common/buildings/16_space.txt` | Unlocked by `rocketry`. Any state, one per country (built or queued). Founding needs `cwp_spc_may_found`. Reuses the university icon until it has art |
| PM group `pmg_cwp_spc_tempo` | `common/production_method_groups/16_space.txt`, `common/production_methods/16_space.txt` | Caretaker (default), Routine, Accelerated, Crash. Each sets `country_cwp_spc_tempo_add` 1 to 4 |
| Modifier types | `common/modifier_type_definitions/cwp_space_modifier_types.txt` | Agency throughput; `country_cwp_spc_tempo_add` (`script_only`, read with `modifier:`) |
| Start effect `cwp_spc_start_values` | `common/scripted_effects/cwp_space_effects.txt`, called from `common/on_actions/cwp_space_on_actions.txt` (`on_game_started`) | USA: Agency level 2 on Routine in New Mexico (the capital if not held), Launch Heritage 12, holds rung 1, Talent bonus 15. USSR (`RUS`): Agency level 2 on Routine in the capital, Heritage 4, Talent bonus 5. UK and France: Heritage 2, no Agency. Opens the program entry for the USA and USSR |
| Triggers | `common/scripted_triggers/cwp_space_triggers.txt` | `cwp_spc_may_found` (not under `subject_type_military_occupation`; carries its own `custom_tooltip` for the build tooltip); `cwp_spc_has_agency` (an Agency of level 1 or more) |
| Script values | `common/script_values/cwp_space_values.txt` | `cwp_spc_agency_level`, `cwp_spc_tempo`, `cwp_spc_launch_heritage`, `cwp_spc_launch_rung`, `cwp_spc_university_levels`, `cwp_spc_talent` (stand-in: literacy, universities, start bonus), `cwp_spc_next_threshold` (6, 70, 125), `cwp_spc_heritage_pct`, `cwp_spc_months_without_agency`. Each `var:` read is guarded, so an unset variable reads 0 |
| JE `je_cwp_spc_founding` | `common/journal_entries/cwp_space.txt` | The hint: shown among possible entries to a country that knows Rocketry and has no program. Activates once it has an Agency, opens the program entry and closes |
| JE `je_cwp_spc_programme`, group `je_group_cwp_space` | same; `common/journal_entry_groups/cwp_space_groups.txt` | Opened by script only. Scripted bar `cwp_spc_heritage_bar` (Launch Heritage towards the next rung). Status: the stage reached (60 characters at most). The bar caption reads "Launch Heritage: X / Y"; its hover (`cwp_spc_heritage_bar_explain_tt`) lists what each rocket class needs, Heritage and technology. Hidden outcome: wound up after 12 months without an Agency. `transferable`, `can_revolution_inherit` |
| Stage buttons `cwp_spc_stage_l1/l2/l3_button` | `common/scripted_buttons/cwp_space_buttons.txt` | Autocomplete checkboxes, ticked when the rung is held, through `cwp_spc_reach_stage` |
| Static modifiers `cwp_spc_stage_l1/l2/l3_reward` | `common/static_modifiers/cwp_space_modifiers.txt` | Prestige 5 / 10 / 15 for 5 years on first reaching a rung |
| Text | `localization/english/cwp/space/cwp_space_l_english.yml` | |

**Country variables** (unset reads 0): `cwp_spc_her_l` (Launch Heritage), `cwp_spc_rung_l` (rung held), `cwp_spc_talent_start`, `cwp_spc_stage_lN`, `cwp_spc_bar`, `cwp_spc_lapse_months`.

## Engine facts found while testing (1.15.3)

- **A JE with `is_shown_when_inactive` cannot be opened by script.** The engine keeps a waiting copy of it, and `add_journal_entry` then logs "already has a journal entry". Hence two entries: the hint has `is_shown_when_inactive`, the program entry has none.
- **A native JE bar counts from its value at activation**, so Heritage held before the entry opened showed as 0%. The bar is a `scripted_progress_bar`, set with `set_bar_progress` through `je:je_cwp_spc_programme ?= { ... value = owner.var:cwp_spc_bar }`. Set from the entry's own `immediate` alone, it stayed empty on day one; set right after `add_journal_entry`, it is filled.
- **Autocomplete scripted buttons tick only once time runs.** A rung held at start is ticked directly by `cwp_spc_reach_stage` in the start effect.
- **The hidden outcome trigger is drawn in the inactive entry's tooltip.** A bare `var:` comparison there logged thousands of lines for countries without the variable; it reads a guarded script value inside a `custom_tooltip`.
- **The engine's AI changes the Tempo method by itself** (the USSR and an AI-run UK dropped to Caretaker within months). To handle in the AI step.

## Still to come in this slice

5. Monthly tick: ground tests, project work, hidden flaws, stand-down.
6. Authorise, press and ease buttons, with their costs (`cwp_cost_s` / `cwp_cost_m`).
7. Yearly tick: routine flights, decay, failure review; the USSR's Talent bonus falling by 1 a year.
8. Mission events and rolls (forecast band, two rolls, four outcomes).
9. Firsts and prestige: the satellite First, graded shares for followers, fade.
10. AI: founding (choosing a state, not the capital), Tempo and schedule by script.
11. Missile hook, empty hook on_actions for later slices, independent review.

All numbers are to be tuned. Thresholds to start a vehicle: L1 6, L2 70, L3 125 Launch Heritage. Tech gates: L1 `rocketry`, L2 `solid_state_electronics`, L3 `transistors`.
