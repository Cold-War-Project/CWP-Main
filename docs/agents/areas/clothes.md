# Clothes for characters

How to give characters Cold War clothes. Investigation of 2026-12-29 (asked by Jack), with one trial garment: a two-button lounge suit in three cloths. **Untested in game.**

## Where the clothes come from now

`gfx/portraits/portrait_modifiers/cwp_clothes.txt` already picks the most modern of vanilla's garments (three-piece suits, khaki service uniforms, greatcoats, the Zhongshan-style tunic). Recombining is used up as a source, apart from small finds. What vanilla has no model for: the two-piece suit with a long tie, the woman's suit, open-collar shirts, battledress and field jackets, camouflage, peaked caps of the period, berets.

## How a garment works in the game

- One `.mesh`, skinned to the body's 69 bones (names carry the prefix `male_body_rig_01:` or `female_body_rig_01:`), four bones a vertex, in the body's bind pose. The game's own poses then move it.
- One extra `.mesh` for each body shape (`fat`, `gaunt`, `infant`, `old`, `thick`, `thin`) with the same vertices moved. The entity's `attribute` lines tie them to the body's sliders.
- Men and women have different bodies and skeletons, so each garment is made once for each.
- `set_tags = "shrink_arms,shrink_chest,shrink_belly"` in `gfx/portraits/accessories` pulls the body in, so that skin does not come through the cloth.
- Vanilla's coats have about 3,700 vertices (worked out from file sizes). Portrait cameras show the body from the waist or hips up, so trousers matter little.
- A garment needs an accessory, a gene template that lists it, and an entry in `portrait_modifiers`. Our gene is in a file of its own (`common/genes/cwp_genes_clothes.txt`); vanilla spreads its accessory genes over several files in the same way. Template 0 of the gene is empty, because characters without a modifier get it.

## Making one

Needs Python with `bpy` 5.3 (from PyPI), `pillow`, `numpy`, `scipy`, `scikit-image`, `trimesh`, `rtree`, `fast_simplification` and `matplotlib`. `CWP_PORTRAITS` points at the unpacked `game/gfx/models/portraits` (reference snapshots, never in the repo).

| Step | Script in `tools/3d/clothes` |
|---|---|
| Shape | `jacket_shell.py` grows a smooth jacket around the measured body; `suit_parts.py` cuts the opening and adds lapels, collar, pockets, buttons, shirt and tie. Run `suit_parts.py` |
| Bones and body shapes | `fit.py` takes both from the nearest part of the body and smooths them |
| Textures and files | `bake.py OUT_DIR` |
| Look | `look.py OUT_DIR` reads the finished files back and draws them in three of the game's poses, on different bodies |

The garment's shape and textures are original. The file format needs the game's skeleton (69 bone names and rest positions), and the bone weights and body-shape offsets are computed from the game's body. No Paradox mesh or texture is copied.

## Trial garment: what is open

- In game: does the new gene load, does the suit follow the body, are the colours right, does the neck fit wide faces?
- The weight of `cwp_modern_suit_clothes` is 15000 for the trial, and 1000 when it lands. The DLC coats and the old suit then share the field with it. In the trial it also hides the Zhongshan suit, winter overcoats and executives' coats on most civilian characters.
- About 9,600 vertices, more than twice a vanilla coat. Halve it before landing.
- Small faults: the lapel notch is rough, there are small shading specks on the shirt, and the shoulder bulges when the arm is raised.

## Source and licence

`gfx/models/portraits/cwp_clothes/`: original, `tools/3d/clothes`, Cold War Project, the mod's own.

`.claude/rules/gui-gfx.md` still says that new models cannot have skeletons. Correct that when a skinned garment has worked in the game.
