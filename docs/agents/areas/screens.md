# Our own screens (`cwp_ui_`, `cwp_cwb_`, `cwp_bal_`)

The parts that all windows of the mod share, the places in the main interface that open them, the windows "Cold War" and "The Military Balance", and the crisis room, a window for events. The shared parts, the sidebar places and the nuclear button have run in the game; the windows and the crisis room have not.

## Files

| File | What |
|---|---|
| `gui/00_cwp_ui_parts.gui` | Shared pieces: window, side panel, tab, lamp, meter, ring, number, requirement, flags, face, buttons, card, sidebar place |
| `gui/00_cwp_sidebar.gui` | The game's sidebar with three more places: organizations, intelligence, space |
| `gui/cwp_ui_root.gui` | One window at a time; places outside the sidebar (clock below the date, nuclear button left of the map lenses, scales on the game's military panel) |
| `gui/zz_cwp_ui_defaults.gui` | What stands in a place while its window is not in the build: nothing |
| `gui/scripted_widgets/cwp_ui_widgets.txt` | Creates the widgets above and both windows at startup |
| `gui/cwp_ui_world_types.gui`, `_camps.gui`, `_sites.gui` | World map for windows, its land lit by owner, and one place for marks on every state; generated: `tools/world_board/README.md` |
| `gui/cwp_coldwar_board.gui` | The window "Cold War" and the clock that opens it |
| `gui/cwp_balance_board.gui` | The window "The Military Balance" and the buttons that open it |
| `gui/cwp_crisis_room.gui` | The crisis room: the event window for a crisis between the superpowers |
| `gui/eventwindow.gui` | The game's file with two lines more, which create the crisis room |
| `common/scripted_effects/cwp_ui_effects.txt` | `cwp_ui_drop` and its like: clean-up of what script stored for a window |
| `gfx/interface/cwp_ui/` | Our pictures, made by `tools/ui_art` and `tools/world_board` |
| `tools/gui_preview/` | Draws a `.gui` window as a picture without the game |

## Rules

1. **Words last.** Picture, colour, position and size first; a word only where nothing else works. `python3 tools/gui_preview/words.py <file>` lists the words on a screen. Sentences belong into tooltips.
2. **Both looks.** Frames, buttons and bars come from vanilla templates or `cwp_ui_` pieces, so that a skin changes them. Never name a `gfx/skins` path in a `.gui` file.
3. **One meaning per lamp.** Amber: you can do something now (`lamp_call` blinks). Red: this hurts or threatens. Trouble at a place on the map is the triangle `marks/alert.dds`, a rival the crossed swords `marks/rival.dds`.
4. **A closed window asks one question.** `board_visible` is a comparison of `cwp_window`, nothing more; the game looks at nothing below a hidden widget. An open window reads stored variables, no triggers or script values that loop.
5. **Data for a window is worked out when it opens and once a month while it is used**, and is cleared a year after the last use. Pattern: `cwp_cwb_effects.txt` and `cwp_cwb_on_actions.txt`. Clear with `cwp_ui_drop`: it asks before it removes, and the game counts that as reading. Without it the error log names every variable that only the interface reads ("set but is never used").
6. **Guard what another feature stores.** A widget with `visible = "[GetGlobalVariable('x').IsSet]"` around everything that reads `x`, and the `datacontext` one level below it. A scripted gui that is not in the build must never be asked.

## A new window

1. `cwp_ui_board` (wide, beside the sidebar) or `cwp_ui_panel` (as wide as the game's own panels). Fill the blocks: `board_visible` with `[GetVariableSystem.HasValue('cwp_window', 'x')]`, `board_title`, `board_icon`, `board_content`, and `board_opened` with an `on_finish = "[GetScriptedGui('x').Execute(...)]"` if script has to prepare something.
2. Add `gui/<file>.gui = <name of the widget>` to a file in `gui/scripted_widgets/`.
3. A place that opens it: define `cwp_ui_slot_<x>` from `cwp_ui_slot` in the window's own file. The first loaded definition of a type wins, so it replaces the empty one in `zz_cwp_ui_defaults.gui`, and without the file the place is empty.
4. Draw it: `tools/gui_preview/README.md`. Free room at 1920 x 1080: x 56 to 1508, y 90 to 995 (right of it stand the construction box and the outliner).

## Engine facts (checked in the game or in the vanilla files)

- The first loaded definition of a GUI type or template wins, in order of file names (seen in game).
- `blockoverride` reaches blocks of nested types by name, also through several levels.
- A panel of the game's own and a window of ours stand in the same room: `cwp_ui_rules` closes one when the other opens.
- The country's right-click menu (`RightClickMenuManager.ShowForCountry`) opens over our window and leaves it open. The game's flags open the country panel instead, which closes ours. So a click on a flag in our windows opens the menu.
- Layers (`layers.gui`): `layer_ingame_menu` lies UNDER the game's interface, so its "Paused" sign, construction box and messages cover a window there (seen in game). `cwp_ui_board` therefore uses `layer_ingame_menu_save`, which vanilla does not use: above the interface, below map lenses, events, menus and tooltips. It hides itself while the pause menu is open, because that one belongs to the interface.
- Right of the game's top bar stand its "Current Situation" button and up to ten alerts and proposals (x 720 to 1420, y 0 to 66). Free places for a button of ours: below the date (x 1346 to 1478, y 78 to 152), left of the map lenses (x 616 to 740, y 1000 to 1080). A panel of the game's own reaches to x 615.
- `GetPlayerJournalEntry` is only known to find entries that belong to a country. For entries without one (our world-wide ones), take `AccessPlayer.AccessActiveNonPlayerObjectiveJournalEntries` and compare `JournalEntry.GetType.GetKey`.
- `GetStateRegion('STATE_X')` works anywhere in a `.gui` file; `.GetLargestStateOwner` is a country, `.GetLargestStateInRegion` a state.
- `DataModelRepeatedItem(n)` is a list of n empty items: with it a widget draws a number as a row of pictures (`cwp_balance_board.gui`). `n` is an int32: `FixedPointToInt(...)`.
- Round bars are `animated_progresspie` with `framesize = { 164 164 } frame = 2` and one texture of two frames, empty and full. `invertprogress = yes` lets a straight bar grow from the right.
- A flag of any size: `texture = "[Country.GetFlag.GetMediumFlagTexture]"`, `frame = "[Country.GetFlag.GetMediumFlagFrame]"`, `framesize = "[GetMediumFlagFrameSize]"`, `using = flag_overlay`.
- Event windows, from the vanilla files and the Community Mod Framework: an event takes the window `gui_window = <name>` from `gui/eventwindow.gui` alone, so that file needs a line `<name> = {}`; its type may stand in any file. The picture (`event_content`) is as large as the window, and the event's text covers it from x 562 or 582 on. Options give a window only their text, so a sign beside an option can only be a text icon in its text. `character_portrait_front_vs_left` and `_right` are the two generals of the battle panel: face to face, without a frame.
- Taken from vanilla files, not yet seen in one of our windows: stripes over a colored shape are a `modify_texture` with `spriteType = Corneredtiled` and `blend_mode = alphamultiply` (`power_bloc_panel.gui`); an icon inside `marker = {}` of a progress bar sits at the end of its filled part (`shared/progressbars.gui`); `FancyTooltip_Character` needs a `datacontext` that is a character, not a country; a state with `duration = 0` before the first real one keeps a widget dark until its turn (`cwp_ui_world_colors_on`).

## The window "Cold War"

Opened by the clock below the date. From left to right it is one picture: the Western camp in blue, the Eastern camp in red, the world between them.

| Part | Shows | Source |
|---|---|---|
| Bar in the title | The balance of forces; the bright stretch and the arrow in it show what one side has gained since the player last looked (a new look counts after half a year). A click opens the entry "The Correlation of Forces" | `cwp_cw_correlation`, `cwp_cwb_was` on the player |
| Flags left and right | The governments of each camp, largest economy on top, bright for members of the leader's bloc | lists `cwp_cwb_west`, `cwp_cwb_east` |
| Map | Land by the owner's camp: brightest in the leader's bloc, darkest for subjects, a little darker for uncommitted countries on its side in their region, amber where both leaders have 15 influence or more, a white flash where a state is occupied and during a crisis | `cwp_wb_west`, `_east`, `_contested` on each country |
| Map | Land by the owner's camp: brightest in the leader's bloc, darkest for subjects, amber where both leaders have relations of 20 or better, a white flash where a state is occupied | `cwp_wb_west`, `_east`, `_contested` on each country (only these and `cwp_wb_alert` belong to the map: the other `cwp_wb_` names are the World Bank's) |
| Map | Land by the owner's camp: brightest in the leader's bloc, darkest for subjects, amber stripes where both leaders have relations of 10 or better (stripes, because with red-green color blindness amber looks like the East's red), a white flash where a state is occupied | `cwp_wb_west`, `_east`, `_contested` on each country (only these and `cwp_wb_alert` belong to the map: the other `cwp_wb_` names are the World Bank's) |
| Faces | The rulers of the two leading countries; an empty chair when a camp has no leader | `cwp_cw_west_leader`, `_east_leader` |
| Field between the faces | Our own country and five countries outside both camps, from West to East; six such countries for the leader of a camp. One lamp for every point by which one leader has better relations there than the other, from the middle to the flag | `cwp_cwb_rows` on the player, `cwp_cwb_lead` on each of them |
| Pictures at the bottom | Open journal entries about the Cold War, decolonization and world crises; those with a possible action first. Their lamp blinks until the entry has been opened once from this window in this session. Entries that open from the map or from the title bar are left out | the game's own list, by group |

With the regional struggles (`cwp_th_*`) in the build it also has: dials for seven parts of the world with a line to the place, the policies of both superpowers (ours is a key while it can be changed), the doomsday clock for world tension, lines in the field where a country joins a side, with a lamp for each of the three months beyond it, and a crisis: a strip over the field with the challenger's arrows, the country, five lamps for the stakes and speech bubbles beside the side that answers next (with a lamp when that is us), under the faces their credibility and in red what backing down now would cost, a sign at the country's capital, and from step 4 on the bombers of both sides over the pole. A small link patch then feeds the field and the map with the influence of the two superpowers in each country (`cwp_th_w`, `cwp_th_e`) instead of their relations with it, lets the land of a country in a crisis flash, and tells which side answers next. Without them these parts are not drawn, and the button below the date shows a globe instead of the clock.

**Levers.** Which countries stand in the field: `cwp_cwb_race` in `cwp_cwb_values.txt`. How bright land is lit, and when it counts as courted by both: `cwp_cwb_light_country`. Which entries stand at the bottom: the groups in the block "Open journal entries" of the `.gui` file (twice).

**Running cost.** One pass over all countries when a player opens the window and once a month for a year after that (about 6,200 statements a month by `running_cost.py`); nothing otherwise. The open window asks about 3,000 questions a second, most of them for the map, which refreshes once a second; a crisis adds about 1,400 for the sign at the capital. Opening the window again on the same day costs nothing.

**Take it out.** First the crisis room (below), which is made from its pieces. Then remove `gui/cwp_coldwar_board.gui`, its line in `cwp_ui_widgets.txt`, `common/*/cwp_cwb_*.txt` and `cwp_cwb_l_english.yml`. The place below the date is then empty. The shared parts and the map stay for the other windows.

## The window "The Military Balance"

Who is stronger, in what, and where. Opened by the scales on the head of the game's military panel and in the title bar of the window "Cold War"; the globe in its own title bar leads back. It exists while the Cold War lasts (`cwp_cw_active`).

| Part | Shows | Source |
|---|---|---|
| Title bar | Army and navy power projection of both camps as one bar, and what each camp spends on them a week | `cwp_bal_power_share`, `cwp_bal_money_w`, `_e` |
| Two armies | A row of figures per kind of weapon, West left, East right. One figure stands for a round number, the same on both sides, so that the larger side fills at least half of its row. What one side has less stands there as empty outlines. The bright figures are our own. The number of the weaker side is dim | `cwp_bal_<kind>_u` (one figure), `_nw`, `_ne` (figures), `_mw`, `_me` (missing); `_own_w`, `_own_e` on the player |
| Looks | The figures follow the technology of the camp's leader: propeller aircraft, jets, flying wings; three generations of tanks; ships with guns, then missiles | `cwp_bal_look_<kind>_w`, `_e`: the frame of the picture |
| Map | Land by camp, the brighter the stronger its army and navy; countries in neither camp in white. The flags of both leaders where a war is fought. The radiation sign on the capital of a country with nuclear weapons | `cwp_bal_land_w`, `_e`, `_n` on each country, `cwp_bal_war` and `cwp_bal_bomb` on a state region |
| List | Wars (war support left on each side), our own strength, our rivals with crossed swords (red: more than 1.5 times as strong), then the strongest countries | lists `cwp_bal_wars`, `cwp_bal_rivals`, `cwp_bal_powers` on the player |

Kinds: `men` (infantry, artillery, marines), `tanks` (armored and mechanized), `air` (aircraft in the army), `ships` (carriers, large warships, escorts), `subs`. **Tanks and aircraft are estimates:** script can only ask whether a kind of unit makes up more than a given share of an army (`country_army_unit_type_fraction`), so `cwp_bal_measure` takes the middle of the step. All texts say "about". Armies below 10 battalions count as men.

With other content in the build the same window shows more, without a patch, because it only reads: who holds the air over our fronts, air bases of all countries and bases abroad on the map (a warning sign: protests or a date to leave), and below our own strength whose license we build under and the flag of a supplier that has stopped deliveries (`cwp_air_*`, `cwp_basing_*`, `cwp_license_by_*`, `cwp_arms_*`). The top row, warheads, and the signs on the capitals need a small link patch, because script has to add up the arsenals. It takes what others believe (`cwp_nw_estimate`), because the nuclear weapons keep the exact numbers of others secret; without it neither is drawn.

**Levers.** Steps of what one figure stands for: `cwp_bal_round_number`. What counts as a warship or as tanks: `cwp_bal_ships_now`, `cwp_bal_count_country`. Brightness: `cwp_bal_land_light`. Pictures: `tools/ui_art/figures.py`.

**Running cost.** Like the window "Cold War": one pass over all countries when a player opens it and once a month for a year after that (about 7,700 statements a month by `running_cost.py`); nothing otherwise. The map's marks ask four questions for each of the 677 states once a second while the window is open.

**Take it out.** Remove `gui/cwp_balance_board.gui`, its line in `cwp_ui_widgets.txt`, `common/*/cwp_bal_*.txt`, `cwp_bal_l_english.yml` and `gfx/interface/cwp_ui/figures/`. Both buttons then disappear by themselves.

## The crisis room

The window in which a crisis between the superpowers asks for an answer: both leaders face to face under a ring of light, the big map behind them, a red telephone between them. It is the game's own event window with another picture; title, text and options are the event's.

| An event asks for it with | Shows |
|---|---|
| `gui_window = event_window_cwp_crisis` | A crisis that runs: the country with the challenger's arrows, five lamps for the stakes. From step 4 on the light turns red and the bombers of both sides are on the map |
| `gui_window = event_window_cwp_crisis_question` | A country that has just changed sides (`cwp_th_question` on the player), before anybody has demanded anything |

Both show the camps on the map with a sign at the country's capital, and in the strip below the flag of each leader, the sign of a country with nuclear weapons, and its credibility; in a crisis also in red what backing down now would cost. The window shows the crisis that runs, not the one an event was about when it came, so its events need `cancellation_trigger = { NOT = { global_var:cwp_th_crisis ?= scope:cwp_th_country } }`. The events come from the regional struggles (`cwp_th_events.txt`), whose branch knows neither the window nor the trigger: a link patch and a fix add them. For another crisis make a third window from `cwp_crisis_room`: it has the blocks `room_alarm`, `room_marks`, `room_country` and `room_stakes`, and `gui/eventwindow.gui` needs its name.

**Needs** the window "Cold War": the map's camps, the lamps and the credibility bars are its pieces, and `cwp_cwb_open_map_sgui` works out who stands where when the crisis room opens.

**Levers.** When the alarm begins: `room_alarm`, and the bombers in `cwp_cwb_crisis_marks`. The pictures: `tools/ui_art/room.py`.

**Running cost.** Nothing until such an event opens. Then the game builds about 4,900 widgets, nearly all of them for the map (an event with two characters has about 90), so a launch must show whether opening it stutters; the sign at the capital is 1,350 of them and the first thing to drop. The map refreshes once a second as in the window "Cold War". One pass over all countries when it opens, unless there was one on the same day, and one in each of the three months after it (`cwp_cwb_open_map`).

**Take it out.** Remove `gui/cwp_crisis_room.gui`, `gui/eventwindow.gui`, `gfx/interface/cwp_ui/crisis/`, `cwp_cwb_open_map` with its scripted gui, `cwp_cwb_bomb_tt`, and the lines `gui_window = event_window_cwp_crisis...` in the events. They then open in the game's normal window.
