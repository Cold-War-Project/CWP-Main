# The war room look

The interface and the map look like the war room of *Dr. Strangelove*. Built on 24 December 2026. Three launches that night showed the interface, the map, the table and the switch between both looks working. It lands only when Jack says so. The painters and how to use them: [`tools/war_room_skin/README.md`](../../../tools/war_room_skin/README.md).

**The rule of the look.** The room is black, colourless and lit only from the ring of lamps above. Green cloth marks where the player decides, maps hang on the wall, and every other colour is a lamp that reports something: red loss or danger, amber attention, green consent or growth, blue influence. Icons are flat ivory signs with at most one lit part. Buildings, goods, technologies, production methods, flags and company badges keep their colours.

## Two looks, one switch

The look is a **theme** of the game (pause menu, Theme): `common/themes/cwp_themes.txt`. Its weight makes it the first choice for everyone who never touched that window. "Default" brings back the old frames and the old map. To offer the look without turning it on, set `dynamic_weight = 0` there (the old look has 1, the highest wins): in all eight themes, only in `cwp_war_room_skin` for the windows, or only in the other seven for the map. The icons and the words cut from the screens (see "Words") are the same in both looks, because icons that databases name, texts and `.gui` files can't follow a theme.

| Part | Files | Without it |
|---|---|---|
| Interface | `gfx/skins/cwp_war_room.skin` and the folder of that name: while the theme is on, a file there takes the place of the file with the same path under `gfx/interface/`, the mod's own included, wherever a `.gui` file names it | delete both and the first theme in the theme file |
| Signs | 1,386 icons below `gfx/interface/`, nearly all listed in the tables in `tools/war_room_skin/signs/`: one set for both looks | `git revert -X ours` the commits "War room: a clearer sign for Create Army", "War room: the lens bar shows its signs" and "War room: one set of signs for both looks", in this order (tried on 25 December 2026). "Admit Local Leaders" keeps its sign, the game has no picture for it |
| Maps and scenes | 39 pictures below `gfx/interface/`: maps above journal entries (`illustrations/journal/`), the council room of a bloc, the ink stamp under a treaty, letter signs, battle markers. They show in both looks | delete them: the game's own pictures show again |
| Map | `gfx/map/textures/cwp_board*`, `gfx/models/papermap/cwp_board*`, six shaders in `gfx/FX/` | delete them and the other themes in the theme file; without `pdxborder.shader` alone, borders break into dots when zoomed far out; without `tree.shader` alone, snowy trees are white grain on the dark land |
| Words | four files, see "Words" below | delete the four together; they belong to both looks |
| Badge of a superpower | `gui/shared/00_cwp_superpower_badge.gui`: the game's type `rank_badge` with a fifth picture, for both looks, and the war room's `flag/power_rank_05.dds` | delete both: superpowers show a bare number, as they did before |
| Frame of a superpower's flag | the war room's `flag/flag_power_*.dds`, strips of five frames, the fifth with two lines. The strips of the old look hold four, and the game shows the fourth, the one of great powers, for a superpower too | cut the strips to four frames (`flag_power` in `tools/war_room_skin/look/gauges.py`): superpowers show the frame of great powers |

**Color on the signs** (Jack, 31 December 2026: white icons stay, color where a value is clearly high or low, good or bad). Red is bad, amber is below normal or a high price, white is normal, green is good; blue on a sign with levels means a low price, as in the market's numbers. Shape or fill should tell the same as the color, for color-blind players. All in both looks:

