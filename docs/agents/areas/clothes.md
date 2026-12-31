# Clothes for characters

How to give characters Cold War clothes. Two garments so far, both men's two-button lounge suits (jacket, trousers, shirt, long tie in one mesh), with ties and shirts that differ from character to character:

- `cwp_male_suit_two_button_01`, 1940s and 1950s, five cloths. Seen in the game on 13 leaders without error lines (December 2026). Its sleeves have been made calmer since: **untested in game**.
- `cwp_male_suit_narrow_01`, about 1958 to 1968, six cloths: narrow lapels with a high notch, slim tie, white handkerchief in the breast pocket, shorter and slimmer. **Untested in game**.

Both were compared with vanilla's own outfits in `gameview.py`, same body, poses, light and cameras.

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
  | our first suit, all in one mesh | 6,470 | 11,368 | 2048 | jacket 15, sleeves 13, back 9, tie 19; trousers 12 in front, 7.5 behind, 3 where no camera looks |
  | our narrow suit, all in one mesh | 6,456 | 11,288 | 2048 | jacket 16, sleeves 14, back 10, lapel 18, tie 20; trousers 12.5 in front, 8 behind, 3.5 where no camera looks |

- Textures: vanilla's newer coats have 2048, most garments 512. Diffuse in DXT1 or DXT5, normal, properties and masks in DXT5, full mip chain. In the normal map x sits in green and y, negated, in alpha. Properties: green specular, blue metalness, alpha roughness.
- Cloth variety: shader `portrait_attachment_pattern`. Each channel of the masks texture is one of four slots; the second texture layout (one repeat is 54 cm) carries the slot's pattern, and an accessory variation (`gfx/portraits/accessory_variations`) gives weave and dye, multiplied with the painted diffuse. A pattern's properties and shading replace the garment's own. A character draws **one** random number, which picks the row of the colour palette for all four slots, so a row is a combination that goes together.
- Every pattern texture of the game is 512 x 512, DXT5, ten mip levels, and all share one texture array: ours have to be the same. Palettes are 16 wide, plain 32-bit.
- Our suits are painted undyed: red is wool, green the tie, blue the shirt, alpha the handkerchief (always white). `cwp_suit_<cloth>` in `accessory_variations/cwp_clothes.txt` has eight palette rows and six pattern sets (plain, club stripe, bands, dots; plain or striped shirt), `cwp_suit_narrow_<cloth>` four quieter ones (plain, knitted, fine stripes, small squares). The plain worsted (coat 01's nap was the measure), the sharkskin and the glen check are our own; stripe and herringbone are vanilla's textures, named by path. Patterns that share a colormask, normal or properties texture name the same file (`OWN` in `dyes.py`), so there are no copies.
- A garment needs an accessory, a gene template that lists it, and an entry in `portrait_modifiers`. Our gene is in a file of its own (`common/genes/cwp_genes_clothes.txt`); vanilla spreads its accessory genes over several files in the same way. Template 0 of the gene is empty, because characters without a modifier get it; `cwp_male_suits` is 1, `cwp_male_suits_narrow` 2.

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
- `blender_preview.py ENTITY --pose idle8_1 --shape fat=1 --out x.png` draws front, both three-quarters, side and back with vanilla's coat in a second row, in Blender on the graphics card: about 35 seconds for ten pictures. `--clay` shows shape and relief alone, `--zoom`, `--lift` and `--views` go closer. It takes files, pose, lights and tone curve from `gameview.py`, but traces light and shadow and leaves out the weave's own relief: for quick looks at shape and folds, while `gameview.py` stays the measure. Cloth seen from behind is left out for the camera and, as seen from the light, for shadows; a hole or black patch that `gameview.py` does not show is the preview's fault. Needs Blender (tried with 5.3); `CWP_BLENDER` names it if it is not found.
- `poke.py ENTITY all` (four minutes) draws 78 poses on 13 builds from six sides, and both wrists and the fork from close by (0, +30, -30 degrees), and counts skin and lower layers that come through. `shirt through the jacket` counts, close to the neck, shirt that the jacket hides on the standing figure (first suit 0 plain and 5 fat; the narrow suit had 46 and 3,012 before it was mended). It first lists edges of trousers and cuffs that are open where they should be sewn: that line must say `none`. Skin at the fork must be 0; `wrist > cuff sleeve` is the hand cutting through the cuff and has to stay near 0. Skin close by at the wrists is mostly a fair look into the cuff (worst pose: `emotions_idleScheming`), and `cuff > sleeve` counts the cuff in front of the sleeve's turned hem; so draw the worst poses before changing anything. Run it after every change to shape, weights or body shapes.

Do not pipe a step into `head`: the script dies before it has written its result.

**On Windows** the tools run as they are, and `CWP_PORTRAITS` may point at the installed game (read only) instead of an unpacked copy. Blender's own `python.exe` makes a virtual environment for the packages (`-m venv FOLDER`), if no other 64-bit Python is there. Between folders in `CWP_GARMENTS` stands `;`, because `:` is part of a path; on Linux it stays `:`. A script of your own that calls `gamemesh.py` or `layout.pack` needs its `if __name__ == "__main__":`, since Windows starts every worker process anew. A garment built on one system does not come out byte for byte on another: the first suit rebuilt on Windows has the same number of points and triangles, but `thin.py` keeps other points, so 11 in 100 triangles and the whole texture layout differ. Compare "byte for byte" only on the machine that built both, and do not commit a rebuild of a finished suit without need.

**On a shared machine** set `CWP_CLOTHES_THREADS=5`: no tool then uses more than five processor threads or worker processes. Without it they take all.

**A new cloth** costs no texture memory: add a line to `SUITS` and `WORN` in `dyes.py` and the name to `CLOTHS` in the garment's `export.py`, run steps 5 and 7, and add the accessory and its line in the gene. New ties and shirts go into `OUTFITS` and `SETS` (narrow suit: `NARROW`).

The garment's shape and textures are original. The file format needs the game's skeleton (69 bone names and rest positions), and the bone weights and body-shape offsets are computed from the game's body. No Paradox mesh or texture is copied.

## The next garment

Read this before a wide 1970s suit or a woman's suit. The narrow suit was made from the first one this way: its folder `tools/3d/clothes/narrow/` holds numbers, and in `pieces.py`, `gamemesh.py` and `bake.py` a few functions of its own.

**Own folder.** Make `tools/3d/clothes/<garment>/` with a file for each common file whose numbers change (table below), always `export.py` (names, folder, list of cloths, name of the variations). Such a file is one call: `like(globals(), HEM_Y=74.6, CHEST_X=lambda x: 0.98 * x)` runs the common file of the same name as if these constants stood there, so everything worked out from them follows; a function is given the common value. Setting a constant after the call changes only what reads it later, so do not. Run every step through `run.py`, which takes a file from that folder if it is there and the common one if not: `python3 run.py <garment> suit_drape`, then `suit_parts`, `pieces`, `gamemesh`, `export OUT_DIR`, `bake OUT_DIR 2048`, `poke ENTITY all`. Set `CWP_CLOTHES_WORK` to a folder of its own for each garment. `dyes.py` stays common, because it writes one file for all suits: add the cloths to `SUITS` and `WORN` there. After a change to a common file rebuild the finished garments and compare: they must come out byte for byte the same.

**Which numbers are the cut.** All in centimetres on the standing figure: x to the wearer's left, y up, z to the back.

| To change | Where |
|---|---|
| Waist, chest, drape, length of the skirt | `form.py`: `SECTION` (half width, front, back, roundness at ten heights), `HEM_Y` |
| Shoulders: width, slope, height of the armhole | `form.py`: `NECK`, `TIP`, `ARMHOLE_*`; chest and shoulder blades `CHEST_*`, `BACK_*`; pad `PAD` in `suit_drape.py` |
| Button stance and how far the fronts part | `form.py`: `BREAK_Y`, `BUTTON_Y`, `EDGE_X`, `SWING`, `CORNER` (rounding of the corner); second button `LOW_BUTTON_Y` in `suit_parts.py` |
| Lapels and collar | `suit_parts.py`: `GORGE`, `NOTCH`, `POINT`, `TIP2`, `LAPEL_EDGE`, `COLLAR_FRONT`, `COLLAR_EDGE`; roll line: `roll_x` in `form.py` |
| Pockets, handkerchief | `suit_parts.py`: `FLAP`, `WELT`, `SQUARE` (`None`: no handkerchief) |
| Shirt collar, cuff, shirt front, tie | `suit_parts.py`: `CREST`, `FALL`; `CUFF`; `SHIRT`; `KNOT`, `BLADE` |
| Trousers: width, taper, break | `trousers.py`: `CUT`; pressed creases `PRESS`, `SHARP`; flares are only the lower rows of `CUT`, which no portrait camera sees below 53 cm |
| Folds of the trunk | `folds.py`: `FRONT`, `BACK` |
| Sleeve: width and head | `form.py`: `SLEEVE`, `CAP`; the final section and head `sleeves.py`: `FORM`, `HEAD` |
| Folds of the sleeves | `sleeves.py`: `NET` (how the hollows lie), `DEEP`, `LEAN`, `LESS`, `RIDGES` (the drags on the head), `SEED` |
| How cloth round the shoulder follows the arm | `stand.py`: `SHARE` |
| Folds of the trousers | `trousers.py`: `FOLDS` (every fold by hand, for each leg) |
| Inner side of the fronts; inside of the shirt's collar band | `FACING` in `pieces.py`, `BAND_DEEP` in `suit_parts.py`. Both are off in the first suit and on in the narrow one |
| Points and triangles spent on sleeves and trousers | `SLEEVE_TRIANGLES`, `TROUSER_TRIANGLES` in `pieces.py` |
| How much of the folds the mesh has | `SLEEVE_RELIEF` in `pieces.py`, `RELIEF` in `trousers.py` |
| How strongly folds of sleeves and trousers are painted | `bake.py`: `k` and `inner` in `write` |
| Seams, darts, stitching, buttonholes, cuff buttons; fly and pockets of the trousers | `bake.py`: `DART`, `LAPEL_HOLE`, `CUFF_BUTTONS`, `tailor`; `legwork` |
| Weave, colours, ties, shirts | `dyes.py` |

**A wide 1970s cut** (not tried, a direction only): lapel point 2 cm further out (the sleeve seam is the limit, see `ARMHOLE_*`), a wider collar with it, tie blade 5 to 5.5 half width with a larger knot, shirt collar points longer, waist in `SECTION` closer, skirt fuller, `CUT` close at the thigh and wide below the knee.

**Folds of sleeves and trousers: drawn, then settled.** The folds are laid out first (`sleeves.py`, `trousers.py`), the cloth gets just the length they need, and `slack.py` lets it settle over them with a pull towards the drawn heights. Slack alone, tried twice, gave a smooth balloon with parallel ribs in the crook of the arm. What was learnt:

- Unroll vanilla's sleeves (angle round the arm, cm down it) and the pattern is plain: a staggered net of hollows, as a tube makes that is pushed together. Each has a steep side above (35 to 40 degrees, about 1 cm wide), a crease and a long flat side below, is 7 to 9 cm long, runs out in points, and comes again every 4 to 6 cm down the arm. Front and back have them up to the armhole; outside the first 8 cm stay smooth.
- Draw hollows, not ridges, and let the deeper one count where two overlap: that leaves edges and flat facets. A sum of soft ridges looks like rubber, long level ones like stacked rings, and steeply slanting ones over the crook bring the swirl back (`LESS`).
- The upper arm looks like a ball if its section is an ellipse. Vanilla's is flat outside and behind (`FORM`, the exponent), its shoulder line runs on to a corner (`HEAD`), and a long drag starts at the shoulder point (`RIDGES`).
- The mesh follows only about half of the folds' height, the normal map has all of it (`mesh` of a `Piece`). That keeps outlines calm and takes away the teeth at raised elbows and the slots that opened when the arm lay on the back.
- Pressed trousers have few folds: two or three from the fork over the thigh, a soft one at the hip, one or two at the knee.
- Worsted wants calmer sleeves than coat 02. The first version was called creased in the game, where the light falls harder than in `gameview.py`: aim for sleeves that look slightly too quiet in the preview. A third less depth and a quarter less paint did it, with the crook's folds kept.
- A hollow of the net must not meet a drawn fold: at the narrow suit's right elbow the two together made a black slot (`DEEP` weakens the net there). Drawn deeper than about 0.1 cm, the break at the elbow is a short dark dash on a hanging arm even at 300 pixels; the crossed arm keeps enough folds without it.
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

- `LAPEL_HOLE` has to lie on the lapel, on narrow lapels it drops off. `DART` has to end in the flap. The breast pocket's inner end lies under the lapel; if it shows, set the last number of `WELT` to 0 and move the pocket out.
- A sleeve that starts further in ends higher on the arm. Measure where sleeve and cuff end against the wrist (first suit 0.9 cm before and 0.5 past it, narrow suit 1.5 before and 0.5 past) and move the last point of `SLEEVE`.
- The stand-in body of the bake (`PLAIN` in `bake.py`) has to stay inside: slim trousers got black spots at the knee from it.
- `HEMS` (rows of the mesh along the front edge), the tie's depth and the folds that start at the button follow `HEM_Y`, `BREAK_Y` and `BUTTON_Y` by themselves.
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
- The game draws no cloth from behind. Every opening one can look into (cuff, skirt between the legs, collar, the gap behind a lapel) needs an inside of its own. To find the gaps, draw the suit once as the game does and once with the back faces too, and compare.
- Trousers: the crotch seam is a curve under the body. Both legs share it as the edge of their grids; two tubes that merely touch leave a hole.
- The stand-in body in `bake.py` must lie wholly inside the clothes. Where it cuts the cloth, the shading shows a dotted dark line. The bake prints a warning; a few hundredths of a centimetre are harmless.
- Body shapes stretch loose ends unevenly. Sleeve end and cuff therefore share one even stretch, measured on both (the cuff is closer to the skin), the pocket flap keeps its length and the tie its width.
- A drawn fold that starts at the outside of the arm and runs level looks like a tuck sewn round the sleeve: let them slant and start softly.
- Narrow lapels uncover the shirt front, and skin beside it. Do not widen it for that: out to 17.6 cm (second number of `SHIRT`) it came through the jacket at the shoulder of a raised arm, 14.2 cm is safe. Lift its hidden part off the chest instead (`between` in `narrow/pieces.py`).
- Skin through the jacket beside the neck, on the fat build with arms forward or raised: the jacket followed the collarbone less there (0.6) than skin and vanilla's coats do (0.85). `torso_weights` in `narrow/gamemesh.py` gives it more, which took that skin from 1,676 pixels close by to 45. The first suit has the old weights, and some skin there on the fat build.
- The jacket's collar rides on the upper part of the shirt's; a fat neck pushes the shirt's edge out further than that, so it came through. `shapes` in `narrow/gamemesh.py` draws hidden shirt in again on every body shape. On the fat one it first presses front and back in under the jacket's collar, because their large triangles came through it as black patches; doing that on the other shapes brings the shirt out.
- A pocket flap stands off the jacket, and at the outline one sees the background under it: `foot` in `narrow/pieces.py` runs its edge down into the cloth.
- A garment's own file can replace a function of the common one, but the common file runs its last block inside `like`, too early for that. So import the module first and run its main from there, as `narrow/bake.py` does.
- An inner piece that shares its edge with an outer one (`FACING`) must not be welded to it in `gamemesh.shapes`: it held the front edge back on the fat body, the fronts gaped at the button and bare skin showed. And it has to be made after `cover`, which moves the right front, or its shadow is baked into the left one as a black fleck. Look at the button close by, on the fat build too.
- `poke.py` takes the entity from the repo first. To test a build that lies elsewhere, copy it in before.
- The handkerchief needs the same columns as the welt it stands in, or the welt cuts it.
- A strong sheen on dark wool looks like leather.
- Pattern textures: 512 x 512, DXT5, ten mips, nothing else (they share one array).
- Vanilla's outfit is waistcoat with shirt front, coat and legwear. The shirt accessory on top of it comes through the coat and makes vanilla look worse than it is.

## Pieces worn on the head

For glasses and hats alike; compared with vanilla's files on disk; the glasses and hats themselves are not yet seen in the game.

- The accessory has `shared_pose_entity = head`; the mesh carries all 61 bones of the head in the head's order. Name them with the prefix `male_head_rig_01:` or `female_head_rig_01:`, as about nine in ten of vanilla's head pieces do. The boater, the pith helmets and other hats of vanilla have bare names and are attached the same way, so a missing prefix alone hides nothing; adding it did not make the hair visible either.
- `python3 tools/3d/clothes/check_head_bones.py` compares names, order, parents and rest places with vanilla's, letter by letter. Run it after every build: the preview finds bones by the bare name and cannot show a wrong one.
- In `portrait_modifiers` hand out a gene of our own with `mode = add`. Vanilla has `replace` only for hairstyles, beards and moustaches, which are in the DNA of every ethnicity. With `replace` a gene of our own shows nothing, not even with a model of vanilla's; with `add` it shows (seen in the game on 31 December 2026, hair branch).

## Glasses

Five pairs of the period, each in a man's and a woman's size, made in `tools/3d/clothes/glasses`. **Untested in game.**

**Who wears them:** `portrait_modifiers/cwp_eyewear.txt`, a group of its own, so medals and sashes in `cwp_accessories.txt` do not take the glasses off. Vanilla's pairs are no longer handed out. People with one of the traits `erudite`, `literary`, `engineer` or `master_bureaucrat` wear them, as before (no soldiers, no monarchs among the men, nobody historical), and no DLC is needed. The mixture follows the date: `postwar` to 1965, `seventies` 1966 to 1980, `eighties` 1981 to 2000, and `postwar` again from 2001, for want of a thin modern pair. (The highest weight wins here too: exactly one entry for everybody, the mixture inside the template.) Then 20 leaders by `has_template`, only in years around dated photographs of them (Wikimedia Commons, looked at, not copied; the years stand at each entry):

- horn-rimmed: Goldwater, Kissinger, Rockefeller, Allende, Kekkonen, Kreisky, Begin, Honecker, Mobutu, Tariq Aziz; browline: Malcolm X, Lumumba, Andropov, Tunku Abdul Rahman; tinted: Jaruzelski, Pinochet (September 1973 to 1974 only), Kim Jong Il (1995 to 1999); metal aviators: Kohl (1983 to 1994), Kim Jong Il from 2000; large square: Andreotti, Jiang Zemin.
- Left out: Gaddafi (most photos without), Husák, Senghor, Hatta, Natsir and Onn Jaafar (round or metal frames we do not have), Suslov, Wehner and others whose photos nobody has looked at.

| Template of the gene `cwp_eyewear` | What | Points / triangles |
|---|---|---|
| 1 `cwp_eyewear_horn_rimmed` | thick black plastic, every fourth one tortoiseshell | 952 / 1,256 |
| 2 `cwp_eyewear_browline` | black brow and temples, metal below | 1,347 / 1,826 |
| 3 `cwp_eyewear_aviator_tinted` | silver wire, olive-grey lenses, cream brow bar | 1,180 / 1,708 |
| 4 `cwp_eyewear_aviator_clear` | gold wire, straight top bar, clear lenses | 1,168 / 1,700 |
| 5 `cwp_eyewear_large_square` | large lenses in thin black plastic | 1,010 / 1,356 |
| 6 `cwp_eyewear_postwar`, 7 `cwp_eyewear_seventies`, 8 `cwp_eyewear_eighties` | mixtures for 1946 to about 1965, 1966 to 1980, 1981 to 2000 | |

Template 0 is empty. Accessories: `gfx/portraits/accessories/cwp_glasses.txt` (women's end in `_female`). Vanilla's pairs have 750 to 1,020 points and 1,070 to 1,270 triangles; ours spend the rest on round wires, pads and hinges. Textures: three of 512 for a pair, shared by both sexes.

**Building.** Needs the installed game (`CWP_PORTRAITS`), Python as for the suits, no Blender. `python3 build.py [pair]` writes everything, script files included (under a minute). After a change of shape in `frames.py` run `wear.py` first: it finds anew how the head carries the pair and writes `seats.json` (some ten minutes the first time, then seconds). `python3 fit.py ENTITY ...` measures the finished files on 240 random moving heads, on every slider alone and on the narrowest and widest heads. `headview.py` draws heads with sliders, ageing, hair and see-through lenses.

**Fit**, share of 240 random heads with a cut deeper than 0.5 mm:

| | Nose | Brow | Cheek | Temple in the side of the head | Ear |
|---|---|---|---|---|---|
| vanilla's `props_glasses_02` | 48 % | 0 | 13 % | 88 % | 39 % |
| our five, men | 6 to 16 % | 0 to 1 % | 0 to 2 % | 0 to 1 % | 9 to 20 % |
| vanilla's `female_glasses`, clipped to the nose, no temples | 1 % | 0 | 0 | | |
| our five, women | 7 to 17 % | 0 | 0 to 1 % | 0 | 3 to 14 % |

The deepest cut on these heads is 3.3 mm for ours (nose and ear) and 8.7 mm for vanilla's (nose). On the narrowest and widest heads the sliders make, ears close or far out, nose and brow small or large, the temples clear the side of the head (0.2 mm at most); the ear is cut by up to 1.6 mm. Vanilla's women's pair hardly cuts because it stands off: half of the time by more than 2.6 mm from the nose, ours by 0 to 0.8. Seen under seven of the hats that `cwp_headgear.txt` hands out, with hair and with beards: only single strands of the thinnest cuts cross the wire pairs.

What it rests on:

- A front has to stay one stiff piece: all its points share one set of weights over `head_mid`, `nose_main` and `nose_low`. The other bones near it move when the face does (`eye_*`, brows, cheeks, lids), and lenses would bend.
- The slider `head_top_width` widens the side of the head through `skull_l_side` and `skull_r_side`, which vanilla's glasses ignore: hence their temples in the skin. Ours take about a quarter of these bones.
- Twelve blend shapes under the head's own attribute names (`head_bs_fat_head`, `head_bs_old_1` and ten of the nose, brow, cheek, eye corner and ear) shift and tilt the pair as a whole where a slider is not made of bones. Vanilla does this on attachments for `head_bs_fat_head`, `gaunt_head`, `infant_head`, `old_1` and `old_ears_01` only. **Whether the game passes the other ten names on to an attachment is not known.** If not, only the bones carry the pairs there: the nose is then cut on 25 to 45 % of men's heads and 18 to 38 % of women's (measured; vanilla's men's pair 48 %), the ear on 5 to 25 %, the side of the head still on 1 % at most. To see it in the game, give someone with glasses the longest and largest nose.
- Children have no shape of their own and get no glasses from the gene.

Traps:

- A lens shows in four or eight steps of alpha: use 0, 0.25, 0.5 or 0.75 (under 0.5 it throws no shadow) and let a fade run in the colour. A dark fade goes through `unbanded` in `paint.py`, or the texture format makes bands of it. No metalness on a lens: it turns into a white mirror.
- The flat side of a black temple flashes white over its whole length, and from near the front its gloss turns it olive (the shader's own Fresnel; less specular does not help). So its normals lean outwards and forwards (`round` in `frames.py`), in the mesh: in the normal map the compression makes blocks of it.
- Black is 16 of 255, which the format holds exactly; other values show blocks under gloss.
- Both sides share one texture, so no pattern near the middle. Each lens has a chart of its own: mirrored reflections look wrong.

## Hats

Five men's hats of the period, made in `tools/3d/clothes/hats`. **Untested in game.** They hang on a gene of their own, `cwp_hats`, because vanilla's gene `headgear` is one block that a second file cannot add to. An entry in the group `headgear` of `portrait_modifiers/cwp_headgear.txt` needs two `accessory` blocks (mode as said above): vanilla's gene with `template = no_headgear`, and `cwp_hats` with the template wanted. The group picks one entry for each portrait, so nobody wears two hats.

**Who wears them.** Within a group of `portrait_modifiers` the game takes the entry with the **highest weight**, in spite of `selection_behavior = weighted_random`; only equal weights draw lots (found with the field clothing, from launches; its proof with these hats is still to come). A weight is therefore a rank, not a share. Each kind of man has one entry of ours at 1200, above `no_headgear` (1000) and below the Gandhi cap (1500), clergy and uniforms, and its gene template holds the whole draw in hundredths, bare heads included as `empty`. The conditions stand in `common/scripted_triggers/cwp_portrait_hat_triggers.txt` and exclude each other. Civilian men, nobody historical but by name:

| Template `cwp_hat_` | Who | Until or when | Shares |
|---|---|---|---|
| `draw_statesman` | western politicians over 40, not business; aristocrats, capitalists, bureaucrats in pops | 1964 | fedora 17, homburg 9 |
| `draw_man` | other western men but for the rural folk; clerks, engineers, shopkeepers, academics in pops | 1964 | fedora 17 |
| `draw_winter_statesman`, `draw_winter_man` | the same among Russians, Ukrainians, Byelorussians | November to February, to 1964 | and ushanka 13 |
| `draw_winter` | the rest of them, all of them from 1965, Mongols; not those with a hat of their people | November to February | ushanka 13 |
| `draw_tropics` | Latin America and the Caribbean: characters, townspeople in pops | 1964 | panama 15, fedora 5, homburg 3 |
| `draw_panama`, `draw_panama_late` | their other pops, and characters 1965 to 1969; characters from 1970 | 1969; no end | panama 15; 5 |
| `draw_songkok`, `draw_songkok_half` | Muslims of Indonesian and Malay culture (`heritage_insulindian`), not business; pops | always | songkok 70; 50 |

Soldiers of a communist country whose primary culture is East Slavic or Mongolian wear the ushanka in winter at the weight of their cap (21000, without that cap's DLC 20000), so the lot decides. By name (weight 10000000): Sukarno, Hatta, Natsir, Habibie as President, Onn Jaafar, Tunku Abdul Rahman.

- That numbers inside a template are shares is nearly certain: vanilla cuts `japanese_top_layer` (2, 2, 1, 1) with the ranges 0 to 0.66 and 0.67 to 1, just where the first two items end. So they count in the order of the list. `asian_beards` has 10 `empty` against three beards.
- For the same reason what two draws have in common stands first, in one order: a man keeps his fedora when he turns 40 and when winter comes, **if** his random number stays the same. Vanilla's files do not say when the number is drawn anew.
- **When the field clothing is merged:** its guerrilla leaders and young agitators are civilians and draw our hats with the field jacket. Add `cwp_portrait_field_guerrilla = no` and `cwp_portrait_field_agitator = no` to `cwp_portrait_hat_character`, and give the berets with the jacket more than 1000. The two triggers exist only there.
- `python3 tools/3d/clothes/hats/who_wears.py` (with `VIC3`) gives the shares for sample people, `--all` looks for people with two valid entries of ours or two pairs of glasses.
- Old entries that weigh less than `no_headgear` and never show, not mended here: `cwp_flat_cap_headgear` (800, 300), `cwp_bowler_hat_headgear` (300), `cwp_executive_hat_headgear` (600, 500), `cwp_academic_cap_headgear` (300), `cwp_african_headgear` (500). Those at 1000 (`cwp_steppe_headgear`, `cwp_mongol_headgear`, `cwp_arab_poor_headgear`, `cwp_swahili_headgear`, `cwp_slavic_rural_headgear`, the keffiyeh in pops) draw lots with the bare head.

Suharto wore one too, but his template is a general, so the mod always dresses him in uniform; he has no entry.

| Template of the gene `cwp_hats` | What | Points / triangles | Texture |
|---|---|---|---|
| 1 `cwp_hat_homburg`, 2 and 3 its colours | stiff felt, one dent, rolled bound brim; black, dark grey | 1,537 / 2,512 | 1024 |
| 4 `cwp_hat_ushanka`, 5 to 7 | shorn fur, ear flaps tied up; dark grey, black, brown | 1,970 / 2,305, of them 856 / 428 cards of hair | 1024 |
| 8 `cwp_hat_songkok` | black velvet | 885 / 1,508, one blend shape | 512 |
| 9 `cwp_hat_panama` | natural straw, folded cloth band | 1,603 / 2,514 | 1024 |
| 10 `cwp_hat_fedora`, 11 to 14 | soft felt, brim snapped down in front; grey, brown, charcoal, navy | 1,404 / 2,252 | 1024 |
| 15 `cwp_hat_felt`, 16 `cwp_hat_sober` | mixtures: all homburgs and fedoras; the dark ones only | | |
| 17 to 26 `cwp_hat_draw_...` | whole draws with bare heads, see below | | |

Template 0 is empty. Vanilla's bowler and boater have 650 and 587 points, its fur-lined `central_asian_01_low` 2,081. Ours spend the rest on thick edges, bow and bound brim, and the ushanka on its outline. The colours of a hat share mesh and textures; colour, felt, ribbon, fur and straw are patterns (`accessory_variations/cwp_hats.txt`), so another colour costs one small palette.

**Building.** Needs the installed game (`CWP_PORTRAITS`), Python as for the suits, no Blender. `python3 build.py [hat]` writes everything, script files included (a minute). After a change of shape in `blocked.py`, `ushanka.py` or `songkok.py` run `seat.py` first: it finds anew how the head carries the hat and writes `seats.json` (some minutes the first time, then ten seconds a hat). It reckons with the mod's own haircuts and stops where they are missing; `CWP_MORE` names another checkout that has them. `hatview.py` draws a man with hat, hair, beard and glasses.

**Fit** (`fit.py`), 260 random people in idle and emotion clips, seen from the front and the sides and from 35 degrees above all round:

| | Skin through, most | Hair through by over 1 mm (European cuts) | The same, African cut | Height over the eyes, 5 to 95 % | Tilt, most | Bend, most |
|---|---|---|---|---|---|---|
| vanilla's bowler | 4.2 mm | 40 % of men | 99 % | -12 to +8 mm | 21° | 0 |
| vanilla's executive hat | 0 | 2 % | 100 % | -7 to +6 mm | 3° | 28 mm |
| vanilla's `balkan_fur_01` | 0 | 93 % | 94 % | -13 to +8 mm | 7° | 20 mm |
| homburg, panama, fedora | 0.6 mm (homburg), 0 | 0 | 1, 4 and 9 % | -5 to +5 mm | 4° | 7 to 8 mm |
| songkok | 0 | 1 %, by up to 5 mm | 12 % | -6 to +5 mm | 4° | 6 mm |
| ushanka | 0 | 9 %, all of them the bushy `european_12`, which swells out below the fur | 0 | -1 to +3 mm | 0 | 0 |

What it rests on:

- A hat has to stay one stiff piece, so all its points share one set of weights: half on the two bones at the sides of the skull, spread evenly from left to right (a wider head gets a wider hat), the rest on `head_mid` and `skull`. Vanilla's bowler hangs on `forehead_main`, which turns by up to 24 degrees with the slope of the forehead. The ushanka hangs on `head_mid` alone.
- The hats choose the hair through a tag, so no entry sets a haircut; a second one would be worn over the first, or over one of the mod's own. Homburg, fedora, panama and ushanka set `cap1`: of vanilla's eleven European styles that leaves `european_05` for five, the winged `european_03` for three (hidden by the brims), and one each of 04, 10 and 12. The songkok sets `pope_cap1`, as vanilla's fur caps and mitres do: `european_05` for seven, a short `european_08` for three, 13 as it is. With `cap1` the winged cut stuck out 27 mm below it. The mod's own cuts have a flat version for both tags. `indian_02`, `chinese_01`, `european_15` and the `historical` ones have none: `indian_02` comes through every hat but the ushanka and hangs out below the songkok. One in eleven East and South-East Asians draws it from the ethnicity; invented people and pops do not, because the mod's hairstyles replace it, but historical people without DNA may, the songkok's leaders among them, and one in eleven has no hair at all. An entry for them in `cwp_hairstyles.txt` with a short cut would settle that.
- The songkok has one blend shape, on `head_bs_forehead_brow_forward_max`: without a brim nothing hides a strong brow. If the game does not pass that name on to an attachment, 0.8 mm of brow shows at that slider's end and nowhere else.
- With our glasses: no temple comes through a hat; rims touch the homburg's brim on 1 % of heads, fedora and panama never. On 1 to 6 % they reach up in front of the songkok's edge, and on 2 to 9 % the ushanka's fur covers up to 3 mm of the upper rim.

Traps:

- The game's second light stands behind the wearer's left shoulder. From his right it makes a white, broken line of every thin edge whose normals look up: they lean outwards (`leaning` in `blocked.py`).
- A dent in the side of the crown whose walls are steeper than about 30 degrees goes black away from the light and looks like a hole at portrait size.
- Next to the crown the three brims stand 6 to 8 mm higher at his right than at his left, to make room for a tuft of `european_03` (`lift`). Look at a changed brim from above, not only from eye level.
- Two coarse meshes that overlap cut through each other. Felt and bound edge therefore end on one shared line of points.
- A coarse mesh cuts round edges off, by up to 7 mm on the ushanka's flaps. What lies or stands on it has to be set onto the mesh, not onto the fine shape, or it hangs in the air (`settled` and `rooted` in `fur.py`).

## What is open

- Untested in game: the calmer sleeves, everything about the narrow suit (its own weaves and ties included), and whether the plain weave stays calm when the portrait moves. Seen in the game with the first version: variations load, ties differ between characters, trousers show, colours agree with `gameview.py`.
- The first suit has no `FACING` and no `BAND_DEEP`: looked at from the side, one sees through it behind the far lapel and at the skirt's front edge, and in `shackles_idle` through the back of the collar band. Switching the two on would mend it.
- The narrow suit's proportions come from written measurements of period garments, not from pictures.
- How often it is worn. `cwp_modern_suit_clothes` has weight 4000 and competes with every other entry that is valid for the character. Portraits show officeholders indoors, so the winter overcoats (DLC) are only for western agitators without office, and the executives' fur-lined overcoat (DLC) only for capitalist pops:

  | Character (civilian man, no regional dress) | Share |
  |---|---|
  | Western leader or politician, business leaders included, all year | 4 in 5 |
  | Western agitator in winter with the overcoats (DLC) | 2 in 3 |
  | Western agitator of the trade unions or the rural folk | 1 in 2, in winter 4 in 9 |
  | African, not in business | 2 in 3 |
  | Chinese communist (Zhongshan suit, 20000) | 1 in 6 |
  | South Asian from 1980, not in business (Nehru coat, DLC, 4000) | 16 in 33 |

  The table is for 1946 to 1957, but for its last row. From 1958 the older suit with waistcoat falls to 250 for characters without regional dress. From 1958 to 1969 the two-button suit falls to 1000 and `cwp_narrow_suit_clothes` comes in with 4000 (western leader: 16 in 21 narrow, 4 in 21 two-button). The dates are in `cwp_portrait_era_narrow_suit_trigger` and `cwp_portrait_era_waistcoat_suit_trigger`.

  With regional dress it is not in the draw at all.
- The trousers have no shoes and the figure then has bare feet. No portrait camera of the game sees lower than 53 cm above the ground; only the main menu's might.
- The sleeves are livelier than coat 01's and `ceo_02`'s, but the fine bright network of `male_civilian_coat_european_02` (shiny cloth) is not reached and hardly fits worsted.
- From three-quarter with crossed arms the sleeve's head is still a little rounder and smoother than on `male_civilian_coat_european_02`, whose fine short creases (under 1.5 cm) in front and behind the upper arm are about twice as steep as ours.
- On the `fat` build the right pocket flap sinks into the skirt in `general_vs_left_saber`, and in `hatmonocle_idle` the thumb goes through the skirt.
- Pixels of skin that `poke.py` counts on the plain and the fat build: first suit 1,019 and 1,301, narrow suit 480 and 1,544, vanilla's coat 02 313 and 808, coat 01 1,445 and 3,718. Most of it is the look into the cuffs, on the fat build the armpit (next but one).
- The narrow suit's pocket square bends with the chest when the arms are crossed (`idle8_1`): it follows the skin weights of the cloth under it.
- On the heaviest build a patch of skin shows at the armpit when an arm lies on the back (`general_vs_*_caneback`), seen from the side, a little more on the narrow suit. Vanilla's coats open there too, and wider, but mostly show a shirt; coat 01 also shows skin from behind.
- With the wrist bent far back (`emotions_idleScheming`) the upper side of the cuff slips under the sleeve, and on the `infant` build the wrist touches it.

## Source and licence

`gfx/models/portraits/cwp_clothes/`: original, `tools/3d/clothes`, Cold War Project, the mod's own.

`.claude/rules/gui-gfx.md` still says that new models cannot have skeletons. The trial suit has worked in the game, so that line is wrong and can go.
