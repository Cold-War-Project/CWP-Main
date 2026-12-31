# Hair for characters

Original men's haircuts, moustaches and eyebrows of the Cold War, made by code in `tools/3d/hair/`. Everything below was compared with vanilla's hair in `gameview.py` (`tools/3d/clothes`), same head, light and camera. **Seen in the game on 31 December 2026** (cbe01788, with the leader faces): all pieces show on the leaders they were made for, black hair is black, nobody is bald by accident, Brezhnev has one pair of brows, no error lines. Not yet seen: the thick moustache on a grown Saddam Hussein, the pencil and pyramid moustaches, the `_cap1` hair under low caps, the bun and short cut on invented women.

| Piece | What it is | About when |
|---|---|---|
| `cwp_male_hair_side_part_ivy_01` | full side parting on his left, front swept over | 1955 to 1968 |
| `cwp_male_hair_swept_back_peak_01` | combed back from a strong peak, deep temples | 1940s to 1970s |
| `cwp_male_hair_side_part_medium_01` | longer, glossy, low parting on his right | 1940s to 1960s |
| `cwp_male_hair_receding_high_01` | bare to the crown, fine hair, fuller sides | any |
| `cwp_male_hair_wavy_short_01` | short tight waves, high forehead | 1950s to 1980s |
| `cwp_male_hair_receding_low_01` | slicked back flat, bare corners | 1930s to 1970s |
| `cwp_male_hair_bald_fringe_short_01` | bald crown, very short thin sides | any |
| `cwp_male_hair_crew_01` | short, brushed up in front, round corners, sides fading to the skin | 1940s to 1960s |
| `cwp_male_hair_flattop_01` | standing hair, about 2 cm in front, cut to a level plane | 1950s |
| `cwp_male_hair_butch_01` | a few millimetres everywhere | 1940s to 1960s |
| `cwp_male_hair_flattop_boogie_01` | level standing top, long glossy sides combed back to meet behind | 1950s |
| `cwp_male_hair_forward_boogie_01` | top swept forwards and across to the brow, sides combed back | 1950s |
| `cwp_male_hair_college_contour_01` | parting, short waved top, sides cut to the skin well above the ear | 1945 to 1965 |
| `cwp_male_hair_professional_contour_01` | high front combed back from a parting, full sides | 1945 to 1965 |
| `cwp_male_hair_hollywood_01` | broad waves combed back all over, no parting, full nape | 1940s to 1950s |
| `cwp_male_mustache_pyramid_01`, `_pencil_01`, `_thick_01`, `_late_stalin_01` | moustaches | see the names |
| `cwp_male_eyebrows_bushy_01` | thick dark brows, a decal on the skin | any |

## How it works in the game

