# Officers' uniforms and caps

Read [clothes.md](clothes.md) first: how a garment works in the game, the steps, the traps. This file has only what the officers add. Everything here is **untested in game**; it was compared with vanilla's officers in `gameview.py`, same body, poses, light and cameras.

## What there is

| Garment | Accessories | Points / triangles | Texture |
|---|---|---|---|
| Western tunic, about 1946 to 1990, with shirt, tie and trousers | `cwp_male_officer_tunic_west_01_` + `army_green`, `khaki`, `tropical`, `stone`, `air_force`, `navy`, `white` | 7,236 / 12,398 | 2048 |
| Western peaked cap | `cwp_male_cap_officer_west_01_` + `army_green`, `khaki`, `khaki_red`, `tropical`, `tropical_red`, `stone`, `air_force`, `white` | 948 / 1,505 | 512 |

For comparison, vanilla: a whole US officer (coat, epaulettes, belt, legwear) 5,733 / 8,993 in several 512 textures, its peaked caps 928 to 1,125 / 1,280 to 1,530 at 512, our first suit 6,470 / 11,368.

One mesh serves many armies; cloth and colour tell them apart. Meant for: `army_green` US Army, `khaki` Britain (red collar tabs, gold cord), `tropical` officers after British rule in Africa and on the Indian subcontinent, `stone` France from the 1980s, `air_force`, `navy` and `white` for air forces and admirals. No country's exact insignia: badge, buttons and medal ribbons are invented.

## Wearing one

- Tunics are in the clothes gene: `gene = cwp_modern_clothes`, `template = cwp_male_officer_tunics_west` (index 7).
- Caps have a gene of their own, `cwp_officer_caps` (`common/genes/cwp_genes_officer_caps.txt`), because vanilla's `headgear` gene can only be added to by overwriting its file. An entry that puts a cap on must also set `gene = headgear`, `template = no_headgear`; one entry may hold both blocks.
- Name the exact item with `accessory = ...` beside `gene` and `template`; no ranges are needed.
- The caps set the tag `cap1`, which gives vanilla's hair that fits under a cap.

## How the scripts are laid out

`tools/3d/clothes/officer_shared/` holds what all of them use, `officer_west/` the western tunic, `officer_caps/` all caps.

- `garment.py`: `common(globals(), lines=[(old, new)], NUMBER=value)` runs the common file of the same name with other numbers and with pieces of its text exchanged. An old text that is not there exactly once stops the run, so a change of the common file cannot pass unnoticed.
- `cloths.py`: the colours of the cloths. Tunics and caps both read them, so they match.
- `layout.py`, `occlusion.py`: the common steps, same results, several times faster. `ride.py`: see below.
- A tunic is built like a suit: `run.py officer_west STEP`, with `gamemesh draft` for a quick layout while the shape is not settled.
- Caps: `officer_caps/build.py west MOD_ROOT` (mesh and textures), then `colours.py MOD_ROOT` (palettes, variations). `forms.py` has the shapes as numbers. They are written as functions, not modelled by hand: mesh, texture layout and paint then share one set of coordinates, and a new shape is a line of numbers.

**Slots of the pattern masks.** Tunic: red cloth, green tie, blue shirt, alpha everything with a colour of its own. The alpha pattern repeats once in 54 cm and has four stripes: collar tab, its cord, cuff braid, metal; `gamemesh.py` shifts each trimming into its stripe. Where an army has no tabs or braid they take the cloth's colour and disappear. Cap: red crown, green band, blue piping, alpha strap. Medal ribbons, peak and badge are painted in their final colours.

The game lays the slots over each other in the order red, green, blue, alpha. **Keep each one full under the next**: where a lower one stops at the border of a higher one, a light line shows.

## What was learnt

- **Things that lie on the coat (pockets, flaps, straps, ribbons).** Weights taken from the cloth below are not enough: over a raised thigh a pocket flap sank 2.5 cm into the coat of a heavy man. Two things cured it. The flap's rows and columns lie exactly where the coat's mesh has its own (`on_its_lines` in `pieces.py`), and its weights are solved for over all poses of the game (`ride.py`). Now 0.7 cm at worst, in `general_vs_left_napoleon`.
- **Turned edges** must move exactly like the cloth beside them on every body shape (`turned_edges` in `gamemesh.py`). Moved along their own normals, the front edge stood out from under the lapel on a heavy man.
- Give pockets, flaps, pleats and straps real height in the mesh (0.3 to 0.9 cm). Drawn on, they looked painted.
- Shoulder straps lie a little before the shoulder's crest. Where they really sit, no camera sees the stars.
- Vanilla's uniforms get their look from three things in the diffuse: a light band along every edge, a dark stitched line inside it, a wide warm shade beside seams and pockets (`Paint.rim`, `wide` in `bake.py`).
- Caps hang on `bn_h_head` alone, as two of vanilla's do, and need no body shapes. The crown curves out from the band, has a welt at its widest line and a cloth top that dips to the back; a straight funnel with a flat top looks like a toy.
- A pattern of the masks that is mapped by grid row and column twists stars into whirls: map it by place (`CapTexels.surface`).

## Checks

`poke.py ENTITY all`, skin pixels over 78 poses and six views: plain 821, heavy 1,488, thin 959, old 801, thick 506 (first suit 1,019 and 1,301, vanilla's coat 02 313 and 808, coat 01 1,445 and 3,718). The largest group on heavy men comes from the poses with a cane behind the back.

Only a game launch can settle: how the cloths look in the game's own light, whether hair and hats of other genes stay away while a cap is worn, and whether the caps' gene is read without error lines.
