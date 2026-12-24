# The war room look

The interface and the map look like the war room of *Dr. Strangelove*. Built on 24 December 2026, not yet seen in the game; it lands only when Jack says so. The painters and how to use them: [`tools/war_room_skin/README.md`](../../../tools/war_room_skin/README.md).

**The rule of the look.** The room is black, colourless and lit only from the ring of lamps above. Green cloth marks where the player decides, maps hang on the wall, and every other colour is a lamp that reports something: red loss or danger, amber attention, green consent or growth, blue influence. Icons are flat ivory signs with at most one lit part. Buildings are black and white prints whose goods keep their colour. Goods, technologies, production methods, flags and company badges keep all theirs.

## Two looks, one switch

The look is a **theme** of the game (pause menu, Theme): `common/themes/cwp_themes.txt`. Its weight makes it the first choice for everyone who never touched that window. "Default" brings back the old look completely.

| Part | Files | Without it |
|---|---|---|
| Interface | `gfx/skins/cwp_war_room.skin` and the folder of that name: while the theme is on, each file there takes the place of the file with the same path under `gfx/interface/`, the mod's own included | delete both and the first theme in the theme file |
| Map | `gfx/map/textures/cwp_war_room/`, `gfx/models/papermap/cwp_war_room/`, three shaders in `gfx/FX/` | delete them and the other themes in the theme file |
| Words | see "Words" below | revert that commit; it belongs to both looks |

A skin holds **pictures only**. `.gui` files, fonts and text colours are shared by both looks, so a new window must work with both sets of pictures: use the templates and types of the game, no colours of its own behind text, and draw it once in each look.

**A new picture under `gfx/interface/`** shows in both looks. If it doesn't fit the black room, put a second version of the same name and size into the skin folder.

## The map

`gfx/FX/pdxterrain.shader`, `pdxwater.shader` and `mapname.shader` are the 1.15.3 files with lines added and none removed or changed; every addition carries the mark `CWP`. They are the one exception to rule R9 in [`rebuild-crash-fix.md`](../rebuild-crash-fix.md).

A shader can't ask which theme is on. It asks how large the flat map is: ours has 8192 by 3520 pixels, all others 8192 by 3616. **Never give the board the usual proportions**, or the switch stays off. With any other theme the shaders do exactly what the game's own do, plus that one question.

**Cost.** Pictures read per point of the screen, war room against the paper map: whole map 143 to 156, water 112 to 122, low quality water 33 to 41, half way between board and landscape 337 to 348, names 9 to 2 (they are few points). The interface draws as many pictures as before, and they take about a third of the graphics memory of the game's files they replace.

## After a game patch

1. Compare the three shaders with the new ones: `diff <vanilla>/gfx/FX/pdxterrain.shader gfx/FX/pdxterrain.shader`. If the game's file changed, copy the new one and put the lines marked `CWP` back in the same places.
2. New or resized interface pictures: compare the game's `gfx/interface` with `tools/war_room_skin/vanilla_sizes.tsv`. A picture that the skin lacks shows as the game drew it, which is out of place but not broken. A picture that the game cuts into frames must have the game's new size.
3. Look at the theme window, one journal entry, the budget and the zoomed-out map in both looks.

## Words

Every word on a screen must earn its place (Jack, 24 December 2026): an icon, a picture, a colour, a position or a shape comes first. On the screens that are always open these are gone, in both looks: the weekday and "Paused" on the clock (the red sign with two bars says it), "Active Journal Entries", "Possible Actions", "Progress Conditions", the type of a journal entry, "Event in …" above event titles, and "Right-click to open Context Menu" at the foot of tooltips, now a mouse sign. The texts are in `localization/english/replace/cwp_fewer_words_l_english.yml`; a key with an empty text shows nothing and logs nothing [VERIFY]. Labels of tables and buttons stayed.

## To check in the game

The list for the first launch is in the test cards of the sprint. What only the game can show: whether the frame rate is at least that of the paper map, whether borders keep their full glow (the map's colour must be nearly opaque there), signs at their smallest size (war goals and state traits on the map, mobilization at 25 pixels), and the paused clock without its word.
