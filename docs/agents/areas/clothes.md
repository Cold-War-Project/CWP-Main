# Clothes for characters

How to give characters Cold War clothes. One garment so far: a men's two-button lounge suit (jacket, shirt, long tie) in five cloths. **Untested in game**, and not yet compared side by side with vanilla's coats, whose models were not available when it was made.

## Where the clothes come from now

`gfx/portraits/portrait_modifiers/cwp_clothes.txt` already picks the most modern of vanilla's garments (three-piece suits, khaki service uniforms, greatcoats, the Zhongshan-style tunic). Recombining is used up as a source, apart from small finds. What vanilla has no model for: the two-piece suit with a long tie, the woman's suit, open-collar shirts, battledress and field jackets, camouflage, peaked caps of the period, berets.

## How a garment works in the game

- One `.mesh`, skinned to the body's 69 bones (names carry the prefix `male_body_rig_01:` or `female_body_rig_01:`), four bones a vertex, in the body's bind pose. The game's own poses then move it.
- One extra `.mesh` for each body shape (`fat`, `gaunt`, `infant`, `old`, `thick`, `thin`) with the same vertices moved. The entity's `attribute` lines tie them to the body's sliders.
- Men and women have different bodies and skeletons, so each garment is made once for each.
- `set_tags = "shrink_arms,shrink_chest,shrink_belly"` in `gfx/portraits/accessories` pulls the body in, so that skin does not come through the cloth.
- Budget. Vanilla splits an outfit over garments (estimated from file sizes): coats 1,700 to 3,700 points, shirts about 2,000, neckwear 500 to 900, so coat, shirt and neckwear come to about 6,500 points. Our suit holds all three in one mesh: 4,461 points, 7,834 triangles.
- Textures as on vanilla's best coats: 2048, diffuse in DXT1, normal, properties and masks in DXT5, full mip chain. In the normal map x sits in green and y, negated, in alpha. Properties: green specular, blue metalness, alpha roughness.
- Cloth variety: shader `portrait_attachment_pattern`. The masks texture says where the cloth pattern lies, the second texture layout (one repeat is 54 cm) carries it, and an accessory variation gives weave and dye, multiplied with our painted diffuse. Our `.asset` names vanilla variations of one constant colour each.
- A garment needs an accessory, a gene template that lists it, and an entry in `portrait_modifiers`. Our gene is in a file of its own (`common/genes/cwp_genes_clothes.txt`); vanilla spreads its accessory genes over several files in the same way. Template 0 of the gene is empty, because characters without a modifier get it.

## Making one

Needs Python with `numpy`, `scipy`, `numba`, `pillow` and `trimesh` with `rtree`. `CWP_PORTRAITS` points at the unpacked `game/gfx/models/portraits` (reference snapshots, never in the repo), `CWP_CLOTHES_WORK` at an empty folder outside the repo. About five minutes in all; every random number has a fixed seed. Run in `tools/3d/clothes`, in this order:

| Step | Command | Does |
|---|---|---|
| 1 | `suit_drape.py` | Cuts the jacket (`form.py`) and lays it on the standing figure (`stand.py`) with a cloth simulation (`drape.py`); then the sleeves once more, three times as fine |
| 2 | `suit_parts.py` | Lapels, collar, pockets, buttons, shirt, tie |
| 3 | `pieces.py` | Edges with thickness, folds and creases (`folds.py`), the grid of the game mesh (`thin.py` for the sleeves) |
| 4 | `gamemesh.py` | Points, texture layout (`layout.py`), bone weights, body shapes |
| 5 | `export.py OUT_DIR` | `.mesh` files and the `.asset` |
| 6 | `bake.py OUT_DIR 2048` | Normal map, properties, masks, painted diffuse (`texels.py`, `occlusion.py`) |

To look at the result:

- `gameview.py` draws finished files with a port of the game's portrait shader, in the game's poses, body shapes and cameras. It is somewhat brighter than the game.
- `poke.py ENTITY all` draws 78 poses on 13 builds from six sides and counts skin and lower layers that come through. Some counted pixels are a fair look into an opening, so draw the worst poses before changing anything. Run it after every change to shape, weights or body shapes.

Do not pipe a step into `head`: the script dies before it has written its result.

**A new cloth** on a painted texture that exists costs no texture memory: add a line to `CLOTHS` in `export.py`, run step 5, and add the accessory and its line in the gene.

The garment's shape and textures are original. The file format needs the game's skeleton (69 bone names and rest positions), and the bone weights and body-shape offsets are computed from the game's body. No Paradox mesh or texture is copied.

## What is open

- In game: does the gene load, does the suit follow the body, are colours and exposure right, does the collar fit wide faces, does vanilla's legwear stay under the skirt of the jacket? The suit brings only a small panel of trousers, for the opening below the buttons.
- The weight of `cwp_modern_suit_clothes` is 15000 for the trial, and 1000 when it lands. The DLC coats and the old suit then share the field with it. In the trial it also hides the Zhongshan suit, winter overcoats and executives' coats on most civilian characters.
- Known faults: on the heaviest build a patch of skin shows at the armpit when an arm lies on the back; pocket flaps get squashed on heavy builds.
- Tie and shirt are painted into the diffuse, so there are three ties for five cloths. Accessory variations of our own could dye them separately.

## Source and licence

`gfx/models/portraits/cwp_clothes/`: original, `tools/3d/clothes`, Cold War Project, the mod's own.

`.claude/rules/gui-gfx.md` still says that new models cannot have skeletons. Correct that when a skinned garment has worked in the game.
