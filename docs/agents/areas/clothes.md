# Clothes for characters

How to give characters Cold War clothes. Garments of our own so far: four men's two-button lounge suits, a double-breasted one and one with a waistcoat (jacket, trousers, shirt, long tie in one mesh), with ties and shirts that differ from character to character, a Zhongshan suit, a safari suit and a woman's suit:

- `cwp_male_suit_two_button_01`, 1940s and 1950s, five cloths. Seen in the game on 13 leaders without error lines (December 2026). Made anew in December 2026 with everything the wide suit was mended with; that build is **untested in game**.
- `cwp_male_suit_narrow_01`, 1958 to 1969 and again 2005 to 2024, six cloths: narrow lapels with a high notch, slim tie, white handkerchief in the breast pocket, shorter and slimmer. Its first version was seen in the game without error lines (December 2026); made anew since like the two-button suit, **untested in game**.
- `cwp_male_suit_wide_01`, 1970 to 1979, six cloths: broad lapels that nearly reach the sleeve, wide collar, wide tie with a big knot, long collar points, lower buttons, close waist, long full skirt, square shoulder, large flaps, trousers close at the thigh and flared below the knee. Its first version was seen in the game without error lines (December 2026); its sleeves were made anew since, **untested in game**.
- `cwp_male_suit_padded_01`, 1980 to 2004, five cloths: broad padded shoulder, low button and notch, medium lapels, longer opening, wider tie, fuller trousers with pleats. **Untested in game.** "The suit of 1980 to 2004" below.
- `cwp_male_suit_double_01`, about 1946 to 1958 and again 1982 to 1992, six cloths: double-breasted, six buttons of which two close, broad peaked lapels, square shoulder. **Untested in game.** "The double-breasted suit" below.
- `cwp_male_suit_three_01`, about 1946 to 1955 and for older conservative men in the 1970s, six cloths: open single-breasted jacket over a waistcoat of the same cloth with six buttons, the last one open. **Untested in game.** "The three-piece suit" below.
- `cwp_female_suit_tailored_01`, about 1946 to 1960, six cloths: fitted jacket, straight skirt and one of two blouses, with a round collar or with a bow. Its first version was seen in the game on seven women without error lines (December 2026); the neckline is new since then and untested there. What is different about it, how it is made and what is open: "The woman's suit" below.
- `cwp_male_suit_zhongshan_01`, 1946 to about 1987, six plain matt cloths: the Zhongshan (Mao) suit, a closed tunic with turn-down collar, five buttons and four patch pockets, and straight trousers. **Untested in game.** "The Zhongshan suit" below.
- `cwp_male_suit_safari_01`, about 1965 to 1990 in Africa, South and Southeast Asia, six plain light cloths: straight unlined jacket with a broad open collar over the bare throat, four buttons, four patch pockets, and straight trousers. **Untested in game.** "The safari suit" below.

All were compared with vanilla's own outfits in `gameview.py`, same body, poses, light and cameras.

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
  | our first suit, all in one mesh | 6,567 | 11,462 | 2048 | jacket 15, sleeves 13, back 9, tie 19; trousers 12 in front, 7.5 behind, 3 where no camera looks |
  | our narrow suit, all in one mesh | 6,605 | 11,522 | 2048 | jacket 16, sleeves 14, back 10, lapel 18, tie 20; trousers 12.5 in front, 8 behind, 3.5 where no camera looks |
  | our wide suit, all in one mesh | 6,570 | 11,479 | 2048 | jacket 14.5, sleeves 12.5, back 9.0, lapel 16.7, tie 18.1; trousers 11.6 in front, 7.3 behind, 3.2 where no camera looks |
  | our Zhongshan suit, all in one mesh | 6,624 | 11,519 | 2048 | fronts 14.7, collar 18.4, breast pockets 16.9, sleeves 12.6, back 9.1; trousers 11.8 in front, 7.3 behind, 3.2 where no camera looks |
  | our safari suit, all in one mesh | 6,641 | 11,493 | 2048 | fronts 14.6, collar 18.3, breast pockets 16.8, side pockets 14.6, sleeves 12.6, back 9.1; trousers 11.7 in front, 7.3 behind, 3.2 where no camera looks |
  | our double-breasted suit, all in one mesh | 6,662 | 11,546 | 2048 | fronts 14.5, lapels 16.6, collar 15.9, sleeves 12.5, back 9.0, tie 18.0; trousers 11.5 in front, 7.2 behind, 3.2 where no camera looks |
  | our three-piece suit, all in one mesh | 6,712 | 11,540 | 2048 | fronts and waistcoat 14.2, lapels 16.3, collar 15.6, sleeves 12.2, back 8.8, tie 17.7; trousers 11.4 in front, 7.1 behind, 3.1 where no camera looks |
  | our suit of 1980 to 2004, all in one mesh | 6,618 | 11,561 | 2048 | fronts 14.3, lapels 16.4, sleeves 12.3, back 8.8, tie 17.8; trousers 11.4 in front, 7.1 behind, 3.1 where no camera looks |

- Textures: vanilla's newer coats have 2048, most garments 512. Diffuse in DXT1 or DXT5, normal, properties and masks in DXT5, full mip chain. In the normal map x sits in green and y, negated, in alpha. Properties: green specular, blue metalness, alpha roughness.
- Cloth variety: shader `portrait_attachment_pattern`. Each channel of the masks texture is one of four slots; the second texture layout (one repeat is 54 cm) carries the slot's pattern, and an accessory variation (`gfx/portraits/accessory_variations`) gives weave and dye, multiplied with the painted diffuse. A pattern's properties and shading replace the garment's own. A character draws **one** random number, which picks the row of the colour palette for all four slots, so a row is a combination that goes together.
- Every pattern texture of the game is 512 x 512, DXT5, ten mip levels, and all share one texture array: ours have to be the same. Palettes are 16 wide, plain 32-bit.
- Our suits are painted undyed: red is wool, green the tie, blue the shirt, alpha the handkerchief (always white). `cwp_suit_<cloth>` in `accessory_variations/cwp_clothes.txt` has eight palette rows and six pattern sets (plain, club stripe, bands, dots; plain or striped shirt), `cwp_suit_narrow_<cloth>` four quieter ones (plain, knitted, fine stripes, small squares), `cwp_suit_wide_<cloth>` four loud ones (broad stripes, paisley, plain, plain with a softly striped shirt). A pattern may have a second figure in alpha (fine lines beside a tie's stripes, the over-check). The plain worsted (coat 01's nap was the measure), the sharkskin, the checks and the shadow stripe are our own; stripe and herringbone are vanilla's textures, named by path. Patterns that share a colormask, normal or properties texture name the same file (`OWN` in `dyes.py`), so there are no copies.
- A garment needs an accessory, a gene template that lists it, and an entry in `portrait_modifiers`. Our gene is in a file of its own (`common/genes/cwp_genes_clothes.txt`); vanilla spreads its accessory genes over several files in the same way. Template 0 of the gene is empty, because characters without a modifier get it; `cwp_male_suits` is 1, `cwp_male_suits_narrow` 2, `cwp_male_suits_wide` 3, `cwp_female_suits_tailored` 6 (other branches have more).

### A game garment in another cloth

If a garment of the game has the right cut and the wrong cloth, an entity of ours can name the game's `pdxmesh` and masks and bring its own variation; no file is copied. `tools/3d/clothes/priest.py` does it for the priest's cassock (`cwp_male_outfit_priest_01`): the game puts silk on the cloth, which looks like black leather, ours has matt wool and silk only on the sash. It works because that garment's own properties texture is neutral (no metal, fully rough): look at it first, shine in there cannot be taken away by a pattern. `gameview.py` draws such an entity. The cassock is worn only once a gene template and an entry in `portrait_modifiers` name it; **untested in game**.

## Making one

