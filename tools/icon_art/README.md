# Icon art tools

- `glyph_icons.py <spec> <game-icons checkout> <out dir>`: draws the embossed production method icons from [game-icons.net](https://github.com/game-icons/icons) SVGs. The spec is `production_method_glyphs.txt`: icon name, glyph (`cancel+x` puts x behind a "no" sign), colour, then the production methods (regular expressions) that use it.
- `to_dds.py in.png out.dds`: DXT5 with full mipmaps.

Needs `numpy`, `opencv-python-headless`, `pillow`, `resvg-py`. Every icon made from someone else's picture gets a row in `gfx/interface/icons/icon_sources.csv` and its author in `credits.txt`.
