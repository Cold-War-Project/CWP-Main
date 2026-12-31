# Officers' uniforms and caps

Read [clothes.md](clothes.md) first: how a garment works in the game, the steps, the traps. This file has only what the officers add. Everything here is **untested in game**; it was compared with vanilla's officers in `gameview.py`, same body, poses, light and cameras.

## What there is

| Garment | Accessories | Points / triangles | Texture |
|---|---|---|---|
| Western tunic, about 1946 to 1990, with shirt, tie and trousers | `cwp_male_officer_tunic_west_01_` + `army_green`, `olive_drab`, `khaki`, `khaki_tabs`, `tropical`, `tropical_tabs`, `stone`, `air_force`, `navy`, `white` | 7,148 / 12,290, with collar tabs 7,300 / 12,506 | 2048 |
| Western peaked cap | `cwp_male_cap_officer_west_01_` + `army_green`, `olive_drab`, `khaki`, `khaki_red`, `tropical`, `tropical_red`, `stone`, `air_force`, `white` | 946 / 1,509 | 512 |
| Soviet tunic with a stand collar, 1943 to 1969, with trousers | `cwp_male_officer_tunic_soviet_01_` + `khaki`, `air_force`, `white` | 5,942 / 10,376 | 2048 |
| Soviet tunic with an open collar, from 1969, with shirt, tie and trousers | `cwp_male_officer_tunic_soviet_open_01_` + `service`, `service_air_force`, `parade`, `parade_air_force`, `parade_belt`, `parade_air_force_belt` | 6,969 / 11,992, with the gold belt 7,262 / 12,472 | 2048 |
| Soviet peaked cap | `cwp_male_cap_officer_soviet_01_` + `army_early`, `air_force_early`, `army`, `air_force`, `parade`, `parade_air_force`, `white` | 946 / 1,509, the early ones 925 / 1,469, the air force's later ones with wings 1,034 / 1,649 | 512, one sheet for all three |
| French kepi of a general | `cwp_male_kepi_officer_01_general` | 810 / 1,269 | 512 |
| Gold cords on the right shoulder, over the western tunic | `cwp_male_officer_cords_01` | 1,387 / 2,260 | 512 |

For comparison, vanilla: a whole US officer (coat, epaulettes, belt, legwear) 5,733 / 8,993 in several 512 textures, its peaked caps 928 to 1,125 / 1,280 to 1,530 and a kepi 655 / 938 at 512, its gold shoulder cords 1,933 / 2,503 at 512, our first suit 6,470 / 11,368.

One mesh serves many armies; cloth and colour tell them apart. No country's exact insignia: badge, buttons and medal ribbons are invented. Meant for:

- `army_green`: US Army from the mid-1950s on. `olive_drab`: before that, a dark brown olive with khaki shirt and tie.
- `khaki`: Britain. `tropical`: officers after British rule in Africa and on the Indian subcontinent. Scarlet collar tabs belong to colonels and generals only: `khaki_tabs`, `tropical_tabs`. They are a mesh of their own, on the same textures.
- `stone`: France from the 1980s. The kepi goes with it, for generals: black band with gold oak leaves, madder red top, gold braid. `air_force`: air forces.
- The gold cords are for senior officers in the western tunic. Which ranks and posts wore them in which army was not looked up. They are made for this tunic alone.
- `navy`, `white`: a stand-in for admirals. Western admirals wore a double-breasted navy coat, and whites with a stand collar.
- Soviet, closed collar: `khaki` for the army (red piping), `air_force` the same cloth with light blue piping and band, `white` the summer tunic, which went out in 1958. This cut was worn until the rules of 1969 brought the open collar. Gold boards of a colonel, silver stars, dark blue trousers with piping.
- Soviet, open collar: `service` is the everyday khaki with khaki shirt and olive tie, `parade` the sea-green dress uniform with white shirt and black tie; both have red piping and collar tabs. `service_air_force` and `parade_air_force` (blue) have light blue ones. With `_belt` the parade cloths wear the gold belt, which hides the third button: for parades. Without it: for walking out. Four buttons, no breast pockets, a red star order and four rows of ribbons.
- Soviet caps, army with a red band and piping, air force with light blue ones:
  - `army_early`, `air_force_early`: up to about 1955, with the closed tunic. A smaller, lower crown, the plain red star, a black strap.
  - `army`, `air_force`: khaki, after that. Larger crown, oval cockade (from 1955), gold cord. By the rules the everyday cap kept its small crown until 1969 and its black strap until 1975; the gold cord came in 1955 for dress caps, and generals had cockade and cord all along. So before 1969 this is a dress cap or a general's.
  - `white`: with the white summer tunic, until 1958. Cockade and gold cord make it a general's or a marshal's before 1955.
  - `parade` sea green, `parade_air_force` blue: with the dress uniforms of 1969.
  - The air force's caps with a cockade have wings of sheet brass on the crown: flying officers had them, from 1957 all of its officers.
  - Source for the dates: undertheredstar.com, its pages on army and air force uniforms by year, read in December 2026.
