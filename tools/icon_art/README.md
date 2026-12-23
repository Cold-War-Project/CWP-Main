# Icon art tools

- `glyph_icons.py <spec> <game-icons checkout> <out dir>`: draws the embossed production method icons from [game-icons.net](https://github.com/game-icons/icons) SVGs. The spec is `production_method_glyphs.txt`: icon name, glyph (`cancel+x` puts x behind a "no" sign), colour, then the production methods (regular expressions) that use it. `feature_glyphs.txt` is the same for mobilization options, laws, treaty articles and new production methods; `own/` holds glyphs drawn for the mod. Sizes per kind are in `SIZE`.
- `ship_silhouettes.py <out dir>`: draws the side view of every ship type and the ship group emblems from scratch, in the vanilla colours per group. A new ship type needs a function there and a line in `MEMBERS`.
- `photo_icon.py <photo> <isnet.onnx> <out.png> [options]`: cuts the subject out of a photo and gives it the technology icons' look (transparent, soft shadow to the lower right). `photo_options.json`, "cutouts", holds the options used for each icon that needed any; the photo for every icon is in `gfx/interface/icons/icon_sources.csv`.
- `building_icon.py` (library): `compose(background(photo, crop), object)` makes a building icon: photo scene, brass frame, the building's good in the lower right corner. "buildings" in `photo_options.json` lists the object on each: `goods/x` is `goods_icons/x.dds`, `invention/x` is `invention_icons/x.dds`, `event/x` is `event_icons/x.dds`, null is none.
- `unit_picture.py <photo> <out.png> [options]`: repaints a photo with brush strokes for the land and air unit pictures (`gfx/unit_illustrations/cwp/`, 512x512). Options per unit are under "unit pictures" in `photo_options.json`.
- `to_dds.py in.png out.dds`: DXT5 with full mipmaps.

Journal entry icons (`event_icons/cwp_*.dds`) are the cut-outs at 150x150; some reuse a technology's picture. `feature-icons.md` lists which icon belongs to which key of a feature, including features still on their own branches.

`controlled_access_highway` is `own/motorway_sign.svg` rendered at 1000 px and given `photo_icon.icon()`'s shadow; `autonomous_swarms` is one cut-out placed three times.

Needs `numpy`, `opencv-python-headless`, `pillow`, `resvg-py`, and for photos `onnxruntime`. Every icon made from someone else's picture gets a row in `gfx/interface/icons/icon_sources.csv` and, unless it is public domain or CC0, its author in `credits.txt`. Accepted licences: public domain, CC0, CC BY and plain attribution. Not share-alike, non-commercial or no-derivatives.
