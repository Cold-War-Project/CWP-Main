# The war room look

The interface and the map look like the war room of *Dr. Strangelove*. Built on 24 December 2026, not yet seen in the game; it lands only when Jack says so. The painters and how to use them: [`tools/war_room_skin/README.md`](../../../tools/war_room_skin/README.md).

**The rule of the look.** The room is black, colourless and lit only from the ring of lamps above. Green cloth marks where the player decides, maps hang on the wall, and every other colour is a lamp that reports something: red loss or danger, amber attention, green consent or growth, blue influence. Icons are flat ivory signs with at most one lit part. Buildings are black and white prints whose goods keep their colour. Goods, technologies, production methods, flags and company badges keep all theirs.

## Two looks, one switch

The look is a **theme** of the game (pause menu, Theme): `common/themes/cwp_themes.txt`. Its weight makes it the first choice for everyone who never touched that window. "Default" brings back the old pictures and the old map; the words cut from the screens (see "Words") stay cut, because texts and `.gui` files can't follow a theme.

| Part | Files | Without it |
|---|---|---|
| Interface | `gfx/skins/cwp_war_room.skin` and the folder of that name: while the theme is on, each file there takes the place of the file with the same path under `gfx/interface/`, the mod's own included | delete both and the first theme in the theme file |
| Map | `gfx/map/textures/cwp_war_room/`, `gfx/models/papermap/cwp_war_room/`, four shaders in `gfx/FX/` | delete them and the other themes in the theme file |
| Words | four files, see "Words" below | delete the four together; they belong to both looks |

A skin holds **pictures only**. `.gui` files, fonts and text colours are shared by both looks, so a new window must work with both sets of pictures: use the templates and types of the game, no colours of its own behind text, and draw it once in each look.

**A new picture under `gfx/interface/`** shows in both looks. If it doesn't fit the black room, put a second version of the same name and size into the skin folder.

## The map

`gfx/FX/pdxterrain.shader`, `pdxwater.shader`, `mapname.shader` and `naval_route.shader` are the 1.15.3 files with lines added and none removed or changed; every addition carries the mark `CWP`. They are the one exception to rule R9 in [`rebuild-crash-fix.md`](../rebuild-crash-fix.md).

A shader can't ask which theme is on. It asks how large the flat map is: ours has 8192 by 3520 pixels, all others 8192 by 3616 or 3624. **Never give the board the usual proportions**, or the switch stays off. With any other theme the shaders do exactly what the game's own do, plus that one question.

**The look is the mod's own dark map of 2023**, as on the screenshots of the Workshop page (Jack, 24 December 2026): the team's old flat map picture and that version's arithmetic, `(0.75 picture + 0.25 LAND_COLOR) x country colour`, one plain colour per country, white names without an edge. Measured on a screenshot laid over the map, eight countries and two seas come out within 4 of 255 steps. Closer to the ground the colour of the country settles over the land from zoom step 6 on (`CwpGround()`), distance darkens instead of brightening (`CwpHaze()`), and the sea is nearly black. To compare a change, draw the map without the game: `tools/war_room_skin/board_preview.py`.

Shipping routes are dark grey dashes instead of blue ones. What is drawn by other parts of the game and looks like today's game, not like 2023: the lines and lamps along borders, the frame round the selected country, front lines, the lettering of country names.

**Cost.** Pictures read per point of the screen, war room against the paper map: whole map 143 to 156, water 112 to 122, low quality water 33 to 41, half way between board and landscape 337 to 348, landscape 332 to 332, names 1 to 9. The flat map takes 19 MB of graphics memory, the game's 118 MB. The interface draws as many pictures as before, and they take 229 MB where the game's files of the same names take 644 MB.

## After a game patch

1. Compare the four shaders with the new ones: `diff <vanilla>/gfx/FX/pdxterrain.shader gfx/FX/pdxterrain.shader`. If the game's file changed, copy the new one and put the lines marked `CWP` back in the same places.
2. New or resized interface pictures: compare the game's `gfx/interface` with `tools/war_room_skin/vanilla_sizes.tsv`. A picture that the skin lacks shows as the game drew it, which is out of place but not broken. A picture that the game cuts into frames must have the game's new size.
3. Look at the theme window, one journal entry, the budget and the zoomed-out map in both looks.

## Words

Every word on a screen must earn its place (Jack, 24 December 2026): an icon, a picture, a colour, a position or a shape comes first. On the screens that are always open these are gone, in both looks: the weekday and "Paused" on the clock (the red sign with two bars says it), "Active Journal Entries", "Possible Actions", "Progress Conditions", the type of a journal entry, "Event in …" above event titles, and "Right-click to open Context Menu" at the foot of tooltips, now a mouse sign. The four files that go together: `localization/english/replace/cwp_fewer_words_l_english.yml`, `localization/english/cwp/interface/cwp_fewer_words_new_l_english.yml`, `gui/cwp_word_icons.gui` and the empty picture `gfx/interface/main_hud/paused_bg_text.dds`. A key with an empty text shows nothing and logs nothing [VERIFY]. Labels of tables and buttons stayed.

## To check in the game

The list for the first launch is in the test cards of the sprint. What only the game can show: whether the frame rate is at least that of the paper map, whether the map still matches the Workshop screenshots with the game's own borders and routes on it, signs at their smallest size (war goals and state traits on the map, mobilization at 25 pixels), and the paused clock without its word.