- Guessed or from memory, not from a source: the white tunic's plain turned-up cuffs, the dark blue trousers (also those of the air force's everyday dress after 1969), gold stars on gold boards after 1969, the red line round the everyday tunic's cuffs, the parade tunic without belt for walking out, the air force's blue parade cap, the size of the wings on its caps and the small star between them, the belt's weave and the form of its buckle. Breeches and high boots are left out: no portrait camera sees anything below 53 cm from the ground, so boots would never show; of breeches only the lower part of their flare would, in `camera_leader`.

## Wearing one

- Tunics are in the clothes gene: `gene = cwp_modern_clothes`, `template = cwp_male_officer_tunics_west` (index 7), `cwp_male_officer_tunics_soviet_closed` (index 8) or `cwp_male_officer_tunics_soviet_open` (index 9). The officers' indexes are 7 to 9; 3 to 6 and 10 to 12 belong to other garments.
- Caps have a gene of their own, `cwp_officer_caps` (`common/genes/cwp_genes_officer_caps.txt`; templates `cwp_male_officer_caps_west`, `cwp_male_officer_caps_soviet` and `cwp_male_officer_kepis`), because vanilla's `headgear` gene can only be added to by overwriting its file. A cap's entry belongs in the headgear group (`cwp_headgear.txt`), never inside a clothes entry. It holds two blocks: the cap, and `gene = headgear`, `template = no_headgear`, or vanilla's hat stays on.
- The gold cords have a gene of their own too, `cwp_officer_cords` (template `cwp_male_officer_cords`), so that they can be added to a tunic. Vanilla's cords (gene `aiguillettes`) also lie on this tunic, but cover the stars on its strap and its top button.
- Name the exact item with `accessory = ...` beside `gene` and `template`; no ranges are needed.
- **Who wears what** is decided in one place, `common/scripted_triggers/cwp_portrait_officer_triggers.txt`. Tunic and cap are picked separately, in two files, so both entries ask the same trigger and always match. Change dates and countries there only. For everyone with `cwp_portrait_officer_own = yes` exactly one tunic trigger is true; the older uniform entries carry `cwp_portrait_officer_own = no` and go on dressing the rest.
- The draw is by weight, so other entries stay possible: about 1 officer in 20 is bareheaded, and a general who is also a Devout politician sometimes gets clergy dress. A Sikh officer wears his turban with the tunic (`cwp_sikh_turban_headgear`, very high weight). The winter greatcoat of communist officers leaves ours out too, because our caps do not go with it. Communist admirals wear the army's khaki: there is no Soviet naval cloth yet. Stalin leads the bureaucrats and counts as a civilian, so he has entries of his own with a very high weight.
- **Characters only, no pops.** A pop's portrait can be a woman (all pop types have `portrait_is_female = { always = yes }`), and these templates hold `empty` for women: an officer pop would stand there undressed. Officer pops keep vanilla's uniforms.
- All blocks say `mode = add`. With `replace`, pieces from the mod's own genes stay invisible in the game.
- `cwp_commander_medals` in `cwp_accessories.txt` hangs vanilla's medals on senior generals and admirals. They do not fit over these tunics (lapel and coat cut through all five), and the tunics have ribbon rows of their own: whoever wears one must be left out there.
- The caps set the tag `cap1`, which gives vanilla's hair that fits under a cap.

## How the scripts are laid out

`tools/3d/clothes/officer_shared/` holds what all of them use, `officer_west/` the western tunic, `officer_soviet/` the closed Soviet one, `officer_soviet_open/` the open one of 1969, `officer_caps/` all caps, `officer_cords/` the gold cords.