| Sign | Color |
|---|---|
| Standard of living | rim and plate: red to 9, amber to 14, white to 19 (Middling), green from 20 (Secure) |
| Coins beside a price | 1 to 5 blue, 6 to 8 white, 9 to 13 amber. The two sort buttons of the treaty goods list use a white copy, `cwp_sort_by_price.dds`, kept by `PICTURES` in `tools/money_signs/prices.py` |
| Popularity of a character | broken red heart from -25 down, green from 25 up: the type `cwp_popularity_heart` in `gui/shared/00_cwp_popularity_heart.gui`. `gui/character_panel.gui`, `politics_panel_overview.gui` and `pops_overview.gui` are vanilla's files for this one change. The text icon `@popularity!` stays white |
| Battle conditions | green helps the side that has it, red hurts it. Aggressive maneuver (casualties and morale damage both rise) keeps its red burst, controlled retreat stays white. Vanilla's guerrilla conditions borrow the signs of careful maneuver, aggressive maneuver and broken supply line though they help and hurt at once: left so. Read the modifiers before coloring a new one |
| Attitudes of countries | belligerent, domineering, antagonistic, defiant and rebellious red, wary amber, cooperative, protective, loyal, genial and conciliatory green |

White on purpose: literacy, GDP, population, legitimacy and the resources of the top bar, whose numbers or bars say it already.

A skin holds **pictures only**. `.gui` files, fonts and text colours are shared by both looks, so a new window must work with both sets of pictures: use the templates and types of the game, no colours of its own behind text, and draw it once in each look.

**A new picture under `gfx/interface/`** shows in both looks, and an icon should: draw it as a flat ivory sign that stands on black and on blue-green. If a frame or a background doesn't fit the black room, put a second version of the same name and size into the skin folder. That works only for a picture whose path a `.gui` file names in plain text. What a database, script or a text icon (`@money!`) names keeps its picture in every look: journal entries, alerts, traits, laws, buildings. A skin file for one of those does nothing, and one without an original writes a line into the error log. `python3 tools/war_room_skin/places.py --check` finds both.

**A new diplomatic action** needs a sign of 100 by 100 pixels named after its key, `gfx/interface/icons/lens_toolbar_icons/<key>.dds`. The bar at the bottom of the screen finds it by that name, and so does every window if the action has no `texture`. The same check lists every button of the bar without a sign.

## The map

`gfx/FX/pdxterrain.shader`, `pdxwater.shader`, `mapname.shader`, `naval_route.shader`, `pdxborder.shader` and `tree.shader` are the 1.15.3 files with lines added and none removed or changed; every addition carries the mark `CWP`. They are the one exception to rule R9 in [`rebuild-crash-fix.md`](../rebuild-crash-fix.md).

A shader can't ask which theme is on. It asks how large the flat map is: ours has 8192 by 3520 pixels, all others 8192 by 3616 or 3624. **Never give the board the usual proportions**, or the switch stays off. With any other theme the shaders do exactly what the game's own do, plus that one question.

**The look is the mod's own dark map of 2023**, as on the screenshots of the Workshop page (Jack, 24 December 2026): the team's old flat map picture and that version's arithmetic, `(0.75 picture + 0.25 LAND_COLOR) x country colour`, one plain colour per country, white names without an edge. Measured on a screenshot laid over the map, eight countries and two seas come out within 6 of 255 steps. Closer to the ground the colour of the country settles over the land from zoom step 6 on (`CwpGround()`), distance darkens instead of brightening (`CwpHaze()`), and the sea is nearly black. Trees do the same with copies of these functions in `tree.shader`: change them together. To compare a change, draw the map without the game: `tools/war_room_skin/board_preview.py`.

**Borders between countries are dark**, as on the map of 2023. White ones were tried and dropped (Jack, 25 December 2026). The game draws a border as two ribbons 1.5 map units wide, one of each country, on the flat map black and half transparent. Zoomed out that is less than a pixel, and the line breaks into dots. In `pdxborder.shader` a ribbon therefore never gets thinner than 1.2 pixels (on a screen 1080 pixels high) and has soft edges, at any height and tilt of the camera. That is the line of the Workshop screenshot of China: its middle is 78 percent darker than the land beside it (border of India and Burma), and the arithmetic of the shader, drawn over a screenshot of the third launch, gives the same.

Up to zoom step 400 the borders are exactly the game's, coloured ribbons. From step 600 on they are black, in every map mode; the change lies between the two steps, because halfway a ribbon is as bright as the land and disappears. The orange glow of a war front or a coming war lies on the same border and stays twice as wide, so that it covers the line on the flat map. Coasts have no ribbon and so no line. Should a graphics interface not hand the flat map to this shader, borders stay the game's in both looks. Map modes with `use_alternate_country_borders` and the borders of states stay the game's.

