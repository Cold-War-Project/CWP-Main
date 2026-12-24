# Our own screens (`cwp_ui_`, `cwp_cwb_`)

The parts that all windows of the mod share, the places in the main interface that open them, and the window "Cold War". The shared parts, the sidebar places and the nuclear button have run in the game; the Cold War window has not.

## Files

| File | What |
|---|---|
| `gui/00_cwp_ui_parts.gui` | Shared pieces: window, side panel, tab, lamp, meter, ring, number, requirement, flags, face, buttons, card, sidebar place |
| `gui/00_cwp_sidebar.gui` | The game's sidebar with three more places: organizations, intelligence, space |
| `gui/cwp_ui_root.gui` | One window at a time; places outside the sidebar (clock below the date, nuclear button left of the map lenses) |
| `gui/zz_cwp_ui_defaults.gui` | What stands in a place while its window is not in the build: nothing |
| `gui/scripted_widgets/cwp_ui_widgets.txt` | Creates the widgets above and the Cold War window at startup |
| `gui/cwp_ui_world_types.gui`, `gui/cwp_ui_world_camps.gui` | World map for windows, generated: `tools/world_board/README.md` |
| `gui/cwp_coldwar_board.gui` | The window "Cold War" and the clock that opens it |
| `gfx/interface/cwp_ui/` | Our pictures, made by `tools/ui_art` and `tools/world_board` |
| `tools/gui_preview/` | Draws a `.gui` window as a picture without the game |

## Rules

1. **Words last.** Picture, colour, position and size first; a word only where nothing else works. `python3 tools/gui_preview/words.py <file>` lists the words on a screen. Sentences belong into tooltips.
2. **Both looks.** Frames, buttons and bars come from vanilla templates or `cwp_ui_` pieces, so that a skin changes them. Never name a `gfx/skins` path in a `.gui` file.
3. **What waits for the player blinks amber** (`lamp_call`). Nothing else blinks amber.
4. **A closed window asks one question.** `board_visible` is a comparison of `cwp_window`, nothing more; the game looks at nothing below a hidden widget. An open window reads stored variables, no triggers or script values that loop.
5. **Data for a window is worked out when it opens and once a month while it is used**, and is cleared a year after the last use. Pattern: `cwp_cwb_effects.txt` and `cwp_cwb_on_actions.txt`.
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
- Round bars are `animated_progresspie` with `framesize = { 164 164 } frame = 2` and one texture of two frames, empty and full. `invertprogress = yes` lets a straight bar grow from the right.
- A flag of any size: `texture = "[Country.GetFlag.GetMediumFlagTexture]"`, `frame = "[Country.GetFlag.GetMediumFlagFrame]"`, `framesize = "[GetMediumFlagFrameSize]"`, `using = flag_overlay`.

## The window "Cold War"

Opened by the clock below the date. From left to right it is one picture: the Western camp in blue, the Eastern camp in red, the world between them.

| Part | Shows | Source |
|---|---|---|
| Bar in the title | The balance of forces; the arrow heads light up when a camp has gained lately | `cwp_cw_correlation`, `cwp_cw_momentum` |
| Flags left and right | The governments of each camp, largest economy on top, bright for members of the leader's bloc | lists `cwp_cwb_west`, `cwp_cwb_east` |
| Map | Land by the owner's camp: brightest in the leader's bloc, darkest for subjects, a little darker for uncommitted countries on its side in their region, amber where both leaders have 15 influence or more, a white flash where a state is occupied and during a crisis | `cwp_wb_west`, `_east`, `_contested` on each country |
| Map | Land by the owner's camp: brightest in the leader's bloc, darkest for subjects, amber where both leaders have relations of 20 or better, a white flash where a state is occupied | `cwp_wb_west`, `_east`, `_contested` on each country (only these and `cwp_wb_alert` belong to the map: the other `cwp_wb_` names are the World Bank's) |
| Faces | The rulers of the two leading countries; an empty chair when a camp has no leader | `cwp_cw_west_leader`, `_east_leader` |
| Rows | Our own country and four countries outside both camps, with the pull of each side. For the leader of a camp all five are such countries | `cwp_cwb_rows` on the player, `cwp_cwb_w`, `cwp_cwb_e` |
| Pictures at the bottom | Open journal entries about the Cold War, decolonization and world crises; those with a possible action first, with name and lamp | the game's own list, by group |

With the regional struggles (`cwp_th_*`) in the build it also has: dials for seven parts of the world, the policies of both superpowers (ours can be changed there), the doomsday clock for world tension, credibility under the faces, and a crisis in the tall row with its stakes. A small link patch then feeds the arms of the rows and the map with the influence of the two superpowers in each country (`cwp_th_w`, `cwp_th_e`) instead of their relations with it, and lets the land of a country in a crisis flash. Without them these parts are not drawn, and the button below the date shows a globe instead of the clock.

**Levers.** Which countries stand in the rows: `cwp_cwb_race` in `cwp_cwb_values.txt`. How bright land is lit, and when it counts as courted by both: `cwp_cwb_light_country`. Which entries count as files: the groups in the block "Open journal entries" of the `.gui` file (twice).

**Running cost.** One pass over all countries when a player opens the window and once a month for a year after that (about 6,000 statements a month by `running_cost.py`); nothing otherwise. The open window asks about 3,000 questions a second, most of them for the map, which refreshes once a second.

**Take it out.** Remove `gui/cwp_coldwar_board.gui`, its line in `cwp_ui_widgets.txt`, `common/*/cwp_cwb_*.txt` and `cwp_cwb_l_english.yml`. The place below the date is then empty. The shared parts and the map stay for the other windows.