- `garment.py`: `common(globals(), lines=[(old, new)], NUMBER=value)` runs the common file of the same name with other numbers and with pieces of its text exchanged. An old text that is not there exactly once stops the run, so a change of the common file cannot pass unnoticed. A constant that the common file has too (`DART` in `bake.py`) must be given in the call; imported before it, the common value takes its place. With `of="officer_west"` it takes the western tunic's file instead, which may itself be made this way: that is how both Soviet tunics are built. So after a change of `officer_west/` try the Soviet steps too.
- `cloths.py`: the colours of the cloths. Tunics and caps both read them, so they match.
- `layout.py`: the common step, same result, several times faster. `occlusion.py`: the common shade calculation, its search tree built much faster. `ride.py`, `neck.py`: see below.
- A tunic is built like a suit: `run.py officer_west STEP`, with `gamemesh draft` for a quick layout while the shape is not settled. A finished layout is kept (`layout.pkl` in the work folder) as long as the pieces stay the same, so a change of weights or body shapes needs only `gamemesh` and `export`; the textures stay valid.
- `boards.py`: the hard shoulder boards, their stars, and the stripes of the pattern slots. `soviet_paint.py`: piping, starred buttons, medals, red star, cuffs. `pulls.py`: the folds on the tunics' fronts. `patches.py`: blurs that keep to a piece's own patch of the texture (see below).
- `officer_soviet_open/belt.py`: the gold belt and the mesh variant that wears it, in which the coat is drawn in under it. On the other builds the belt is let out until the coat stays under it everywhere (`let_out`, 0.1 cm at most).
- Caps: `officer_caps/build.py west|soviet|kepi MOD_ROOT` (mesh and textures), then `colours.py MOD_ROOT` (palettes, variations). A `Version` in `forms.py` is a further mesh with another form or other badges on the same texture sheet, which holds the pieces of all versions: that is how the early and the winged Soviet cap are made. `embroidery.py` is the kepi's gold: oak leaves, braid. `forms.py` has the shapes as numbers. They are written as functions, not modelled by hand: mesh, texture layout and paint then share one set of coordinates, and a new shape is a line of numbers.
- Gold cords: `officer_cords/build.py MOD_ROOT` with `CWP_CLOTHES_WORK` set to the western tunic's work folder. `hang.py` lets chains of points sag between their ends onto the tunic's finished game mesh, so run it again after every change of that tunic's shape. Plait and rope are calculated from their strands and laid end to end on the texture, which repeats along the cords. They have no pattern slots (shader `portrait_attachment`, as vanilla's).

**Slots of the pattern masks.** Tunic: red cloth, green tie, blue shirt, alpha everything with a colour of its own. The alpha pattern repeats once in 54 cm and has four stripes: collar tab, a free one, cuff braid, metal; `gamemesh.py` shifts each trimming into its stripe. Where an army has no braid it takes the cloth's colour and disappears. Cap: red crown, green band, blue piping, alpha everything else in four stripes (13.5 cm each): patent leather for the peak, a white one for the enamelled star, whose colours are painted, strap or cord, badge and buttons. So their metal follows the uniform's; on the kepi all the gold takes the strap's stripe. Medal ribbons and the cockade's enamel are painted in their final colours.

The Soviet tunics have more colours than that, so their green slot is striped as well, and each stripe has another meaning in the two slots:

| Stripe | Green slot, all cloth | Alpha slot |
|---|---|---|
| 0 | boards: ground, edge, stripes in the branch's colour | boards: lace; the gold belt |
| 1 | the trousers' own cloth | piping of their side seams |
| 2 | tie (none on the closed tunic) | stars: silver on the closed tunic, gold on the open one |
| 3 | piping of collar and cuffs, ground of the collar tabs | buttons; edge and emblem of the collar tabs |

The game lays the slots over each other in the order red, green, blue, alpha. **Keep each one full under the next**: where a lower one stops at the border of a higher one, a light line shows. The one exception is what is painted in its final colour, such as the gold cord on the collar tabs: the red slot must be empty there, or the cloth's colour multiplies the gold.

## What was learnt

