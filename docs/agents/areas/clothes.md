# Clothes for characters

How to give characters Cold War clothes. One garment so far: a men's two-button lounge suit (jacket, trousers, shirt, long tie) in five cloths, with ties and shirts that differ from character to character. A first trial version ran in the game without error lines (December 2026); **the present version is untested in game**. It was compared with vanilla's own outfits in `gameview.py`, same body, poses, light and cameras.

## Where the clothes come from now

`gfx/portraits/portrait_modifiers/cwp_clothes.txt` already picks the most modern of vanilla's garments (three-piece suits, khaki service uniforms, greatcoats, the Zhongshan-style tunic). Recombining is used up as a source, apart from small finds. What vanilla has no model for: the two-piece suit with a long tie, the woman's suit, open-collar shirts, battledress and field jackets, camouflage, peaked caps of the period, berets.

## How a garment works in the game

- One `.mesh`, skinned to the body's 69 bones (names carry the prefix `male_body_rig_01:` or `female_body_rig_01:`), four bones a vertex, in the body's bind pose. The game's own poses then move it.
- One extra `.mesh` for each body shape (`fat`, `gaunt`, `infant`, `old`, `thick`, `thin`) with the same vertices moved. The entity's `attribute` lines tie them to the body's sliders.
- Men and women have different bodies and skeletons, so each garment is made once for each.
- `set_tags = "shrink_arms,shrink_chest,shrink_belly,shrink_legs"` in `gfx/portraits/accessories` pulls the body in, so that skin does not come through the cloth.
- Budget (measured in vanilla's files; px/cm is the density on the texture that ships):

  | Garment | Points | Triangles | Texture | px/cm |
  |---|---|---|---|---|
  | `male_coat_ceo_01` | 3,614 | 6,154 | 512 | 2.5 |
  | `male_coat_ceo_02` | 3,960 | 5,970 | 2048 | 14.9 |
  | `male_civilian_coat_european_01` | 1,699 | 2,462 | 512 | 3.6 |
  | `male_civilian_coat_european_02` | 2,504 | 4,230 | 512 | 4.0 |
  | `male_coat_european_greatcoat_01` | 7,281 | 12,224 | 512 | 3.1 |
  | `male_waistcoat_european_01` / `02` / `03` (with shirt front and neckwear) | 2,367 / 1,579 / 1,712 | 3,500 / 2,140 / 2,521 | 512 | 5 |
  | `male_shirt_european_01` | 1,715 | 2,803 | 512 | 6.2 |
  | `male_legwear_european_01` | 2,362 | 3,648 | 512 | 4.2 |
  | coat 01, waistcoat 01 and legwear 01 together | 6,428 | 9,610 | 3 x 512 | |
  | our suit, all in one mesh | 5,013 | 8,826 | 2048 | 9 to 24, trousers 6 |

- Textures: vanilla's newer coats have 2048, most garments 512. Diffuse in DXT1 or DXT5, normal, properties and masks in DXT5, full mip chain. In the normal map x sits in green and y, negated, in alpha. Properties: green specular, blue metalness, alpha roughness.
- Cloth variety: shader `portrait_attachment_pattern`. Each channel of the masks texture is one of four slots; the second texture layout (one repeat is 54 cm) carries the slot's pattern, and an accessory variation (`gfx/portraits/accessory_variations`) gives weave and dye, multiplied with the painted diffuse. A pattern's properties and shading replace the garment's own. A character draws **one** random number, which picks the row of the colour palette for all four slots, so a row is a combination that goes together.
- Every pattern texture of the game is 512 x 512, DXT5, ten mip levels, and all share one texture array: ours have to be the same. Palettes are 16 wide, plain 32-bit.
- Our suit is painted undyed: red is wool, green the tie, blue the shirt. `cwp_suit_<cloth>` in `accessory_variations/cwp_clothes.txt` has eight palette rows and six pattern sets (plain, club stripe, bands, dots; plain or striped shirt). Weaves of the wool are vanilla's textures, named by path.
- A garment needs an accessory, a gene template that lists it, and an entry in `portrait_modifiers`. Our gene is in a file of its own (`common/genes/cwp_genes_clothes.txt`); vanilla spreads its accessory genes over several files in the same way. Template 0 of the gene is empty, because characters without a modifier get it.

## Making one

Needs Python with `numpy`, `scipy`, `numba`, `pillow` and `trimesh` with `rtree`. `CWP_PORTRAITS` points at the unpacked `game/gfx/models/portraits` (reference snapshots, never in the repo), `CWP_CLOTHES_WORK` at an empty folder outside the repo. About five minutes in all; every random number has a fixed seed. Run in `tools/3d/clothes`, in this order:

| Step | Command | Does |
|---|---|---|
| 1 | `suit_drape.py` | Cuts the jacket (`form.py`) and lays it on the standing figure (`stand.py`) with a cloth simulation (`drape.py`); then the sleeves once more, three times as fine |
| 2 | `suit_parts.py` | Lapels, collar, pockets, buttons, shirt, tie, trousers (`trousers.py`) |
| 3 | `pieces.py` | Edges with thickness, folds and creases (`folds.py`), the grid of the game mesh (`thin.py` for the sleeves) |
| 4 | `gamemesh.py` | Points, texture layout (`layout.py`), bone weights, body shapes |
| 5 | `export.py OUT_DIR` | `.mesh` files and the `.asset` |
| 6 | `bake.py OUT_DIR 2048` | Normal map, properties, masks, painted diffuse (`texels.py`, `occlusion.py`) |
| 7 | `dyes.py MOD_ROOT` | Tie and shirt patterns, colour palettes and `accessory_variations/cwp_clothes.txt` |

To look at the result:

- `gameview.py` draws finished files with a port of the game's portrait shader, in the game's poses, body shapes and cameras. Checked against the shader's source, and its tone curve fitted to pictures of the trial suit in the game: colours of cloth agree closely, skin comes out redder than in the game. `CWP_GARMENTS` names further unpacked folders, to draw vanilla's clothes beside ours. An outfit of vanilla's is waistcoat (which has shirt front and neckwear in it), coat and legwear, without the separate shirt.
- `poke.py ENTITY all` draws 78 poses on 13 builds from six sides and counts skin and lower layers that come through. Some counted pixels are a fair look into an opening, so draw the worst poses before changing anything. Run it after every change to shape, weights or body shapes.

Do not pipe a step into `head`: the script dies before it has written its result.

**A new cloth** costs no texture memory: add a line to `SUITS` and `WORN` in `dyes.py` and the name to `CLOTHS` in `export.py`, run steps 5 and 7, and add the accessory and its line in the gene. New ties and shirts go into `OUTFITS` and `SETS`.

The garment's shape and textures are original. The file format needs the game's skeleton (69 bone names and rest positions), and the bone weights and body-shape offsets are computed from the game's body. No Paradox mesh or texture is copied.

## What is open

- In game: do our variations load and do ties differ between characters; is the palette read as sRGB, as `gameview.py` assumes (if ties and wool look washed out, it is not); do the trousers show, now that the entry sets no legwear.
- `cwp_modern_suit_clothes` has weight 1000, the same as the older lounge suit. A western politician wears it in one case of two (one of three in winter, with the overcoats), a business character in one of four (executives' coats 2000), a Chinese communist in one of seven (Zhongshan suit 5000).
- The trousers have no shoes and the figure then has bare feet. No portrait camera of the game sees lower than 53 cm above the ground; only the main menu's might.
- On the heaviest build a patch of skin shows at the armpit when an arm lies on the back, seen from the side. Vanilla's coats open there too, and wider.

## Source and licence

`gfx/models/portraits/cwp_clothes/`: original, `tools/3d/clothes`, Cold War Project, the mod's own.

`.claude/rules/gui-gfx.md` still says that new models cannot have skeletons. The trial suit has worked in the game, so that line is wrong and can go.
