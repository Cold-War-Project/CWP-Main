# The Big Board

Draws the world map that the mod's own screens share (nuclear targets, espionage, organizations, the Cold War at a glance): sea, land, coast lines, grid, and one lit shape per strategic region, area and state. Everything is worked out from `map_data`, so the board agrees with the real map.

## Run it

From the mod root. Needs numpy, scipy, opencv and Pillow; takes about 20 seconds.

| Command | What it does |
|---|---|
| `python3 tools/world_board/build.py` | Writes all textures, both `.gui` files and `states.tsv` |
| `... --vanilla <game folder>` | Reads the strategic regions again (the game folder is the one with `common/` in it) and renews `regions.tsv`. Only needed when a strategic region changed |
| `... --table <file>` | Also writes boxes and middles of regions and areas to a file, for people who draw on the board |
| `... --preview <folder>` | Also writes two pictures: regions coloured as around 1960, and states coloured by their number |
| `python3 tools/world_board/tracks.py [folder for a preview]` | Draws the lines of the window "Cold War": from its dials to the parts of the world, and the bomber tracks. Two seconds; run it when a dial moves |
| `python3 tools/world_board/check.py <folder>` | Draws the same two pictures from the `.gui` files and textures alone and compares them. Run it after every change |

Run it again when `map_data` changes. Don't edit the generated files by hand.

## What it writes

| File | Content |
|---|---|
| `gfx/interface/cwp_ui/world/sea.dds`, `land.dds`, `borders.dds`, `coast.dds`, `grid.dds` | The layers of the board, from bottom to top. Lit shapes lie between land and borders |
| `gfx/interface/cwp_ui/world/leads.dds`, `tracks_west_1..3.dds`, `tracks_east_1..3.dds` | White lines over the whole board, from `tracks.py`. The three pictures of a side show the same dots a third of a step apart, so lights run up to the bombers when a window shows them in turn; thin dashes lead on to the targets |
| `gfx/interface/cwp_ui/world/region/`, `area/`, `state/` | White shapes, coloured in the `.gui` file |
| `gui/cwp_ui_world_types.gui` | The board, regions, areas, places to click |
| `gui/cwp_ui_world_camps.gui` | One shape type per state, and `cwp_ui_world_camps`, which colours all states by their owners. Blocks `camp_west` ... let a window light the land by other variables |
| `gui/cwp_ui_world_sites.gui` | `cwp_ui_world_sites`: the same content over the middle of every state, for marks that script switches on |
| `states.tsv` | Every state with its number, box, middle, strategic region and area |

Tables to edit: `areas.tsv` (which area a state belongs to) and `preview_1960.tsv` (colours of the preview). `regions.tsv` comes from the game.

All positions are screen pixels on a board of 1160 x 512.

## Use it in a screen

```
cwp_ui_world = {
	blockoverride "world_areas" {
		cwp_ui_world_region_near_east = {
			blockoverride "shape_color" { color = { 0.90 0.22 0.18 0.70 } }
		}
	}
	blockoverride "world_marks" {
		cwp_ui_world_spot_region_near_east = {
			blockoverride "spot_mark" { icon = { size = { 24 24 } parentanchor = center texture = "..." } }
			blockoverride "spot_click" { onclick = "[GetVariableSystem.Set('cwp_my_choice', 'region_near_east')]" }
			blockoverride "spot_tooltip" { tooltip = "region_near_east" }
		}
	}
}
```

- Names: `cwp_ui_world_region_<x>`, `cwp_ui_world_area_<a>`, `cwp_ui_world_state_<x>` for shapes; `cwp_ui_world_spot_region_<x>`, `cwp_ui_world_spot_area_<a>` for places to click.
- The last number of a colour is its strength: about 0.70 for a lit shape, 0.20 for a dim one. The land stays visible below.
- The board is switched on when a window opens: `world_areas` lights up quickly, `world_marks` more slowly. Nothing to do for a window; its own animations go on the widgets inside.
- To colour every state by its owner's camp, put `cwp_ui_world_camps = {}` into `world_areas` and let script store on each country how brightly its land is lit, 0 to 1: `cwp_wb_west`, `cwp_wb_east`, `cwp_wb_contested` (courted by both). A variable that is not set leaves the land dark. The owner is read live, once a second. States under occupation flash white, and all land of a country with the variable `cwp_wb_alert`.

## Change it

- **A state is in the wrong area:** correct `areas.tsv` and run the generator.
- **A new area:** add its key and meaning to `AREAS` in `build.py`, give it states in `areas.tsv`, run. The types `cwp_ui_world_area_<key>` and `cwp_ui_world_spot_area_<key>` appear by themselves.
- **Look:** colours, line widths and limits for small islands and lakes are constants at the top of `build.py`.
- **A second skin** repaints the files under the same names. Their size is free, because the `.gui` files give every picture its size. White shapes must stay white.

## Good to know

- Coast, borders and shapes come from one cleaned picture of the states, so they always fit together. Tiny islands are dropped, unless a state has nothing else: then it gets dots.
- A state smaller than 5 x 5 pixels gets a dot of that size added, so that it can be seen.
- The middle of a region lies on the land mass with most of its states, deep enough inside for a place to click, and at least 40 pixels from the next one. The generator prints the pairs that are closer.
- Eastern Siberia and the Pacific lie on both sides of the date line, so their shapes are as wide as the board.
- Textures stay under 12 MB together: only coast lines and shapes up to 200 pixels wide have double resolution. A compressed texture needs a width and height that divide by four; the generator takes care of that.
