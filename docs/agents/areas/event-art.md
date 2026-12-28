# Event art

Pictures shown in event windows and on loading screens, and what still needs painting. Sources and credits: `credits.txt`, "Event Pictures".

## Rules (Jack, 2026-12-23)

- No photographs in event pictures. Use vanilla's videos where they fit, the team's painted pictures where they fit better, and flag the rest here.
- The paintings are in `gfx/event_pictures/cwp/`: seven from 23 December, eight from 25 December and nine of the eleven earlier (April) repaints, added on 28 December because seven of them show the late era. The other two stay out: `eastbloc_politburo` and `unspecified_confrence` show recognizable real politicians.
- Match the picture to what the text says happens, and to who sees it. The catalogue names the trigger or the countries for each painting. `unspecific_early_diplomatic_signing` shows the American and Soviet flags: only for treaties between those camps. `europenorthamerica_early_cabinet_table` has a readable map of Europe and the Mediterranean, because it shows the Suez Crisis, but Jack wants it used broadly (2026-12-25): any cabinet or general staff decision, in any region. Where a communist government can commonly receive the event, gate it with `cwp_country_has_communist_leadership` and keep vanilla's video for them.
- `europenorthamerica_late_troops_and_fire` shows a burning harbor: only for events with real fighting, not for maneuvers or border incidents. `europenorthamerica_late_riot_troops` shows soldiers: not where the text says police.
- Vanilla's `asia_politician_parliament_motion` shows a turbaned assembly seated on the floor: not for a Western legislature (`distribution_of_power_laws.1` to `.3` still have it). Events any country can get ask `cwp_western_assembly_picture_fits` and give Europe, the Americas and Australasia a painting.

## Region and era (Jack, 2026-12-28)

Every event picture has a region and an era, because the look of things changed a lot between the three eras. This holds for every new event and every new image request.

| Era | Years | Looks like |
|---|---|---|
| `early` | 1946 to 1969 | Hats, typewriters, film cameras, trucks of the war years |
| `late` | 1970 to 1999 | Tube televisions, computer terminals, camouflage uniforms, small cars |
| `modern` | 2000 to 2046 | Flat screens, mobile phones, glass offices, body armor |

Regions are vanilla's own name prefixes: `europenorthamerica` (with Russia, Australia and New Zealand), `southamerica` (all of Latin America), `middleeast` (with Egypt and the Maghreb), `africa` (south of those), `asia`, and `unspecific` for a scene that could be anywhere. A picture is filed under the region it shows; it may be shown to others when it fits.

- **Name:** `gfx/event_pictures/cwp/<region>_<era>_<subject>.dds`, for example `europenorthamerica_late_trading_floor.dds`.
- **Catalogue:** [`event-pictures.tsv`](event-pictures.tsv) lists every painting, and every video our visible events use, with region, era, what it shows and who should see it. A new picture gets a row. Vanilla's videos were judged by name and use, not by watching them: `victorian` clashes with every era of the mod, `any` shows nothing that dates it.
- **Check:** `python3 .claude/tools/event_pictures.py` finds missing files, wrong names and faulty blocks. `--table` counts the paintings by region and era. Branches made before 28 December 2026 still use names like `cwp_cabinet_table`: run it with `--fix` after merging one.

### Choosing the picture in an event