- **Things that lie on the coat (pockets, flaps, straps, ribbons).** Weights taken from the cloth below are not enough: over a raised thigh a pocket flap sank 2.5 cm into the coat of a heavy man. Two things cured it. The flap's rows and columns lie exactly where the coat's mesh has its own (`on_its_lines` in `pieces.py`), and its weights are solved for over all poses of the game (`ride.py`). Now 0.7 cm at worst, in `general_vs_left_napoleon`.
- **Folds on a closed front.** The suit's folds ran as many near-level waves down to the hem, and white cloth looked crumpled. A tunic that is cut close shows two or three soft pulls at the waist button; everything else is at most half as deep, dies away towards the dart (a seam holds the cloth flat) and is gone in the skirt (`pulls.py`). Judge it in white, at portrait size.
- **The mesh gets only the soft form of a fold.** Its rows lie almost 4 cm apart. Where one ran along the bottom of a pull, the mesh had an edge there, and the game's ambient shade drew it as a thin level line. The difference goes into the texture.
- **The common blur leaks.** `Texels.blur` takes in what lies beside a piece on the texture. Along seams, on boards and tabs, and between the two halves of the belt the painted light came out up to a fifth too light or too dark. `patches.py` blurs each piece by itself, and `level` keeps two pieces from meeting at a seam in a step. All tunics here use it; the common step would profit too.
- **A shoulder board and a collar that lies down.** The board has to end beside the collar (`SHORTER` in `boards.py`). Reaching under it, its point was cut off by the collar's edge, and on heavy men the dark shade from under the collar came to light.
- **A collar tab with straight ends** needs the collar laid flat (`tab` in `officer_soviet_open/suit_parts.py`). Along the collar's own rows, which follow its front edge there, it became a dagger. It lies 0.2 cm over the collar: at half of that the collar's bend cut into it on lean and heavy men.
- **Turned edges** must move exactly like the cloth beside them on every body shape (`turned_edges` in `gamemesh.py`). Moved along their own normals, the front edge stood out from under the lapel on a heavy man.
- **The neck of a heavy man.** The head has neck bones of its own that a garment cannot use, so in some poses skin rises beside the collar. Three things together cured it: more of the collarbone's weight beside the neck (`torso_weights`), all layers there moved off the skin alike on `fat` as far as the worst pose needs (`neck.clear`), and the edge where lapels and collar roll over smoothed on every body shape (`rolled`). What the coat hides of the shirt's collar, and the corners of the shirt's front beside the neck, move like the coat over them and lie deeper on `fat`.
- **The bend of the elbow.** A crease deeper than about 0.1 cm there is a black dash on a hanging arm, visible at portrait size on light cloth. The creases are pressed out of the bend and its shade is lightened (`crook` in `bake.py`).
- **Colour cannot hide shape.** What only some cloths wear must leave nothing behind in the shared mesh and textures. A braid in the cloth's colour is invisible only if neither relief nor shade is painted for it: its weave is in the braid's own pattern. Raised collar tabs showed on every cloth, so they got a second mesh. (No accessory of the game puts two untagged entities on at once, so an extra little mesh for them would have been a first.)
- **Sheen comes from the pattern.** Where a mask is full, the pattern's properties replace those of the garment. A black tie with the suits' silk pattern (metalness 0.7) looked like leather; the uniforms' tie has a matt weave and a dark grey.
- Give pockets, flaps, pleats and straps real height in the mesh (0.3 to 0.9 cm). Drawn on, they looked painted.
- **The game draws no cloth from behind.** A board needs an underside, and a sleeve without a shirt cuff a funnel from its edge back to the wrist, or one looks through the arm (`closed` in `officer_soviet/pieces.py`). Such a sleeve also has to reach further: about 2 cm past the wrist (vanilla's coats 3.5 cm).
- **A stand collar** is a stiff ring: its foot moves with the cloth, its upper edge with the breast bone alone, as vanilla's do. Weighted like the cloth all the way up, it was crushed by every raised shoulder. On other body shapes both halves must move alike, though one front lies on the other (`Stand` in `officer_soviet/gamemesh.py`).
- **Where two edges meet, a few millimetres of what lies under them come to light.** The stand collar goes on under the fronts, painted black there, and at its front corner that showed as a black notch, most of all on white cloth. The strip gets a soft shadow instead (`shading` in `officer_soviet/bake.py`).
- **Small stars and enamel** are painted by position in space (`from_front`) and lie in the texture as one sees them (`laid_as_seen`). By grid row and column their pattern became a whirl; unrolled from a disc, one corner lay over the next.
- Polished silver sparkles in the game's light as soon as its relief is more than a few hundredths of a centimetre. Keep the relief tiny and give the form by colour.
- **Cords that hang on a coat** take their weights, ring by ring, from the cloth under their middle line, solved over all poses (`ride.glued`). The slide moves as one piece. The tips hang from it in one straight line on every body shape: bound to the cloth they bent over a belly.
- Shoulder straps lie a little before the shoulder's crest. Where they really sit, no camera sees the stars.
- Vanilla's uniforms get their look from three things in the diffuse: a light band along every edge, a dark stitched line inside it, a wide warm shade beside seams and pockets (`Paint.rim`, `wide` in `bake.py`).
- Caps hang on `bn_h_head` alone, as two of vanilla's do, and need no body shapes. Their meshes name the head's bones with the prefix `male_head_rig_01:`, as most of vanilla's headgear and nearly all of its hair do. Some of vanilla's hats have bare names, but hair of ours with bare names stayed invisible in the game, cause unproven. The crown curves out from the band, has a welt at its widest line and a cloth top that dips to the back; a straight funnel with a flat top looks like a toy.
- A pattern of the masks that is mapped by grid row and column twists stars into whirls: map it by place (`CapTexels.surface`). A badge is laid on the texture as it lies on its plate (`pressed` in `officer_caps/build.py`); unrolled into a circle, star and wings were squeezed until nobody could read them.
- **Pale flecks at body length.** A texture is packed in blocks of 4 x 4 pixels whose colours all lie on one line. Where cloth (red 1), piping (red and blue 1) and something without red (peak, enamel, the gap beside a piece) meet in one block, the cloth loses up to a quarter of its dye. In the small levels, which the body-length cameras use, such a block covers centimetres, and undyed cloth shows as pale flecks along the piping. A wider gap alone does not help. The cure: red stays full everywhere, also in the gaps and under everything that lies over it; what is no cloth takes its colour from the alpha slot. Only the cockade's enamel is left without red. Check it at the size of `camera_body` and in paint alone.
- Pieces that meet at a hard edge must share their points exactly (`sewn`): a gap of 0.01 cm between a cap's top and side let single bright pixels through.
- The cap's top needs five rings. With four the light drew a whirl on it.

## Checks

The builds below are at full strength, far beyond the game's: its genes give a body at most 0.45 of `fat`, 0.5 of `thick` or `thin`, and all of `gaunt` (`gene_bs_body_type` and `gene_height` in vanilla's `01_genes_morph.txt`). The pose with a sack belongs to pops alone.

