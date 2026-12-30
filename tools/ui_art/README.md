# Interface pictures

Scripts that model, render and write the small pictures under `gfx/interface/cwp_ui/` (all folders except `world/`). Everything is built from code: no downloaded models, textures, photos or emblems, and nothing is taken from the game's own files. The one exception is two sheets of national flags, `poles/flags.dds` and `nations/flags.dds`, from the open collection `flag-icons` (MIT license, its text lies beside each sheet and in the mod's `credits.txt`).

## Render again

```
pip install --target <folder> bpy          # Blender as a Python package; numpy, Pillow and OpenCV are needed too
tools/ui_art/all.sh <folder> [raw folder]  # everything, about 15 minutes on four free cores
```

One picture: run its Blender script with a name, then the build step for its group.

```
PYTHONPATH=<folder> python3 -B tools/ui_art/sidebar.py --raw <raw folder> --res 448 --samples 96 orgs
python3 -B tools/ui_art/build.py --raw <raw folder> sidebar
python3 -B tools/ui_art/sheet.py --to <raw folder>      # contact sheets on slate and black
```

Colours, contrast, halo and size can be changed in `build.py` and `post.py` without Blender, as long as the raw renders are kept. They are not committed.

## Files

| File | What it does |
|---|---|
| `bl.py` | Blender helpers: light, painted-metal materials, modelling, render to a raw `.npz` |
| `sidebar.py` `lamps.py` `button.py` `clock.py` `portrait.py` | the models, one script for each group; the lit glass of the lamps and the hands and glass of the clock are drawn there in two dimensions |
| `head.py` | the frame of the title bar of every wide window and the globe for that bar, each in both looks (numpy and Pillow, writes the textures itself; the globe is cut from the finished picture for the sidebar) |
| `room.py` | the crisis room: hall, ring of light, table and telephone, rendered as layers of one picture, and its textures |
| `marks.py` | flat signs for the world map, drawn with Pillow |
| `figures.py` | the small missiles, aircraft, tanks, soldiers and ships of the window "The Military Balance", full and as empty outlines; its sign, the flag pin, the signs for a bomb, a rival and trouble, and the line of light. Pillow only, writes the textures itself |
| `poles.py` | the window "The Winds of Change": sky and parade ground, darkness, beam, poles, folds of a flag, signs for its keys (Pillow only, writes the textures itself); with `--flags` the sheet of flags and the script that knows their places, from the list `poles_flags.tsv` |
| `bloc.py` | the window "Eastern Bloc": the square at night, crowds in four sizes, a tank, the border in three states, the hole in a flag, signs for its keys (Pillow only, writes the textures itself; shares its noise with `poles.py`) |
| `nations.py` | the window "The National Question": the stone wall, the light, the rod and shadow of a flag, the cloth that comes off in five steps (a mask for the flag on top, and the rolled cloth over it), its signs (Pillow only, writes the textures itself); with `--flags` the sheet of flags and the script that knows their places, from the list `nations_flags.tsv` |
| `post.py` | tone curve, brush dabs, dark contour, halo, scaling |
| `dds.py` | writes uncompressed 32-bit DDS with all mipmaps; `python3 dds.py <files>` checks files |
| `bc7.py` | writes large pictures as BC7, a quarter of the size; `python3 bc7.py <files>` checks files |
| `build.py` | raw renders to textures |
| `sheet.py` | contact sheets |
| `all.sh` | runs all of it |

## Rules for new pictures

- The texture is twice the size on a 1080p screen. Look at the result at half size before keeping it.
- Light comes from straight above and slightly in front: bright upper edges, dark lower edges, shadow falls down.
- Transparent background, one soft dark halo of about 5 texture pixels, as the game's own icons have. On a 76x76 sidebar texture the object itself is 42 to 52 pixels wide; larger ones run over the rim of the round button.
- Strong outline, few parts, thick lines: a wire needs at least 2 texture pixels.
- The round buttons are green: green objects vanish on them.
- Textures of one group stack exactly: the layers of a lamp or of the clock share size and centre.
- Files appear under their final name only when they are complete (`dds.write`).

## Layers

- **Lamp:** `glow_<colour>` (128x128, behind or above, any size), `socket`, then `<colour>` (lit glass only, 64x64, opaque, covers the dark glass). The colours differ in their cut as well: green a ring, amber two bars, blue a diamond; red and white are plain (a cross would read as "no").
- **Button:** `cover_strip` has 8 frames of 112x112 from left to right, cover closed to open. The plate lies at the same place in every frame (19 to 93 across, 42 to 109 down); the free space above it is for the open cover. The large pictures (480x480) have the plate at 81 to 399 across, 182 to 465 down.
- **Clock:** `face`, `hour`, one frame of `minute_strip` (18 frames of 148x148; frame 1 = 17 minutes to midnight, frame 18 = midnight), `glass`.
- **Portrait:** the picture, `frame` above it. `mask` is the opening of the frame (white, transparent outside) for cutting a square portrait to the shape of the frame. `empty` and `silhouette` are already cut.
- **Crisis room:** layers of one picture of 620x600, seen from one place. `hall` (the whole picture), `alarm` over it (the same hall in red light, fades in and out), the live map at 8, 12 (545x241), `light` at line 216, the two faces, `table` at line 400, `shade` over the shoulder on the right, `shade_left` (72x180 at 0, 420) between the face on the left and the table, against coats that would hang down beside it. From x 562 on the event's text covers the picture, which fades out there.
- **Marks:** white with a dark edge; the game multiplies them with a colour.
- **Figures:** white as well, facing right, tall ones 48x92 and wide ones 100x64. The frames of one file are looks of different times, from old to new: 2 warheads, 3 aircraft, 3 tanks, 2 warships.
