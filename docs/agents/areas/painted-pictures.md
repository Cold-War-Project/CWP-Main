# Painted pictures

State pictures and company backgrounds painted from the mod's own 3D models (2026-12-23). Everything in them is original: models from `gfx/models`, small shapes built in the scene scripts, shaders and random strokes. No photos, outside art, generated images, real people, insignia or brand names.

Jack's choice: these scenes are for the smaller background pieces (states, companies). Loading screens and event pictures come from elsewhere, so the ten loading-screen scenes in `tools/3d/loading_scenes.py` only serve as material here.

- To make one: `blender --background --factory-startup --python tools/3d/pictures.py -- <name>`. The table `PICTURES` in that script has every name with its file, size and look; companies are `company_<business>`, such as `company_steel`. Add `draft <out.png>` for a quick look. Give an output folder instead to get the `.dds` and a `.png` there; without one, only the `.dds` is written, in its place in the mod.
- Scenes: `picture_scenes.py` (states), `company_scenes.py` (companies). `loading_screen.py` renders them with Cycles and lays the brush strokes.

## State pictures

`gfx/state_pictures/{docks,ocean,urban_african,urban_arabic,urban_asian,urban_european,urban_latin_american}.dds`: 1020 x 500, DXT5, no mipmaps. The other pictures in that folder are not from here.

## Company backgrounds

`gfx/interface/icons/company_icons/company_backgrounds/comp_illu_cwp_<business>.dds`: 1028 x 496, DXT5, mipmaps. One for each line of business, dim and with an empty left side like vanilla's, because the panel's text lies on top. The fill is a neutral grey with fine grain; without both, DXT5 shows coloured bands in the fade. Every company in `common/company_types` uses one, normally that of its first building type. Exceptions are companies better known for something else: Rolls-Royce (aircraft), Olivetti (electronics), Brown Boveri and ASEA (power), Saint-Gobain (chemicals).

A new company picks the nearest business: `aircraft`, `armaments`, `chemicals`, `computers`, `electronics`, `finance`, `fishing`, `food`, `forestry`, `grain`, `laboratory`, `livestock`, `machinery`, `media`, `mining`, `oil`, `plantation`, `power`, `railways`, `shipyard`, `steel`, `telecom`, `textiles`, `vehicles`.

## Not in the mod yet

`PICTURES` also lists ten pictures for diplomatic plays, war results, units and military panels (`opening_moves` to `stealth_aircraft`). The files in the mod under those names are not from here; running one of these names without an output folder replaces them.
