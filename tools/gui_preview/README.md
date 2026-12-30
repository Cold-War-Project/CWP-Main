# GUI preview: `.gui` windows as pictures, without the game

Draws a window from a `.gui` file to a PNG, so that sizes, overlaps, cut-off text and the overall look can be judged
on a machine without the game, in the vanilla look and with a skin. `words.py` lists the words a player sees at once.
Python 3.11 or newer with Pillow and numpy.

```
python3 tools/gui_preview/render.py gui/cwp_space_window.gui cwp_space_window -o space.png --data space.json
python3 tools/gui_preview/render.py gui/cwp_space_window.gui cwp_space_window -o space_war.png --data space.json --skin gfx/skins/cwp_war_room
python3 tools/gui_preview/words.py gui/cwp_space_window.gui cwp_space_window --data space.json
python3 -m unittest discover tools/gui_preview/tests
```

The second argument is the `name` of a widget in the file, or the name of any type. It is drawn even when its own
`visible` is false; everything inside it follows `visible`.

## Does the game know these functions?

```
python3 tools/gui_preview/check_functions.py --types FOLDER                       (all of gui/ and localization/english/)
python3 tools/gui_preview/check_functions.py --types FOLDER gui/cwp_space_window.gui
```

Follows every `[Country.GetX.GetY(...)]` in windows and texts through the game's own list of functions. It reports names
the game does not have, wrong numbers of arguments, a number of one kind compared with one of another, brackets and
quotes without an end, and three faults that a launch has shown: a color written out in a function,
`GetStateRegion('X').GetLargestStateInRegion`, and a `datacontext` that begins with the kind of thing it yields, such as
`"[Country.GetOverlord]"` (a flag stays gray). Such faults only show in the game's log, as a missing text or as a widget
that never appears. `FOLDER` (or `CWP_DATA_TYPES`) holds the files that the console command `dump_data_types` writes to
`logs/data_types`. They are not in this repository.

It cannot check what the list does not say: the kinds of object a function takes, what follows a function marked
`[unregistered]`, a single word without a dot (a game concept in a text, a value from script in a window), and whether
a widget has the object it asks about. On vanilla's own 208 `.gui` files it finds two places, both about
`GetDraggedDatacontext`, which the list leaves out. So a finding is nearly always a fault.

## Vanilla files

They are not in this repository. Name the folders once; without them boxes stand in for textures, and widgets that
come from vanilla types are missing.

| Option | Environment variable | Folder |
|---|---|---|
| `--vanilla-gui` | `CWP_VANILLA_GUI` | the game's `gui` |
| `--vanilla-gfx` | `CWP_VANILLA_GFX` | the folder that holds `gfx` |
| `--vanilla-fonts` | `CWP_VANILLA_FONTS` | the game's `fonts` |
| `--vanilla-loc` | `CWP_VANILLA_LOC` | `localization/english` |

The fonts are only needed for signs that the mod's own fonts lack, such as arrows.

Files of the mod win over vanilla files with the same path. The first run reads all of vanilla and keeps it in the
temporary folder; later runs take one to three seconds.

## Options

- `--data values.json`: what the game would supply, see below.
- `--skin FOLDER`: look textures up there first, as a theme does (`gfx/interface/x.dds` becomes `FOLDER/x.dds`).
- `--backdrop hud|none|PICTURE`: a dark map with grey stand-ins for the game's own interface (default), a plain
  colour, or a picture, such as a screenshot or the real interface (next section).
- `--at x,y`: the place of the top left corner. A side panel or a bare type has no place of its own: vanilla's panels
  stand at `--at 0,85`.
- `--size 1920x1080`, `--scale 2` (twice the pixels, same layout), `--crop` (only the window). The game's interface
  scale is a smaller size here: what it leaves of 1920x1080 is 1745x982 at 110%, 1600x900 at 120%, 1280x720 at 150%.
- `--boxes`: a frame and a name around every widget.
- `--extra FOLDER`: another mod folder with `gui/`, `gfx/` or `localization/` that wins over this repository.

## The game's own interface

`ingame_hud` is the whole of it: top bar, sidebar, outliner, lens bar. To see a new sidebar button in its place, or a
window among the real bars:

```
python3 tools/gui_preview/render.py $CWP_VANILLA_GUI/ingame_hud.gui ingame_hud --data tools/gui_preview/hud.json --backdrop none -o hud.png
python3 tools/gui_preview/render.py gui/cwp_space_window.gui cwp_space_window --backdrop hud.png -o space.png
```

A wide window of ours is two widgets, its panel below the interface and the window above it, so draw three times:

```
python3 tools/gui_preview/render.py gui/cwp_ui_board_back.gui cwp_ui_back_wide --data values.json --backdrop none -o back.png
python3 tools/gui_preview/render.py $CWP_VANILLA_GUI/ingame_hud.gui ingame_hud --data tools/gui_preview/hud.json --backdrop back.png -o hud.png
python3 tools/gui_preview/render.py gui/cwp_coldwar_board.gui cwp_coldwar_board --data values.json --backdrop hud.png -o window.png
```

Types that the mod replaces are drawn in the mod's version; if the mod has its own `ingame_hud.gui`, name that file
instead. `topbar`, `information_panel_bar` (the sidebar) and `lens_toolbar` can also be drawn alone, from the files of
the same names. The interface stands as in normal play unless the data file says otherwise: no menu, panel or lens open,
and every panel on its `default` tab. For another tab set both:
`"InformationPanel.IsTabSelected('default')": false, "InformationPanel.IsTabSelected('pops')": true`.

## Messages

On the error stream it lists: braces that do not pair up, textures not found, text that does not fit its box (key, both
widths), text boxes without a size, widgets that stick out of the window, unknown types and templates, conditions it
assumed to be true, widgets of the file that `visible` hides, and values it had to make up. Also two things the game does
not do as written: a round bar (`animated_progresspie`) whose `max` is not 1, since the game always takes 0 to 1, and a progress bar
without a size that is told to grow in an `hbox` or `vbox`.

## The data file

```json
{
	"vars": {"cwp_window": "space", "cwp_space_tab": "orbits"},
	"values": {
		"cwp_space_lift": 12,
		"GetPlayer.GetName": "United States",
		"GetPlayer.GetCustom('cwp_space_goal')": "cwp_space_goal_moon",
		"Country\\.GetMapColor": [0.2, 0.4, 0.8, 1]
	},
	"scripted": {"cwp_space_stop_sgui": false, "cwp_space_start_sgui": {"IsShown": true, "IsValid": false}},
	"lists": {
		"GetGlobalList('cwp_members')": [{"Country.GetName": "France"}, {"Country.GetName": "Italy"}],
		"GetPlayer.MakeScope.GetList('stations')": 5
	},
	"objects": {"USA": {"Country.GetName": "United States", "Country.GetNameNoFlag": "United States", "cwp_cw_core": 1}},
	"flags": {"France": "#2a4b9b", "Italy": "/tmp/flags/italy.png"},
	"default_visible": true
}
```

- `values`: any expression from a `[...]`, written as in the `.gui` or `.yml` file (spaces do not matter), or a regular
  expression for several at once. `ScriptValue('x')` and `Var('x')` are found under plain `x`; a `Var` that is not
  listed is not set. A text that is a localization key is translated. A texture expression takes a path.
- `vars`: interface variables (`GetVariableSystem`). Set the one that opens your window and the one for its tab.
- `scripted`: scripted guis; not listed means shown and valid.
- `lists`: how many items a `datamodel` has, or one object per item with the values inside that item.
- `objects`: a country (state, character) with the values and variables that belong to it. Written as `"@USA"` it can
  be a list item (then `Scope` stands for it), the value of a variable or of any expression (`"GetPlayer": "@USA"`), and
  a `datacontext` with that value makes everything below read from it. `ObjectsEqual` compares by name.
- `flags`: the colour of a country's flag or a picture of it, by its `Country.GetName`.
- `And`, `Or`, `Not`, comparisons, sums, `Select_...`, `TransparentIfFalse` and conversions are computed. A condition
  that is not listed counts as true, or as false with `"default_visible": false`.
- `GetCustom('x')` without a value shows the longest text that `common/customizable_localization` has for `x`, since all
  of them have to fit.

## How close it is

Compared with screenshots of four windows at 1920 x 1080 (a mod window, a journal entry, an event, a state panel): of
104 texts 88 stand on the same pixel and the others one pixel beside it, with the same line breaks and sizes. Buttons,
backgrounds, tabs and scrollbars match, colours differ by at most 3 of 255. Sprites follow the game's shader files.

Not like the game, or guessed:

- Nothing moves: hover and pressed looks are left out. What fades or slides in by itself (`_show`, `trigger_on_create`)
  is drawn the way it ends up; other `state = { }` blocks do nothing. A `_show` with `duration = 0`
  ends there: in our windows its `next` was never reached (seen in the game).
- Flags without a picture are striped boxes of the right size, people are a silhouette (`person.png` where the game shows
  two opponents without a frame), other 3D pictures are plain boxes, charts are a circle or a box.
- A lamp that blinks or flickers on is drawn lit.
- `hbox` and `vbox` follow Qt's rules, whose words the engine shares; free room without an `expand` child is spread
  evenly.
- Scroll areas stand at their top. Drop-down lists stay closed. `attachto` is ignored.
- Interface themes that come with DLC change textures; the preview shows the plain vanilla ones.
