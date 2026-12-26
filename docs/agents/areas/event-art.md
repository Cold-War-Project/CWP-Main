# Event art

Pictures shown in event windows and on loading screens, and what still needs painting. Sources and credits: `credits.txt`, "Event Pictures".

## Rules (Jack, 2026-12-23)

- No photographs in event pictures. Use vanilla's videos where they fit, the team's painted pictures where they fit better, and flag the rest here.
- The painted pictures of December 2026 are in `gfx/event_pictures/cwp/`: seven from 23 December and eight from 25 December. The eleven earlier (April) repaints are not shipped for now; they are in the project files (`event-art/discord/final/`).
- Match the picture to what the text says happens. `cwp_flag_lowering` shows the Union Jack and an African guard, so events whose metropole varies ask `cwp_british_african_independence` first. `cwp_coup_announcement` shows Latin American or Southern European officers: `cwp_coup_announcement_picture_fits` limits it. `cwp_diplomatic_signing` shows the American and Soviet flags: only for treaties between those camps. `cwp_night_arrests` shows Soviet-style uniforms: only for the socialist bloc. `cwp_troops_moving_up` shows American trucks and Sherman tanks, and `cwp_soldiers_and_crowd` the same kit in a brick-built Western street: `cwp_western_army_picture_fits` limits both to non-communist countries of Europe and North America. Vanilla's `asia_politician_parliament_motion` shows a turbaned assembly seated on the floor: not for a Western legislature (`distribution_of_power_laws.1` to `.3` still have it, listed below). Events any country can get ask `cwp_western_assembly_picture_fits` and give Europe, the Americas and Australasia a painting. `cwp_cabinet_table` shows ministers and generals during the Suez Crisis, with a readable map of Europe and the Mediterranean. Jack wants it used broadly (2026-12-25): any cabinet or general staff decision, in any region. Where a communist government can commonly receive the event, gate it with `cwp_country_has_communist_leadership` and keep vanilla's video for them.

## Format

- `event_image = { texture = "gfx/event_pictures/cwp/<name>.dds" }` shows a still. Vanilla's `gui/eventwindow.gui` has the widget for it (`Event.HasTexture`), and several Workshop mods use it. Seen working in our own game (2026-12-25).
- Several `event_image` blocks with a `trigger` each pick a picture by condition; vanilla makes the triggers exclude each other (`ig_petitions.4`).
- Size: 1700x960, DXT1 without mipmaps (0.8 MB; a video is 15 MB). The event window stretches any still to 1120 wide and 606 to about 700 high, depending on how much text the event has (measured in game, 2026-12-25), so a 1700x1200 still comes out squashed: people 13 to 30 percent too wide.
- Crop like vanilla: figures large, the scene running off every edge, the main subject clear of the text. The text covers the right half, so the subject belongs in the left half. A dark painting gets its shadows lifted, or its edge vanishes into the dark window. No painted border: vanilla's pictures have none.
- `.claude/tools/event_still.py` crops, lifts and converts. Values used (fx fy zoom lift): `cwp_cabinet_table` 0.3 0.56 1.12 1.15; `cwp_committee_hearing` 0.29 0.48 1.15 1.2; `cwp_council_vote` 0.26 0.58 1.2 1.25; `cwp_coup_announcement` 0.35 0.45 1.1 1; `cwp_diplomatic_signing` 0.5 0.5 1 1; `cwp_flag_lowering` 0.33 0.6 1.15 1; `cwp_freighter_unloading` 0.64 0.5 1.15 1; `cwp_lone_gunman` 0.43 0.5 1.05 1; `cwp_midnight_in_berlin` 0.47 0.6 1.15 1.3; `cwp_newspaper_office` 0.3 0.62 1.2 1.25; `cwp_night_arrests` 0.36 0.5 1.1 1.25; `cwp_private_dinner` 0.29 0.55 1.18 1.2; `cwp_soldiers_and_crowd` 0.27 0.58 1.2 1; `cwp_strike_meeting` 0.32 0.55 1.15 1; `cwp_troops_moving_up` 0.29 0.62 1.22 1.
- A video alias also plays its ambience; a still does not. Name the sound with `on_opened_soundeffect = "event:/SFX/Events/..."`. Leave it out when no sound suits the picture. Avoid `SFX/DLC` sounds, which may be missing without the DLC.