- Models: `gfx/models/portraits/cwp_hair/`, one folder each. A haircut is a closed cap on the skull and loose locks over it, 970 to 4,780 triangles, one 512 texture set, shader `portrait_hair`, skinned to the head's 61 bones with the weights of the skin below. The diffuse is painted light and nearly colourless, because the game multiplies it with the character's hair colour.
- Every haircut has a second mesh `_cap1`, pressed flat above the ears, for hats that set the tag `cap1` or `pope_cap1`. It uses the same textures. `no_hair` removes the hair, `no_beard` the moustache.
- **Bones in a head attachment are named with the rig prefix, `male_head_rig_01:head_root` and so on**, as in vanilla's attachments, although the head's own mesh has plain names. Some vanilla hats lack it, so it may not matter; `gameview.py` shows no difference. `build.py` writes the prefix.
- Moustaches have a shape file `_bs_fat` for the head's fat slider.
- Triangles must be wound so that their cross product points along the normals: the shader turns the normal of a back face round. `build.py` checks it.
- Eyebrows: decal in `gfx/models/portraits/decals/cwp_eyebrows/`. It multiplies the skin colour, so it stays dark under grey hair.
- Accessories: `gfx/portraits/accessories/cwp_hair.txt`. Genes: `common/genes/cwp_genes_hair.txt`, three own ones (`cwp_hairstyles`, `cwp_mustaches`, `cwp_eyebrows`) with an empty template 0 each and one template for each piece.
- Who wears them: `cwp_hairstyles.txt`, `cwp_beards.txt` and `cwp_eyebrows.txt` in `gfx/portraits/portrait_modifiers`. Every entry that picks one of ours also sets vanilla's gene to its empty template, or both would be worn: `hairstyles` to `no_hairstyles`, `mustaches` to `no_mustache` (and `beards` to `no_beard`), for the brows `gene_eyebrows_shape` and `gene_eyebrows_fullness` to `no_eyebrows`. **Our own genes are set with `mode = add`, never `replace`**: with `replace` nothing shows and the game logs nothing (tested in game with a vanilla moustache both ways). Vanilla uses `replace` only on `hairstyles`, `beards` and `mustaches`, the genes every person's DNA holds, and `add` on every other accessory gene, as our suit does. Morphs use `mode = add`, the mode vanilla uses to switch a decal.
- **`mode = add` with an empty template takes nothing off.** The ethnicities (`common/ethnicities`) give two invented men in five a big 19th-century beard and every second one a moustache. Until December 2026 "clean-shaven" was `no_beard` in `add` mode, so those beards stayed on pops, priests and politicians. `cwp_clean_shaven` replaces both genes; `no_beard` is only the fallback that leaves historical people alone.
- **The entry with the highest weight wins; only equal weights are drawn by lot** (it fits everything seen in the game in December 2026). A weight is not a share: an entry with less weight than another that fits the same person never shows. The numbers inside a gene template with `range = { 0 1 }` are shares. They may add up to 255 at most in one template: above that the game logs "weight sum exceeds 255" and may never pick some (seen 31 December 2026; the script keeps to it). So every kind of invented man (region, years, age, soldier or not) has exactly one entry, `cwp_hair_mix_NN` or `cwp_face_mix_NN`, and the gene template of the same name lists all he may wear, vanilla's pieces included. `python tools/3d/hair/shares.py` writes entries and templates between the `>>>` and `<<<` marker lines; change the lists in the script, never the blocks. `--table` prints who wears what in per cent. Not yet seen in the game in this form.
- The mixes: western, Latin American, Slavic and Middle Eastern civilians get our cuts and, for a part, vanilla's three modern ones (04, 05, 13; `european_peasant_hair` also has 19th-century hair at the sides). Western soldiers under 50 get crew cut, butch and, in the USA, flattop beside those three until 1965, East Slavic ones and those of communist states only the butch; other soldiers get the military cut. Everyone else, black, African and Asian men among them, keeps `european_peasant_hair`. Moustaches and beards are mixed for all invented men except clergy (clean-shaven or their full beards, as before) and Sikhs, with a clean-shaven share. Weights only order the kinds: everyday hair 100, civilian mixes 500, military cut 1000, soldiers' mixes 1050, monks 1100, women 30000, named leaders 100000.
- Bushy brows go to one invented man over 50 in ten: a morph has no shares, so nine plain entries of the same weight stand beside it.
- Pops keep the old entries, where the fault remains: moustaches (40, or 80 for officers) and African beards (50) lose to clean-shaven (100) and never show, and before 1980 every Turkish and Iranian pop has a moustache (140).
- The single-piece templates of the medium side parting, the 1950s cuts, the pencil and the pyramid are in no entry; they are there for naming a leader.
- Leaders: each piece goes at any date, by `has_template`, to the leaders it was modelled on: Kennedy, Nixon, Johnson, Ford, Eisenhower, Kissinger; Stalin and Saddam Hussein (moustache); Brezhnev (brows). The clean-shaven ones among them also have `beards` and `mustaches` emptied (`cwp_clean_shaven_leaders`). Other historical people keep the looks of their DNA; where the template has no DNA (all of them until the leader faces land), the game draws hair, beard and hair colour at random from the ethnicity, which is where full beards, orange hair and white hair at 32 come from. Pops never get them: script cannot tell a woman there, and a woman would be bald, because the templates are empty for women.
- The six leaders who wear the songkok (Sukarno, Hatta, Natsir, Onn Jaafar, Tunku Abdul Rahman, Habibie) get vanilla's short cut by `has_template` (`cwp_songkok_leaders_hair`), with or without the leader faces.
- Women: no models of our own. Invented women of European, Latin American, Caucasian and East Asian cultures wear vanilla's pinned-up bun (`female_hair_european_04`, half before 1965 by equal weights, a quarter later by the shares of `cwp_womens_later_hair`) or its short cut (`cwp_womens_pinned_up_hair`, `cwp_womens_short_hair`, `cwp_womens_later_hair` in `cwp_hairstyles.txt`), not the loose long `female_hair_arabic_01` that `european_peasant_hair` also draws. Historical women follow their DNA, women in pops keep the old mix. Not yet seen in game.

