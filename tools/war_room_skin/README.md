# War room skin: the painters

These scripts draw every picture of the war room look: the interface skin (`gfx/skins/cwp_war_room/`) and the Big Board map (`gfx/map/textures/cwp_war_room/`, `gfx/models/papermap/cwp_war_room/`). Nothing in them comes from the game's own art. What the look is, how it is switched and what to do after a game patch: [`docs/agents/areas/war-room-look.md`](../../docs/agents/areas/war-room-look.md).

## Setup

```
python3 -m venv ~/venv && ~/venv/bin/pip install numpy scipy pillow etcpak==0.9.13
```

`etcpak` compresses the large pictures. Newer versions crash on this work; without it everything is written uncompressed, at four times the size.

## Drawing

```
cd tools/war_room_skin
python3 build.py                                  # all pictures but two groups (below), about ten minutes
python3 build.py --only buttons/ tabs/tab_button  # only names that contain one of these
python3 build.py --only cwp_ui/ --out /tmp/try    # somewhere else, to look at it first
python3 build.py --list                           # every name
git show a2e6a55bd:gfx/map/textures/flatmap.dds > /tmp/dark.dds
python3 board.py --dark /tmp/dark.dds --vanilla <game folder>   # the map, its table and the things on it
```

The map itself is the team's own dark map of 2023; the picture is in the history of this repository, and `--dark` names it. `board.py` needs the game folder only for the tools on the table, whose pictures must fit the shapes of the game's models. Delete `__pycache__` before committing.

Two groups of the skin start from pictures of the mod that other tools draw:

- Laws, institutions, treaty articles, four mobilization options and buildings (about 200 pictures, `look/mod_icons.py`) need the icons of `tools/icon_art`, and the 39 signs of the currencies need those of `tools/money_signs`. Until those branches (`claude/project-thread-ilpcaz`, `claude/project-thread-mbyxzz`) have landed, unpack them and name the folders, the money branch first: `CWP_ICONS=<folder>:<folder> python3 build.py --only icons/`. Without it, these pictures stay as they are. Then run `CWP_ICONS=<folder> python3 sources.py`, which writes down whose photographs and outlines are in them.
- The currency desk (`cwp_currency_desk/`, 54 pictures) is drawn by its own painter: `tools/currency_desk/draw.py --look war_room`, on the money branch (`claude/project-thread-mbyxzz`).

## What is where

| File | Draws |
|---|---|
| `look/base.py` | Colours, light and materials. Every other module takes them from here |
| `look/frames.py`, `keys.py`, `bars.py`, `edge.py` | Windows, buttons and tabs, bars, the rim of the screen with the clock |
| `look/gauges.py`, `glows.py`, `markers.py`, `war.py` | Instruments, glows, what stands on the map, war screens |
| `look/pictures.py` | Maps under window titles and above journal entries |
| `look/signs*.py`, `signs/*.tsv` | The ivory signs: one row in a table for each picture, one short function for each word |
| `look/windows.py` | Shared pictures of the mod's own windows |
| `look/mod_icons.py` | The mod's own icons repainted: laws, institutions and currencies as signs, buildings as black and white prints |
| `goods_models.py`, `scenes/` | Goods for the corner of those prints, modelled with Blender's Python module, and the scenes they go into. Only for the 25 buildings whose picture shows goods in the game's own drawing, which may not be repainted |
| `sources.py` | The table `gfx/skins/cwp_war_room/icons/icon_sources.csv` and the artists in `credits.txt` |
| `paint.py`, `dds.py` | Shapes, light, noise; reading and writing `.dds` |
| `scene.py`, `gui_sprite.py`, `pdx_gui.py`, `board_preview.py` | Previews: test screens drawn from the real `.gui` files, and the map without the game |

## A new picture

1. **A sign** (icon): add a row to the table in `signs/` that covers its folder: path without `.dds`, width, height, percent of the frame, sign. `factory + arrow!green@tr*50` is a factory with a small green arrow at the top right. The top of `look/signs.py` explains the writing. A new word is a function marked `@sign` that returns a distance.
2. **Anything else:** a function marked `@tex("path/below/gfx/interface.dds")`. A picture of the game takes its size from `vanilla_sizes.tsv`; for others give `size=(w, h)`.
3. **A picture that another tool of the mod draws**, like the currency desk or the icons of `tools/icon_art`: let that tool, or `look/mod_icons.py`, write a second version with the same name into the skin. `CWP_ICONS=<folder>` lets `mod_icons.py` read the originals from another branch that is unpacked there.

Rules that `build.py` and `dds.py` follow by themselves: from 8,192 pixels on a picture is stored as BC7, whose sides must divide by 4, so they are rounded up. Pictures that the game reads frame by frame or shows pixel for pixel keep their exact size and are listed in `EXACT`. A name painted twice stops the build.

Which pictures of the mod have no war room version yet (they show as they are, which is fine for goods, technologies, flags and company badges):

```
cd gfx; comm -23 <(cd interface; find . -name '*.dds' | sort) <(cd skins/cwp_war_room; find . -name '*.dds' | sort)
```

## Sources

The outlines of hands, animals and a few objects in `signs/glyphs*.tsv` come from [game-icons.net](https://game-icons.net) (CC BY 3.0). Each row names its artist. The photographs behind the building prints come from Wikimedia Commons (public domain, CC0, CC BY). `sources.py` puts all of them into `credits.txt`: run it after adding a glyph. All coasts, borders and cities are the mod's own map data, and the flat map is the team's own picture of 2023.
