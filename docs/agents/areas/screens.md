# Our own screens (`cwp_ui_`, `cwp_cwb_`, `cwp_bal_`, `cwp_pole_`, `cwp_sat_`, `cwp_nq_`)

The parts that all windows of the mod share, the places in the main interface that open them, the windows themselves, each with a section below, and the crisis room, a window for events. All of them have been opened in the game (three looks, 25 Dec 2026), also at an interface scale of 120% and with an autosave while one was open. What has not been seen there since says so in its section.

## Files

| File | What |
|---|---|
| `gui/00_cwp_ui_parts.gui` | Shared pieces: window, side panel, tab, lamp, meter, ring, number, requirement, flags, face, buttons, card, sidebar place |
| `gui/00_cwp_ui_drawer.gui` | The drawer: the frame of a wide window under a second name, for the intelligence window and Mission Control, which each create a panel of their own |
| `gui/00_cwp_ui_help.gui`, `gui/cwp_spy_help.gui`, `gui/cwp_sp_help.gui`, `gui/cwp_nw_help.gui` | The help screen of a wide window: its pieces, and the pages of the intelligence window, Mission Control and the nuclear window. Texts: `localization/english/cwp/help/cwp_help_windows_l_english.yml` |
| `gui/cwp_ui_sidebar_names.gui` | The names of the sidebar's buttons above our wide windows |
| `gui/00_cwp_sidebar.gui` | The game's sidebar with three more places: organizations, intelligence, space |
| `gui/cwp_ui_root.gui` | One window at a time; places outside the sidebar (clock below the date, the nuclear button beside it, keys on the heads of the game's own panels) |
| `gui/zz_cwp_ui_defaults.gui` | What stands in a place while its window is not in the build: nothing |
| `gui/scripted_widgets/cwp_ui_widgets.txt` | Creates the widgets above and our windows at startup |
| `gui/cwp_ui_board_back.gui`, `gui/scripted_widgets/cwp_ui_board_back_widgets.txt` | The panels behind the wide windows, one for each width |
| `gui/cwp_ui_world_types.gui`, `_camps.gui`, `_sites.gui` | World map for windows, its land lit by owner, and one place for marks on every state; generated: `tools/world_board/README.md` |
| `gui/cwp_coldwar_board.gui` | The window "Cold War" and the clock that opens it |
| `gui/cwp_balance_board.gui` | The window "The Military Balance" and the buttons that open it |
| `gui/00_cwp_ui_poles.gui` | What the two windows with flagpoles share: flags carried by upright bars, wells for causes, keys, the switch for more or less autonomy |
| `gui/cwp_flagpoles_board.gui` | The window "The Winds of Change" and the button that opens it |
| `gui/cwp_bloc_board.gui` | The window "Eastern Bloc" and the button that opens it |
| `gui/cwp_nations_board.gui` | The window "The National Question" and the button that opens it |
| `gui/cwp_crisis_room.gui` | The crisis room: the event window for a crisis between the superpowers |
| `gui/eventwindow.gui` | The game's file with two lines more, which create the crisis room |
| `common/scripted_effects/cwp_ui_effects.txt` | `cwp_ui_drop` and its like: clean-up of what script stored for a window |
| `gfx/interface/cwp_ui/` | Our pictures, made by `tools/ui_art` and `tools/world_board` |
| `gfx/skins/cwp_war_room/cwp_ui/` | Second versions of thirteen of them for the war room look: eleven painted on the skin's branch, `head` and `globe` by `tools/ui_art/head.py`. They stand here because a skin's picture whose original is not in the build writes a line into the error log (seen in the first launch of the skin); without the skin the folder does nothing |
| `tools/gui_preview/` | Draws a `.gui` window as a picture without the game. `check_functions.py` there finds functions in windows and texts that the game does not have |

## Rules

1. **Words last.** Picture, colour, position and size first; a word only where nothing else works. `python3 tools/gui_preview/words.py <file>` lists the words on a screen. Sentences belong into tooltips.
2. **Both looks.** Frames, buttons and bars come from vanilla templates or `cwp_ui_` pieces, so that a skin changes them. Never name a `gfx/skins` path in a `.gui` file.
3. **One meaning per lamp.** Amber: you can do something now (`lamp_call` blinks). Red: this hurts or threatens. Trouble at a place on the map is the triangle `marks/alert.dds`, a rival the crossed swords `marks/rival.dds`.
4. **A closed window asks one question.** `board_visible` is a comparison of `cwp_window`, nothing more; the game looks at nothing below a hidden widget. An open window reads stored variables, no triggers or script values that loop.
5. **Data for a window is worked out when it opens and once a month while it is used**, and is cleared a year after the last use. Pattern: `cwp_cwb_effects.txt` and `cwp_cwb_on_actions.txt`. Clear with `cwp_ui_drop`: it asks before it removes, and the game counts that as reading. Without it the error log names every variable that only the interface reads ("set but is never used"). A variable that is not cleared this way goes into the register: `python3 .claude/tools/check_variables.py --fix`.
6. **Chosen among several.** Where one key of a row is chosen, it has the frame `cwp_ui_chosen` and the others have an `alpha` of 0.4 to 0.6. The skin's own chosen frame has a lit edge on all sides (`tools/war_room_skin/look/chosen.py`); its turning glow fades without a rim, because it lies behind flags and icons of many sizes (`look/glows.py`).
7. **Dead keys say why.** A key that can do nothing now is dead and its tooltip says what is missing; a large one gets the lock (`cwp_espionage/locked.dds`).
8. **Older saves.** What a window reads from stored values is filled on opening if it is missing, or a save from before the feature shows it empty.
9. **Emblems of organizations** are flat bone (218, 214, 200), 128 px, with mipmaps, the Warsaw Pact's too. A list that a journal entry on the page already shows is not drawn a second time. The lamps of the world map vary by 0.04 around one mean (`lamp_light` in `tools/world_board/build.py`); more shows as blotches on large countries.
10. **Guard what another feature stores.** A widget with `visible = "[GetGlobalVariable('x').IsSet]"` around everything that reads `x`, and the `datacontext` one level below it. A scripted gui that is not in the build must never be asked.

## A new window

1. `cwp_ui_board` (wide, beside the sidebar) or `cwp_ui_panel` (as wide as the game's own panels). Fill the blocks: `board_visible` with `[GetVariableSystem.HasValue('cwp_window', 'x')]`, `board_title`, `board_icon`, `board_content`, and `board_opened` with an `on_finish = "[GetScriptedGui('x').Execute(...)]"` if script has to prepare something.
   Every wide window comes out of the side of the screen (next section). The intelligence window and Mission Control do it through `cwp_ui_drawer` and `cwp_ui_drawer_back`, the same frame with one name, `drawer_visible`, for the condition of both widgets. So each of the two creates a back of its own instead of using one of `gui/cwp_ui_board_back.gui`; Mission Control needs that, because plain dark sky goes on behind the sidebar (`back_behind`), hidden while the help page is open. A new window takes `cwp_ui_board`.
2. Add `gui/<file>.gui = <name of the widget>` to a file in `gui/scripted_widgets/`; for a drawer one line for each of its two widgets, the back first.
3. A place that opens it: define `cwp_ui_slot_<x>` from `cwp_ui_slot` in the window's own file. The first loaded definition of a type wins, so it replaces the empty one in `zz_cwp_ui_defaults.gui`, and without the file the place is empty.
4. Draw it: `tools/gui_preview/README.md`. Free room at 1920 x 1080: x 53 to 1516, y 85 to 997 (right of it stand the construction box and the outliner).

## The frame of a wide window

A wide window comes out of the side of the screen, like the game's own panels and the organizations panel: it cannot be dragged or minimized, so it must not look like it (Jack, 25 Dec 2026). It is two widgets, because the game has one layer below its interface and one above it.

- `cwp_ui_board_back` is the panel, below the interface: from behind the sidebar and the top bar down to the lower edge of the screen, with a frame and a shadow only on its free side. `gui/cwp_ui_board_back.gui` creates one for each width in use. **A new wide window adds its `cwp_window` there**, or a third panel if it is much narrower.
- `cwp_ui_board` is what stands on the panel, above the interface, whose "Paused" sign, construction box and messages would cover it otherwise: the head, 18 higher than the 48 that `board_size` counts for the title, and the content.

**The head.** Its frame is a picture of our own, `cwp_ui/head.dds`: the game's `top_header_frame` has a disc at each end for the round keys of a side panel, and at this height the discs lay squashed beside the closing cross. In the war room look the lamps hang in a straight row above the keys. The cross ends 8 before the right edge, the help key stands 8 left of it. A key that a window puts into `board_head` ends 9 before the cross at `{ 1020 2 }` in a window 1448 wide, the next one at `{ 968 2 }`; the middle of such a window lies at x 404 of `board_head`.

**Size.** `board_size` may be up to 1452 x 893. The window then ends just above the map lens bar (y 997 of 1080). It takes the clicks of whatever it covers, so it must not reach further.

**Larger interface scales, smaller screens.** At an interface scale of 120% a screen of 1920 x 1080 has room for 1600 x 900. The template `cwp_ui_fit` shrinks both widgets toward their upper left corner until lens bar and outliner are as free as before: 0.78 at 120%, 0.56 at 150%. On larger screens and at scales below 100% it lets them grow, to at most 1.28 (80% on 1920 x 1080), and never into the lens bar (the part with 1.18 in the formula). Nothing else has to be done for it. Draw a new window with `--size 1600x900`, `1280x720` and `2400x1350` (80%) too, to see whether its smallest words can still be read. Where they cannot, the window "Cold War" shows a second version of them: `visible = "[LessThan_float(ScaleToFitElementInside('(int32)1920', '(int32)1080'), '(float)0.75')]"` is true from 150% on, and there its journal entries lose their names for a larger picture and the names in the field grow.

The sidebar has three buttons more than the game's and needs 900 px of height. Below that `cwp_ui_sidebar_fit` (`gui/00_cwp_sidebar.gui`) shrinks it, and `cwp_ui_sidebar_names` uses the same template. A further button changes both numbers in it.

**Map lenses.** An open lens pushes its bar up by 200, under the window. So the panel closes an open lens when it appears, and `cwp_ui_rules` closes the window when a lens opens. The organizations panel is as narrow as the game's own and stays.

**What it covers.** The places below the date. The nuclear button (`cwp_ui_hud_nuclear`, `gui/cwp_nw_board.gui`) is away while any window but the organizations panel is open: on a small screen even a narrow window, 1240 wide, reaches it. The clock right of it (`cwp_ui_hud_coldwar`) stays beside the narrow ones; a new narrow window is added to its condition. Escape or the button in the head closes every window.

**The names of the sidebar's buttons.** The game shows them right of the sidebar while the mouse is on it. They belong to the interface, so a wide window, which lies above the interface, covers them (a player's report, 30 Dec 2026). `gui/cwp_ui_sidebar_names.gui` shows them a second time above the windows, on `layer_ingame_menu_load`. The copies listen to the same two animations as the originals (`show_sidebar_labels`, `hide_sidebar_labels`) and are transparent (`alpha`) unless a wide window is open; the mouse goes through them, so the names disappear when it leaves the icons. The shade behind them is 620 wide, so that it fades only after the longest name; a longer name needs a wider shade. **A button that is added to `gui/00_cwp_sidebar.gui`, moved or renamed needs the same change there.** Seen in the game over the wide windows (30 Dec 2026).

## The help screen of a window

A key with a question mark in the head, left of the cross, lays a page over the content; the key, or closing the window, takes it away. The intelligence window and Mission Control have one, because players could not tell how to begin and what to aim for (a player's report, 30 Dec 2026), and so has the nuclear window. The windows themselves got no new words. The first two have been seen in the game, the third not yet.

- The page has three parts: the steps in order, with a tick on what is done and a bright frame on the next one; what to aim for and when, with the pictures of the keys that lead there; and the one rule that is easy to get wrong, drawn as the bar it belongs to.
- For another window: put a `cwp_ui_help_key` into the block `board_help` and a page made from `cwp_ui_help_page` last into `board_content`, both with a new value of the interface variable `cwp_help`. `cwp_ui_board` clears that variable whenever a window opens.
- A page only reads variables and lists that the feature's script has stored already. It needs no variables of its own.
- The texts repeat rules of the feature. Whoever changes such a rule (the 60% of the stores, the marks of suspicion, what a landing needs first, the ways to complete the program) changes the text too.

## Engine facts (checked in the game or in the vanilla files)

- The first loaded definition of a GUI type or template wins, in order of file names (seen in game).
- A skin swaps only pictures that a `.gui` file names in plain text. A path that comes from a data function, script, a database or a text icon looks the same in every skin (seen in the first launch of the skin).
- `blockoverride` reaches blocks of nested types by name, also through several levels.
- A panel of the game's own and a window of ours stand in the same room: `cwp_ui_rules` closes one when the other opens.
- The country's right-click menu (`RightClickMenuManager.ShowForCountry`) opens over our window and leaves it open. The game's flags open the country panel instead, which closes ours. So a click on a flag in our windows opens the menu.
- Layers (`layers.gui`): `layer_ingame_menu` lies UNDER the game's interface, so its "Paused" sign, construction box and messages cover a window there (seen in game). `cwp_ui_board` therefore uses `layer_ingame_menu_save`, which vanilla does not use: above the interface with its map lens bar (both stand in `ingame_hud`; `layer_lens_toolbar` is not used by any vanilla window), below events, menus and tooltips. So a window over the lens bar covers it and takes its clicks, also the bar that an open lens has pushed up by 200. It hides itself while the pause menu is open, because that one belongs to the interface.
- One widget has one layer. What must lie partly under and partly over the interface is two widgets (`cwp_ui_board_back` and `cwp_ui_board`).
- Right of the game's top bar stand its "Current Situation" button and up to ten alerts and proposals (x 720 to 1420, y 0 to 66). Below the date stand our nuclear button (x 1318 to 1402, y 68 to 152), the clock (x 1402 to 1476, y 78 to 152) and, below the clock, the flag of a crisis (y 158 to 190). Free place for a button of ours: left of the map lenses (x 616 to 740, y 1000 to 1080), but a picture button there passes for a lens. A panel of the game's own reaches to x 615.
- `GetPlayerJournalEntry` is only known to find entries that belong to a country. For entries without one (our world-wide ones), take `AccessPlayer.AccessActiveNonPlayerObjectiveJournalEntries` and compare `JournalEntry.GetType.GetKey`.
- `GetStateRegion('STATE_X')` works anywhere in a `.gui` file; `.GetLargestStateOwner` is a country. `.GetLargestStateInRegion`, a state, cannot follow it directly ("requires non const promote", seen in the log): set `datacontext = "[GetStateRegion('STATE_X')]"` and ask `StateRegion.GetLargestStateInRegion`.
- A value of a kind can be written out in a function only as a number or as yes or no: `'(int32)3'`, `'(CFixedPoint)0.5'`, `'(float)1'`, `'(bool)yes'`. A color cannot: the log complained about `'(CVector4f){...}'`. Take two widgets, each with its own condition and color.
- `DataModelRepeatedItem(n)` is a list of n empty items: with it a widget draws a number as a row of pictures (`cwp_balance_board.gui`). `n` is an int32: `FixedPointToInt(...)`.
- Round bars are `animated_progresspie` with `framesize = { 164 164 } frame = 2` and one texture of two frames, empty and full. **They always go from 0 to 1, whatever `max` says**: with `max = 100` every ring with 1 or more was full (seen in the game). Divide the value. `invertprogress = yes` lets a straight bar grow from the right.
- A `progressbar` without a size that is told to grow (`layoutpolicy_horizontal = expanding` in an `hbox`) stays at about 116 x 16 and covers its neighbors (seen in the game). Give it a `size`; a list of bars goes into a `dynamicgridbox`. `tools/gui_preview` reports both faults.
- An upright bar (`direction = vertical`) fills from the bottom, and `invertprogress = yes` turns that round (`v3_plotline_marker`, the bar of a country's rank). Its `marker` hangs from the end of the filled part as a box 2 high, so what stands in the marker needs its own position.
- A scripted button may have a picture and words of its own for the interface: `icon = "<path>"` (`ScriptedButton.GetIcon`) and `tags = { x }` (`ScriptedButton.HasTag('x')`), both in the game's `scripted_buttons.md`. So a window of ours can show the buttons of a journal entry as keys with signs: they stay one thing, with the entry's own conditions, prices and tooltips.
- `datacontext` on a widget also holds for its own `visible`. To ask about the thing above, put the `datacontext` one widget further in.
- **A `datacontext` never begins with the kind of thing it yields.** `"[Country.GetOverlord]"` and `"[Country.MakeScope.Var('x').GetCountry]"` end without a country, and a flag that reads it stays gray, on the icon itself as well as on a widget around it (seen in both looks at the windows). Most likely the game works the line out again with the country it has just found, and that one has no overlord. Begin with another kind: `Scope` for an item of a list (`"[Scope.GetCountry.GetOverlord]"`), `GetPlayer`, a state. Of some 3,500 such lines in the game's files and nine other mods none begins with its own kind, except where a second time changes nothing (`"[Country]"`, `Goods.WithMarketContext(...)`). `check_functions.py` finds them.
- **A text asks by itself whether its object is there.** The first time a window opens, its widgets are on the screen for a moment before the game has asked their `visible`, and the tooltip under the mouse pointer is built in that moment. If it says `[Country.GetName]` and the country only comes with the script of `board_opened`, the log gets five lines each time the text is built, 130 in all. Seen twice, each time only at the very first opening, although a widget further out asked `IsValid` first; the reason is a conclusion from that. So the tooltip asks as well, as on the game's map lens bar: `tooltip = "[SelectLocalization(GetPlayer.MakeScope.Var('x').GetCountry.IsValid, 'KEY', '')]"`, and the text begins at the same place (`GetPlayer.MakeScope.Var('x').GetCountry.GetName`) instead of taking the `Country` of the widget. Only the widget that lies under the key which opens the window needs this, but where that is depends on the size of the screen. For everything else `visible = "[GetPlayer.MakeScope.Var('x').GetCountry.IsValid]"` further out is enough.
- A flag of any size: `texture = "[Country.GetFlag.GetMediumFlagTexture]"`, `frame = "[Country.GetFlag.GetMediumFlagFrame]"`, `framesize = "[GetMediumFlagFrameSize]"`, `using = flag_overlay`.
- Event windows, from the vanilla files and the Community Mod Framework: an event takes the window `gui_window = <name>` from `gui/eventwindow.gui` alone, so that file needs a line `<name> = {}`; its type may stand in any file. The picture (`event_content`) is as large as the window, and the event's text covers it from x 562 or 582 on. Options give a window only their text, so a sign beside an option can only be a text icon in its text. `character_portrait_front_vs_left` and `_right` are the two generals of the battle panel: face to face, without a frame.
- The politics panel fills the screen. The game's template `half_and_fullscreen_hide` hides whatever uses it while that panel, a change of law, the technology tree, the pop or building browser or a treaty draft is open. A place on the politics panel therefore needs a widget of its own outside that template, measured from the top middle.
- A scripted button with `autocomplete = yes` cannot be pressed by the player: leave it out of a window's keys with `Not(ScriptedButton.IsAutocomplete)`.
- `has_journal_entry` does not see an entry that script added in the same tick. A window that opens right after it asks for a variable that the entry's opening sets.
- `add_liberty_desire` takes a script value block and does nothing to a country without an overlord. So `value = X subtract = liberty_desire` sets it to X exactly (`cwp_show_wish`).
- What appears when a window opens gets the pair of the game's `default_content_fade`: `_show` goes to the final look in one state of real length, `_hide` sets the look to start from, with `duration = 0` (`cwp_ui_world_colors_on`). The final look also stands in the widget's own values, so that it is there even if no state runs; the first time a window opens, it may simply be there. A `_show` of no length that made a widget dark and handed over with `next` left it dark in our windows: the figures, the map's colors and the clock were missing in the first look at them. Why is not known. The game's files have such a `_show` only where nobody would notice a fault (`add_wargoal_panel.gui`, `diplomatic_play_panel.gui`); where it counts, they start dark with `trigger_on_create = yes` (`popups.gui`, `credits_window.gui`), and so does the crisis room (seen in the game). Round bars were drawn all the same: they do not take over the transparency of what they stand in.
- What stands in the `marker` of a bar rides on the end of its filled part, also outside the marker's own box with `allow_outside = yes`: so the flags climb their poles. `modify_texture` with `blend_mode = alphamultiply` cuts a hole through which one sees what lies below (both seen in the game).
- Taken from vanilla files, not yet seen in one of our windows: stripes over a colored shape are a `modify_texture` with `spriteType = Corneredtiled` and `blend_mode = alphamultiply` (`power_bloc_panel.gui`); `FancyTooltip_Character` needs a `datacontext` that is a character, not a country.
- `scale` takes a function, and what stands inside shrinks with it. The game's front end fits whole screens that way: `ScaleToFitElementInside('(int32)1920', '(int32)1080')` is the factor at which something of that size just fits the screen (`frontend_main.gui`, `frontend_bookmarks.gui`). Sums go through `Min_float`, `Add_float`, `Subtract_float`, `Multiply_float` and `Divide_float`, with numbers written as `'(float)0.5'`. A shrunken widget keeps its upper left corner and its `position`: the flag of the country panel is 550 x 309 at `{ 5 13 }` with a scale of 0.57, and the key over it begins at that corner (`country_panel.gui`). Our wide windows were seen in the game at 80%, 100% and 120%.
- A `state` with `trigger_when` runs once each time its condition becomes true. `GetLensToolbar` reaches the map lens bar from anywhere (`GetLensToolbar.IsAnyLensOpen`, `GetLensToolbar.Close`; `right_click_menu.gui`), while `LensToolbar` alone is known only inside `lens_toolbar.gui`. Choosing between two names of an interface variable is `Select_CString(<condition>, 'a', 'b')`. All from the game's files and lists of functions; a window and a map lens have closed each other in the game.

## Test scenes

Most states of our windows take decades of a game to come about. The events in `events/cwp_show_events.txt` set them up by hand, so one launch in 1946 shows them all. They run only from the console and change the world: use a game made for looking. Let it run until the second month has begun, when many journal entries have opened (scenes 1 to 5 do without), pause, type the command, then open the window. What a scene sets by hand lasts until the next month begins; then the window's own script measures the world again. Scenes 3 and 4 make countries independent for good, so run 1 and 2 before them.

| Command | Window | Shows |
|---|---|---|
| `event cwp_nq.90` | "The National Question" | as the Soviet Union (`tag RUS`) or Yugoslavia (`tag YUG`): opens the journal entry and puts the nations on the four stages, every fifth on none. `tag USA` after it shows what another country sees. Run in a country without such nations, it brings no key |
| `event cwp_show.1` | "Eastern Bloc" | the communists take over: red flags at five heights, a crowd of every size |
| `event cwp_show.2` | "Eastern Bloc" | 1956: an uprising in Hungary, a strike in Poland, barbed wire |
| `event cwp_show.3` | "Eastern Bloc" | 1968: limited sovereignty, the wall, Albania gone |
| `event cwp_show.4` | "Eastern Bloc" | 1989: the broken wall, Poland and Hungary gone, two countries in crisis |
| `event cwp_show.5` | "The Winds of Change" | 1960: colonies at every height, our five largest just free, the light far down. Run it as an empire (`tag GBR`); any other country frees the five largest of the world |
| `event cwp_show.6` | "The Military Balance" | the 1980s: large armies, modern figures |
| `event cwp_showc.1` | the crisis room | Cuba has changed sides, a question to us |
| `event cwp_showc.2`, `.3` | the crisis room | a crisis over Cuba at its first step, and on the brink of war |
| `event cwp_showc.4` | "Cold War" | October 1962: the clock near midnight, a note on its way |

The scenes of the bloc look the same from every country, but the keys at the right are those of the player: run them as the Soviet Union, and scene 2 once as Hungary (`tag HUN`), before scenes 3 and 4. A question that a scene settles by hand (the takeover) leaves the journal and the keys only on the next day. A new window gets a scene for every state its card asks a tester to look at. The effects behind them are in `common/scripted_effects/cwp_show_effects.txt`.

## The window "Cold War"

Opened by the clock below the date. From left to right it is one picture: the Western camp in blue, the Eastern camp in red, the world between them.

| Part | Shows | Source |
|---|---|---|
| Bar in the title | The balance of forces; the bright stretch and the arrow in it show what one side has gained since the player last looked (a new look counts after half a year). A click opens the entry "The Correlation of Forces" | `cwp_cw_correlation`, `cwp_cwb_was` on the player |
| Keys at the right of the title | The other windows of the same subject: "The National Question" (only while it has something to show; it stands outermost, so it leaves no hole), "The Winds of Change", "Eastern Bloc", the news dossier, "The Military Balance" | the `cwp_ui_hud_*` types, from x 812 on; the bar ends at x 800. The first three windows then show an arrow back to this one (`cwp_ui_slot_coldwar_back`): it shows while the interface variable `cwp_from_coldwar` is there, which `gui/cwp_ui_root.gui` clears when all of our windows are closed |
| Flags left and right | The governments of each camp, largest economy on top, without colonies, most of which fly their ruler's flag (`cwp_cwb_has_own_flag`; satellites, occupied countries and dominions are there), bright for members of the leader's bloc | lists `cwp_cwb_west`, `cwp_cwb_east` |
| Map | Land by the owner's camp: brightest in the leader's bloc, darkest for subjects, a little darker still for countries outside both camps that are on one side in their region, amber stripes where both leaders have an influence of 10 or more (stripes, because with red-green color blindness amber looks like the East's red), a white flash where a state is occupied and during a crisis | `cwp_wb_west`, `_east`, `_contested` on each country (only these and `cwp_wb_alert` belong to the map: the other `cwp_wb_` names are the World Bank's) |
| Faces | The rulers of the two leading countries; an empty chair when a camp has no leader | `cwp_cw_west_leader`, `_east_leader` |
| Field between the faces | Our own country and five countries outside both camps, from West to East; six such countries for the leader of a camp. One lamp for every point by which one leader has better relations there than the other, from the middle to the flag | `cwp_cwb_rows` on the player, `cwp_cwb_lead` on each of them |
| Pictures at the bottom | Open journal entries about the Cold War, decolonization and world crises; those with a possible action first. Their lamp blinks until the entry has been opened once from this window in this session. Entries that open from the map or from the title bar are left out | the game's own list, by group |

With the regional struggles (`cwp_th_*`) in the build it also has: dials for seven parts of the world with a line to the place, the policies of both superpowers (ours is a key while it can be changed), the doomsday clock for world tension, lines in the field where a country joins a side, with a lamp for each of the three months beyond it, and a crisis: a strip over the field with the challenger's arrows, the country, five lamps for the stakes and speech bubbles beside the side that answers next (with a lamp when that is us), under the faces their credibility and in red what backing down now would cost, a sign at the country's capital, and from step 4 on the bombers of both sides over the pole. A small link patch then feeds the field and the map with the influence of the two superpowers in each country (`cwp_th_w`, `cwp_th_e`) instead of their relations with it, lets the land of a country in a crisis flash, and tells which side answers next. Without them these parts are not drawn, and the button below the date shows a globe instead of the clock.

**Levers.** Which countries stand in the field: `cwp_cwb_race` in `cwp_cwb_values.txt`. How bright land is lit, and when it counts as courted by both: `cwp_cwb_light_country`. Which entries stand at the bottom: the groups in the block "Open journal entries" of the `.gui` file (twice).

**Running cost.** One pass over all countries when a player opens the window and once a month for a year after that (an estimated 6,200 statements a month); nothing otherwise. The open window asks about 3,000 questions a second, most of them for the map, which refreshes once a second; a crisis adds about 1,400 for the sign at the capital. Opening the window again on the same day costs nothing.

**Take it out.** First the crisis room (below), which is made from its pieces. Then remove `gui/cwp_coldwar_board.gui`, its line in `cwp_ui_widgets.txt`, `common/*/cwp_cwb_*.txt` and `cwp_cwb_l_english.yml`. The place below the date is then empty. The shared parts and the map stay for the other windows.

## The window "The Military Balance"

Who is stronger, in what, and where. Opened by the scales on the head of the game's military panel and in the title bar of the window "Cold War"; the globe in its own title bar leads back. It exists while the Cold War lasts (`cwp_cw_active`).

| Part | Shows | Source |
|---|---|---|
| Title bar | Army and navy power projection of both camps as one bar, and what each camp spends on them a week | `cwp_bal_power_share`, `cwp_bal_money_w`, `_e` |
| Two armies | A row of figures per kind of weapon, West left, East right. One figure stands for a round number, the same on both sides, so that the larger side fills at least half of its row. What one side has less stands there as empty outlines. The bright figures are our own. The number of the weaker side is dim | `cwp_bal_<kind>_u` (one figure), `_nw`, `_ne` (figures), `_mw`, `_me` (missing); `_own_w`, `_own_e` on the player |
| Looks | The figures follow the technology of the camp's leader: propeller aircraft, jets, flying wings; three generations of tanks; ships with guns, then missiles | `cwp_bal_look_<kind>_w`, `_e`: the frame of the picture |
| Map | Land by camp, the brighter the stronger its army and navy; countries in neither camp in white. The flags of both leaders where a war is fought. The radiation sign on the capital of a country with nuclear weapons. On one state a war takes the place of a base and an air base, the radiation sign that of an air base | `cwp_bal_land_w`, `_e`, `_n` on each country, `cwp_bal_war` and `cwp_bal_bomb` on a state region |
| List | Wars (war support left on each side), our own strength, our rivals with crossed swords (red: more than 1.5 times as strong), then the strongest countries | lists `cwp_bal_wars`, `cwp_bal_rivals`, `cwp_bal_powers` on the player |

Kinds: `men` (infantry, artillery, marines), `tanks` (armored and mechanized), `air` (aircraft in the army), `ships` (carriers, large warships, escorts), `subs`. **Tanks and aircraft are estimates:** script can only ask whether a kind of unit makes up more than a given share of an army (`country_army_unit_type_fraction`), so `cwp_bal_measure` takes the middle of the step. All texts say "about". Armies below 10 battalions count as men.

With other content in the build the same window shows more, without a patch, because it only reads: who holds the air over our fronts, air bases of all countries and bases abroad on the map (one flag for each host country, those of the camp leaders first, `cwp_bal_mark_bases`; above 10 hosts only the leaders' bases, and smaller flags if those alone are more than 10; a warning sign: protests or a date to leave), and below our own strength whose license we build under and the flag of a supplier that has stopped deliveries (`cwp_air_*`, `cwp_basing_*`, `cwp_license_by_*`, `cwp_arms_*`). The top row, warheads, and the signs on the capitals need a small link patch, because script has to add up the arsenals. It takes what others believe (`cwp_nw_estimate`), because the nuclear weapons keep the exact numbers of others secret; without it neither is drawn. The tooltips of the warheads list the countries by warheads (`cwp_bal_top_nukes_w`, `_e`), those of all other figures by power.

**Levers.** Steps of what one figure stands for: `cwp_bal_round_number`. What counts as a warship or as tanks: `cwp_bal_ships_now`, `cwp_bal_count_country`. Brightness: `cwp_bal_land_light`. Pictures: `tools/ui_art/figures.py`.

**Running cost.** Like the window "Cold War": one pass over all countries when a player opens it and once a month for a year after that (an estimated 7,700 statements a month); nothing otherwise. The map's marks ask four questions for each of the 677 states once a second while the window is open.

**Take it out.** Remove `gui/cwp_balance_board.gui`, its line in `cwp_ui_widgets.txt`, `common/*/cwp_bal_*.txt`, `cwp_bal_l_english.yml` and `gfx/interface/cwp_ui/figures/`. Both buttons then disappear by themselves.

## The window "The Winds of Change"

The end of empire as a row of flagpoles. Opened by the flag on the head of the game's diplomatic panel and in the title bar of the window "Cold War". It is there from the first day: the journal entry of the same name opens at the first month's end and only then marks the colonies, so until then `cwp_pole_is_colony` asks what the entry will ask. The bar in the title and the entry's buttons come with the entry. The first month has not been seen in the game yet. A colony and a former colony see the poles of the country that rules or ruled them, an empire its own, everybody else those of the world; the globe in the title bar switches.

| Part | Shows | Source |
|---|---|---|
| Pole | One colony of 1946. On top the ruler's flag, below it the flag of the people, as high as its liberty desire. The colored end of the pole is what it climbs or falls in a year at the present pace. The calmest colony stands left, the next one to leave last | live from the game; the pace `cwp_pole_year`; order: list `cwp_pole_row` on the player |
| The colony's flag | The flag it will fly, from a sheet of 56: today many colonies still have the ruler's. Without a place in the sheet it is the game's flag | `cwp_pole_flag`, from `cwp_pole_find_flag` (generated) |
| Red line | 90: from there it can go to war for its independence. 75, if it is one of those that will demand a date | the game's define; `cwp_emp_demand_months` |
| Light | The part of the sky from which Transfer Power reaches a colony: 75, then 40, 20, 10 as the tide rises. Flags below it are dark, unless the colony can go for another reason (the Philippines were promised it). Those that no light helps, because their ruler keeps them, say so in the tooltip | `cwp_pole_light`, `cwp_pole_ready`, `cwp_pole_stays` |
| Ring | Green: the months until an agreed date. Red: the months until it demands one | `cwp_emp_promise_months`, `cwp_emp_demand_months` |
| Free countries | Right of the colonies, the last to leave first: own flag on top, and the old ruler's as high as their relations. A blue or red lamp for its camp | `cwp_pole_left`, `cwp_pole_from`, `cwp_pole_tie`, `cwp_cw_west`, `cwp_cw_east` |
| Title bar | The tide of anticolonial nationalism with its marks; a click opens the journal entry. Then, for an empire at war with colonies, the months of colonial war | the entry's first bar, `cwp_emp_war_months` |
| Table | The country in the beam (over its flag, the game's own breakdown of its liberty desire): what makes its flag climb (the tide, foreign support, shelter abroad), its keys for more or less autonomy or a treaty, and the key to its own journal entry if that decides about it. For a free country the relations with the old ruler and the treaty of independence | live; `cwp_emp_bases`, `cwp_emp_answer`, `cwp_pole_story` |
| Keys at the right | The buttons of the journal entry "The Winds of Change", with their own conditions, prices and tooltips | `icon` in `cwp_decolonization_buttons.txt` |

The demands and the line at 75, the promised dates, the shelter, the treaties and the months of colonial war come from the branch "end of empire" (`cwp_emp_*`). The window only reads them, so without that branch these parts are simply absent. With it, a small link patch puts the colonies with a date where their flags hang and marks those that settlers govern, because script has to read that branch's variables for it.

A new state that a journal entry makes on former colonial land (Pakistan, Israel, Laos, Cambodia, the Democratic Republic of Vietnam, Algeria, Indonesia) has no `cwp_metropole`; `cwp_pole_find_old_ruler` names its old ruler. A new entry of that kind needs a line there, or its state stands only among those of the world. A player whom the entry does not concern may see no tide bar and no keys; the light still shows how far the tide has come.

The flags of the sheet are those of the open collection `flag-icons` (MIT license, text beside the sheet) and a few of our own drawing; `tools/ui_art/poles_flags.tsv` says which country has which.

**Levers.** Who is in the row: `cwp_pole_find_ruler`. How many poles: 55 in `cwp_pole_refresh_row` and `cwp_pole_set_up`; in a longer row the first to leave drop out. The window knows four widths, for up to 8, 16, 37 (Britain has 36) and 55 poles. If the numbers of `cwp_withdrawal_candidate` change, `cwp_pole_measure_light` and the text `cwp_pole_tide_tt` have to follow.

**Running cost.** One pass over all countries when a player opens the window and once a month for a year after that (an estimated 18,500 statements a month, most of them the search for a flag, which a country with a place in the sheet does once); nothing otherwise. Opening it again on the same day costs nothing. The open window asks for the entry's buttons once a second, because the conditions of Transfer Power go through all subjects. What stays: one number on each former colony, its place in the order of leaving, because the game does not keep it, how many there are (`cwp_pole_gone`), and up to where each player has seen them (`cwp_pole_seen`).

**Take it out.** Remove `gui/cwp_flagpoles_board.gui`, its line in `cwp_ui_widgets.txt`, `common/*/cwp_pole_*.txt`, `cwp_pole_l_english.yml` and `gfx/interface/cwp_ui/poles/` (while the window "Eastern Bloc" stays, keep `beam`, `pole`, `rising`, `falling`, `folds`, `backing` and `appeal`, and `tools/ui_art/poles.py`, whose functions `bloc.py` uses; whichever of the two goes last also takes `gui/00_cwp_ui_poles.gui`), and in `cwp_decolonization_buttons.txt` the `icon` and `tags` lines that name them. The button on the diplomatic panel then disappears by itself. Its pictures are made by `tools/ui_art/poles.py` with `poles_flags.tsv`: remove these too, their lines in `all.sh` and the README there, and the line about flag-icons in `credits.txt`.

## The window "Eastern Bloc"

What a communist state holds, is taking over or has lost, as a row of flagpoles on a city square at night. Opened by the star over a wall on the head of the game's diplomatic panel, beside the flag of "The Winds of Change", and in the title bar of the window "Cold War". A state with a bloc sees its own, a satellite or a former one that of its ruler, everybody else the largest one.

| Part | Shows | Source |
|---|---|---|
| Pole of a country that is being taken over | Its own flag on top; the ruler's flag climbs with communist control and arrives at 100 | `cwp_sov_control_current_var`, live |
| Pole of a satellite | The ruler's flag on top; its own flag climbs with its liberty desire. The colored end of the pole is what it climbs or falls in a year at the present pace, the red line is 90, from where it can go to war for its independence | live; `cwp_sat_year` |
| Pole of a country that stands on its own | Its own flag on top; the old ruler's hangs as high as their relations. A blue or red lamp for its camp. Members of the ruler's power bloc stand among the satellites, as the GDR does after its sovereignty; those that got away stand at the right, the last to leave first | `cwp_sat_from`, `cwp_sat_tie`, `cwp_sat_ally`, `cwp_sat_left`, `cwp_cw_west`, `cwp_cw_east` |
| Crowd | How close a crisis is, in four sizes from a quarter of the way on; during the takeover, how strong the resistance is; in the sovereign GDR, how much of its legitimacy is gone ("The Two Germanies") | `cwp_sat_heat`, `cwp_sat_crowd` |
| Hole in the flag | The crisis is open, or Die Wende in the GDR, as in Budapest in 1956 and in Bucharest and East Berlin in 1989, when people cut the emblem out of their flags | `cwp_sat_crisis` |
| Tank | The ruler's troops occupy the country: a military occupation, or an intervention that won | `cwp_sat_tanks` |
| Border | Barbed wire; a wall once the ruler has proclaimed limited sovereignty; a broken wall once it has renounced intervention | `cwp_ebloc_doctrine_var`, `cwp_ebloc_sinatra_var` on the ruler, live |
| Title bar | The name of the bloc, its ruler, and whether the ruler's troops would still win: a lamp each for legitimacy, peace and the army. Then our own open journal entries about the bloc | live; `cwp_sat_named`, `cwp_sat_army` |
| Table | The country in the beam (over its flag, the game's own breakdown of its liberty desire): communist control and resistance, or how close the crisis is and foreign support for its independence; its keys for more or less autonomy or a treaty | live and as above |
| Keys at the right | Our decisions about the bloc and the buttons of our open journal entries about it, with their own conditions, prices and tooltips | `GetPlayer.GetDecisions`, found by name; `icon` in `cwp_ebloc_buttons.txt` and `cwp_sovietization_buttons.txt` |

**When a crisis opens** comes from the entry's own values and triggers (`cwp_ebloc_unrest_value`, `cwp_ebloc_crisis_threshold`, `cwp_ebloc_sol_fall_value`, `cwp_ebloc_door_reform`; `ebloc.md`). The crowd shows the nearest of its three ways, the table the streets and the workers in a well each. Only the numbers beside them are repeated: 5% radicals, legitimacy 50, 10% clout (`cwp_sat_values.txt`, `cwp_sat_measure_heat`, the text `cwp_sat_heat_text`).

**Whose bloc a country was in** is noted while a player uses the window (`cwp_sat_from`, with `cwp_sat_held` once it really belonged to it). A country that left before anybody looked is only known by `cwp_ebloc_was_bloc_var`; it counts as one of the Soviet Union's. A neighbor whose democracy survives a takeover, such as Finland, never belonged to the bloc and leaves the window. Satellites stay in it when their ruler gives up communism.

**Levers.** Who is in the row: `cwp_sat_belongs`, `cwp_sat_has_left`. Whose row: `cwp_sat_find_ruler`. How many poles: 37 in `cwp_sat_refresh_row` and `cwp_sat_set_up`; in a longer row the calmest satellites and those that left drop out. A new decision about the bloc becomes a key with one more `cwp_sat_decision` in the window.

**Running cost.** One pass over all countries when a player opens the window and once a month for a year after that (an estimated 18,000 statements a month); nothing otherwise. What stays: on each country of a bloc whose it is (`cwp_sat_from`, `cwp_sat_held`, `cwp_sat_soviet`), on those that got away their place in the order of leaving, how many there are (`cwp_sat_gone`), and up to where each player has seen them (`cwp_sat_seen`).

**Take it out.** Remove `gui/cwp_bloc_board.gui`, its line in `cwp_ui_widgets.txt`, `common/*/cwp_sat_*.txt`, `cwp_sat_l_english.yml`, `gfx/interface/cwp_ui/bloc/`, and the `icon` lines in the two button files. The button on the diplomatic panel then disappears by itself. Its pictures are made by `tools/ui_art/bloc.py`: remove it too, and its lines in `all.sh` and the README there. If "The Winds of Change" is gone as well, `gui/00_cwp_ui_poles.gui` and the pictures it uses go too.

## The window "The National Question"

The nations inside a multinational state, as a stone wall with one flag for each. On top hangs the flag of the state; as a nation climbs from agitation to independence, that flag comes off from the lower right corner in five steps, and the nation's own flag shows below it. Opened by the flag left of the title of the game's politics panel and in the title bar of the window "Cold War", which shows while the journal entry "The National Question" (`je_cwp_frag_nations`) is open in our own state or in another, and goes with the last of them (if that state is annexed instead, with the next click on the key, or after two months). Our own state comes first; the flags in the title bar switch to the others. Not seen in the game yet: its tooltips the first time the window opens (they asked for a country before there was one), and the key going.

| Part | Shows | Source |
|---|---|---|
| Flag on the wall | The nation's own flag from a sheet of 56, a plain one in the color of the culture without a place in the sheet. Over it the flag of the state, as far as it is still on: fully, but for a corner, before the first stage; then one step for agitation, parallel institutions, sovereignty and the demand for independence | `cwp_nq_flag`, from `cwp_nq_find_flag` (generated); `cwp_frag_rung`, live |
| Bar below it | The months of 12 toward the next stage (red), or back (green): to the previous one, from sovereignty and the demand for independence to parallel institutions | `cwp_frag_up`, `cwp_frag_down`, live |
| Triangle | It demands independence | stage 4 |
| Flag without anything over it | A nation that has left, by agreement, by declaration or in a war of secession; crossed swords while it is at war with the state | `cwp_nq_has_left`; the owner of its capital, live |
| Title bar | The signs that the state itself is failing, a red lamp each: legitimacy, turmoil, lost war, default, sovereignty, coup; then, apart from them, those of lost control: war of secession, occupation, revolution. Three of the first six and one of the others, six months in a row, and it breaks apart; the ring counts these months down, a second ring the three months to a negotiated end | `cwp_nq_s1` to `_s10`, `cwp_frag_breakdown_months`, `cwp_frag_negotiation_months` |
| Table | The nation in the light: its stage and months; its seven grievances with red lamps (three or more drive it on, five or more twice as fast, one or none lets it fall back; opening the window counts them afresh); language rights and special status with green ones, each takes one grievance away | `cwp_nq_g1` to `_g7`, `cwp_frag_rights`, `cwp_frag_special` |
| Keys at the right | The buttons of our own journal entry, with their own conditions, prices and tooltips, but for the two stages that complete by themselves (a player cannot press those). Only while our own state is on the wall | `icon` in `cwp_frag_buttons.txt` |

**Why no flagpoles.** The judges of the first designs wanted these nations on the poles of "The Winds of Change", as a second page. A pole shows a number from 0 to 100; here a nation stands on one of four stages for a year or longer, and what matters is the state as a whole: how much of its flag is left on the wall.

The stages, the grievances and the signs belong to `common/scripted_effects/cwp_frag_effects.txt` (`fragmentation.md`). The window calls the entry's own triggers, so new thresholds there reach it by themselves, but not its texts: `cwp_nq_g_*`, `cwp_nq_sign_*` and `cwp_nq_stage_*` in `cwp_nq_l_english.yml` name the numbers. A new grievance needs a line in `cwp_nq_measure`, in `cwp_nq_forget_seat` and one more `cwp_nq_cause` in the window.

The flags of the sheet are those of the open collection `flag-icons` (MIT license, text beside the sheet) and a few of our own drawing; `tools/ui_art/nations_flags.tsv` says which people has which.

**Levers.** At most 32 flags, in rows of equal length: one row up to 4, two up to 8, three up to 18, then four (`cwp_nq_hang`; the three sizes of the flags stand in the window). When there are more, the seats that come last in the game's own order drop out.

**Running cost.** Nothing while no player uses it, but for one global variable a month for each state in which the question is open. When a player opens the window, and once a month for a year after that: the tests of the entry's nine signs and of seven grievances for each nation, and one pass over all countries for those that have left, an estimated 3,500 statements for the Soviet Union with 15 nations. What the window stores goes when a nation loses its seat (`cwp_nq_forget_seat`), when the entry ends (`cwp_nq_forget_state`; a window that shows this state closes) and a year after the last use (`cwp_nq_forget_all`). If the last question ends while nobody looks, a few numbers stay on the player.

**Take it out.** Remove `gui/cwp_nations_board.gui`, its line in `cwp_ui_widgets.txt`, the last widget of `cwp_ui_panel_places` in `gui/cwp_ui_root.gui`, `common/*/cwp_nq_*.txt`, `events/cwp_nq_events.txt`, `cwp_nq_l_english.yml`, `gfx/interface/cwp_ui/nations/`, the three calls of `cwp_nq_*` in `cwp_frag_effects.txt` and the `icon` lines in `cwp_frag_buttons.txt`. Its pictures are made by `tools/ui_art/nations.py` with `nations_flags.tsv`: remove these too, their lines in `all.sh` and the README there.

## The crisis room

The window in which a crisis between the superpowers asks for an answer: both leaders face to face under a ring of light, the big map behind them, a red telephone between them. It is the game's own event window with another picture; title, text and options are the event's.

| An event asks for it with | Shows |
|---|---|
| `gui_window = event_window_cwp_crisis` | A crisis that runs: the country with the challenger's arrows, five lamps for the stakes. From step 4 on the light turns red and the bombers of both sides are on the map |
| `gui_window = event_window_cwp_crisis_question` | A country that has just changed sides (`cwp_th_question` on the player), before anybody has demanded anything |

Both show the camps on the map with a sign at the country's capital, and in the strip below the flag of each leader, the sign of a country with nuclear weapons, and its credibility; in a crisis also in red what backing down now would cost. The window shows the crisis that runs, not the one an event was about when it came, so its events need `cancellation_trigger = { NOT = { global_var:cwp_th_crisis ?= scope:cwp_th_country } }`. The events come from the regional struggles (`cwp_th_events.txt`), whose branch knows neither the window nor the trigger: a link patch and a fix add them. Behind the table stand four people: two more, half hidden by the faces, looked like stray shoulders. For another crisis make a third window from `cwp_crisis_room`: it has the blocks `room_alarm`, `room_marks`, `room_country` and `room_stakes`, and `gui/eventwindow.gui` needs its name.

**Needs** the window "Cold War": the map's camps, the lamps and the credibility bars are its pieces, and `cwp_cwb_open_map_sgui` works out who stands where when the crisis room opens.

**Levers.** When the alarm begins: `room_alarm`, and the bombers in `cwp_cwb_crisis_marks`. The pictures: `tools/ui_art/room.py`.

**Running cost.** Nothing until such an event opens. Then the game builds about 4,900 widgets, nearly all of them for the map (an event with two characters has about 90), so a launch must show whether opening it stutters; the sign at the capital is 1,350 of them and the first thing to drop. The map refreshes once a second as in the window "Cold War". One pass over all countries when it opens, unless there was one on the same day, and one in each of the three months after it (`cwp_cwb_open_map`).

**Take it out.** Remove `gui/cwp_crisis_room.gui`, `gui/eventwindow.gui`, `gfx/interface/cwp_ui/crisis/`, `cwp_cwb_open_map` with its scripted gui, `cwp_cwb_bomb_tt`, and the lines `gui_window = event_window_cwp_crisis...` in the events. They then open in the game's normal window.
