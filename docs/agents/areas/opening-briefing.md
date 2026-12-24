# Opening briefing and help entries (`cwp_brief`)

One popup for each human player, early in the second month: the ruler, the country, and the three highest-priority pressures with the screen or journal entry to open. No gameplay effect. Plus help entries (game concepts): 11 general ones, and one file pair per feature.

Files (all `cwp_brief_*`): `common/on_actions`, `events/`, `common/scripted_triggers` (one per pressure, thresholds), `common/scripted_effects` (ranking), `common/customizable_localization`, `common/scripted_guis`, `gui/00_cwp_brief_button.gui`, `common/game_concepts`, `localization/english/cwp/brief`.

**When it comes.** `cwp_brief_monthly` (country monthly pulse) gives it once to every country a person plays, two days after the first pulse; `cwp_brief_seen` marks the country. So it also reaches a player who joins a running campaign or switches country. By the first pulse the journal entries it names are open.

**Opening it again.** `cwp_brief_open_sgui`, called by the type `cwp_ui_slot_brief` (an empty slot of the shared screen parts that this file fills). Not a decision: a decision that can always be taken keeps the "Available Decisions" alert on.

**How it picks.** `immediate` runs `cwp_brief_pick`: variables `cwp_brief_p1..p3` hold flags, printed by `cwp_brief_pressure_1..3`, removed in `after`. Priority: occupied, war or revolt, divided, colony or subject, camp leader, empire, devastated (a state at 0.2+), infamy (notorious or worse), debt (default or 0.5+), unrecognised, monarchy question, communist movement (10%+), low legitimacy (under 25), discontented army, bloc member, one-party state, illiterate peasants (literacy under 20%, peasants over 50%), living standard below expected. A line names a journal entry only if it can apply (monarchy lines test the entry's candidate trigger).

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

1. New game as USA, RUS, AOZ, HND, ROC, POL, JAP, SWI: the popup appears in the first days of the second month; compare with the table. Screenshot the longest text (window fit).
2. Hover every concept link; check for nested tooltips and missing loc.
3. `event cwp_brief.1` in the console shows it again. Save, load: it must not reappear.
4. error.log: flag comparisons, `cwp_brief_*`, `concept_cwp_*`.

5. Join or switch to another country years later (console `tag`): the popup comes within a month.

## Help entries for features (`cwp_help_*`)

One pair of files per feature that can be landed or dropped alone: `common/game_concepts/cwp_help_<feature>.txt` and `localization/english/cwp/help/cwp_help_<feature>_l_english.yml`. They show in the game's encyclopedia and wherever a text links them. **Leave a pair out together with its feature**, or the encyclopedia explains something that is not there.

- An entry is one to three sentences, at most 45 words: what the thing is, then the rule a player cannot see where they meet it. Facts come from the script, not from docs.
- An entry links only to the game's own concepts, to entries in its own file, and to the entries of the briefing. Never to another feature's file.
- No entry for something its journal entry or tooltip already explains.
- Links from the feature's own text are rows in [`../help-links.tsv`](../help-links.tsv): key, phrase, concept. `.claude/tools/help_links.py --write` applies the rows whose text and concept are both in the tree. Run it after merging a feature.
- When a feature changes a rule, change its entry in the same commit.

Known gaps: a country divided without a war between its halves (two Germanies, two Koreas) gets no "divided" line. The button works once a window defines the empty slot `cwp_ui_slot_brief`; until then use `event cwp_brief.1`.

## Icons for decrees and features

[`../feature-icons.tsv`](../feature-icons.tsv) gives decrees, new journal entries, laws, treaty articles and alerts a picture of their own (embossed game-icons.net glyphs, CC BY 3.0). After merging a feature run `.claude/tools/point_icons.py --write`: it sets the icon lines of the keys that are in the tree and whose picture exists. `--draw` makes pictures and needs `tools/icon_art/`, which comes with the icon branch; if `credits.txt` or `icon_sources.csv` conflict with it, keep the rows of both in the csv and run `tools/icon_art/sources.py`.