Give each picture its own `event_image` block with a `trigger`, newest era first, and put the default last. The shared triggers are in `common/scripted_triggers/cwp_event_picture_triggers.txt`: `cwp_picture_since_modern`, `cwp_picture_since_late`, `cwp_picture_region_<region>`, `cwp_picture_western` (that region's non-communist countries: Europe, North America, Australia, New Zealand), `cwp_picture_late_western`, `cwp_picture_late_eastern_bloc`. Use these instead of a new trigger for each picture.

```
event_image = {
	trigger = { cwp_picture_late_western = yes }
	texture = "gfx/event_pictures/cwp/europenorthamerica_late_riot_troops.dds"
}
event_image = {
	trigger = { cwp_western_army_picture_fits = yes }
	texture = "gfx/event_pictures/cwp/europenorthamerica_early_soldiers_and_crowd.dds"
}
event_image = {
	trigger = { always = yes }
	video = "europenorthamerica_before_the_battle"
}
```

- "Since" means that a gap falls back to the era before it: until a modern picture exists, 2010 shows the late one. A painting of the wrong decade is still closer than a Victorian video.
- The default carries `trigger = { always = yes }`. No event in vanilla or in the Workshop mods we have on file combines blocks with triggers and a last block without one. The Workshop mod Tech & Res ends 70 events with `always = yes`. That the first true block wins is inferred from this and **not yet seen in our own game**.
- Flavor text follows the same eras with `triggered_desc` inside `first_valid`, the plain `desc` last (example: `decree_events.108`). Use it when the text names something that dates it.
- An era trigger picks a picture or a line of text. It never decides what happens (`AGENTS.md`, core design rule).
- An event that only one era can see needs no era trigger: use a picture of that era.

## Format

- `event_image = { texture = "gfx/event_pictures/cwp/<name>.dds" }` shows a still. Vanilla's `gui/eventwindow.gui` has the widget for it (`Event.HasTexture`), and several Workshop mods use it. Seen working in our own game (2026-12-25).
- Size: 1700x960, DXT1 without mipmaps (0.8 MB; a video is 15 MB). The event window stretches any still to 1120 wide and 606 to about 700 high, depending on how much text the event has (measured in game, 2026-12-25), so a 1700x1200 still comes out squashed: people 13 to 30 percent too wide.
- Crop like vanilla: figures large, the scene running off every edge, the main subject clear of the text. The text covers the right half, so the subject belongs in the left half. A dark painting gets its shadows lifted, or its edge vanishes into the dark window. No painted border: vanilla's pictures have none.
- `.claude/tools/event_still.py` crops, lifts and converts. The values used (fx fy zoom lift) are in the catalogue's `crop` column.
- A video alias also plays its ambience; a still does not. Name the sound with `on_opened_soundeffect = "event:/SFX/Events/..."`. Leave it out when no sound suits the picture. Avoid `SFX/DLC` sounds, which may be missing without the DLC.

## Events without a fitting picture

[`event-art-needed.tsv`](event-art-needed.tsv) lists each event, the region and era it needs (`any` means a picture for each), who already sees a painting, its current vanilla video and the scene. The rows were picked by the subject of the vanilla video (steam ships, top hats, line infantry) and by event text, not by watching each video. Delete an event's row when every region and era it can appear in has a fitting picture; until then fill in `painted_for`. `painting_to_try` names one of ours that may suit; check the country, the era and the text first.

| Scene | Events | What to paint |
|---|---|---|
| `parade` | 21 | Military parade or officers after 1945: tanks, missiles, uniforms of the period |
| `troops` | 18 | Modern troops on the move: trucks, tanks, field radios |
| `front` | 15 | A post-1945 front line: dug-in infantry, artillery, armour |
| `nuclear` | 11 | Atomic test, reactor hall or control room |
| `students` | 11 | Student occupation, sit-in or antiwar march |
| `boardroom` | 9 | Businessmen, bankers or officials in a postwar office |
| `factory` | 9 | Postwar factory floor or assembly line |
| `street_fight` | 7 | Street fighting or a blockade with cars, buses and tanks |
| `rail` | 9 | Diesel or electric train, station of the period |
| `independence` | 9 | Independence outside British Africa: French, Belgian, Portuguese, Dutch or Asian setting |
| `single` | 10 | One event only: see its title |
| `road` | 6 | Motorway, petrol station, cars of the 1950s-80s |
| `ship_people` | 6 | Passenger or refugee ship of the 1940s-60s |
| `market` | 6 | Trading floor or central bank in a panic |
| `berlin_wall` | 5 | Crowds at the Berlin Wall, or the wall being built |
| `jungle` | 5 | Jungle or hill war: patrol, helicopters or guerrillas |
| `navy` | 5 | Carrier, destroyers or a naval patrol after 1945 |
| `farm` | 4 | Mechanized farm or farm workers after 1945 |
| `society` | 4 | Reception, party or charity event after 1945 |
| `city` | 3 | City street or newsstand after 1945 |
| `conference` | 2 | International organization in session: delegates, name plates, microphones |
| `hearing` | 2 | Televised committee hearing: microphones, cameras, witness table |
| `riot_police` | 2 | Police against demonstrators, one picture for each era |
| `airlift` | 1 | Transport aircraft landing or unloading |
| `kidnapping` | 1 | Political kidnapping or terrorism of the 1970s |

## Loading screens and backgrounds

The first seven December paintings are also loading screens (Jack, 2026-12-23), with three painted for the purpose, all cropped to 16:9 by `.claude/tools/loading_screens.py`. The same script writes the 18 fallback files with DLC names, the start screen, the menu and pause backgrounds, and the grey picture in the politics panels.

- All ten show the early era.
- Files are 2560x1440 DXT1. Nine originals are 2336 pixels wide or more; `Lone_Gunman` is only 1600x900 and looks softer, so ask for a larger original.
- The game's own marks cover the top left corner (status text) and the bottom right corner (logos, 462x185 at 1080p).
- The menu background is covered by the menu video. It shows on the load game and credits screens, and is darkened because the credits are drawn straight over it. The start screen carries the mod logo.

The seven AI-made state pictures (`gfx/state_pictures`) still have no replacement.
