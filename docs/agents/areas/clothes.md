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
  | our suit, all in one mesh | 6,464 | 11,364 | 2048 | jacket 15, sleeves 13, back 9, tie 19; trousers 12 in front, 7.5 behind, 3 where no camera looks |

- Textures: vanilla's newer coats have 2048, most garments 512. Diffuse in DXT1 or DXT5, normal, properties and masks in DXT5, full mip chain. In the normal map x sits in green and y, negated, in alpha. Properties: green specular, blue metalness, alpha roughness.
- Cloth variety: shader `portrait_attachment_pattern`. Each channel of the masks texture is one of four slots; the second texture layout (one repeat is 54 cm) carries the slot's pattern, and an accessory variation (`gfx/portraits/accessory_variations`) gives weave and dye, multiplied with the painted diffuse. A pattern's properties and shading replace the garment's own. A character draws **one** random number, which picks the row of the colour palette for all four slots, so a row is a combination that goes together.
- Every pattern texture of the game is 512 x 512, DXT5, ten mip levels, and all share one texture array: ours have to be the same. Palettes are 16 wide, plain 32-bit.
- Our suit is painted undyed: red is wool, green the tie, blue the shirt. `cwp_suit_<cloth>` in `accessory_variations/cwp_clothes.txt` has eight palette rows and six pattern sets (plain, club stripe, bands, dots; plain or striped shirt). The plain worsted is our own (coat 01's nap was the measure); stripe and herringbone are vanilla's textures, named by path. Patterns that share a colormask, normal or properties texture name the same file (`OWN` in `dyes.py`), so there are no copies.
- A garment needs an accessory, a gene template that lists it, and an entry in `portrait_modifiers`. Our gene is in a file of its own (`common/genes/cwp_genes_clothes.txt`); vanilla spreads its accessory genes over several files in the same way. Template 0 of the gene is empty, because characters without a modifier get it.

## Making one

Needs Python with `numpy`, `scipy`, `numba`, `pillow` and `trimesh` with `rtree`. `CWP_PORTRAITS` points at the unpacked `game/gfx/models/portraits` (reference snapshots, never in the repo), `CWP_CLOTHES_WORK` at an empty folder outside the repo. About twelve minutes in all, half of it the search for a tight texture layout; every random number has a fixed seed. Run in `tools/3d/clothes`, in this order:

| Step | Command | Does |
|---|---|---|
| 1 | `suit_drape.py` | Cuts the jacket (`form.py`) and lays it on the standing figure (`stand.py`) with a cloth simulation (`drape.py`); then the sleeves once more, three times as fine, with their form and folds (`sleeves.py`, folds settled by `slack.py`) |
| 2 | `suit_parts.py` | Lapels, collar, pockets, buttons, shirt, cuffs, tie, trousers (`trousers.py`, folds settled by `slack.py`) |
| 3 | `pieces.py` | Edges with thickness, the lining inside the skirt, folds and creases (`folds.py`), the grid of the game mesh (`thin.py` for sleeves and trousers) |
| 4 | `gamemesh.py` | Points, texture layout (`layout.py`), bone weights, body shapes |
| 5 | `export.py OUT_DIR` | `.mesh` files and the `.asset` |
| 6 | `bake.py OUT_DIR 2048` | Normal map, properties, masks, painted diffuse (`texels.py`, `occlusion.py`) |
| 7 | `dyes.py MOD_ROOT` | Tie and shirt patterns, colour palettes and `accessory_variations/cwp_clothes.txt` |

To look at the result:

- `gameview.py` draws finished files with a port of the game's portrait shader, in the game's poses, body shapes and cameras. Checked against the shader's source, and its tone curve fitted to pictures of the trial suit in the game: colours of cloth agree closely, skin comes out redder than in the game. `CWP_GARMENTS` names further unpacked folders, to draw vanilla's clothes beside ours. An outfit of vanilla's is waistcoat (which has shirt front and neckwear in it), coat and legwear, without the separate shirt.
- `poke.py ENTITY all` (four minutes) draws 78 poses on 13 builds from six sides, and both wrists and the fork from close by (0, +30, -30 degrees), and counts skin and lower layers that come through. It first lists edges of trousers and cuffs that are open where they should be sewn: that line must say `none`. Skin at the fork must be 0; `wrist > cuff sleeve` is the hand cutting through the cuff and has to stay near 0. Skin close by at the wrists is mostly a fair look into the cuff (worst pose: `emotions_idleScheming`), and `cuff > sleeve` counts the cuff in front of the sleeve's turned hem; so draw the worst poses before changing anything. Run it after every change to shape, weights or body shapes.

Do not pipe a step into `head`: the script dies before it has written its result.

**A new cloth** costs no texture memory: add a line to `SUITS` and `WORN` in `dyes.py` and the name to `CLOTHS` in `export.py`, run steps 5 and 7, and add the accessory and its line in the gene. New ties and shirts go into `OUTFITS` and `SETS`.

The garment's shape and textures are original. The file format needs the game's skeleton (69 bone names and rest positions), and the bone weights and body-shape offsets are computed from the game's body. No Paradox mesh or texture is copied.

## The next garment

Read this before a narrow 1960s suit, a wide 1970s one or a woman's suit. The way was tried once with a narrow suit (not in the repo): narrower lapels, a slim tie, tapered trousers and a jacket 2 cm shorter took changes in three files and went through all steps, bake included, without other edits. `poke.py` found no open edges, no skin at the fork and on the plain build nearly the same counts as for the first suit (705 against 662); the other builds were not run.

**Own folder.** Make `tools/3d/clothes/<garment>/` and copy only the files whose numbers change (table below), always `export.py` (names, folder, list of cloths). Run every step through `run.py`, which takes a file from that folder if it is there and the common one if not: `python3 run.py <garment> suit_drape`, then `suit_parts`, `pieces`, `gamemesh`, `export OUT_DIR`, `bake OUT_DIR 2048`, `poke ENTITY all`. Set `CWP_CLOTHES_WORK` to a folder of its own for each garment. `dyes.py` stays common, because it writes one file for all suits: add the cloths to `SUITS` and `WORN` there.

**Which numbers are the cut.** All in centimetres on the standing figure: x to the wearer's left, y up, z to the back.

| To change | Where |
|---|---|
| Waist, chest, drape, length of the skirt | `form.py`: `SECTION` (half width, front, back, roundness at ten heights), `HEM_Y` |
| Shoulders: width, slope, height of the armhole | `form.py`: `NECK`, `TIP`, `ARMHOLE_*`; chest and shoulder blades `CHEST_Z`, `BACK_Z` |
| Button stance and how far the fronts part | `form.py`: `BREAK_Y`, `BUTTON_Y`, `EDGE_X`, `swing`, `edge_x` (rounding of the corner); second button `LOW_BUTTON_Y` in `suit_parts.py` |
| Lapels and collar | `suit_parts.py`: `GORGE`, `NOTCH`, `POINT`, `TIP2`, `LAPEL_EDGE`; collar width behind: `side` in `lapel_and_collar`; roll line: `roll_x` in `form.py` |
| Pockets | `suit_parts.py`: first lines of `flap` and `welt` |
| Shirt collar, cuff, tie | `suit_parts.py`: `CREST`, `FALL`; `cuff(out=...)`; `half` in `tie_blade` and `tie_knot` |
| Trousers: width, taper, break | `trousers.py`: `CUT`; pressed creases `PRESS`, `SHARP`; flares are only the lower rows of `CUT`, which no portrait camera sees below 53 cm |
| Folds of the trunk | `folds.py`: `FRONT`, `BACK` |
| Sleeve: width and head | `form.py`: `SLEEVE`, `CAP`; the final section and head `sleeves.py`: `FORM`, `HEAD`; shoulder pad `padded` in `suit_drape.py` |
| Folds of the sleeves | `sleeves.py`: `NET` (how the hollows lie), `DEEP`, `LEAN`, `LESS`, `RIDGES` (the drags on the head), `SEED` |
| How cloth round the shoulder follows the arm | `stand.py`: `SHARE` |
| Folds of the trousers | `trousers.py`: `FOLDS` (every fold by hand, for each leg) |
| How much of the folds the mesh has | `SLEEVE_RELIEF` in `pieces.py`, `RELIEF` in `trousers.py` |
| How strongly folds of sleeves and trousers are painted | `bake.py`: `k` and `inner` in `write` |
| Seams, darts, stitching, buttonholes, cuff buttons; fly and pockets of the trousers | `bake.py`: `tailor`; `legwork` |
| Weave, colours, ties, shirts | `dyes.py` |

**Two cuts as a start.**

- Narrow 1960s (tried, values that worked): `HEM_Y` 72.8; `NOTCH` 8.0, 138.4; `POINT` 10.2, 137.4; `TIP2` 9.9, 140.6; in `LAPEL_EDGE` the third to fifth points 1.3 / 4.4 at the same heights and 7.4, 129.6; front of the collar (`front` in `lapel_and_collar`) 10.6, 142.6; `half` of the tie blade 0.85 to 2.5; in `CUT` from 60 cm down the inside 0.4 to 0.8 further out, the outside 0.8 to 1.6 further in, front and back 0.8 to 1.5 closer. Knot and shirt collar were left as they are and should become smaller too.
- Wide 1970s (not tried, a direction only): lapel point 2 cm further out (the sleeve seam is the limit, see `ARMHOLE_*`), a wider collar with it, tie blade 5 to 5.5 half width with a larger knot, shirt collar points longer, waist in `SECTION` closer, skirt fuller, `CUT` close at the thigh and wide below the knee.

**Folds of sleeves and trousers: drawn, then settled.** The folds are laid out first (`sleeves.py`, `trousers.py`), the cloth gets just the length they need, and `slack.py` lets it settle over them with a pull towards the drawn heights. Slack alone, tried twice, gave a smooth balloon with parallel ribs in the crook of the arm. What was learnt:

- Unroll vanilla's sleeves (angle round the arm, cm down it) and the pattern is plain: a staggered net of hollows, as a tube makes that is pushed together. Each has a steep side above (35 to 40 degrees, about 1 cm wide), a crease and a long flat side below, is 7 to 9 cm long, runs out in points, and comes again every 4 to 6 cm down the arm. Front and back have them up to the armhole; outside the first 8 cm stay smooth.
- Draw hollows, not ridges, and let the deeper one count where two overlap: that leaves edges and flat facets. A sum of soft ridges looks like rubber, long level ones like stacked rings, and steeply slanting ones over the crook bring the swirl back (`LESS`).
- The upper arm looks like a ball if its section is an ellipse. Vanilla's is flat outside and behind (`FORM`, the exponent), its shoulder line runs on to a corner (`HEAD`), and a long drag starts at the shoulder point (`RIDGES`).
- The mesh follows only about half of the folds' height, the normal map has all of it (`mesh` of a `Piece`). That keeps outlines calm and takes away the teeth at raised elbows and the slots that opened when the arm lay on the back.
- Pressed trousers have few folds: two or three from the fork over the thigh, a soft one at the hip, one or two at the knee.
- The result hangs on the seed. Try eight for each arm, hanging and crossed, from the front and both three-quarter sides. A warning about cloth folded over is harmless in the crotch seam, anywhere else it is a knot.
- The sleeve settles on the standing figure with slightly bent arms (`FLEX`); drawn folds need no raised arm to appear. Folds of the trousers stay 0.7 cm off the shrunken body (`depth` in `trouser_legs`).
- Where the hanging sleeve touches the back, the baked shadow is a black spot that shows as soon as the arm moves away: `shading` in `bake.py` counts the sleeve there only for a third.
- The balloon had two more causes. The weights went from trunk to arm within 6 cm, so the sleeve head turned as one stiff ball; vanilla takes about 20 cm (`SHARE`, measured on the body and its coats). And the sleeve narrowed too early: vanilla's upper arms are 43 to 37 cm round, ours were 40 to 30, now 42 to 37 and 29 at the end.
- Thin a sleeve with a real price on long edges (`slim=1e-2`). With 2e-4 the steep folds jammed and the smooth cloth was eaten away: edges of 31 cm, 2 cm off the fine cloth, skin on the lower arm. Previews of the fine cloth do not show this; look at the finished mesh.
- Vanilla's folds look lively because they are in the relief **and** in the diffuse: thin light ridges, dark hollows, the inside of the legs a third as bright as the front. Log contrast of the diffuse at 0.5 to 2 cm on thigh and knee: vanilla 0.04 to 0.13, ours 0.06 to 0.11 (first version 0.02 to 0.06).
- A leg is one grid and one net, but four pieces on the texture (`parts`), each with its own density (`TROUSER_DENSITY` in `pieces.py`). Anything measured in texels jumps at their borders, so `limbs` in `bake.py` measures folds on the grid, and `grain` in `gamemesh.py` makes the stripes run on.
- A point of the sleeve's edge that has no partner on the jacket opens a slit when the arm moves. `thin.tube` therefore joins every point it could not take out of the edge to its neighbour.
- The jacket's shadow is only faintly painted on the trousers: a hard edge would stay put while both move.

**What has to move along.** These places repeat a position and do not follow by themselves:

- `HEMS` in `pieces.py` are the rows of the game mesh along the front edge: spread them again when hem or button moves more than about 2 cm.
- The lapel's buttonhole in `tailor` (`11.0, 133.2` to `9.05, 133.9`) has to lie on the lapel; on narrow lapels it drops off, so move it in. The dart (`8.6, 123.5` to `9.4, 93.5`) has to end in the flap.
- The breast pocket's inner end lies under the lapel (`lo0` in `welt`). If lapels get so narrow that it shows, square it off.
- The rest positions of folds in `folds.py` are cm from the front edge and heights: with another button height the folds that start at the button have to move with it.
- A double-breasted front, a coat without lapels or with a centre-back seam of another kind is new code in `form.py`, `pieces.py` (`cover`, `line_up`) and `gamemesh.shapes` (`lies`), not a change of numbers.

**What is tied to the man's body.** For a woman's garment these come first:

- Paths and prefix: `male_body`, `male_head` in `gameview.py` (`BODY`, `HEAD`, `pose_matrices`, `Character`, `fill`), `gamemesh.py` (`body_moves`, `skin`), `suit_drape.py` (`body_under`), `suit_parts.py` (`skin_depth`), `poke.py`; the bone prefix `male_body_rig_01:` in `export.py`. The woman's body has the same points, triangles and 69 bone names, so everything that works through bone names and point numbers carries over. The order of the bones differs from the 27th on, so never carry a bone's number from one body to the other. Her prefix is `female_body_rig_01:`.
- Every number of the cut: her shoulders lie about 10 cm lower and she is narrower. Take level sections of the body first and draw `SECTION`, `ARMHOLE_*`, `CHEST_Z`, `CUT` anew.
- Heights and positions written into code: `SPINE_Y` and the ranges in `torso_weights` and `arm_weights` (`stand.py`), `ARM` and `room` in `suit_drape.py`, the `least`, `hips`, `pit`, `knot` and collar ranges in `gamemesh.shapes`, the stand-in body of `shading` in `bake.py`, `covered` and `CLOSE` in `poke.py`.
- Body shapes: her body has two more, `bust_lift` and `bust_size_min`. Vanilla's women's coats list the usual ones and two for the bust in their entities, `body_bs_bustsizemin` and `body_bs_bustsizemax` (example: `female_coat_european_military_01.asset`); three of the outfits looked at have them.
- A skirt has no fork: leave `trousers.py` out and hang it from the waist as a tube, with weights shared between both thighs.

**Order of work.**

1. Render the vanilla garments that it will be seen beside, same poses and cameras, and write down their points, triangles and px/cm.
2. The cut without folds: change the numbers, run steps 1 to 5 and look at bare geometry (`picture(..., show=1)`) from the front, the side and behind. Do not go on before the silhouette is right.
3. `poke.py ENTITY plain`, then `all`. Mend shape and weights now; later every change costs a new bake.
4. Folds, seams, bake. Look at `show=3` (diffuse alone) and `show=1` (relief alone) apart from each other: faults hide in the sum.
5. Cloths and ties. Then side by side with vanilla at portrait size, at three to four times that and in the poses with raised, crossed and back-held arms.
6. Files of the mod: accessory, gene template line, `portrait_modifiers` entry with its period (trigger on the era), docs.

**Traps already paid for.**

- The hand moves with the wrist bone from about 3 cm before the wrist. Cuffs and sleeve ends need the same share (`with_hand`), and the cuff has to clear the ball of the thumb, not only the wrist.
- The game draws no cloth from behind. Every opening one can look into (cuff, skirt between the legs, collar) needs an inside of its own.
- Trousers: the crotch seam is a curve under the body. Both legs share it as the edge of their grids; two tubes that merely touch leave a hole.
- The stand-in body in `bake.py` must lie wholly inside the clothes. Where it cuts the cloth, the shading shows a dotted dark line. The bake prints a warning; a few hundredths of a centimetre are harmless.
- Body shapes stretch loose ends unevenly. Sleeve end and cuff therefore share one even stretch, measured on both (the cuff is closer to the skin), the pocket flap keeps its length and the tie its width.
- A drawn fold that starts at the outside of the arm and runs level looks like a tuck sewn round the sleeve: let them slant and start softly.
- Pattern textures: 512 x 512, DXT5, ten mips, nothing else (they share one array).
- Vanilla's outfit is waistcoat with shirt front, coat and legwear. The shirt accessory on top of it comes through the coat and makes vanilla look worse than it is.

## What is open

- In game: do our variations load and do ties differ between characters; is the palette read as sRGB, as `gameview.py` assumes (if ties and wool look washed out, it is not); do the trousers show, now that the entry sets no legwear; does the plain weave stay calm when the portrait moves.
- How often it is worn. `cwp_modern_suit_clothes` has weight 4000 and competes with every other entry that is valid for the character. Portraits show officeholders indoors, so the winter overcoats (DLC) are only for western agitators without office, and the executives' fur-lined overcoat (DLC) only for capitalist pops:

  | Character (civilian man, no regional dress) | Share |
  |---|---|
  | Western leader or politician, business leaders included, all year | 4 in 5 |
  | Western agitator in winter with the overcoats (DLC) | 2 in 3 |
  | Western agitator of the trade unions or the rural folk | 1 in 2, in winter 4 in 9 |
  | African, not in business | 2 in 3 |
  | Chinese communist (Zhongshan suit, 20000) | 1 in 6 |
  | South Asian from 1980, not in business (Nehru coat, DLC, 4000) | 4 in 9 |

  With regional dress it is not in the draw at all.
- The trousers have no shoes and the figure then has bare feet. No portrait camera of the game sees lower than 53 cm above the ground; only the main menu's might.
- The sleeves are livelier than coat 01's and `ceo_02`'s, but the fine bright network of `male_civilian_coat_european_02` (shiny cloth) is not reached and hardly fits worsted.
- From three-quarter with crossed arms the sleeve's head is still a little rounder and smoother than on `male_civilian_coat_european_02`, whose fine short creases (under 1.5 cm) in front and behind the upper arm are about twice as steep as ours.
- On the `fat` build the right pocket flap sinks into the skirt in `general_vs_left_saber`, and in `hatmonocle_idle` the thumb goes through the skirt.
- `poke.py` counts 1,019 pixels of skin on the plain build and 1,426 on the fat one, most of it the look into the cuffs, which are still narrower than coat 02's.
- On the heaviest build a patch of skin shows at the armpit when an arm lies on the back (`general_vs_*_caneback`), seen from the side. Vanilla's coats open there too, and wider.
- With the wrist bent far back (`emotions_idleScheming`) the upper side of the cuff slips under the sleeve, and on the `infant` build the wrist touches it.

## Source and licence

`gfx/models/portraits/cwp_clothes/`: original, `tools/3d/clothes`, Cold War Project, the mod's own.

`.claude/rules/gui-gfx.md` still says that new models cannot have skeletons. The trial suit has worked in the game, so that line is wrong and can go.