## Events without a fitting picture

[`event-art-needed.tsv`](event-art-needed.tsv) lists each event, its current vanilla video and the scene it needs. The rows were picked by the subject of the vanilla video (steam ships, top hats, line infantry) and by event text, not by watching each video. April pictures are named only as a possible fit; check the country before using one. When an event gets a picture, delete its row; keep the row when a condition still leaves some countries with the vanilla video.

| Scene | Events | What to paint | April picture that would fit |
|---|---|---|---|
| `parade` | 21 | Military parade or officers after 1945: tanks, missiles, uniforms of the period | `eastbloc_anniversaryparade` |
| `troops` | 18 | Modern troops on the move: trucks, tanks, field radios | `westbloc_conflictfire` |
| `front` | 15 | A post-1945 front line: dug-in infantry, artillery, armour | `westbloc_conflictfire` |
| `nuclear` | 11 | Atomic test, reactor hall or control room |  |
| `students` | 11 | Student occupation, sit-in or antiwar march | `westbloc_riotmillitary` |
| `boardroom` | 9 | Businessmen, bankers or officials in a postwar office | `unspecified_confrence` |
| `factory` | 9 | Postwar factory floor or assembly line | `westbloc_carfactory` |
| `street_fight` | 9 | Street fighting or a blockade with cars, buses and tanks | `eastbloc_revolutiontank` |
| `rail` | 9 | Diesel or electric train, station of the period |  |
| `independence` | 9 | Independence outside British Africa: French, Belgian, Portuguese, Dutch or Asian setting |  |
| `single` | 10 | One event only: see its title |  |
| `road` | 6 | Motorway, petrol station, cars of the 1950s-80s |  |
| `ship_people` | 6 | Passenger or refugee ship of the 1940s-60s | `unspecified_shipindock` |
| `market` | 6 | Trading floor or central bank in a panic | `westbloc_marketcrash` |
| `berlin_wall` | 6 | Crowds at the Berlin Wall, or the wall being built |  |
| `jungle` | 5 | Jungle or hill war: patrol, helicopters or guerrillas |  |
| `navy` | 5 | Carrier, destroyers or a naval patrol after 1945 |  |
| `farm` | 4 | Mechanized farm or farm workers after 1945 |  |
| `society` | 4 | Reception, party or charity event after 1945 | `eastbloc_politburo` |
| `city` | 3 | City street or newsstand after 1945 |  |
| `conference` | 2 | International organization in session: delegates, name plates, microphones | `unspecified_confrence` |
| `hearing` | 2 | Televised committee hearing: microphones, cameras, witness table |  |
| `airlift` | 1 | Transport aircraft landing or unloading |  |
| `kidnapping` | 1 | Political kidnapping or terrorism of the 1970s | `westbloc_euroterrorism` |

## Loading screens and backgrounds

The first seven December paintings are also loading screens (Jack, 2026-12-23), with three painted for the purpose, all cropped to 16:9 by `.claude/tools/loading_screens.py`. The same script writes the 18 fallback files with DLC names, the start screen, the menu and pause backgrounds, and the grey picture in the politics panels.

- Files are 2560x1440 DXT1. Nine originals are 2336 pixels wide or more; `Lone_Gunman` is only 1600x900 and looks softer, so ask for a larger original.
- The game's own marks cover the top left corner (status text) and the bottom right corner (logos, 462x185 at 1080p).
- The menu background is covered by the menu video. It shows on the load game and credits screens, and is darkened because the credits are drawn straight over it. The start screen carries the mod logo.

The seven AI-made state pictures (`gfx/state_pictures`) still have no replacement.
