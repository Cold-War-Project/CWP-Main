# Clothes for characters

How to give characters Cold War clothes. So far: four men's two-button lounge suits, a double-breasted one and one with a waistcoat (jacket, trousers, shirt, long tie in one mesh), with ties and shirts that differ from character to character, a woman's suit, the Zhongshan suit, the safari suit, and what soldiers wear in the field:

- `cwp_male_suit_two_button_01`, 1940s and 1950s, five cloths. Seen in the game on 13 leaders without error lines (December 2026). Made anew in December 2026 with everything the wide suit was mended with; that build is **untested in game**.
- `cwp_male_suit_narrow_01`, 1958 to 1969 and again 2005 to 2024, six cloths: narrow lapels with a high notch, slim tie, white handkerchief in the breast pocket, shorter and slimmer. Its first version was seen in the game without error lines (December 2026); made anew since like the two-button suit, **untested in game**.
- `cwp_male_suit_wide_01`, 1970 to 1979, six cloths: broad lapels that nearly reach the sleeve, wide collar, wide tie with a big knot, long collar points, lower buttons, close waist, long full skirt, square shoulder, large flaps, trousers close at the thigh and flared below the knee. Its first version was seen in the game without error lines (December 2026); its sleeves were made anew since, **untested in game**.
- `cwp_male_suit_padded_01`, 1980 to 2004, five cloths: broad padded shoulder, low button and notch, medium lapels, longer opening, wider tie, fuller trousers with pleats. **Untested in game.** "The suit of 1980 to 2004" below.
- `cwp_male_suit_double_01`, worn by about one man in three to 1957 and about one in ten from 1980 to 2004, six cloths: double-breasted, six buttons of which two close, broad peaked lapels, square shoulder. **Untested in game.** "The double-breasted suit" below.
- `cwp_male_suit_three_01`, for conservatives, businessmen and older men to 1957 and old conservatives to 1979, six cloths: open single-breasted jacket over a waistcoat of the same cloth with six buttons, the last one open. **Untested in game.** "The three-piece suit" below.
- `cwp_female_suit_tailored_01`, about 1946 to 1960, six cloths: fitted jacket, straight skirt and one of two blouses, with a round collar or with a bow. Its first version was seen in the game on seven women without error lines (December 2026); the neckline is new since then and untested there. What is different about it, how it is made and what is open: "The woman's suit" below.
- `cwp_male_suit_zhongshan_01`, 1946 to about 1987, six plain matt cloths: the Zhongshan (Mao) suit, a closed tunic with turn-down collar, five buttons and four patch pockets, and straight trousers. **Untested in game.** "The Zhongshan suit" below.
- `cwp_male_suit_safari_01`, about 1965 to 1990 in Africa, South and Southeast Asia, six plain light cloths: straight unlined jacket with a broad open collar over the bare throat, four buttons, four patch pockets, and straight trousers. **Untested in game.** "The safari suit" below.
- `cwp_male_field_jacket_01` in nine cloths and `cwp_male_beret_01` in five colours: [their own section](#field-jacket-camouflage-and-berets). Partly seen in the game.

All were compared with vanilla's own outfits in `gameview.py`, same body, poses, light and cameras.

## Where the clothes come from now

`gfx/portraits/portrait_modifiers/cwp_clothes.txt` already picks the most modern of vanilla's garments (three-piece suits, khaki service uniforms, greatcoats, the gown of Sun Yat-sen). Recombining is used up as a source, apart from small finds. What vanilla has no model for: the two-piece suit with a long tie, the woman's suit, open-collar shirts, battledress, peaked caps of the period, and what is ours by now (field jackets, camouflage, berets).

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
- A garment needs an accessory, a gene template that lists it, and an entry in `portrait_modifiers`. Our gene is in a file of its own (`common/genes/cwp_genes_clothes.txt`); vanilla spreads its accessory genes over several files in the same way. Template 0 of the gene is empty, because characters without a modifier get it; `cwp_male_suits` is 1, `cwp_male_suits_narrow` 2, `cwp_male_suits_wide` 3, `cwp_female_suits_tailored` 6, `cwp_male_field_jackets` 10. Gaps between the numbers do no harm (vanilla's `props` gene has two); 5 is the three-piece suit; 11 and 12 are set aside for garments in work. 13 is the Zhongshan suit, 14 the suit of 1980 to 2004, 15 the safari suit, 16 half safari and half two-button; 4 is the mixture of 1946 to 1957 with the double-breasted and a few three-piece suits.

### A game garment in another cloth

If a garment of the game has the right cut and the wrong cloth, an entity of ours can name the game's `pdxmesh` and masks and bring its own variation; no file is copied. `tools/3d/clothes/priest.py` does it for the priest's cassock (`cwp_male_outfit_priest_01`): the game puts silk on the cloth, which looks like black leather, ours has matt wool and silk only on the sash. It works because that garment's own properties texture is neutral (no metal, fully rough): look at it first, shine in there cannot be taken away by a pattern. `gameview.py` draws such an entity. It is worn through the template `cwp_male_outfits_priest` (index 20) by `cwp_christian_clergy_clothes`; **untested in game**.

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

Folder `tools/3d/clothes/zhongshan/`, all its texts and palettes written by its own `dyes.py` (`run.py zhongshan dyes MOD_ROOT`; leave the common `dyes.py` alone). For men only, and with trousers of its own: an entry that puts it on must not add legwear. Accessories `cwp_male_suit_zhongshan_01_<cloth>`, index 13 in the gene; shares: `mid_grey` 5, `blue_grey` 4, `navy` 4, `charcoal` 3, `olive_drab` 2, `grey_beige` 2. Years from general knowledge, without a source: China and North Korea to the middle of the 1980s, Vietnam to the 1970s or 1980s, before 1949 also Nationalist officials, later only Chinese ceremonies of state.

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

Folder `tools/3d/clothes/safari/`, lists and palettes written by its own `dyes.py` (`run.py safari dyes MOD_ROOT`; leave the common `dyes.py` alone). It began from the Zhongshan suit and uses that suit's drill and button relief by path. Accessories `cwp_male_suit_safari_01_<cloth>`, index 15 in the gene (16 is the mixture with the two-button suit, 48 to 50 those of the pops); shares: `sand` 14, `stone` 9, `grey_blue` 9, `pale_grey` 7, `olive_brown` 7, `dark_blue` 5. For Manley, Burnham and Nyerere see [Kariba suit](https://en.wikipedia.org/wiki/Kariba_suit) (Jamaica, early 1970s; barred from its parliament in 1981), for India the 1960s to 1980s [The Better India](https://thebetterindia.com/185389/india-icon-safari-suit-eighties-fashion-history). The other years and regions are from general knowledge, without a source: politicians about 1965 to 1990 in southern and eastern Africa, South Asia and Southeast Asia; less often in the Middle East and the Caribbean, about 1970 to 1985; after 1990 older men only (in the mod nobody but Kaunda and Nyerere). Always beside the lounge suit, never the only dress. No shoulder straps and no cloth belt: with four pockets they read as a uniform at 300 px.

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

Folder `tools/3d/clothes/padded/`, lists and palettes written by its own `cloths.py` (`run.py padded cloths MOD_ROOT`; leave the common `dyes.py` alone). Accessories `cwp_male_suit_padded_01_<cloth>`, index 14 in the gene; shares: `navy` 14, `charcoal` 12, `mid_grey` 9, `blue_stripe` 9, `grey_brown` 6, beside 8 for the two-button and 6 for the double-breasted suit. Its cut follows period photographs looked at on Wikimedia Commons (none copied); for the back none was found. `thin.py` takes over the Zhongshan suit's thinning by reference: a change there changes this suit too.

What it taught:

- Sew a sleeve with the first row of its own grid only, never with whatever lies within 0.30 cm (`join()` in the common `gamemesh.py`). Here a point of the left sleeve was sewn to the side seam 6 cm below the armpit: with the arm away from the body the side was pulled out into a beak. Crossed arms hide it; look at `idleFarmer1_1`, `crudehoe` and `idlePeasant1_1` on `plain` and `thin`. The older suits for men, the Zhongshan suit included, do not have it (the Zhongshan suit's nearest point is 0.21 cm away, so its own join has to stay).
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

Folder `tools/3d/clothes/double/`, lists and palettes written by its own `dyes.py` (`run.py double dyes MOD_ROOT`; leave the common `dyes.py` alone). Accessories `cwp_male_suit_double_01_<cloth>`, index 4 in the gene; the shares stand in `cwp_male_suits_postwar` (one in three) and `cwp_male_suits_padded` (one in ten). The years in history, from general knowledge without a source: 1946 to 1958 freely, older and conservative men to about 1962, conservative men again from about 1982 to 1992 (navy, chalk stripe, charcoal, mid grey; brown seldom), not from 1963 to 1980.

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

Folder `tools/3d/clothes/three/`, lists and palettes written by its own `dyes.py` (`run.py three dyes MOD_ROOT`; leave the common `dyes.py` alone). Accessories `cwp_male_suit_three_01_<cloth>`, index 5 in the gene; shares: `charcoal` 12, `navy` 11, `mid_grey` 8, `chalk_stripe` 8, `glen_check` 6, `brown` 6. The first numbers added up to exactly 255, and the game logged "weight sum exceeds 255"; 253 is fine (the hair genes). Keep a list well below that, about 100. Years from general knowledge, without a source: conservatives, bankers and older men about 1946 to 1957; old conservatives kept it to the end of the 1970s.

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

**Who wears it.** `cwp_female_tailored_suit_clothes` in `portrait_modifiers/cwp_clothes.txt`, weight 4000, for adult civilian women who do not wear a dress of their region (`cwp_portrait_character_female_regional_dress`), its twin `cwp_female_round_collar_suit_clothes` (gene index 51) for whoever may draw a draped headscarf, and `cwp_female_uniform_clothes` for women generals and officers, who have no uniform of their own yet. The suit has no last year, although the cut is one of the 1940s and 1950s, because there is nothing newer. No woman character draws vanilla's long European dress any more.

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

`accessory = ...` in `portrait_modifiers` finds only what stands in the template's `male` list; a woman's garment named there logs "Can't find accessory" and is not worn. Pick it with `range`: `{ 0 0.49 }` is the first of two, `{ 0.51 1 }` the second. `check_mod.py` finds this and every gene, template or piece that does not exist (`check_portraits.py`).

The numbers inside the gene's template (cloths) are true shares, because `range = { 0 1 }` draws evenly over them; four cloths among seven women agree with that. So are the weights of the blouse patterns in the accessory variation, as far as seen (one patterned blouse in seven).

Queens and heiresses wear the suit too (`cwp_female_monarch_clothes`), South Asian ones the sari, Arab ones the black dress. Known gaps: the shalwar kameez (Benazir Bhutto has a sari) and the Burmese htamein (Aung San Suu Kyi has the suit). What they wear on the head: Headscarves, below.

### Women in the portraits of pops

No trigger tells a woman in a pop from a man, so one entry dresses both: what she wears is the `female` list of the template his clothes come from. Vanilla's lists gave her a bodice, a bustle dress or a striped gown of the nineteenth century (seen in Korea in 1946, and the same for every culture). Templates 30 to 47 of `cwp_modern_clothes` repeat vanilla's men's pieces in vanilla's order and have women's clothes of our own choice; the five templates of lounge suits and the priest's have a women's list too. **A new entry that can dress a pop takes its clothes from such a template, never straight from vanilla's** (`european_*`, `civilian_coats`, `coats`, `outfits` of uniforms and clergy).

| Pops | She wears |
|---|---|
| Townspeople of the West, Japan, Turkey, Iran, Israel, Southeast Asia and China, Latin America's Indians, the Arctic and Oceania; Koreans by lot with the hanbok until 1979 | the tailored suit. He has the suit of the decade, as the characters do |
| Arab, African and steppe townspeople | dress of their region; from 1980 by lot the tailored suit too |
| Workers and farmers | where a regional dress applies to him, hers of the same people: East Slavs until 1964, Koreans and Chinese until 1979, Latin Americans, the Arctic, Oceania and villages of Turkey and Iran until 1999, Arabs, Africans, the steppe, South Asia and Latin America's Indians always. Else, or by lot, the tailored suit in four plain cloths, a stand-in: there is no frock, overall or later woman's garment yet |
| Communist China: townspeople and workers to 1983, then by lot to 1989, countryfolk by lot to 1989; Vietnamese townspeople under the communists by lot to 1986 | jacket and trousers (`female_outfit_chinese_01_low`) or a plain tailored suit; he wears the Zhongshan suit (`cwp_zhongshan_pop_clothes`) |
| North Korean townspeople to 1984, then by lot; workers by lot | hanbok or a plain tailored suit; he wears the Zhongshan suit |
| Bureaucrats of the Republic of China by lot to 1975 | the tailored suit; he wears the Zhongshan suit |
| Townspeople of Africa and South Asia, 1965 to 1989, by lot; of Southeast Asia by lot with the suits | dress of their region, sari, tailored suit; he wears the safari suit (`cwp_african_safari_clothes`, `cwp_south_asian_safari_clothes`, `cwp_southeast_asian_safari_clothes`) |
| Workers and farmers of Southeast Asia, until 1979 (rural folk 1999) | vanilla's `female_outfit_chinese_01_low`, jacket and trousers |
| South Asia, and Hindu and Sikh clergy | vanilla's blouse and skirt with the cloth of the sari (`cwp_pops_sari_cloth`; without it the belly is bare), also where he wears a suit. His suits are one mixture for all years from 1980 (7 padded, 4 two-button, 3 narrow), to spare entries |
| Africa | vanilla's wrapped dresses without the loincloth `female_outfit_african_common_02` |
| Soldiers, officers, Christian, Jewish and other clergy | the tailored suit in dark cloths. Muslim clergy vanilla's Arab dress, Buddhists the robe and shaven head of a nun |

Vanilla's women's outfits were drawn and judged by picture. Fit for the period: `indian_*` with the top layer, `arabic_*`, `central_asian_*`, `korean_common`, `slavic_01_low` (village, to about 1960), `chinese_01_low`, `african_common_01` and `_03`; in villages also `south_american_01_low`, `circumpolar_01_high` (a fur parka), `korean_low_01` and, for feasts rather than every day, `polynesian_01_low`. Not: `south_american_01_high`, `european_common`, `european_agitator`, `working_class`, `polynesian_01_high`, `chinese_01_mid`, `chinese_agitator`. None of this has been seen in the game yet.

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
- Whoever may be in a field jacket (`cwp_portrait_field_dress`, `cwp_portrait_field_wearer`) draws none of these hats: `cwp_portrait_hat_character` leaves them out.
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

## Headscarves, headwraps and veils

Women characters covered their head nowhere until January 2027. They do now, with vanilla's models, which are good; models of our own may replace them later. **Untested in game.** They hang on a gene of their own, `cwp_headscarves` (`common/genes/cwp_genes_headscarves.txt`; template 0 is empty), and whoever gets one gets `no_headgear` in vanilla's `headgear`. Who wears what stands in `common/scripted_triggers/cwp_portrait_headscarf_triggers.txt`: for each woman at most one entry of `cwp_headgear.txt` holds, and the numbers in the template are the shares.

| Woman character, civilian | Covers her head with |
|---|---|
| Muslim in the plain black dress (Arabian peninsula; Arab countrywomen and landowners; African Muslims of the old order; Muslims under a theocracy; invented Arab queens). Christian Arabs wear the dress bareheaded, West Africans until 1979 the headwrap | always: two in three the black hijab `female_headgear_arabic_low_tier_01`, else the draped scarf in plain cotton |
| Invented Muslim of the devout in the tailored suit, not in a communist country; Samia Suluhu Hassan | always the draped scarf, one in five with vanilla's gold lace (`female_headgear_arabic_common_03`) |
| Other invented Muslim in the suit: of the rural folk in any year; from 1980 every Arab, African and Southeast Asian | the same, half of them |
| In the sari, with the Indian cosmetics: Muslim of the old order or under a theocracy; Khaleda Zia, Sheikh Hasina | always a loose veil, brown or white (`female_headgear_indian_high_01`, `_02`); Benazir Bhutto always the white one |
| In the sari: other Muslims, and the rural folk of every faith in the north and west of South Asia | the same, half of them |
| African, not Ethiopian, where no row above holds; old order, Ellen Johnson Sirleaf, Joyce Banda and Wangari Maathai always; Winnie Mandela like the others | headwrap, half of them; two in three in a print |
| East Slav of the rural folk or the devout, until 1964, with the Slavic cosmetics | kerchief (`female_headgear_slavic_common_01`), half of them |
| Hebe de Bonafini, with the same cosmetics | the kerchief in white |

`tools/3d/clothes/headscarves.py` writes three pieces in cloths of our own, like the priest's cassock only an entity, an accessory, a variation and a palette on vanilla's mesh: `cwp_female_headwrap_print_01` (strip weave, wheels and knots from vanilla's African patterns in six colourings; vanilla's own wrap is plain in eight colours) and `cwp_female_headscarf_plain_01` (seven plain colours without the lace), and `cwp_female_kerchief_white_01`.

- The bow of the second blouse comes through a draped scarf. Whoever may draw one therefore wears a suit from the template `cwp_female_suits_round_collar`.
- Vanilla's two face veils with a gold tube and the headdress with coins are of the nineteenth century and stay unused; there is no niqab.
- Drawn in `gameview.py` with the tailored suit: the headwraps, the draped scarf, the hijab, the kerchief on a bald head. **Not drawn, to be seen in game**: women's hair under the kerchief, the veils on the sari, hijab and scarf on the black dress, the scarf on a heavy face.
- The tags: `no_hair` takes the hair away, `headgear` and `slavic_common_01` ask for a version of the hairstyle for under a hat. Queen Victoria's hair, which many leaders' DNA names, has none, so Bhutto and Hasina get `arabic_hairstyles` (`cwp_veiled_leaders_hair`). Vanilla's `female_hair_indian_03`, common in South Asia, has none either: look at it under the veil.
- Known gaps: Central Asian women in steppe dress go bareheaded; no niqab; the Mothers' kerchief was tied under the chin, vanilla's is tied behind.
- Pops still get vanilla's headgear. The years and shares are from general knowledge, not checked against a source.

## What is open

- Untested in game: the three men's suits as rebuilt, the suit of 1980 to 2004, the Zhongshan suit, the matt cassock, and whether the plain weave stays calm when the portrait moves. The double-breasted suit (folds show in front) and the three-piece suit were seen right in January 2027 on western politicians of 1946, the three-piece only from the front. The safari suit was seen right the same month, on leaders in 1970; not yet Kaunda, the pops and the lining when a leg moves. Seen in the game with the first version of the two-button suit: variations load, ties differ between characters, trousers show, colours agree with `gameview.py`.
- The narrow suit's proportions come from written measurements of period garments, not from pictures; the wide suit's from general knowledge of the period, not from a measured source.
- The wide suit against vanilla's coats: crossed arms are still a little rounder than `ceo_02`'s, the sleeve head is smoother and the back plainer than on `male_civilian_coat_european_02`, and one looks further into the cuffs. On `fat` and `infant` men the right flap still ends as a thin sliver in `general_vs_left_saber`. On `infant` a small dark step stays in the raised armpit in `hattop_idle`, and a dark jagged fold shows in the crook of the right arm in `emotions_idleScheming`. On `fat` the tie's lower end has a painted dark V where the belly opens the jacket, on all three suits. On heavy and `infant` men the wrist touches the cuff in `emotions_idleScheming`.
- How often it is worn. **A weight in `portrait_modifiers` is a rank, not a share** (seen in the game, December 2026): of the valid entries the one with the highest weight is worn, and only entries of equal weight are drawn by lot. An entry of 1000 beside one of 4000 never shows. So:
  - what is to alternate gets the same weight, which gives equal shares;
  - unequal shares are the numbers in one template of the gene (`common/genes/cwp_genes_clothes.txt`), with `range = { 0 1 }`. The cuts of one span of years therefore share one template, and there is one entry for each span, never two valid at once (`cwp_portrait_era_*`). A new cut goes into the template of its years, not into an entry with a weight of its own;
  - this cannot mix our suits with vanilla's coat and waistcoat, which are three other genes: only equal weights can.

  | Character (civilian man) | Wears |
  |---|---|
  | Until 1957: businessmen, industrialists, landowners and the devout, and everybody from the age of 55, unless in regional dress only | the three-piece suit joins the draw as an equal (`cwp_portrait_character_three_piece_suit`): beside the suit alone half and half. From 1958 to 1979 only those of these groups who are 65 or older. Upper strata pops with a suit to 1957 too, level with everything else they draw (gown, fur-lined overcoat). Shares in the rows below shrink where it joins |
  | No regional dress, until 1957 | in twelve about seven the two-button suit, four the double-breasted, one the three-piece |
  | No regional dress, 1980 to 2004 | the padded suit; one in eight the two-button suit, one in ten the double-breasted |
  | No regional dress, from 2025 | two-button suit |
  | No regional dress, 1958 to 1969, and 2005 to 2024, when the slim cut was back | narrow suit; 1 in 5 the two-button suit |
  | No regional dress, 1970 to 1979 | wide suit; 1 in 4 the two-button suit |
  | Western agitator without office, November to February (DLC) | suit or overcoat, half and half |
  | Arab, in a country of the Arabian peninsula, Kuwait, Qatar or Bahrain | always the robe with the keffiyeh, business leaders too; not officers, clergy and communists (South Yemen) |
  | Arab elsewhere (Egypt, Syria, Lebanon, Iraq...) | suit, until 1952 half of the Muslims with the tarboosh; only invented landowners and men of the rural folk the robe with the keffiyeh |
  | Steppe, until 1979 | always regional dress |
  | Southeast Asian | suit; until 1979 invented landowners of Thailand, Laos and Cambodia vanilla's Siamese coat, a court dress that looked wrong on Sukarno |
  | African, until 1979 | suit or regional dress, half and half (1965 to 1989 thirds, next row) |
  | African, South Asian and Southeast Asian, 1965 to 1989, unless in regional dress only (most South Asian politicians until 1979, whose Gandhi cap must not meet it) or Vietnamese in a communist country | the safari suit joins the draw as an equal (`cwp_portrait_character_safari_suit`): beside the suit alone half and half, beside suit and regional dress a third each |
  | Arab outside the peninsula, Caribbean, white South African, 1970 to 1985 | the same with a mixture of half safari suits and half two-button suits, so one in four wears it (`cwp_portrait_character_safari_suit_rare`) |
  | Kaunda and Nyerere from 1965, Manley and Burnham 1972 to 1988, as civilians | always the safari suit (`cwp_portrait_character_safari_suit_always`) |
  | South Asian until 1979 | Nehru coat (DLC) or kurta, half and half, half of the non-Muslims with the Gandhi cap; trade unionists, and Muslims of the intelligentsia, the petty bourgeoisie and business: suit or Nehru coat. From 1980 all but the devout, rural folk and landowners: suit or Nehru coat, until 1989 or the safari suit |
  | African from 1980, not in business | suit or African dress, half and half; until 1989 a third each with the safari suit |
  | Chinese outside the communist states, until 1979 | suit; landowners, rural folk and the devout the long gown that vanilla gives Sun Yat-sen (`cwp_chinese_gown_clothes`). Under the Republic of China, until 1975, suit or Zhongshan suit, half and half (not business, not the old order) |
  | Chinese, Korean, Vietnamese men in a communist state | the Zhongshan suit (`cwp_portrait_character_zhongshan_always`): China to 1983, North Korea to 1984, Vietnam to 1975; then it or the lounge suit by lot (`_late`): China to 1989, Vietnam to 1986, North Korea always. Deng, Kim Jong-il and Kim Jong-un never change. This goes by culture and communist country, so Koreans or Chinese in the Soviet Union wear it too. Party leaders of the Armed Forces without a uniform (Deng, Kang Sheng, Kim Jong-un and others) stand in `cwp_portrait_character_party_civilian`. The years are from general knowledge, not checked against a source |
  | Clergy: the historical people in `cwp_portrait_character_clergy_by_name`; of the invented men the rulers and the devout of a theocracy, the devout among Shiites, and agitators of the devout who are not Protestants | cassock, robe or habit of their faith. Everybody else of the devout is a layman (as Adenauer, De Gasperi, Schuman and Mukherjee were) and dresses like any politician of his culture |

  Regional dress ends with 1979, but the devout, the rural folk and the landowners keep it, all but the Chinese gown and the Siamese coat. Business leaders wear no regional dress, but for those of the Arabian peninsula and of South Asia. Clothes and headgear are drawn apart and know nothing of each other, so whoever may draw a hat of his people must not be able to draw a suit: both ask `cwp_portrait_character_regional_dress`, and `cwp_portrait_character_regional_dress_only` keeps the suits away. A new bishop or mullah among the character templates needs a line in the list of clergy. The older suit with waistcoat is only for monarchs without the uniforms (DLC). The template numbers have been seen to vary the cloths in the game; that they give the shares exactly has not been counted.
- The trousers have no shoes and the figure then has bare feet. No portrait camera of the game sees lower than 53 cm above the ground; only the main menu's might.
- The sleeves are livelier than coat 01's and `ceo_02`'s, but the fine bright network of `male_civilian_coat_european_02` (shiny cloth) is not reached and hardly fits worsted.
- From three-quarter with crossed arms the sleeve's head is still a little rounder and smoother than on `male_civilian_coat_european_02`, whose fine short creases (under 1.5 cm) in front and behind the upper arm are about twice as steep as ours.
- On `fat` and `infant` the right pocket flap ends as a thin strip in `general_vs_left_saber`, on all three suits; on heavy men flaps still dip into the belly fold. On the `fat` build, in `hatmonocle_idle` the thumb goes through the skirt.
- Pixels of skin that `poke.py` counts on the plain and the fat build: first suit 531 and 713, narrow suit 334 and 1,171, wide suit 390 and 379, vanilla's coat 02 313 and 808, coat 01 1,445 and 3,718. Most of it is the look into the cuffs, on the fat build the armpit (next but one).
- The narrow suit's pocket square bends with the chest when the arms are crossed (`idle8_1`): it follows the skin weights of the cloth under it.
- On the heaviest build a patch of skin shows at the armpit when an arm lies on the back (`general_vs_*_caneback`), seen from the side, a little more on the narrow suit. Vanilla's coats open there too, and wider, but mostly show a shirt; coat 01 also shows skin from behind.
- With the wrist bent far back (`emotions_idleScheming`) the upper side of the cuff slips under the sleeve, and on the `infant` build the wrist touches it; on the wide suit the cuff then comes through the sleeve's edge in two or three small jags, seen only from close by.

## Field jacket, camouflage and berets

Seen in the game on 31 December 2026: the olive jackets, all five camouflages and all five berets on soldiers, the flat British helmet, Guevara, Montgomery's beret. The rules for shares: camouflage and berets in France in 1958, helmets and berets in Britain in 1952. **Untested in game**: the round and the Vietnamese helmet, generals at a front, guerrilla leaders. Scripts: `tools/3d/clothes/field/`. Numbers beside vanilla's under "Checks".

| Piece | Accessories | Points / triangles | Texture, px/cm |
|---|---|---|---|
| Field jacket with trousers and undershirt: four pockets, covered fastening, open collar, a cut between the American M-1951 and M-65 | `cwp_male_field_jacket_01_` + `olive`, `olive_drab`, `khaki`, `grey_green`, and in camouflage `leaf` (American, 1967), `tiger` (Southeast Asia), `lizard` (France, Portugal), `birch` (Soviet), `woodland` (American, 1981) | 6,446 / 11,261 | 2048; fronts 15, sleeves 13, back 9.5, trousers 9.5 in front, 6.5 behind |
| Beret | `cwp_male_beret_01_` + `black`, `maroon`, `green`, `olive`, `red`; `black_long_hair` for Guevara's curls; `black_with_jacket`, `olive_with_jacket`, `red_with_jacket` for guerrilla leaders | 2,194 / 4,057 | 1024; 28 |

One jacket stands for all armies, and `woodland` for every four-colour print since the 1970s, the British one included. The prints are drawn by rule (`camo.py`), not from scans; the badge on the beret is invented. There is no woman's version: women among soldiers and officers wear vanilla's dress, as with vanilla's uniforms.

### Who wears them

Who, where and from when stands in `common/scripted_triggers/cwp_portrait_field_triggers.txt`, the entries in the last sections of `cwp_clothes.txt`, `cwp_headgear.txt` and `cwp_hairstyles.txt`. A date only says from when to when a thing was in use.

**An army equips by its country, not by the man's own people.** The rules below ask for the country's primary cultures (`any_primary_culture`): a Tajik in the Afghan army looks like his comrades, not like a Soviet soldier. Only what belongs to the man himself asks for his culture: African hair, and where guerrilla leaders and agitators are at home. A country with several primary cultures belongs to the first row that fits one of them; `RUS` and `RSF` are always the Soviet army, other countries only if all their primary cultures are Soviet peoples.

| Who (men only) | Where | From when | In the field jacket |
|---|---|---|---|
| Soldiers (pops) | Countries that are not communist; communist ones too in a liberation war (`cwp_guerrilla_war`) or a revolution | 1950 | 1 in 3, from 1992 1 in 2 |
| | Communist countries | 1960 | the same |
| | The Soviet army | 1968 only camouflage suits; 1980 | 1 in 12; then the same |
| Officers (pops) | As the soldiers | as the soldiers | 1 in 7, from 1992 1 in 4; early Soviet ones 1 in 12 |
| Generals who have arrived at a front; in a country that fights a liberation war or a revolution all generals and the politicians of the Armed Forces | As the soldiers | as the soldiers, Soviet ones 1980 | always |
| Rulers, admirals, all other generals | | | never, they have [dress uniforms](clothes-officers.md) |
| Fidel and Raúl Castro, Guevara, Sankara, Chávez; Saddam Hussein as ruler; Ortega while his country is communist or in a revolution or liberation war | | | always, as rulers too |
| Guerrilla leaders under 60: agitators of the Armed Forces; agitators of the countryside with a revolutionary ideology; during a liberation war or a revolution every revolutionary | The Armed Forces' everywhere, the countryside's in Latin America, Africa, the Middle East, South and Southeast Asia | as the soldiers | always, unless other clothes weigh more: Chinese, Korean and Vietnamese ones in communist countries keep the Zhongshan suit (20,000) on purpose |
| Revolutionary agitators under 30 | The same regions | 1959, in communist countries as the soldiers | always; at 30 they put on a suit |
| Radical, pacifist, green and revolutionary agitators under 30, always bareheaded | The West and Japan | 1965 to 1994 | the same |

| Cloth | Who | From when | Share of the soldiers' jackets (officers' within a tenth of it) |
|---|---|---|---|
| Plain, always exactly one | `olive_drab`: the USA until 1953, Japan, South Korea, China and Taiwan while not communist (but not Hong Kong, Singapore and Macao), Greece, Turkey, Latin America until 1960. `khaki`: the Soviet army, Arab countries, Iran, Afghanistan, Pakistan, North Korea. `grey_green`: Central, Northern and Eastern Europe, Italy. `olive`: all others | 1950 | the rest |
| `leaf` | USA | 1967 to 1981 | 1 in 4 |
| `tiger` | Southeast Asia (but not Singapore, nor India for its hill peoples), not communist | 1962; 1976 | 1 in 2; 1 in 4 |
| `lizard` | France 1951 to 1962, Portugal 1961 to 1974 | | 1 in 2 |
| | Portugal otherwise 1955 to 1994, Israel 1963 to 1968, Arab countries 1970 to 2004, Africa 1975 to 2004, guerrillas there 1961 to 2004 | | 1 in 4 |
| `birch` | The Soviet Union as above, no generals | 1968; 1980 | all; 1 in 4 |
| `woodland` | Britain 1968, all others 1985 | | 1 in 4 |
| | Britain 1975, the USA October 1981, all others 1992 | | 4 in 5; where a print from above is still in use, 2 in 3 |

Commanders at a front wear camouflage as often as plain cloth where its share is 1 in 2 or more, and none where it is 1 in 4 (cloth of picked troops). Guerrilla leaders draw by lot among all that their side has.

On the head, with the field jacket:

| What | Who | How often |
|---|---|---|
| Nothing | Everyone in field dress | the rest: nearly all Americans, 3 in 4 in other Western armies and the Third World, 1 in 2 in Britain and France from the 1960s and in communist armies, 1 in 3 in Britain before and in South Asia until 1984; commanders at a front 3 in 4, in Britain and in France from 1962 1 in 2 |
| Flat British helmet (vanilla's) | Pops of Britain, Canada, Australia, New Zealand and the like until 1959, of India, Pakistan and the rest of South Asia until 1984 | nearly 1 in 2 |
| Round steel helmet with a star (vanilla's Japanese one of 1930, no DLC needed) | Pops of communist countries, China until its beret | nearly 1 in 2; the Soviet army 1 in 4 until 1979; all from 1992 2 in 5 |
| Green sun helmet (vanilla's) | Communist Vietnam, its generals too; historical people never | the same; generals 1 in 2 |
| Turban | Sikhs | always |
| Black, maroon or green beret | Not communist and not the USA, from 1950, West Germany from March 1970, Japan from 1992. Red ones too in France from 1957 and in the Third World (but not New Zealand, for its Maori) from 1960; olive ones in Britain (for its khaki one) and from 1962 in France | 1 in 4, every colour as often as the others; France from 1962 and Britain from 1960 1 in 2 |
| | USA: green from September 1961, maroon from 1973, black from 1975 | 1 in 12; no commanders |
| | USA, black for the whole army, June 2001 to June 2011 | 1 in 2 |
| | Pops of communist countries from 1963: black, maroon; in Latin America and the Caribbean, after Cuba's militia, olive as well; China olive from May 2000. Generals only the olive one | 1 in 12; Latin America 1 in 4; China 1 in 2; generals 1 in 2 |
| Beret with the jacket | Invented guerrilla leaders from 1956 (black, olive, from 1970 red), not Iranians, Afghans and Kurds | 1 in 2; 1 in 3 where a hat of their people weighs the same, none where it weighs more, such as the keffiyeh |
| Their own beret | Guevara and Saddam Hussein (as ruler) black, Sankara maroon, Chávez red | always |
| | Montgomery black **with every uniform, the officers' khaki tunic included**. A deliberate exception to "no beret with a dress tunic": it is how he was known | always |

Western soldiers have no helmet, because vanilla has none that fits them: the numbers of the helmet are left free for one of our own, and those men go bareheaded. Historical people get no hat by chance, because they keep their own hair.

### How the rules hang together

- **The highest weight wins.** `selection_behavior = weighted_random` does not draw in proportion to the weights: the game puts on the entry with the highest weight, and only entries of the same weight are drawn by lot. Seen in the game in December 2026. A suit with 4,000 beside 1,000: 13 of 13 leaders in it. Lizard with 8,000 beside 10,000 and berets with 1,000 to 2,500 beside 18,000: none on any of nine French soldiers, at a twentieth of the weights either. Haircuts with 1,000,000 each: both, about half and half. Vanilla's files are written for it: `japanese_common_clothes` weighs 90 beside the usual 100 and "should be overwritten by all other cases", and hats of which "it is extremely important that this hat is worn" lie just above the rest. So an entry that weighs less than another of the same man **never shows**. Three ways to unequal shares, all in use here (for soldiers', officers' and commanders' field dress they are right even if the game should draw in proportion after all):
  - Pops: the number of the portrait (below) leaves only one kind of thing, in bands of numbers (`cwp_portrait_field_number_*`).
  - Characters: one entry with `range = { 0 1 }` on a template of our gene, whose own numbers are the shares, `empty` for none. The five cloths of the first suit show that this draw does work.
  - Equal weights for an even draw.
- **One trigger settles it: `cwp_portrait_field_dress`**, for soldiers' and officers' pops, commanders in the field and the leaders known in olive. The game draws clothes, headgear and hair from three groups that know nothing of each other; all three ask it. Every weight of ours is multiplied by 1,000 for these men, so a settled one weighs about 10,000,000 (hair a flat 1,000,000); that lifts it above the other uniforms, 20,000 to 22,000 each. Another uniform that must not meet field dress asks for `cwp_portrait_field_dress = no`, as `cwp_portrait_officer_own` does.
- For a pop the trigger reads the number from 0 to 100 that the game keeps for its portrait, `pop_weight_modifier_scale` (vanilla makes it fat or thin with it): 30 to 45 are in field dress, soldiers up to 65, and from 1992 officers up to 55 and soldiers up to 80. The overweight and the thinnest therefore never are. The same number settles who of them wears a helmet (`cwp_portrait_field_pop_helmet`), a beret (`cwp_portrait_field_pop_beret`) or camouflage (`cwp_portrait_field_pop_camouflaged`). The number is not spread evenly in every country (31 December 2026: 10 of 14 American pops below 40, and probably two of nine British ones between 76 and 85), so the lists take it in small steps, every 12 for hats and every 7 for cloth, which also mixes cloths and hats. Judge shares in the game over several countries, not over one.
- Guerrilla leaders and agitators are not in it. Their jacket has a weight above civilian clothes and below a uniform tunic, and a tag decides about the hat: the jackets set `cwp_field_jacket`, a `_with_jacket` beret asks for it in `required_tags` and shows nothing without it. **To be seen in the game:** vanilla passes tags from hats to hair and beards, never from clothes to a hat. If the engine does not do it, these men simply go bareheaded.
- Berets and helmets have a gene of their own (`common/genes/cwp_genes_field_headgear.txt`), because vanilla's `headgear` cannot be added to without overwriting its file. An entry that puts one on also sets `headgear` to `no_headgear`. All of it is `mode = add`: with `replace` a garment of ours stays invisible (only hair is `replace`, as in vanilla).
- The jacket's entries set `medals` to `no_medals`: pinned to a uniform's chest, they would hang over the open collar.
- **Hair.** The military cuts of `cwp_military_hair` have 19th-century hair at the sides, which only a cap hides, and a haircut cannot know which hat was drawn. So men in field dress, and guerrilla leaders who may draw a beret, get one of three vanilla cuts that suit every hat they may draw. Under a helmet it is the combed one (`male_hair_european_04`), which the tag `cap1` of the helmet makes flat there; crops come through helmets on tall heads. All others have the crop (`05`, also under a beret, by its tag `pope_cap1`) or the close crop (`13`); officers, commanders and guerrilla leaders can have the combed one too. Men of African descent without a helmet have the close crop only: vanilla's curls come through the felt. Women among the pops get one of vanilla's cuts 01, 02 and 04 by the same entries. Historical people keep their own hair, apart from the five known by their beret, and Sikhs the hair under their turban.

### Making them

Jacket: `run.py field STEP` in the usual order, `dyes MOD_ROOT` included (it has a `dyes.py` of its own, which writes `cwp_field_clothing.txt`). Beret, in `field/beret`: `drape.py`, `mesh.py MOD_ROOT`, `paint.py MOD_ROOT 1024`. What was learnt for soft cloth and hats:

- The suits' solver keeps cloth near its design; on washed cotton that gives a balloon. `cloth.py` lets a fine net hang from the collar, pulls the cord at the waist, and then gives the cloth more length than room, most where a worn jacket is pushed together (`CREASED` in `suit_drape.py`).
- Judge sleeves in `khaki`. Olive and camouflage hide dents that the light cloth shows.
- The folds that crossed arms need look like a ladder of dents on a hanging arm. They are few, long and slanting, and painted only where crossed arms show them (`hanging` in `bake.py`).
- Pockets, collar and the band over the fastening lie on the jacket in thin layers. Whatever is hidden below is cut away or sunk (`sunk` in `gamemesh.py`), or it comes through on heavy builds and in crossed arms, the raised cloth beside the sleeve's seam under the end of the shoulder strap first of all; the skirt of a heavy man falls from the belly (`fallen`) and does not follow the body under it.
- **Pattern textures (`colormask`, `normal`, `properties` of `pattern_textures`) must be 512 x 512 with ten mips, DXT5, even one of a single colour.** All 262 of each kind in vanilla are; the shader takes them from one array, so a small one may show another's pattern or nothing. Palettes may have any number of rows.
- **Name all four channels (`r`, `g`, `b`, `a`) in the `pattern` of a `variation`, even those the masks do not use.** For each one left out the game logs "Could not find pattern []" and "Could not find pattern_layout []"; the berets first had only two.
- A print uses all four channels of the pattern's masks: the ground, then three colours laid over it. A row of the palette is the same print, fresh or washed out, with trousers and undershirt to match.
- The game's genes for the skull move bones, and a hat follows only as far as its bones do. `beret/heads.py` makes head shapes to fit it on.

### Checks

`poke.py ENTITY all`, skin pixels over 78 poses and six views:

| | plain | fat | thin | old | thick |
|---|---|---|---|---|---|
| Field jacket | 770 | 1,267 | 1,719 | 1,459 | 813 |
| Narrow suit | 480 | 1,544 | | | |
| First suit | 1,019 | 1,301 | | | |
| Vanilla's coat 02 | 313 | 808 | | | |
| Vanilla's coat 01 | 1,445 | 3,718 | | | |

The undershirt comes through the jacket nowhere, on 13 builds. The beret on 80 heads: never more than 1.6 cm off, the felt at most 0.6 cm under the skin. Hair in front of the hat, pixels of a head 520 x 560 seen from the front, on the average and the worst of 12 heads (9 for the beret):

| | combed | crop | close crop | African curls, flat |
|---|---|---|---|---|
| Round helmet | 25 / 54 | 132 / 920 | 67 / 574 | |
| Flat helmet | 101 / 172 | 354 / 1,676 | 299 / 2,028 | |
| Our beret | | 48 / 90 | 120 / 702 | 830 / 1,993 |
| Vanilla's beret | 469 / 622 | | | 1,060 / 1,914 |

The rules were worked out with the officers' in place, in 685,000 cases from 1946 to 2040: every heritage and every culture they name, all 482 countries of the mod as western and as communist ones, pops with every number that matters, generals at home and at a front, admirals, politicians and rulers, liberation war and revolution, summer and winter; 221,000 of them again without the DLC. Every entry puts on one garment and at most one hat; all men of one army have the same plain cloth and the same choice of prints and hats; a hat that does not belong to the clothes, a uniform cap with field dress or a beret with a tunic, comes up in at most 5 of 1,000 portraits (but for Montgomery); no hair meets a hat it does not suit.

### What the common tools could take over

The common files in `tools/3d/clothes` are unchanged; what is new lies in the copies in `field/`. Useful for every garment:

- **Layers.** Cloth under a sewn-on piece is cut away or let down (`sunk`, `level` in `gamemesh.py`, `beneath` in `pieces.py`), and the layers stay in order when two body shapes add up (`Layers`). The common `keep_clear` pushes a part whose normals face the body the wrong way; `gamemesh.py` turns the collar's inside round for it.
- **Sleeves.** Bone weights that change quickly in the crook of the arm (`CROOK`), a rounder shoulder and upper sleeve (`shaped` in `suit_drape.py`), folds of crossed arms kept quiet where hanging arms show them (`hanging` in `bake.py`).
- **Skirts.** On a heavy man the skirt falls from the belly (`fallen`).
- **Texture layout.** `tight.py` is the common search on rows of bits, so fast that thousands of orders can be tried.
- **Preview.** `gameview.py` should draw a build outside the repo, and warn when a pattern texture is not 512 x 512 with ten mips.
- **Checks.** What counts as covered skin as a setting of `poke.py` (here a wrapper). Used here, but not in the repo: checks for sewn-on pieces under the cloth, hovering buttons, hats on 80 heads and hair in front of a hat, and a model of the portrait rules that works out the cases above.

### What is weaker than vanilla, and what a launch must show

- No American, Soviet or later western helmet and no field cap: these are the pieces that field dress lacks most. The round helmet of the communist armies is a Japanese one with a small star in front. Vanilla ships six winter caps (`male_headgear/winter_cap`, with and without a peak, two with a star) that no entity uses.
- Close by: light dashes inside the jacket's collar at the back of the neck, faint angular lines at the waist, pockets that lie rather flat, and from behind a ragged centimetre in the seam of the right armpit.
- To look at in the game: `error.log`; on 1 January 1946 Montgomery, ruler of the British zone in Germany, in his black beret, the only man in a piece of this section on that day; about one soldier's portrait in three (men) in field dress from 1950, for the spread of the pops' numbers is not documented, with short hair and headgear that belongs to it: try the USA, Britain, France and the Soviet Union in the 1950s, 1968 and 1985; a general at a front in the jacket, without medals and sash, and in his dress uniform again at home; women among the soldiers are dressed and have hair; a Latin American guerrilla leader in the jacket does show his beret, one in a suit has none; camouflage does not shimmer when the portrait moves.

Dates and patterns: camopedia.org (USSR, USA, United Kingdom, France, Portugal, Israel, Tiger stripe, Lizard, Woodland, Cuba, Angola, Syria, Thailand, Philippines) and Wikipedia (Military beret and its colours, Berets of the United States Army, Disruptive Pattern Material, Brodie and Mk IV helmet). From memory only: the communist naval infantry's black beret of 1963, and how long India and Pakistan kept the flat helmet.

## Source and licence

`gfx/models/portraits/cwp_clothes/`: original, `tools/3d/clothes`, Cold War Project, the mod's own.

`.claude/rules/gui-gfx.md` still says that new models cannot have skeletons. The trial suit has worked in the game, so that line is wrong and can go.