Needs Python with `numpy`, `scipy`, `numba`, `pillow` and `trimesh` with `rtree`. `CWP_PORTRAITS` points at the unpacked `game/gfx/models/portraits` (reference snapshots, never in the repo), `CWP_CLOTHES_WORK` at an empty folder outside the repo. A few minutes in all; every random number has a fixed seed. Run in `tools/3d/clothes`, in this order:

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
- `poke.py ENTITY all` (four minutes) draws 78 poses on 13 builds from six sides, and both wrists and the fork from close by (0, +30, -30 degrees), and counts skin and lower layers that come through. `shirt through the jacket` counts, close to the neck, shirt that the jacket hides on the standing figure (first suit 211 plain and 58 fat, narrow suit 332 and 148: that is the rim of the shirt's own collar, so look before judging). It first lists edges of trousers and cuffs that are open where they should be sewn: that line must say `none`. Skin at the fork must be 0; `wrist > cuff sleeve` is the hand cutting through the cuff and has to stay near 0. Skin close by at the wrists is mostly a fair look into the cuff (worst pose: `emotions_idleScheming`), and `cuff > sleeve` counts the cuff in front of the sleeve's turned hem; so draw the worst poses before changing anything. Run it after every change to shape, weights or body shapes.

Do not pipe a step into `head`: the script dies before it has written its result.

**On Windows** the tools run as they are, and `CWP_PORTRAITS` may point at the installed game (read only) instead of an unpacked copy. Blender's own `python.exe` makes a virtual environment for the packages (`-m venv FOLDER`), if no other 64-bit Python is there. Between folders in `CWP_GARMENTS` stands `;`, because `:` is part of a path; on Linux it stays `:`. A script of your own that calls `gamemesh.py` or `layout.pack` needs its `if __name__ == "__main__":`, since Windows starts every worker process anew. A garment built on one system does not come out byte for byte on another: the first suit rebuilt on Windows has the same number of points and triangles, but `thin.py` keeps other points, so 11 in 100 triangles and the whole texture layout differ. Compare "byte for byte" only on the machine that built both, and do not commit a rebuild of a finished suit without need.

**On a shared machine** set `CWP_CLOTHES_THREADS=5`: no tool then uses more than five processor threads or worker processes. Without it they take all. A rebuild gives the same files byte for byte only with the same number: the sleeves' simulation differs by up to 0.09 cm between one thread and three, and the texture layout with it. The three-piece suit was built with 3.

**A new cloth** costs no texture memory: add a line to `SUITS` and `WORN` in `dyes.py` and the name to `CLOTHS` in the garment's `export.py`, run steps 5 and 7, and add the accessory and its line in the gene. New ties and shirts go into `OUTFITS` and `SETS` (narrow suit: `NARROW`, wide suit: `WIDE`). A rerun on another system rewrites `cwp_silk_club_normal.dds` and `cwp_silk_dots_normal.dds` with other rounding: restore them from git.

The garment's shape and textures are original. The file format needs the game's skeleton (69 bone names and rest positions), and the bone weights and body-shape offsets are computed from the game's body. No Paradox mesh or texture is copied.

## The next garment

Read this before a double-breasted suit. Another garment for women: "The woman's suit" below. The narrow suit was made from the first one this way: its folder `tools/3d/clothes/narrow/` holds numbers, and in `pieces.py`, `gamemesh.py` and `bake.py` a few functions of its own. The wide suit's folder `wide/` was made the same way. Inner sides, sleeve ends, elbow and flaps are common to all suits now (the wide suit alone leaves out the lifting of the flaps over a raised leg, `LEG=()`): start from the folder whose cut is nearest.

**Own folder.** Make `tools/3d/clothes/<garment>/` with a file for each common file whose numbers change (table below), always `export.py` (names, folder, list of cloths, name of the variations). Such a file is one call: `like(globals(), HEM_Y=74.6, CHEST_X=lambda x: 0.98 * x)` runs the common file of the same name as if these constants stood there, so everything worked out from them follows; a function is given the common value. Setting a constant after the call changes only what reads it later, so do not. Run every step through `run.py`, which takes a file from that folder if it is there and the common one if not: `python3 run.py <garment> suit_drape`, then `suit_parts`, `pieces`, `gamemesh`, `export OUT_DIR`, `bake OUT_DIR 2048`, `poke ENTITY all`. Set `CWP_CLOTHES_WORK` to a folder of its own for each garment. `dyes.py` stays common, because it writes one file for all suits: add the cloths to `SUITS` and `WORN` there. After a change to a common file rebuild the finished garments and compare: they must come out byte for byte the same. What a finished garment must not take over gets its old value as a constant in its own file (as `LEG=()` in `wide/gamemesh.py`). To test a change, compare two rebuilds, one before it and one after.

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
| Inner side of the fronts; inside of the shirt's collar band | `FACING` in `pieces.py`, `BAND_DEEP` in `suit_parts.py`. Both are on for every suit; a front closed to the top takes `FACING=()` |
| Trunk nearer to its cut | `SAG` in `suit_drape.py` |
| Elbow; the cloth's pattern on the sleeves | `CROOK`, `POINT`, `SIDES`, `HELD`; `PATTERN` in `gamemesh.py` |
| Sleeve end; the shirt cuff's room in it | `SLEEVE_END` in `pieces.py`; `CUFF_ROOM` in `gamemesh.py` |
| Room at the neck | `OFF_NECK` in `suit_parts.py`; `LOOSER`, `BESIDE`, `WHERE`, `SUNK` in `gamemesh.py` |
| Flaps over a raised leg | `LEG`, `CLEAR`, `LIFT` in `gamemesh.py`; `FLAP_LINES` in `pieces.py` |
| Depth under lapels and collar; tie behind the closed fronts | `SINK`, `OVER_SKIN`; `TIE_ROOM`, `ASIDE` in `pieces.py` (`TIE_ROOM` stands in `gamemesh.py` too: change both) |
| Trousers beside the fly | `THIGH` in `trousers.py` |
| Strength of drawn folds; paint | `HIGH`, `FINE` in `folds.py`; `DRAWN`, `ARMPIT`, `INSIDE`, `SOFT` in `bake.py` |
| Points and triangles spent on sleeves and trousers | `SLEEVE_TRIANGLES`, `TROUSER_TRIANGLES` in `pieces.py` |
| How much of the folds the mesh has | `SLEEVE_RELIEF` in `pieces.py`, `RELIEF` in `trousers.py` |
| How strongly folds of sleeves and trousers are painted | `bake.py`: `k` and `inner` in `write` |
| Seams, darts, stitching, buttonholes, cuff buttons; fly and pockets of the trousers | `bake.py`: `DART`, `LAPEL_HOLE`, `CUFF_BUTTONS`, `tailor`; `legwork` |
| Weave, colours, ties, shirts | `dyes.py` |

**The wide 1970s cut**, in short (all numbers in `wide/`, first suit in brackets): shoulder point 22.0, 143.7 (21.4, 143.1); half width at the waist 15.2 (15.8), at y 80 20.5 (19.6); button 104.6 (107.4), hem 69.4 (70.8); lapel point 16.6, 135.1 (13.0, 136.1), collar point 13.9, 140.7 (11.8, 140.1); flap 16.8 by 6.6 (15.0 by 5.3); knot 2.85 half wide (2.05), tie 5.05 (3.80). What it taught:

- Hold a narrow waist to its cut after the drape (`SAG`), or it hangs like a sack.
- A lapel whose upper edge runs level reads as a peaked lapel. One that starts low and slanted has to grow out of the front's edge as a cone.
- A tie wider than the opening has to narrow behind the closed front.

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
- "Inflated" crossed arms lack edges between flat planes, they are not too thick: our sleeves are no deeper than vanilla's. The wide suit's have a squarer section, a flatter outer side and a small corner at the shoulder. Folds that cross the edge between the lit and the dark plane show as streaks: keep them low.
- The elbow: with `arm_weights` the sleeve goes over to the forearm most slowly in the crook (11 cm) and fastest at the point (4 to 5), vanilla's coats the other way round (1.5 to 2 and 6.5). `gamemesh.py` has `CROOK` 3.0 and `POINT` 2.6 (cm to each side of the joint; the slim sleeves in `narrow/` need `CROOK` 3.0, 2.0 and `SIDES` 2.5), and the crossed arm gets a corner at the elbow. At the sides the change needs more room (`SIDES`), or a hand at the ear gives the outline teeth. The bake has to use the weights that the sleeve was made with.

**What has to move along.** These places repeat a position and do not follow by themselves:

- `LAPEL_HOLE` has to lie on the lapel, on narrow lapels it drops off. `DART` has to end in the flap. The breast pocket's inner end lies under the lapel; if it shows, set the last number of `WELT` to 0 and move the pocket out.
- A sleeve that starts further in ends higher on the arm. Measure where sleeve and cuff end against the wrist (first suit 0.9 cm before and 0.5 past it, narrow suit 1.5 before and 0.5 past) and move the last point of `SLEEVE`.
- The stand-in body of the bake (`PLAIN` in `bake.py`) has to stay inside: slim trousers got black spots at the knee from it.
- `HEMS` (rows of the mesh along the front edge), the tie's depth and the folds that start at the button follow `HEM_Y`, `BREAK_Y` and `BUTTON_Y` by themselves.
- A double-breasted front, a coat without lapels or with a centre-back seam of another kind is new code in `form.py`, `pieces.py` (`cover`, `line_up`) and `gamemesh.shapes` (`lies`), not a change of numbers.

**What is tied to the man's body.** For a woman's garment these come first (`womans_suit/hers.py` and the files beside it do all of it, see "The woman's suit"):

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
- Facing and lining have to overlap, the lining nearer to the cloth. The facing needs the front's own grid lines and moves with the lapel on every body shape. Over the back the lining ends at about 81 cm: higher up its large triangles come out where the legs part. Inner sides turned away from the light go black; tilt their normals upwards. `facing`, `rolled`, `lining` and `sleeve_end` in `pieces.py`.
- Kept clear of the skin by itself, the band inside the shirt collar goes 1 to 3 cm back to the throat on every body shape, so that on old, thin and infant necks one sees the background behind the far side of the collar. So the band rides on the collar.
- What lies on the jacket (flaps, welt, buttons) needs weights made for it, or a raised leg sinks the flaps on heavy men: `lean`, `feet` and `over_leg` in `gamemesh.py`.
- Characters are not lit as in our pictures: the character panel uses `politician_environment` and `ruler_environment`, with the sun from the other side than in `environment_standard`. Look at a garment in those too (`env=` of `picture`).
- A sunlit shirt is over-exposed, so a pale dye looks white. Dye shirts deeper than they should look, with little green, or they turn lemon and turquoise (`CREAM`, `BLUE` in `dyes.py`, for all suits).
- Shallow folds painted by their broad shade look like stains on light cloth. Paint only what bends more sharply than the cloth within 0.8 cm, and take away no more than a quarter (`limbs`, `drawn` and `sky` in `bake.py`). Judge it on tan.
- Closed rings such as cuffs need shading from their own grid: shaded by their place on the texture they get a hard edge at the ring's seam.
- A sleeve's pattern laid out on the half-bent arm it is made on is drawn out in the crook of a hanging one, up to 1.8 times: `PATTERN` lays it out for arms as worn. In return the pattern is up to 28 % tighter at the point of a hanging elbow, which faces backwards.
- A sleeve closed straight across looks like a washer: run its inside a centimetre up the sleeve in full shade. The shirt cuff must then begin further up, and its hidden rows must not decide its width on the body shapes, or a stout forearm widens the whole cuff. After every change to a cuff run the full `poke.py`.
- `poke.py`'s `cuff > sleeve` counts every look into the hollow sleeve end, `wrist > cuff sleeve` is mostly `infant` in `emotions_idleScheming`.
- Soft paint doubles what light does to a gentle fold (`SOFT`).
- With a lowered or turned head the throat comes through a shirt collar that lies close. Vanilla's waistcoat 02 leaves 0.8 to 1.4 cm, our suits 1.0 to 1.3 (`OFF_NECK` in `suit_parts.py`; it was 0.4 to 0.7 in the first two at first). Shifts beside the neck must be the same for all layers and die away slowly: full out to 13 cm from the neck's axis, nothing from 22 cm on (`beside` in `gamemesh.py`).
- `poke.py` does not see the head's skin above 145 cm: look at the neck close by, on `fat` and `infant` too. Its view of the fork follows the hips since December 2026; counts of 0 there from before say nothing about poses like `sack_idle`.
- Trousers: the crotch seam is a curve under the body. Both legs share it as the edge of their grids; two tubes that merely touch leave a hole.
- The stand-in body in `bake.py` must lie wholly inside the clothes. Where it cuts the cloth, the shading shows a dotted dark line. The bake prints a warning; a few hundredths of a centimetre are harmless.
- Body shapes stretch loose ends unevenly. Sleeve end and cuff therefore share one even stretch, measured on both (the cuff is closer to the skin), the pocket flap keeps its length and the tie its width.
- A drawn fold that starts at the outside of the arm and runs level looks like a tuck sewn round the sleeve: let them slant and start softly.
- Narrow lapels uncover the shirt front, and skin beside it. Do not widen it for that: out to 17.6 cm (second number of `SHIRT`) it came through the jacket at the shoulder of a raised arm, 14.2 cm is safe. Lift its hidden part off the chest instead (`between` in `narrow/pieces.py`).
- Skin through the jacket beside the neck, on the fat build with arms forward or raised: the jacket followed the collarbone less there (0.6) than skin and vanilla's coats do (0.85). `COLLARBONE` in `gamemesh.py` gives it more, for all suits; on the narrow one that took the skin from 1,676 pixels close by to 45.
- The jacket's collar rides on the upper part of the shirt's; a fat neck pushes the shirt's edge out further than that, so it came through. `shapes` in `narrow/gamemesh.py` draws hidden shirt in again on every body shape. On the fat one it first presses front and back in under the jacket's collar, because their large triangles came through it as black patches; doing that on the other shapes brings the shirt out.
- A pocket flap stands off the jacket, and at the outline one sees the background under it: `foot` in `pieces.py` runs its edge down into the cloth. Only the end of the edge: drawn in under its outline, it makes slits.
- A garment's own file can replace a function of the common one, but the common file runs its last block inside `like`, too early for that. So import the module first and run its main from there, as `narrow/bake.py` does.
- An inner piece that shares its edge with an outer one (`FACING`) must not be welded to it in `gamemesh.shapes`: it held the front edge back on the fat body, the fronts gaped at the button and bare skin showed. And it has to be made after `cover`, which moves the right front, or its shadow is baked into the left one as a black fleck. Look at the button close by, on the fat build too.
- `poke.py` takes the entity from the repo first. To test a build that lies elsewhere, copy it in before.
- The handkerchief needs the same columns as the welt it stands in, or the welt cuts it.
- A strong sheen on dark wool looks like leather.
- Pattern textures: 512 x 512, DXT5, ten mips, nothing else (they share one array).
- Vanilla's outfit is waistcoat with shirt front, coat and legwear. The shirt accessory on top of it comes through the coat and makes vanilla look worse than it is.

## The Zhongshan suit

Folder `tools/3d/clothes/zhongshan/`, all its texts and palettes written by its own `dyes.py` (`run.py zhongshan dyes MOD_ROOT`; leave the common `dyes.py` alone). For men only, and with trousers of its own: an entry that puts it on must not add legwear. Accessories `cwp_male_suit_zhongshan_01_<cloth>`, index 13 in the gene; shares proposed: `mid_grey` 5, `blue_grey` 4, `navy` 4, `charcoal` 3, `olive_drab` 2, `grey_beige` 2. Years from general knowledge, without a source: China and North Korea to the middle of the 1980s, Vietnam to the 1970s or 1980s, before 1949 also Nationalist officials, later only Chinese ceremonies of state.

It is the model for any closed front with patch pockets (safari jacket, Nehru jacket). What it taught:

- What lies on the jacket (pockets, flaps, buttons) takes its weights from the cloth under it. Seat the buttons last of all, rim 0.2 cm in the cloth, placed in cm and with cloth all round.
- Body shapes bring the last line of a turned edge out of the cloth: put it back on every shape.
- A part behind a hollow collar must lie deeper than the collar's corner points suggest, or it comes through between them. Add a row at the back corners of the neck.
- A sleeve without a shirt cuff has to reach about 2 cm past the wrist and needs an inside.
- `join()` in the common `gamemesh.py` sews any borders within 0.30 cm together, here the right sleeve to the side seam. This folder joins sleeves at the armhole only. The wide suit has two such places, harmless.
- The common `thin.py` leaves useless slim triangles in front of the armpits (900 to 2,100 on the lounge suits); `zhongshan/thin.py` does not. Take it for the next garment.
- On a plain dark front the lounge suits' worsted shines like leather: roughness 0.89 and no metalness is matt. Judge folds on the lightest cloth. An even light band along a sewn edge looks like piping: wear it unevenly.
- After a change of layout run the full bake; `again` scrambles the suit.
- Cloth turned inside out is a hole in the game: count back sides in all poses. Judge the back in `politician_environment`, where the light comes from the other side.
- This folder's `poke.py` does not count the hidden feet of turned edges as wrong order. The reviewer compared both counts on three poses and found no real fault hidden; it makes the pocket through its flap look a little smaller (217 pixels for 281).

Skin that `poke.py` counts: 7 on the plain, 33 on the fat build. The review (December 2026) found it fit to hand over, and below vanilla in this order: the back, nearly flat between the shoulder blades; upper arm and elbow of crossed arms, rounder; folds of the front, more even and more alike left and right; pockets, which lie flatter. Open:

- `sack_idle`: side buttons stand up to 0.6 cm off the cloth, and on heavy men the side pocket comes through its flap, which then looks very narrow.
- On `fat` the left front edge runs in small zigzags at the buttons.
- On `infant` the wrist touches the sleeve end in `emotions_idleScheming`.
- The collar is the ordinary, rounder one. Mao's own later suits had a wider, more pointed one.

## The safari suit

Folder `tools/3d/clothes/safari/`, lists and palettes written by its own `dyes.py` (`run.py safari dyes MOD_ROOT`; leave the common `dyes.py` alone). It began from the Zhongshan suit and uses that suit's drill and button relief by path. Accessories `cwp_male_suit_safari_01_<cloth>`, index 15 in the gene; shares proposed: `sand` 70, `stone` 45, `grey_blue` 45, `pale_grey` 35, `olive_brown` 35, `dark_blue` 25. Years and regions from general knowledge, without a source: politicians about 1965 to 1990 in southern and eastern Africa, South Asia and Southeast Asia; less often in the Middle East and the Caribbean, about 1970 to 1985; after 1990 older men only. Always beside the lounge suit, never the only dress. No shoulder straps and no cloth belt: with four pockets they read as a uniform at 300 px.

What it taught:

- **Few, uneven folds.** Vanilla's coat has one or two strong folds on each part with quiet cloth between. Folds of nearly equal size everywhere, with relief and broad paint adding up, match the measured contrast and still look like blotched sateen, most on light cloth in `ruler_environment`. So do not aim at a contrast figure alone, and let every dark place sit in a fold one can see.
- **Sleeves on light cloth** (redone in January 2027): no zigzag and no folds that cross. Crossings close to small cells when the arm hangs and to rings beside the hand when the arms cross. About seven long folds on each arm, uneven in depth and spacing, left and right different.
- Never start a fold on the elbow's point: it makes a spur in the outline, worst at -35, the event camera's angle. Start it about 30 degrees round the arm and let it rise slowly. Measure how far the outline stands out of a line between the points 3 cm above and below, beside a game coat in the same pose (hanging at -35: coat 02 about 0.2 cm, ours 0.5), and judge sleeves with the whole elbow in the picture, at 35 to both sides and from behind.
- Before repainting a dark mark, draw it with the normal map, without it, and the paint alone. What stays without the normal map comes from the mesh and its corner shading.
- Where the sleeve's end turns with the hand, choose each quad's diagonal over all poses (`smooth_wrist` in `gamemesh.py`), not by the standing figure. Do not spread the hand's turn further up: over 13 cm the counted skin went from 4 to 1,300. A smooth sleeve loses mesh at its end, so give its last 9 cm more. Shade what is turned in at an open end, or it looks like a thick ring.
- Keep a light dye below about 0.45 to 0.5, or it burns out to white silk.
- Collar and lapel in one grid: the fold points for the notch and the collar's point lie above the line of the collar's front edge, or the cells turn over and the notch crumples. Count the turned cells. Fairing pulls the notch together; put the edge back afterwards. Keep baked contact shade off the collar's face at the notch (`notch` in `bake.py`), or it shows as a black smear.
- Hide the front's edge within about 2.6 cm of the collar's fold and turn the fold in by 0.6 cm: at 1.1 cm it came through the strip inside the collar, at 0.4 cm holes opened.
- To soften a shoulder, lower the armhole points beside the shoulder point and the sleeve head with it. The point alone leaves the sleeve head standing up as an ear with crossed arms.
- A turned edge at the hem needs the bone weights of its face, or it shows as a black line when a leg moves. Even out the weights under a breast pocket, or its flap is pulled to a point by a raised arm.
- The bare V shows where the game's body and head meshes meet (y about 140). On old men the two age differently and a slit of up to 0.15 cm opens; a small skin-coloured patch behind it closes it. Vanilla's own open necks show the same line.

Skin that `poke.py` counts: 4 on the plain, 36 on the fat build, at most 25 on the others. The first review (January 2027) had the blotches, the notch and doubled files mended, a later one the sleeves, and they were; the last mend of the elbows is newer than it. Open:

- Crossed arms are a little smoother than the game's coats, and the lower forearm is plainer.

- Relief between the buttons is about two thirds of `male_civilian_coat_european_02`'s. Dark blue is quieter than the light cloths.
- In `sack_idle` a side pocket on `fat` is partly covered. On `infant` at full strength the right front passes before the left and the trousers through the hem in some poses; no grown man reaches it.
- When a leg moves, the skirt's lining lies in front of the cloth, seen from its back side. It should not be drawn; look at it once in the game.
- Close up a dark fleck stays in the left notch; standing, from behind, a slight corner at the shoulder.

## The suit of 1980 to 2004

Folder `tools/3d/clothes/padded/`, lists and palettes written by its own `cloths.py` (`run.py padded cloths MOD_ROOT`; leave the common `dyes.py` alone). Accessories `cwp_male_suit_padded_01_<cloth>`, index 14 in the gene; shares proposed: `navy` 70, `charcoal` 60, `mid_grey` 45, `blue_stripe` 45, `grey_brown` 30. Its cut follows period photographs looked at on Wikimedia Commons (none copied); for the back none was found. `thin.py` takes over the Zhongshan suit's thinning by reference: a change there changes this suit too.

What it taught:

- Sew a sleeve with the first row of its own grid only, never with whatever lies within 0.30 cm (`join()` in the common `gamemesh.py`). Here a point of the left sleeve was sewn to the side seam 6 cm below the armpit: with the arm away from the body the side was pulled out into a beak. Crossed arms hide it; look at `idleFarmer1_1`, `crudehoe` and `idlePeasant1_1` on `plain` and `thin`. The four older suits for men do not have it (the Zhongshan suit's nearest point is 0.21 cm away, so its own join has to stay).
- Let the arm's share of the weights fade towards the armhole's seam on both sides, or a dark pit opens at the corner with a hand on the hip.
- After thinning look for points whose normal is more than 90 degrees off their own triangles.
- The turned edges of lapels and collar must end inside the jacket on every body shape. On stout builds keep the run of the lapel's roll from the plain build.
- The painted ring of shade round a button becomes an eye on stout builds: keep a part of it. The lower button hangs on the cloth a little above its middle.
- Silk glares at 30 to 40 degrees because the light comes from behind the figure. Roughness helps more than shape; a garment may have a properties texture of its own for its silk. The three older suits' ties still have the pale band.
- The third column of the tie's palette is free for a light small figure. A dark figure on red or navy is not seen.
- The common `settle()` lets the trousers' seat come through the back when the legs are apart; 1.4 cm further in cures it (`SEAT`).
- Small mip levels of the masks mix wool, shirt and tie and put light specks on dark cloth in tiny portraits (`bake.py` here keeps them apart).
- `neck_isle` and `neck_order` jump when a bridge one pixel wide closes: look at the picture before believing them.

Skin that `poke.py` counts: 278 on the plain, 167 on the fat build (wide suit 386 and 332). The review (January 2027) found one fault, the sleeve sewn to the side, mended since. Against vanilla: collar, lapels and stout builds cleaner; fronts and sleeves calmer, less lively close up; the forearm of crossed arms rather smooth. Open:

- On `fat` the belly hides part of the lower button and of the flap, and in `sack_idle` some skin of the chest shows from behind.
- A fine nick at the armpit's corner on stout builds, seen only close by. With crossed arms the stripes crumple at the side seam.
- In `general_vs_left_saber` the right front's lower corner shows its inner side.
- From all six sides together more small openings than on the wide suit (4,968 pixels for 4,390 on `plain`); from the game's own directions about half as many.

## The double-breasted suit

Folder `tools/3d/clothes/double/`, lists and palettes written by its own `dyes.py` (`run.py double dyes MOD_ROOT`; leave the common `dyes.py` alone). Accessories `cwp_male_suit_double_01_<cloth>`, index 4 in the gene; shares proposed: `navy` 62, `charcoal` 50, `mid_grey` 45, `navy_stripe` 42, `glen_check` 30, `brown` 26. Years from general knowledge, without a source: 1946 to 1958 freely, older and conservative men to about 1962, conservative men again from about 1982 to 1992 (navy, chalk stripe, charcoal, mid grey; brown seldom), not from 1963 to 1980.

What it taught, for any front closed in two layers:

- Both fronts are draped on one common surface down to the hem, the covered one a little behind it and 1.3 cm shorter. No slack in the buttoned panel: its drag folds are put in by hand.
- Cloth is stiff for 3.3 to 5.5 cm round each button. Leave two rows of the mesh between the stiff zones of two rows of buttons, or the bend becomes a hard band of shade (seen in `crudehoe`). Lighten the shade painted under the buttons, or it shows as a dark ring on stout builds.
- Leave out everything more than 5 cm under the closed front. A piece's own border counts as open, so check that no hidden strip stays in; pushing such a strip deeper makes it worse in a bow.
- The roll's inner wall turns slowly from lapel to collar, or a black tooth shows at the gorge. The facing's edge lies 0.13 cm behind that wall and is fixed to it and into the shirt: that took the open holes from over 4,000 pixels to about 40.
- A fine piece lying on a coarser one takes its weights from that one's triangles, as the last step of all.
- Where something comes through, let the cloth out only in the body shape concerned; at the skirt move it straight forward. Body shapes add up, so give each only a share of a rounding. Measure front edge and lapel as one outline. Count what comes through collar and lapels too.
- A tie's folds need their gentle side towards his left, or pale slivers show below the knot. The two-button, narrow and wide suits still have them.
- **Folds** (redone in January 2027): a few deep ones of unlike size instead of many soft ones, or navy stays flat. A wide, low hollow gets painted as two dark strokes, a stain: paint only its lower side. A second fold beside a first should be a ridge with its steep side down; as another hollow it looks like a claw mark.
- Never interpolate positions across a seam where they jump from one side of the body to the other. At the centre back seam the columns beside it picked up the front's folds and stood out by up to 0.9 cm. Do each half by itself (`q` in `pieces.py`).
- Grid rows without width have no normal of their own, and a normal of zero length is NaN in the game's shader, which our renderer hides. Give them their neighbour's. `double/export.py` refuses a mesh with one.
- Set painted contrast by measuring it against vanilla's coats. Dark and light cloths alike use the smoother worsted; the older nap shows as a furry edge against the light.

Skin that `poke.py` counts: 258 on the plain, 167 on the fat, 313 on the infant build. A second review (January 2027) of the new folds and sleeves found nothing that had to be mended; the even back seam, the cloth below the left flap and the fold on the right forearm are newer than it. The search for the texture layout takes long but always ends the same; `layout.pkl` in the work folder only saves repeating it. Open:

- Between the buttons and on the right skirt the relief is about half of `male_civilian_coat_european_02`'s, and navy is the quietest cloth. Crossed arms are softer than that coat's.
- With raised arms (`sack_idle`) the fold on the right forearm is carried more by paint than by relief.
- In `sack_idle` the belly covers part of a button on `fat`; on `infant` the trousers show before the front.
- On plain and thin builds the front edge turns by about 30 degrees at one point below the lapel.
- Seen from behind, dark cloth has a pale grainy rim on the shoulder.

## The three-piece suit

Folder `tools/3d/clothes/three/`, lists and palettes written by its own `dyes.py` (`run.py three dyes MOD_ROOT`; leave the common `dyes.py` alone). Accessories `cwp_male_suit_three_01_<cloth>`, index 5 in the gene; shares proposed: `charcoal` 62, `navy` 55, `mid_grey` 42, `chalk_stripe` 38, `glen_check` 30, `brown` 28. Years from general knowledge, without a source: conservatives, bankers and older men about 1946 to 1955; older conservative men again in the 1970s.

What it taught, for any open front over another garment:

- The waistcoat is a surface of its own. Keep the order of the layers in every mixed body shape, and where two meet let the hidden one give way. Tucking its hidden end in too far opens holes.
- An open front needs its facing almost to the side seam. Look at the turned front edge on every build: on gaunt men it was once thrown 2.8 cm across the waistcoat, a black block beside each lapel, and no count showed it.
- Folds: few, uneven, and none across another. On each front one long fall with quiet cloth beside it; on each sleeve about seven long folds across the arm, left and right different. Folds that cross make a net of small light and dark cells, or rings beside the hand with crossed arms, worst on light cloth. Deepen folds the simulation found before drawing new ones, and cut broad paint before fine paint.
- On stout builds keep only part of a fold in the mesh over the belly (`FILLED`), and lift the far ends of the flaps.
- Do not calm the cloth under the buttons of an open front, it becomes a dark dish. Lay the buttons on the finished mesh.
- Taper a turned edge at a round corner of the hem, or it leaves a nick.
- "90 degrees" in the bake's log means normals of zero length in collapsed rows.

Skin that `poke.py` counts: 301 on the plain, 249 on the fat build. The second review (January 2027) found nothing that had to be mended; the even centre back seam is newer than it (the cause is under "The double-breasted suit"). Open:

- Under both pocket flaps three to five upright folds stand close together and look slightly pleated, clearest in mid grey.
- Forearm and upper arm are smoother than `male_civilian_coat_european_02`'s when the arm is bent. Navy is the quietest cloth, its waistcoat rather flat in `politician_environment`.
- On `infant` at full strength the fingers go through the waistcoat in `general_vs_left_napoleon`, as on the wide suit; in `sack_idle` cloth lies over the flaps on `fat`.
- The glen check cannot be made out at 300 px. Patterned ties were not looked at on this suit.

## The woman's suit

`cwp_female_suit_tailored_01`: fitted jacket with four buttons and a flared skirt, straight skirt to below the knee, and one of two blouses: with a closed round collar, or with a bow tied at the neck (`cwp_female_suit_tailored_01_bow`). That is two meshes with one set of textures, in six cloths with eight blouse cloths each; each cloth has both blouses, half and half. The cut is that of about 1946 to 1960. The first version was seen in the game on seven women without error lines (December 2026), all with hanging arms: heavy builds, raised arms and hands on hips have not been seen there. The neckline is newer than that and has not been in the game at all. Compared with vanilla's women's clothes in `gameview.py`, on her body, in her poses.

| Garment | Points | Triangles | Texture | px/cm (a tenth of the surface has less / half / a tenth has more) | Body shapes |
|---|---|---|---|---|---|
| `female_coat_european_military_01` | 3,243 | 5,230 | 512 | 2.0 / 4.1 / 5.4 | 8, both for the bust among them |
| `female_coat_european_greatcoat_01` | 7,281 | 12,224 | 512 | 3.0 / 3.3 / 3.5 | 6 |
| `female_outfit_european_common_01` | 4,129 | 6,331 | 512 | 1.6 / 2.3 / 4.9 | 8 |
| `female_outfit_working_class_01` | 2,041 | 3,316 | 512 | 2.7 / 3.6 / 4.3 | 6 |
| `female_outfit_european_royal_01` | 3,665 | 5,961 | 1024 | 3.3 / 3.7 / 13.7 | 8 |
| `female_outfit_european_agitator_01`, the closest in kind | 3,076 | 5,064 | 512 | 1.3 / 1.8 / 5.1 | 6 |
| ours, with collar | 5,388 | 9,246 | 2048 | 5.9 / 10.2 / 16.7 (skirt 9, back 10, sleeves 14, fronts 17, lapels 19; lining and facings, hardly ever seen, 5 to 6) | 8 |
| ours, with bow | 6,443 | 10,962 | the same files | 5.9 / 10.3 / 16.7 (bow and band 17, knot 19) | 8 |

**Its folder**, `tools/3d/clothes/womans_suit/`, changes more than numbers. `hers.py` runs the common file of the same name for her: every `male_` path, entity and bone prefix is read as `female_`, constants get our values, and where a height of the man's body stands in the middle of a line, that text is exchanged. If a common file no longer has the text, the step stops and names it. Run it like the narrow suit: `python3 run.py womans_suit suit_drape`, then `suit_parts`, `pieces`, `gamemesh`, `export OUT_DIR`, `bake OUT_DIR 2048`, `poke ENTITY all`, `flecks ENTITY`. The two tests look at one blouse at a time, the one that the entity's name says. `dyes MOD_ROOT` is her own and writes `accessory_variations/cwp_womans_suit.txt`. With `CWP_DRAFT=1` `gamemesh` packs the texture in seconds instead of minutes, for a look at the shape; every new layout needs a new bake. The quick look in Blender works through `run.py` too: `run.py womans_suit blender_preview ENTITY --beside female_outfit_european_agitator_01_entity`.

**Another garment for women** needs the same `hers.py`, `gameview.py`, `stand.py` (her joints and how her trunk shares its weights) and `poke.py`: move them to a folder of their own then, instead of copying.

**What is different from the man's**

- A woman's jacket closes right over left. The suit is cut and sewn like the man's, and `export.py` turns the finished mesh over, bones and triangles included. So what every other file calls left ends up on her right.
- The bust is added to the level sections in `form.py` (`BUST`: where, how far forward, how it runs out), and the dart that shapes it runs from under it over the waist into the pocket flap (`DART` in `bake.py`). The front edge stays closed down to the lowest of four buttons (`swing`).
- **The neckline is finished without a tie.** The first version had a man's: a deep V, and a blouse whose collar points stood apart. It looked as if a tie were missing. Now the jacket closes 6 cm higher, over the bust (`BREAK_Y`, `BUTTONS`), and the blouse fills what is left. One has a collar whose round halves meet at the throat (`shirt_collar` in `suit_parts.py`: one line from the throat round the point to the centre back), a plain edge and small covered buttons (`covered` in `bake.py`). The other has a bow (`bow.py`), the usual answer of the time to a man's tie.
- **How the bow is made.** Band and knot are modelled. Loops and ends are strips of cloth that fall and settle in a small simulation of their own (`fall`): first the ends on the blouse, then the jacket goes on over them, then the loops on all of it. A slightly different number gives another bow, so try many and choose by eye. Loops and ends are doubled cloth with an edge that one sees (`doubled`, `strip_piece` in `pieces.py`).
- **What the second blouse costs.** 1,716 triangles, no texture file: both layouts share one, and only the bow and a second front of the blouse, on which its shadow lies, have a place of their own in it. All else lost 6 to 7 % of its px/cm. What only one of the two meshes has says so in `only` in `pieces.py`; `only` in `gamemesh.py` takes the build apart, `export.py` writes both. The entity of the second is named `..._bow_<cloth>_entity`.
- Her sleeves are a third slimmer than his: 31 cm round the upper arm, 27 at the elbow, 21 at the end (vanilla's agitator jacket 33.5, 26.5, 19.3). The folds had to shrink with them (`DEEP`, `NET`, `RIDGES` in `sleeves.py`).
- The skirt is one tube, a piece of its own in `pieces.py` with drawn folds (`SKIRT` and `LAP` in `folds.py`). Its weights (`weights` in `gamemesh.py`) go with the thigh at the sides, with both thighs in the middle, and only partly with the knee, or it bends like a trouser leg. Where it lies under the jacket it takes the jacket's weights and body shapes.
- Two shapes more, for the bust: `bustsizemin` and `bustsizemax` in the entity are `bust_size_min` and `bust_lift` in the body's files (`BUST` in `gameview.py`).
- The texture has no tie and no handkerchief: red is wool, blue the blouse. A cloth can have up to three colours beside its ground (`SUITS` in `dyes.py`: the tweed has a light yarn and two kinds of dyed knots).

**Traps**

- Where cloth is gathered into the knot, it has to be narrower and flatter than the knot is there. Else it comes out through the knot's edge as thin fingers and dark slits (`loop` in `bow.py`).
- A triangle of the loops can lie clear of the lapel at all three corners and still cut its edge. `lift` in `gamemesh.py` raises the loops until no spot of any triangle is below what they lie on. The ends lie only on the blouse: raised over the lapels as well, they crumple.
- The neck came through the upper edge of band and collar in 34 and 20 of 76 poses, because both kept still when she bent her head. The upper edge now goes with the lowest bone of the neck (`bn_sp_cervical`) by seven tenths, less and less towards the lower edge (`with_neck`), and it is 19 and 11. Vanilla's high collars do that by 60 to 100 %. The bones above it are in the head's mesh only, so a neck that bends further up (`sack_idle`, `shackles_idle`) still touches the edge.
- When an arm goes up, jacket and collar part on top of the shoulder, and bare skin showed there: the blouse ended at the shoulder seam. It now goes on over the shoulder to the back (`yoke` in `suit_parts.py`), and stays below the collar of either blouse, or it comes through as dark specks.
- When she turns her head, the side of her neck swells by up to 1 cm just below the collar, and no bone that a garment can use follows it. So nothing may be open there: the band of the bow left a slit of 2 to 4 mm to the jacket's collar, and skin showed in it in 15 of 76 poses. Now it reaches out to the collar as the round one does (4).
- White cloth burns out in the game's light. Vanilla's white blouse does so on 45 % of its surface; ours did on 68 % (collar) and 56 % (bow), and the bow lost its folds. Only cloth painted well below white shows a form there, so the light part of the painted folds rises ever more slowly (`soft` in `bake.py`): now 15 % and 42 %, and it still looks white beside vanilla's. The front between the lapels is flat and has no light folds; with its plain share of the light it looked like grey cloth under a white collar, so it is painted lighter (`shading`).
- The paint darkens every hollow, and on white cloth one of a third of a millimetre is a grey stain. The collar had one on both sides of the neck, where two curves of its shape met in a crease (`soft` in `shirt_collar` joins them now). The grey shape did not show it; the paint alone with its contrast raised did.
- The inside of the blouse's collar and of the band is drawn from the neck's side, so its cloth looks at the skin. The step that keeps cloth clear of the skin on other builds (`keep_clear`) pushed it into the throat of the gaunt and the elderly, by up to 4 cm, and it came out above the collar as a dark sliver. `within` in `gamemesh.shapes` leaves it out. Neither `poke.py` nor `flecks.py` finds that: it is cloth in front of skin.
- Behind its fold the lapel's inner side runs straight back to the blouse. Along the normal of the cloth it came round into the opening and showed in front (`build` in `pieces.py`).
- The bow's loops are doubled strips, in folds tighter than their triangles are small. Where one reached round a folded edge, cloth of the far side showed on the near one as a dark torn nick: corners faced up to 180 degrees away from their triangle, and no normal map can put that right. So the middle of each edge keeps a line of points (`edged` in `pieces.py`), and each side has points (`parted`), directions (`settle` in `gamemesh.py`) and a place in the texture (`charts`) of its own; side by side there, the two mixed along the edge and it showed fine teeth. No direction in the normal map is more than 75 degrees off its triangle (`facing` in `bake.py`). On the hanging ends the same only frayed the hems: they do without.
- The inside of the round collar was nearly black, with white specks along its rim. Its cloth looks sideways, so little light falls on it, and where its rim lay a millimetre off the fold the white outside shone through. Now it turns up towards the fold as the collar does, is painted almost as light as the outside there (`shading` in `bake.py`), and its rim has the very points of the fold on every body shape (`closed` in `pieces.py`, `band` in `gamemesh.shapes`). The collar's front edge, which turns in at the throat, was a black speck when she bent forward and is painted lighter too. The blouse on the shoulder keeps 1.4 mm outside it (`yoke`), or a pale shard shows behind the neck from the side.
- Sewing the sleeves into the armholes (`join`) leaves about 180 triangles with two corners on one spot, at the top of the sleeves. They close nothing, and `only` in `gamemesh.py` leaves them out of the files.
- A painted line has to start softly, over two texels (0.12 cm). A plain condition such as `off > 0` in `bake.py` is a staircase at three times portrait size.
- The common `blur` in `texels.py` does take in the neighbours in the texture, against its description. At the width of the painted light (`relief` in `bake.py`) every new layout made whole pieces up to a tenth lighter or darker, white ones most, and the two halves of the collar unlike. Hers blurs each patch by itself (`Texels` in her `bake.py`). The men's suits use the common one.
- The hem of jacket and skirt has to go with both thighs alike in the middle, before and behind (`stand.py`). Held by the hips it stayed behind when a leg moved, and the hem had a step.
- The skin round her armpit goes wholly with the arm. With the hands on the back it came through behind the armhole until the seam went further with the arm there too (`SHARE`). In front the same change opened the armpit on the child's build, so it stands only for the back. Builds with thick arms get extra room there (`stout` in `gamemesh.shapes`).
- On top of the shoulder her skin goes with the collarbone, but the men's table let the jacket go a third of the way with the arm there. With an arm raised (`hattop_idle`, `struggle_umbrella_idle`) the cloth turned in and skin came out beside the collar, on the plain build too (first and last row of `SHARE`).
- Of the neck band only the inside is drawn, of the blouse's collar only the outside. The band ended 1 to 3 mm from the fold, and on the far side of the neck the background showed through the slit. Now it follows the fold, with its points where the collar has them (`closed` in `pieces.py`).
- The jacket's collar lies a little off the shoulder. One looks in under its edge as far as the neck seam, and past the seam blouse and skin showed as light flecks, most on heavy builds. A strip from the seam up to the collar's fold closes it, as the stand of a sewn collar does (`collar_stand` in `pieces.py`).
- What only rests on the jacket shows the background under its edge as soon as it stands at the outline. Pocket flaps and buttons therefore run 3 mm down into the cloth (`foot` and `build` in `pieces.py`). From the side one also looks in behind the front edge and behind the lapel's fold, so the facing goes from the hem up to the collar (`FACING`).
- `poke.py` cannot find such places: every layer lies where it belongs, and one looks past it. `flecks.py` does. It draws all poses on eight builds from the cameras that the game's windows use and from seven directions more, and lists small patches of skin, blouse or background in the middle of the cloth (one minute). It would serve the men's suits as well.
- The game never moves the body shapes as far as `poke.py`'s extremes. `01_genes_morph.txt` gives an adult at most `fat` 0.45, `thin` (tall) or `thick` (short) 0.5 and `gaunt` 1 (the age curve adds up to 0.4 after 70), `old` reaches 0.4 at 90 (men 0.5), `infant` is 0 from the age of 15, and no gene moves the two bust shapes. Our `cwp_weight.txt` does push some characters to the full 0.45. So judge a fault by `heaviest` and the builds after it in her `poke.py`, not by `fat` 1.
- On heavy builds the jacket's collar sank into the blouse's (`clear` keeps them apart), and the upper corner of the fronts came through the collar on top of it, which looked like black specks (`cover` in `pieces.py` sinks it by 4 mm).
- The lower corner of each front is one point where all rows of the grid meet. The pass that settles the game mesh on the fine cloth pushes the points round it over the hem, so they keep their place (`settle`). Hem and front edge also run into each other there in one straight line, so a normal has no direction: the turned edge stood up as a light fleck until those cells took their neighbour's (`grid_normals` in `pieces.py`). The round corner of the pocket flaps had the same.
- The belly of the `fat` body sags by 5 cm, its sides by 1. A jacket that follows the skin sags with it: the pocket flaps slope and the lowest button slides away from the others. Below the waist ours sinks by one measure all round (`levelled` in `gamemesh.py`). Vanilla's coats sag by up to 8 cm; the men's suits follow the skin too and could use the same function. With her hands on her hips the row of buttons still bends, but that is her trunk: 12 to 14 degrees, 16 to 17 on vanilla's military coat (`general_vs_left_handships`).
- A thin turned edge is seen from its side and takes its colour from one of the smallest texture levels (the game's portrait shader samples without anisotropy). There wool, white blouse and undyed lining are mixed, and on dark cloth that shows as light specks along pocket flaps and lapels at portrait size. So blouse, buttons and lining keep some 12 pixels from the wool in the layout (`ROOM` in `gamemesh.py`), and in the mask's levels from the fifth on everything is wool but what is wholly blouse (`save_mask` in `bake.py`). The men's suits are packed and saved without this.

**Who wears it.** `cwp_female_tailored_suit_clothes` in `portrait_modifiers/cwp_clothes.txt`, weight 4000, for adult civilian women who do not wear a dress of their region (`cwp_portrait_character_female_regional_dress`), and `cwp_female_uniform_clothes` for women generals and officers, who have no uniform of their own yet. The suit has no last year, although the cut is one of the 1940s and 1950s, because there is nothing newer. No woman character draws vanilla's long European dress any more.

A weight is a rank, not a share ("How often it is worn" below). So:

| Character (woman) | Wears |
|---|---|
| Western, Latin American, Middle Eastern outside Arabia, East and Southeast Asian, communist or not | the suit; Koreans, and Muslims in a theocracy, below |
| African, but for the Muslims below | the suit; vanilla's African dresses leave the shoulders bare |
| South Asian, in any office and any year | always the sari: vanilla's flowered cloth over a blouse (`female_outfit_indian_low_01` with `indian_top_layer`; alone the belly is bare) or, with the Indian cosmetics, also Sarojini Naidu's and the homespun one, a third each |
| Arab on the peninsula; invented Arab landowner or countrywoman elsewhere; African Muslim of the devout, the rural folk or the landowners; Muslim of any people but the South Asian under a theocracy | vanilla's plain black dress; but for the theocracy not in communist countries |
| Korean until 1979, not in business, not in communist countries | suit or hanbok, half and half |
| Steppe until 1979, and the devout, rural folk and landowners after | regional dress, not in communist countries |
| General, admiral, politician of the armed forces | the suit |

Every woman's outfit of vanilla was drawn once to choose these (December 2026). Not for this period: `european_common_01`, `european_agitator_01`, `working_class_01`, `polynesian_01_high`, `african_common_02`, `chinese_01_mid`, `chinese_agitator_01`. Of the men's, `male_outfit_polynesian_01_high` is a jacket with ribbon tie of about 1900, and vanilla's `european_shirt` draws it half the time; trade union and rural agitators wear the suit until there are open collars.

The numbers inside the gene's template (cloths) are true shares, because `range = { 0 1 }` draws evenly over them; four cloths among seven women agree with that. So are the weights of the blouse patterns in the accessory variation, as far as seen (one patterned blouse in seven).

Queens and heiresses wear the suit too (`cwp_female_monarch_clothes`), South Asian ones the sari, Arab ones the black dress. Known gaps: the shalwar kameez (Benazir Bhutto has a sari), the Burmese htamein (Aung San Suu Kyi has the suit), and a headscarf: no Arab or Iranian woman character has one. The women of the pop portraits still wear vanilla's bustle dress when they are clerks, engineers, bureaucrats, academics, capitalists or aristocrats: `cwp_suit_clothes` gives such pops vanilla's `european_civilian_coats`, and `female_outfit_european_common_01` is that template's female half. A template with the same men's coats and our suit for women would mend it (one more gene index).

**Open**

- Untested in game: the new neckline with both blouses, the variations with their own weaves, whether the tweed's herringbone stays calm when the portrait moves, how often the suit is seen.
- Chest and shoulders are smoother than on vanilla's agitator jacket, which is draped. A pressed suit is, but from 3 times portrait size on vanilla shows more small folds.
- White blouses still burn out in full light on a part of their surface (numbers above). Pale blue, cream and patterned ones do not.
- The bow has the blouse's colour. One in a colour of its own is possible without a new texture: band and bow have their own place in the layout, and the mask's green channel (the man's tie) is free.
- The bow lies on the lapels in every pose looked at, but it moves with them like a sewn-on thing: nothing in it swings.
- With crossed arms the sleeves' painted hollows stay where they were painted, as vanilla's do.
- Pixels of skin that `poke.py` counts over 76 poses, with collar and with bow: 1,356 and 1,394 on the plain build, 1,354 and 1,395 on the heaviest that the game makes, 1,304 and 1,345 with `fat` 1 (other garments' numbers: "What is open" below). It is the look into the cuffs when a hand is bent and into the collar when she bends forward. Bare skin beside the collar with a raised arm: none on the plain, the heaviest and the thin build. Blouse through the jacket at the neck: none on the plain and the heavy builds, a few pixels in single poses on the gaunt and the thin old one (at most 15 in a pose, close up).
- From exactly the side of her trunk a hair-thin slit of background or blouse is left behind the front edge between two buttons in a few poses (`general_vs_right_handships`; widest on the gaunt build in `idlefarmer1_1`), and behind the fold of the lapel (`holyscripture_idle`). The game's cameras hardly see it: over 76 poses on eight builds `flecks.py` finds 5 / 18 pixels from `camera_body`, 2 / 7 from `camera_event_left`, 2 / 26 from `camera_event_right`, 30 / 47 from `camera_duel_01` and 264 / 229 from `camera_duel_02`, which stands 40 degrees to the side (with collar / with bow). The bow's from the first three are mostly on `fat` 1, which no character reaches.
- `poke.py` also counts fair sights as wrong layers: the far lapel from exactly the side, the blouse's collar in front of the jacket's beside the neck, the band's inside behind the neck, the front over the sunk rim of a button, the blouse on the shoulder in the gap between its own collar and the jacket's.
- Long loose hair (`female_hair_arabic_01`) sinks a little into the lapels on heavy builds, and the bow's loops come through its strands, as the puffed sleeves and the bow of vanilla's agitator outfit do.
- At 5 times portrait size the outline of the blouse's cuff is angular, and so is that of the bow's ends.
- From the side the jacket's skirt stands out behind, close to the fashion of 1947. A plainer jacket of the late 1950s hangs closer.
- Below the skirt legs and feet are bare. No portrait camera sees that far down.
- The proportions come from what is generally known of the period's cut, not from measured garments.

## What is open

- Untested in game: the three men's suits as rebuilt, the suit of 1980 to 2004, the double-breasted suit, the three-piece suit, the Zhongshan suit, the safari suit, the matt cassock, and whether the plain weave stays calm when the portrait moves. Seen in the game with the first version of the two-button suit: variations load, ties differ between characters, trousers show, colours agree with `gameview.py`.
- The narrow suit's proportions come from written measurements of period garments, not from pictures; the wide suit's from general knowledge of the period, not from a measured source.
- The wide suit against vanilla's coats: crossed arms are still a little rounder than `ceo_02`'s, the sleeve head is smoother and the back plainer than on `male_civilian_coat_european_02`, and one looks further into the cuffs. On `fat` and `infant` men the right flap still ends as a thin sliver in `general_vs_left_saber`. On `infant` a small dark step stays in the raised armpit in `hattop_idle`, and a dark jagged fold shows in the crook of the right arm in `emotions_idleScheming`. On `fat` the tie's lower end has a painted dark V where the belly opens the jacket, on all three suits. On heavy and `infant` men the wrist touches the cuff in `emotions_idleScheming`.
- How often it is worn. **A weight in `portrait_modifiers` is a rank, not a share** (seen in the game, December 2026): of the valid entries the one with the highest weight is worn, and only entries of equal weight are drawn by lot. An entry of 1000 beside one of 4000 never shows. So:
  - what is to alternate gets the same weight, which gives equal shares;
  - unequal shares are the numbers in one template of the gene (`common/genes/cwp_genes_clothes.txt`), with `range = { 0 1 }`. The cuts of one span of years therefore share one template, and there is one entry for each span, never two valid at once (`cwp_portrait_era_*`). A new cut goes into the template of its years, not into an entry with a weight of its own;
  - this cannot mix our suits with vanilla's coat and waistcoat, which are three other genes: only equal weights can.

  | Character (civilian man) | Wears |
  |---|---|
  | No regional dress, until 1957, 1980 to 2004, and from 2025 | two-button suit. For 1980 to 2004 there is now `cwp_male_suit_padded_01`, and for about 1946 to 1958 and 1982 to 1992 the double-breasted `cwp_male_suit_double_01`; neither is in the gene yet. Nor is the three-piece `cwp_male_suit_three_01`, for conservatives, bankers and older men about 1946 to 1955 |
  | No regional dress, 1958 to 1969, and 2005 to 2024, when the slim cut was back | narrow suit; 1 in 5 the two-button suit |
  | No regional dress, 1970 to 1979 | wide suit; 1 in 4 the two-button suit |
  | Western agitator without office, November to February (DLC) | suit or overcoat, half and half |
  | Arab, in a country of the Arabian peninsula, Kuwait, Qatar or Bahrain | always the robe with the keffiyeh, business leaders too; not officers, clergy and communists (South Yemen) |
  | Arab elsewhere (Egypt, Syria, Lebanon, Iraq...) | suit, until 1952 half of the Muslims with the tarboosh; only invented landowners and men of the rural folk the robe with the keffiyeh |
  | Steppe, until 1979 | always regional dress |
  | Southeast Asian | suit; until 1979 invented landowners of Thailand, Laos and Cambodia vanilla's Siamese coat, a court dress that looked wrong on Sukarno |
  | African, until 1979 | suit or regional dress, half and half. For about 1965 to 1990 there is now `cwp_male_suit_safari_01`, for South and Southeast Asians too; it is not in the gene yet |
  | South Asian until 1979 | Nehru coat (DLC) or kurta, half and half, half of the non-Muslims with the Gandhi cap; trade unionists, and Muslims of the intelligentsia, the petty bourgeoisie and business: suit or Nehru coat. From 1980 all but the devout, rural folk and landowners: suit or Nehru coat |
  | African from 1980, not in business | suit or African dress, half and half |
  | Chinese outside the communist states, until 1979 | suit; landowners, rural folk and the devout the long gown |
  | Chinese, Korean, Vietnamese in a communist state | always the long gown, as a stand-in: **the Zhongshan suit has still to be modelled.** What vanilla gives Sun Yat-sen (`male_outfit_chinese_common_01`) is a gown, seen in the game in December 2026 |
  | Clergy: the historical people in `cwp_portrait_character_clergy_by_name`; of the invented men the rulers and the devout of a theocracy, the devout among Shiites, and agitators of the devout who are not Protestants | cassock, robe or habit of their faith. Everybody else of the devout is a layman (as Adenauer, De Gasperi, Schuman and Mukherjee were) and dresses like any politician of his culture |

  Regional dress ends with 1979, but the devout, the rural folk and the landowners keep it, all but the Chinese gown and the Siamese coat. Business leaders wear no regional dress, but for those of the Arabian peninsula and of South Asia. Clothes and headgear are drawn apart and know nothing of each other, so whoever may draw a hat of his people must not be able to draw a suit: both ask `cwp_portrait_character_regional_dress`, and `cwp_portrait_character_regional_dress_only` keeps the suits away. A new bishop or mullah among the character templates needs a line in the list of clergy. The older suit with waistcoat is only for pops, and for monarchs without the uniforms (DLC). The template numbers have been seen to vary the cloths in the game; that they give the shares exactly has not been counted.
- The trousers have no shoes and the figure then has bare feet. No portrait camera of the game sees lower than 53 cm above the ground; only the main menu's might.
- The sleeves are livelier than coat 01's and `ceo_02`'s, but the fine bright network of `male_civilian_coat_european_02` (shiny cloth) is not reached and hardly fits worsted.
- From three-quarter with crossed arms the sleeve's head is still a little rounder and smoother than on `male_civilian_coat_european_02`, whose fine short creases (under 1.5 cm) in front and behind the upper arm are about twice as steep as ours.
- On `fat` and `infant` the right pocket flap ends as a thin strip in `general_vs_left_saber`, on all three suits; on heavy men flaps still dip into the belly fold. On the `fat` build, in `hatmonocle_idle` the thumb goes through the skirt.
- Pixels of skin that `poke.py` counts on the plain and the fat build: first suit 531 and 713, narrow suit 334 and 1,171, wide suit 390 and 379, vanilla's coat 02 313 and 808, coat 01 1,445 and 3,718. Most of it is the look into the cuffs, on the fat build the armpit (next but one).
- The narrow suit's pocket square bends with the chest when the arms are crossed (`idle8_1`): it follows the skin weights of the cloth under it.
- On the heaviest build a patch of skin shows at the armpit when an arm lies on the back (`general_vs_*_caneback`), seen from the side, a little more on the narrow suit. Vanilla's coats open there too, and wider, but mostly show a shirt; coat 01 also shows skin from behind.
- With the wrist bent far back (`emotions_idleScheming`) the upper side of the cuff slips under the sleeve, and on the `infant` build the wrist touches it; on the wide suit the cuff then comes through the sleeve's edge in two or three small jags, seen only from close by.

## Source and licence

`gfx/models/portraits/cwp_clothes/`: original, `tools/3d/clothes`, Cold War Project, the mod's own.

`.claude/rules/gui-gfx.md` still says that new models cannot have skeletons. The trial suit has worked in the game, so that line is wrong and can go.