Shipping routes are dark grey dashes instead of blue ones. What is drawn by other parts of the game and looks like today's game, not like 2023: the frame round the selected country, the colour of front lines, the lettering of country names.

**Vulkan and DirectX.** The launches so far ran without DirectX. All 120 variants of the six shaders compile for DirectX 11 with Microsoft's own compiler as well, with as many samplers as the game's and at most one texture more, but nobody has seen the map there yet.

**Cost.** Measured in the second launch, paused, camera at the same spot: 123 frames per second zoomed out against 117 with the paper map, 80 in both close to the ground. Pictures read per point of the screen, war room against the paper map: whole map 143 to 156, water 112 to 122, low quality water 33 to 41, half way between board and landscape 337 to 348, landscape 332 to 332, names 1 to 9, borders 2 to 2, trees the same number. The flat map takes 19 MB of graphics memory, the game's 158 MB. The interface draws as many pictures as before, and they take less memory: the skin 108 MB where the files it replaces take 280 MB, the shared signs and maps 61 MB instead of about 190 MB.

## After a game patch

1. Compare the six shaders with the new ones: `diff <vanilla>/gfx/FX/pdxterrain.shader gfx/FX/pdxterrain.shader`. If the game's file changed, copy the new one and put the lines marked `CWP` back in the same places. Then `tools/war_room_skin/shader_check.py` compiles them without the game.
2. New or resized interface pictures: compare the game's `gfx/interface` with `tools/war_room_skin/vanilla_sizes.tsv`. A picture that the skin lacks shows as the game drew it, which is out of place but not broken. A picture that the game cuts into frames must have the game's new size. Then `tools/war_room_skin/places.py --game <game folder>` finds out again which pictures the theme can swap, and `build.py` paints what is missing.
3. Compare `gui/shared/00_cwp_superpower_badge.gui` with the type `rank_badge` in the game's `gui/shared/flags.gui`.
4. Compare the three windows of the popularity heart (table above) with the game's.
5. Look at the theme window, one journal entry, the budget and the zoomed-out map in both looks.

## Words

Every word on a screen must earn its place (Jack, 24 December 2026): an icon, a picture, a colour, a position or a shape comes first. On the screens that are always open these are gone, in both looks: the weekday and "Paused" on the clock (the red sign with two bars says it), "Active Journal Entries", "Possible Actions", "Progress Conditions", the type of a journal entry, "Event in …" above event titles, and "Right-click to open Context Menu" at the foot of tooltips, now a mouse sign. The four files that go together: `localization/english/replace/cwp_fewer_words_l_english.yml`, `localization/english/cwp/interface/cwp_fewer_words_new_l_english.yml`, `gui/cwp_word_icons.gui` and the empty picture `gfx/interface/main_hud/paused_bg_text.dds`. A key with an empty text shows nothing and logs nothing [VERIFY]. Labels of tables and buttons stayed.

## To check in the game

Three launches, the last at commit d607e9a49 on 25 December 2026. Seen: the windows of the first screens, the clock without its word, the main menu, the bar at the bottom with its signs, the map in both looks from all the way out down to camera height 360, the map modes for markets, blocs, strategic regions and relations, evenly wide borders with the glow of the war fronts over them (white ones then), the edge of the map in the Pacific, the badge of a superpower in both looks and its frame, the lowest graphics quality, the frame rate, no line of ours in the error log. Snowy trees are darker than their land again, as in the game's own look: bright grain covered 15 to 17 percent of snowy plains in the second launch, 1 to 3 percent in the third, and 2 to 6 percent in the old look.

Not seen yet: the dark borders (so far only drawn over screenshots of the third launch with the arithmetic of the shader), heat maps such as standard of living, the windows for technology, armies, construction and diplomacy with another country (drawn without the game, where they fit), signs at their smallest size (war goals and state traits on the map, mobilization at 25 pixels), and anything on Windows with DirectX.
