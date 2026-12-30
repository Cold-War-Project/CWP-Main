# War room skin: the painters

These scripts draw every picture of the war room look: the interface skin (`gfx/skins/cwp_war_room/`), the signs and some pictures that both looks share (below `gfx/interface/`), and the Big Board map (`cwp_board*` in `gfx/map/textures/` and `gfx/models/papermap/`). Nothing in them comes from the game's own art. What the look is, how it is switched and what to do after a game patch: [`docs/agents/areas/war-room-look.md`](../../docs/agents/areas/war-room-look.md).

## Setup

```
python3 -m venv ~/venv && ~/venv/bin/pip install numpy scipy pillow etcpak==0.9.13
```

`etcpak` compresses the large pictures. Newer versions crash on this work; without it everything is written uncompressed, at four times the size.

## Drawing

```
cd tools/war_room_skin
python3 build.py                                  # all pictures of the skin, about five minutes
python3 build.py --only buttons/ tabs/tab_button  # only names that contain one of these
python3 build.py --only cwp_ui/ --out /tmp/try    # somewhere else, to look at it first
python3 build.py --list                           # every name
git show a2e6a55bd:gfx/map/textures/flatmap.dds > /tmp/dark.dds
python3 board.py --dark /tmp/dark.dds --vanilla <game folder>   # the map, its table and the things on it
```

The map itself is the team's own dark map of 2023; the picture is in the history of this repository, and `--dark` names it. `board.py` needs the game folder only for the tools on the table, whose pictures must fit the shapes of the game's models. Delete `__pycache__` before committing.

The currency desk (`cwp_currency_desk/`) has a painter of its own, `tools/currency_desk/draw.py --look war_room` on the money branch (`claude/project-thread-mbyxzz`). The second version of its pictures belongs to that branch, and the one for the shared parts of our own windows (`cwp_ui/`, `look/windows.py`) to `claude/project-thread-h8opmf`: a skin file without an original is a line in the error log.

## What is where

| File | Draws |
|---|---|
| `look/base.py` | Colours, light and materials. Every other module takes them from here |
| `look/frames.py`, `keys.py`, `bars.py`, `edge.py` | Windows, buttons and tabs, bars, the rim of the screen with the clock |
| `stage.py`, `look/parts.py` | A small photo studio: builds a piece from outlines and heights in Blender (`pip install bpy numpy scipy pillow etcpak`, no program to install) and photographs it under the ring of lamps. Only painting such a piece needs Blender, not listing or painting the others |
| `look/dials.py`, `look/chosen.py` | Built that way: steel bezels round charts, signs, faces and goods; the lamp strip on a chosen field and the slider of a scrollbar |
| `look/gauges.py`, `glows.py`, `markers.py`, `war.py` | Instruments, glows, what stands on the map, war screens |
| `look/pictures.py`, `look/pictures_journal.py` | Maps under window titles and above journal entries |
| `look/signs*.py`, `signs/*.tsv` | The ivory signs, the same in both looks: one row in a table for each picture, one short function for each word |
| `look/windows.py` | Shared pictures of the mod's own windows |
| `places.py`, `named_by.tsv` | Who names each picture of the game: a `.gui` file, so that the theme can swap it, or a database or text icon, so that it can't |
| `sources.py` | The artists of the outlines in `credits.txt` |
| `paint.py`, `dds.py` | Shapes, light, noise; reading and writing `.dds` |
| `scene.py`, `gui_sprite.py`, `pdx_gui.py`, `board_preview.py` | Previews: test screens drawn from the real `.gui` files, and the map without the game |
| `shader_check.py`, `fxc.c` | Compiles the map's shaders without the game, see below |

## A new picture

1. **A sign** (icon): add a row to the table in `signs/` that covers its folder: path without `.dds`, width, height, percent of the frame, sign. `factory + arrow!green@tr*50` is a factory with a small green arrow at the top right. The top of `look/signs.py` explains the writing. A new word is a function marked `@sign` that returns a distance.
2. **Anything else:** a function marked `@tex("path/below/gfx/interface.dds")`. A picture of the game takes its size from `vanilla_sizes.tsv`; for others give `size=(w, h)`. With `both=True` it replaces the game's picture in both looks.
3. **A picture that another tool of the mod draws**, like the currency desk: let that tool write a second version with the same name into the skin.

The game swaps a picture only where a `.gui` file names it in plain text. `build.py` looks that up in `named_by.tsv` and leaves everything else out of the skin. What a database names can only be replaced in both looks (`both=True`, written below `gfx/interface/`): all signs, so that a window and the texts in it show the same ones, the maps above journal entries, the room behind a bloc, the seal and the letter signs of diplomacy, the two battle markers. With `--out` it paints everything. After a game patch, or when a new window names a picture for the first time, write the table anew and run `build.py`: `python3 places.py --game <game folder>`. `python3 places.py --check` lists files of the skin that no theme can swap or that have no original, also for new windows of the mod that the table doesn't know yet, and buttons of the lens bar without a sign. Nothing names those pictures: the game takes `icons/lens_toolbar_icons/<key of the diplomatic action>.dds`. `python3 places.py --missing` lists the pictures those windows name that have no war room version: fine for signs, a gap for frames and backgrounds.

Rules that `build.py` and `dds.py` follow by themselves: from 8,192 pixels on a picture is stored as BC7, whose sides must divide by 4, so they are rounded up. Pictures that the game reads frame by frame or shows pixel for pixel keep their exact size and are listed in `EXACT`. A name painted twice stops the build.

A rule for you: a picture that a window lays over another one (`blend_mode` in a `modify_texture`) is taken without its alpha, except for `normal` and `alphamultiply`. To paint "nothing" there, use half grey for `overlay`, white for `multiply` and `darken`, black for the others; `nothing` makes the widget black.

## Checking the shaders

A shader that does not compile leaves the map black, and Vulkan and DirectX have different compilers. `shader_check.py` compiles every effect that carries a line of ours in all quality levels, next to the game's own version: 120 variants in about four minutes. Run it after every change in `gfx/FX/` and after a game patch.

```
apt install glslang-tools spirv-tools wine64 gcc-mingw-w64-x86-64-win32
pip download --platform win_amd64 --only-binary=:all: --no-deps PyQt5-Qt5   # a zip file; take d3dcompiler_47.dll out of it
x86_64-w64-mingw32-gcc -O1 -o fxc.exe fxc.c                                 # the .dll beside it
python3 shader_check.py --game <folder> --fxc fxc.exe
python3 shader_check.py --game <folder> --fxc fxc.exe pdxborder low         # only names with one of these words
```

`<folder>` holds the game's shader files in the game's own folders `game/gfx/FX`, `jomini/gfx/FX` and `clausewitz/gfx/FX`. Without `--fxc` it checks Vulkan alone. What it can't see: whether the engine hands over the flat map, and how anything looks.

## Sources

The outlines of hands, animals and a few objects in `signs/glyphs*.tsv` come from [game-icons.net](https://game-icons.net) (CC BY 3.0). Each row names its artist; `sources.py` puts them into `credits.txt`: run it after adding one. All coasts, borders and cities are the mod's own map data, and the flat map is the team's own picture of 2023.