## What a launch must check

First whether the pieces show at all, on the leaders named above (Brezhnev has only the brows, a decal, so he proves nothing about the models). Then whether invented men differ from each other: western men under 50 in 1955 to 1965 should show about ten cuts, not one, and about one in three a moustache. Then whether error.log names any of the new files; whether an own morph gene with a decal works under `special_genes` (vanilla does the same for `decals`); whether the empty vanilla template really leaves the head bare; the `cap1` versions under the mod's caps; the moustaches' fat shape.

Women on tall skulls: vanilla's `female_hair_portuguese_01` lets the crown poke through (seen on Ichikawa Fusae, bald on top), and `female_hair_european_03` follows only two bones and leaves the forehead bare. Do not give either to a leader.

## Making and changing

Python with numpy, scipy, numba and pillow; `CWP_PORTRAITS` points to the game's `gfx/models/portraits` (read only). In `tools/3d/hair`:

- `python build.py CUT` builds a haircut from `cuts/CUT.py`: outline, height, combing direction and length as lists of (angle round the head, elevation, value). `cuts/common.py` holds what the cuts share, `kinds.py` the kinds of locks.
- `cuts/duck.py`: long sides combed back that meet behind the head, for the boogies, the professional contour and the Hollywood. The ninth cut of the 1950s chart, the executive contour, was tried and left out: at portrait size it is `receding_low_01`.
- Short standing hair (`cuts/standing.py`, used by crew, flattop and butch): `PLANE` cuts the hair level, `STUB` paints stubble instead of combed hair, `FRINGE` as a list says where the sides thin out and how far, and locks with `stand=1` stand up like brushes (`upright()` in `locks.py`). `heads.py` counts 55 to 85 per mille of scalp on them, and 60 to 80 on the college contour, on every head alike: that is the fade.
- `python tash.py all` builds the moustaches (`cuts/moustaches.py`), `python brows.py` the eyebrows.
- Looking: `view.py` (sides, colours, beside vanilla), `heads.py` (13 heads and expressions, counts scalp that shows through), `faces.py` (mouths), `hats.py` (low hats; give it the `_cap1` names), `measure.py` (contrast and brightness in numbers), `look.sh` (several views side by side), `stage_a.py` and `sheetview.py` (bare form with combing lines, a texture sheet).

## Known weaknesses

- On the fattest heads the neck roll covers the lowest hair at the nape: scalp in front of the hair goes from about 1 to about 20 per mille of the hair's pixels (vanilla's 05: 10 to 12).
- On old faces and with the fullest cheeks up to a tenth of a moustache's points lie more than 0.05 cm in the skin (`late_stalin_01` at worst 0.5 cm, the others 0.2 cm; vanilla's `european_01` 5 % and 0.2 cm). Vanilla has no shape for age either.
- `bald_fringe_short_01` was painted lighter after the game showed Eisenhower's grey hair dark brown; the lighter one has not been seen in the game, and in brown it is a little lighter than the other cuts. Its strands over the crown are hardly visible from the front.
- None of the eight 1950s cuts (crew to Hollywood) has been seen in the game. Invented men wear them until about 1965; the years and ages are estimates. Not in communist countries, except the butch for soldiers. Crew, flattop and butch are duller than vanilla's combed hair, as stubble is.
- `hollywood_01` looks a little blocky from behind, where the ends of the locks show; straight from the front it is close to `professional_contour_01`, whose parting hardly shows. `forward_boogie_01` looks like a short fringe straight from the front.
- Close up, the faded sides break into small flakes, because the hair's mask is cut hard at one half.
- `wavy_short_01` looks coarse close up.
- Grey temples alone are not possible: greying comes from the hair colour as a whole.
