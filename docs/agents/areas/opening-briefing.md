# Opening briefing and help entries (`cwp_brief`)

One popup for each human player, five days after the start: the ruler, the country, and the three highest-priority pressures with the screen or journal entry to open. No gameplay effect. Plus 11 game concepts (help entries).

Files (all `cwp_brief_*`): `common/on_actions`, `events/`, `common/scripted_triggers` (one per pressure, thresholds), `common/scripted_effects` (ranking), `common/customizable_localization`, `common/game_concepts`, `localization/english/cwp/brief`.

**Hook.** `on_game_started_after_lobby`, chained. The vanilla on_actions file documents it as once per campaign, after the lobby, when players are known; loading a save does not repeat it. A player who joins or switches later gets none.

**How it picks.** `immediate` runs `cwp_brief_pick`: variables `cwp_brief_p1..p3` hold flags, printed by `cwp_brief_pressure_1..3`, removed in `after`. Priority: occupied, war or revolt, divided, colony or subject, camp leader, empire, devastated (a state at 0.2+), debt (default or 0.5+), unrecognised, monarchy question, communist movement (10%+), discontented army, bloc member, one-party state, illiterate peasants (literacy under 20%, peasants over 50%), living standard below expected. A line names a journal entry only if it can apply (monarchy lines test the entry's candidate trigger, since the entry may not be active on day 5); contextless entries (Cold War, Winds of Change, Chinese Civil War) open on the first monthly pulse, so the text says "from the first month".

## What start countries should see

Read from 1946 history, not run. Entries marked (run) depend on values the game computes.

| Country | First | Second | Third |
|---|---|---|---|
| USA | Western camp leader | empire (Philippines; colonial line) | (run): debt, communists, army, party, living, else fallback |
| RUS | Eastern camp leader | empire (Mongolia) | devastated |
| AOZ (German zone) | occupied (German Question) | divided | devastated |
| HND (India) | colony | (run): peasants if literacy under 20% | (run): living, communists, army |
| SWI (neutral minor) | (run): likely living standard or fallback | fallback | empty |
| ROC | civil war | divided | (run): debt, communists, army, peasants, living (its damage, 0.18, is under the 0.2 line) |
| PRC | civil war | divided | one-party state, unless a (run) item outranks it |
| POL | occupied (Ending the Occupation) | devastated | bloc member (Eastern), unless a (run) item outranks it |
| JAP | occupied | devastated | monarchy (Postwar Constitution), unless debt (run) outranks it |

## Help entries and the file checked for each

| Concept | Checked in |
|---|---|
| camps, western_camp, eastern_camp, non_alignment | `scripted_effects/cwp_cold_war_effects.txt`, `scripted_triggers/cwp_cold_war_triggers.txt`, `diplomatic_actions/cwp_cold_war_actions.txt` |
| recognition | `scripted_triggers/cwp_recognition_triggers.txt` |
| coup_plot | `journal_entries/cwp_coup.txt`, `areas/coups.md` |
| national_currents | `areas/pan-national.md` |
| self_government | `areas/decolonization.md` |
| communist_appeal | `political_movements/cwp_cold_war_movements.txt` |
| red_scare | `areas/red-scare.md`, `scripted_triggers/cwp_red_scare_triggers.txt` |
| occupation_exit | `scripted_triggers/cwp_postwar_settlement_triggers.txt` |

`common/game_concepts` is not in `replace_paths`, so vanilla's concepts still load.

## Launch check

1. New game as USA, RUS, AOZ, HND, ROC, POL, JAP, SWI: the popup appears around 6 January; compare with the table. Screenshot the longest text (window fit).
2. Hover every concept link; check for nested tooltips and missing loc.
3. `event cwp_brief.1` in the console shows it again. Save, load: it must not reappear.
4. error.log: flag comparisons, `cwp_brief_*`, `concept_cwp_*`.

Not built: a "show again" button, a briefing for players who join late, help entries for other systems.