`poke.py ENTITY all`, skin pixels over 78 poses and six views, western tunic: plain 817, heavy 1,446, thin 939, old 770, thick 533, gaunt 756, child 1,033 (first suit 1,019 and 1,301, vanilla's coat 02 313 and 808, coat 01 1,445 and 3,718). The largest group on heavy men comes from the poses with a cane behind the back. The shirt does not come through the coat on any plain, thin, old or thick build; on heavy ones the shirt's own collar is seen in the narrow gap beside the coat's (at worst 70 pixels in a close view, old and heavy, `shackles_idle`); at the game's strengths nothing shows.

Soviet open tunic: plain 817, heavy 1,523, thin 939, old 782, thick 532, gaunt 755, child 1,044, with the gold belt the same within a dozen. Tabs and boards never sink in. The coat shows before the belt only in the pose with a sack. The shirt behaves as on the western tunic.

Soviet closed tunic: plain 109, heavy 1,301 (nearly all of it in the two poses with a cane behind the back), thin 57, old 83, thick 160, gaunt 33, child 97. Its sleeves end over the hand and its collar is closed, so there is less to look into; the liner never comes through.

Gold cords, over all poses: a middle line sinks 0.84 cm at worst, in poses that only pops have; half of all points never sink more than 0.05 cm.

Only a game launch can settle: how the cloths look in the game's own light, whether hair and hats of other genes stay away while a cap is worn, and whether the genes of the caps and the cords are read without error lines.
