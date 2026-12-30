# Event art

Pictures shown in event windows and on loading screens, and what still needs painting. Sources and credits: `credits.txt`, "Event Pictures".

## Rules (Jack, 2026-12-23)

- No photographs in event pictures. Use vanilla's videos where they fit, the team's painted pictures where they fit better, and flag the rest here.
- The paintings are in `gfx/event_pictures/cwp/`: 15 painted by 25 December 2026, 54 made in Google Flow on 28 and 29 December and picked by Jack, and 11 posted on Discord by the team on 28 December. A Discord painting goes before a Flow one where both fit. The eleven April pictures were made by passing real photographs through an AI tool. Jack put them on the back burner (2026-12-28: "probably not suitable to be used"): do not use them. They are marked `set_aside` in the catalogue, four of them with `_april` behind the name because a new painting has the name now; the originals stay in the project files (`event-art/discord/final/`).
- Match the picture to what the text says happens, and to who sees it. The catalogue names the trigger or the countries for each painting. `unspecific_early_diplomatic_signing` shows the American and Soviet flags: only for treaties between those camps. `europenorthamerica_early_cabinet_table` has a readable map of Europe and the Mediterranean, because it shows the Suez Crisis, but Jack wants it used broadly (2026-12-25): any cabinet or general staff decision, in any region. Where a communist government can commonly receive the event, gate it with `cwp_country_has_communist_leadership` and keep vanilla's video for them.
- Vanilla's `asia_politician_parliament_motion` shows a turbaned assembly seated on the floor: not for a Western legislature. Events any country can get ask `cwp_western_assembly_picture_fits` and give Europe, the Americas and Australasia a painting. No event of ours (`cwp_`) uses it any more: the others see `unspecific_politicians_arguing` (2026-12-30).

## Region and era (Jack, 2026-12-28)

Every event picture has a region and an era, because the look of things changed a lot between the three eras. This holds for every new event and every new image request.

| Era | Years | Looks like |
|---|---|---|
| `early` | 1946 to 1969 | Hats, typewriters, film cameras, trucks of the war years |
| `late` | 1970 to 1999 | Tube televisions, computer terminals, camouflage uniforms, small cars |
| `modern` | 2000 to 2046 | Flat screens, mobile phones, glass offices, body armor |

Regions are vanilla's own name prefixes: `europenorthamerica` (with Russia, Australia and New Zealand), `southamerica` (all of Latin America), `middleeast` (with Egypt and the Maghreb), `africa` (south of those), `asia`, and `unspecific` for a scene that could be anywhere. A picture is filed under the region it shows; it may be shown to others when it fits.

- **Name:** `gfx/event_pictures/cwp/<region>_<era>_<subject>.dds`, for example `europenorthamerica_early_newspaper_office.dds`.
- **Catalogue:** [`event-pictures.tsv`](event-pictures.tsv) lists every painting, and every video our visible events use, with region, era, what it shows and who should see it. A new picture gets a row. Vanilla's videos were judged by name and use, not by watching them (`middleeast_engineer_blueprint` turned out to be an Ottoman scholar with a candle), so look at one in game before relying on it: `victorian` clashes with every era of the mod, `any` shows nothing that dates it.
- **Check:** `python3 .claude/tools/event_pictures.py` finds missing files, wrong names and faulty blocks. `--table` counts the paintings by region and era. Branches made before 28 December 2026 still use names like `cwp_cabinet_table`: run it with `--fix` after merging one.

### Choosing the picture in an event

Give each picture its own `event_image` block with a `trigger`, newest era first, and put the default last. The shared triggers are in `common/scripted_triggers/cwp_event_picture_triggers.txt`: `cwp_picture_since_modern`, `cwp_picture_since_late`, `cwp_picture_region_<region>`, `cwp_picture_western` (that region's non-communist countries: Europe, North America, Australia, New Zealand), `cwp_picture_late_western`. Use these instead of a new trigger for each picture. A picture with recognizable uniforms, vehicles or maps has its own `..._picture_fits` trigger there. The army column (`diplomatic_friction.2`):

```
event_image = {
	trigger = {
		cwp_picture_since_modern = yes
		cwp_picture_region_europenorthamerica = yes
	}
	texture = "gfx/event_pictures/cwp/europenorthamerica_modern_troops_moving_up.dds"
}
event_image = {
	trigger = { cwp_picture_late_western = yes }
	texture = "gfx/event_pictures/cwp/europenorthamerica_late_troops_moving_up.dds"
}
event_image = {
	trigger = { cwp_western_army_picture_fits = yes }
	texture = "gfx/event_pictures/cwp/europenorthamerica_early_troops_moving_up.dds"
}
event_image = {
	trigger = { always = yes }
	video = "europenorthamerica_before_the_battle"
}
```

Pictures that go together, so give an event all of them:

| Subject | early | late | modern |
|---|---|---|---|
| Council vote, any region | `unspecific_early_council_vote` | `unspecific_late_council_vote` | `unspecific_modern_council_vote` |
| Newspaper, any region | `europenorthamerica_early_newspaper_office` | `europenorthamerica_late_newspaper_office` | `unspecific_modern_newsroom` |
| Strike meeting, any region | `europenorthamerica_early_strike_meeting` | the early one | `europenorthamerica_modern_strike_meeting` |
| Petrol shortage | none | `europenorthamerica_late_petrol_queue` | the late one |
| Army column | `europenorthamerica_early_troops_moving_up` | `europenorthamerica_late_troops_moving_up` | `europenorthamerica_modern_troops_moving_up` |
| Police against demonstrators | none | `europenorthamerica_late_riot_police` | `europenorthamerica_modern_riot_police` |
| Market crash | none | `europenorthamerica_late_trading_floor` | `europenorthamerica_modern_trading_floor` |
| Factory | `europenorthamerica_early_assembly_line` | `europenorthamerica_late_assembly_line` | the late one |
| Socialist parade | `europenorthamerica_early_red_parade` | `europenorthamerica_late_military_parade` | the late one |
| Crisis meeting | `europenorthamerica_early_cabinet_table` | `europenorthamerica_late_situation_room` | `europenorthamerica_modern_situation_room` |
| Soldiers face a crowd | `europenorthamerica_early_soldiers_and_crowd`, `asia_early_soldiers_and_crowd` | the same subject for `africa`, `middleeast` and `southamerica` | the ones before |

- `europenorthamerica_early_protest_march` shows an American street and only white marchers. Do not use it for the civil rights events (`cwp_usa.10`, `cwp_usa.12`).
- `europenorthamerica_early_command_room` has a board that reads DEFCON 2: the USA only. `africa_early_state_visit` shows an airliner marked BOAC: only for Britain and Africa.
- `europenorthamerica_late_situation_room` has American-looking uniforms and a map that looks like Afghanistan: only for a distant danger, and only in North America and Australasia.

- "Since" means that a gap falls back to the era before it: until a modern picture exists, 2010 shows the late one. A painting of the wrong decade is still closer than a Victorian video.
- The game shows the first block whose trigger is true, and `trigger = { always = yes }` on the last block works as the default. Both seen in our own game (2026-12-28), with eras, regions and era flavor text. A last block without any trigger is untested; no vanilla event does that.
- Flavor text follows the same eras with `triggered_desc` inside `first_valid`, the plain `desc` last (example: `decree_events.108`). Use it when the text names something that dates it.
- Vanilla's `victorian` videos (spiked helmets, top hats, steam ships, barricades) are out of the `cwp_` events since 2026-12-30, and its African videos show only in Africa or in an event about Africa. Exceptions: `unspecific_trains` in two African events (steam trains ran there into the 1970s), and the rows for Japan's constitution and the shacks in the list below.
- When no picture of the right region and era exists, take the right region first: `africa_late_soldiers_and_crowd`, `middleeast_late_soldiers_and_crowd` and `southamerica_late_soldiers_and_crowd` also stand in for the early era, asked by region alone (`cwp_picture_region_africa`...); the Latin American one with `cwp_country_has_communist_leadership = no`, because its helmets and rifles are American. `europenorthamerica_late_central_bank` shows no computer and serves currency and debt events of every era.
- Ask these before you use the picture (found by a simulation of 21 countries in 1950, 1980 and 2010, 2026-12-30):
  - `asia_early_soldiers_and_crowd` only with `cwp_asia_army_picture_fits` and before 2000: never China, North Korea, Vietnam under communists, South or Central Asia.
  - `asia_early_strait_patrol` only for the Taiwan Strait and other sea events, never for a land war.
  - `europenorthamerica_early_protest_march` only before 1970 (`NOT = { cwp_picture_since_late = yes }`); the riot police follow. `southamerica_early_coup_announcement` and `unspecific_early_officers_meeting` only before 2000.
  - `europenorthamerica_early_red_parade` after a block for the late parade, and only when the text is about the party's or the bloc's power. An army on the move or a call from the officers is no parade.
  - Officers, command posts and pilots get a table or an office (`unspecific_early_officers_meeting`, `europenorthamerica_modern_situation_room`), never a street crowd. Whoever has no picture sees `unspecific_politicians_arguing`, a council vote, for a plot `ep1_clandestine_meeting` or `votp_conspiring`, and for crowds `votp_agitator_speaking`.
  - A cabinet decision after 2000 outside the West shows `unspecific_modern_council_vote`, not the cabinet table.
- **Spread the pictures** (2026-12-30, after a tour of 35 events that showed the same quarrel in a chamber seven times). `unspecific_politicians_arguing` and `unspecific_signed_contract` were the default of 500 events. Before you use one of them, look at what happens in the text:
  - a cabinet weighs a decision: council vote, cabinet table, Soviet deliberation, and after 2000 in the West the situation room when it is about foreign policy or war;
  - a law or a motion: council vote or, before 1970 in the West, `unspecific_early_podium_speech`; in Africa `africa_leader_arguing`. A committee hearing for an inquiry or a law in committee, before 1970;
  - something becomes known: newspaper office, newsroom, or `ep1_printing_press` before 2000;
  - money: `europenorthamerica_late_central_bank` before 2000, the trading floor only for currencies and markets;
  - a private word or a plot: `ep1_clandestine_meeting`, `votp_conspiring`, `europenorthamerica_early_private_dinner`;
  - a treaty signed or an offer accepted: `unspecific_signed_contract`. A refusal or a protest is no contract.
  - Two events that follow each other don't share a picture unless they show the same scene.
- The eras after 2000 have the fewest paintings: `unspecific_modern_council_vote` and `unspecific_politicians_arguing` still stand for 80 to 150 events each that one country could get. The paintings that would help most: a cabinet room, two delegations at a table, a press conference and a parliament, all after 2000, and a cabinet room of the 1970s to 1990s.
- When an event is about a place abroad, ask the region of that country, not of the one that looks, and ask it before any block about the one that looks: `scope:x ?= { cwp_picture_region_africa = yes }` (`cwp_mr.1`, `cwp_th.10`). When the event asks for a decision, a cabinet or situation room fits better than the scene abroad.
- The crisis window (`event_window_cwp_crisis`) draws its own room and never shows the event's picture (`cwp_th.2`, `.4`, `.5`).
- An era trigger picks a picture or a line of text. It never decides what happens (`AGENTS.md`, core design rule).
- An event that only one era can see needs no era trigger: use a picture of that era.

## Format

- `event_image = { texture = "gfx/event_pictures/cwp/<name>.dds" }` shows a still. Vanilla's `gui/eventwindow.gui` has the widget for it (`Event.HasTexture`), and several Workshop mods use it. Seen working in our own game (2026-12-25).
- Size: 1700x960, DXT1 without mipmaps (0.8 MB; a video is 15 MB). The event window stretches any still to 1120 wide and 606 to about 700 high, depending on how much text the event has (measured in game, 2026-12-25), so a 1700x1200 still comes out squashed: people 13 to 30 percent too wide.
- Crop like vanilla: figures large, the scene running off every edge, the main subject clear of the text. The text covers the right half, so the subject belongs in the left half. A dark painting gets its shadows lifted, or its edge vanishes into the dark window. No painted border: vanilla's pictures have none.
- `.claude/tools/event_still.py` crops, lifts and converts. The values used (fx fy zoom lift) are in the catalogue's `crop` column.
- A video alias also plays its ambience; a still does not. Name the sound with `on_opened_soundeffect = "event:/SFX/Events/..."`. Leave it out when no sound suits the picture. Avoid `SFX/DLC` sounds, which may be missing without the DLC.

## Events without a fitting picture

[`event-art-needed.tsv`](event-art-needed.tsv) lists each event, the region and era it needs (`any` means a picture for each), who already sees a painting, its current vanilla video and the scene. The rows were picked by the subject of the vanilla video (steam ships, top hats, line infantry) and by event text, not by watching each video. Delete an event's row when every region and era it can appear in has a fitting picture; until then fill in `painted_for`.

| Scene | Events | What to paint |
|---|---|---|
| `troops` | 13 | Modern troops on the move: trucks, tanks, field radios |
| `front` | 12 | A post-1945 front line: dug-in infantry, artillery, armour |
| `students` | 11 | Student occupation, sit-in or antiwar march |
| `parade` | 9 | Military parade or officers after 1945: tanks, missiles, uniforms of the period |
| `single` | 9 | One event only: see its title |
| `factory` | 8 | Postwar factory floor or assembly line |
| `rail` | 6 | Diesel or electric train, station of the period |
| `independence` | 6 | Independence outside British Africa: French, Belgian, Portuguese, Dutch or Asian setting |
| `road` | 5 | Motorway, petrol station, cars of the 1950s-80s |
| `nuclear` | 4 | Atomic test, reactor hall or control room |
| `street_fight` | 4 | Street fighting or a blockade with cars, buses and tanks |
| `farm` | 4 | Mechanized farm or farm workers after 1945 |
| `society` | 4 | Reception, party or charity event after 1945 |
| `berlin_wall` | 3 | Crowds at the Berlin Wall, or the wall being built |
| `city` | 3 | City street or newsstand after 1945 |
| `olympics` | 3 | Olympic stadium: teams march in, flags without real emblems |
| `korea` | 3 | Infantry of the Korean War, and a fortified line with watchtowers |
| `boardroom` | 2 | Businessmen, bankers or officials in a postwar office |
| `navy` | 2 | Carrier, destroyers or a naval patrol after 1945 |
| `hearing` | 2 | Televised committee hearing: microphones, cameras, witness table |
| `japan_cabinet` | 2 | Japanese ministers of 1946 in dark suits, an American officer at the table |
| `hijacking` | 2 | An airliner on a runway at dusk, soldiers at a distance |
| `collective_farm` | 2 | Soviet-style collective farm: combine harvesters, officials with a ledger |
| `bomber` | 2 | Jet bombers on an airfield at night |
| `early_soldiers` | 2 | Soldiers and townspeople before 1970, in Africa and in the Middle East |
| `ship_people` | 1 | Passenger or refugee ship of the 1940s-60s |
| `riot_police` | 1 | Police against demonstrators, one picture for each era |
| `conference` | 1 | International organization in session: delegates, name plates, microphones |
| `shacks` | 1 | Shacks of planks and sheet metal beyond the last tram stop, new apartment blocks behind |
| `space_station` | 1 | A space station above the Earth |
| `moon_base` | 1 | A base on the Moon, crew in pressure suits |
| `mountain_frontier` | 1 | A stone outpost on a Himalayan ridge above a military road |

## Loading screens and backgrounds

The first seven December paintings are also loading screens (Jack, 2026-12-23), with three painted for the purpose, all cropped to 16:9 by `.claude/tools/loading_screens.py`. The same script writes the 18 fallback files with DLC names, the start screen, the menu and pause backgrounds, and the grey picture in the politics panels.

- All ten show the early era.
- `Decolonization_retouched` is the team's `Decolonization` with the British flag drawn anew (2026-12-30): in the original the bottom edge and the crosses didn't follow the folds. Use it for every crop, the event picture `africa_early_flag_lowering` included.
- Files are 2560x1440 DXT1. Nine originals are 2336 pixels wide or more; `Lone_Gunman` is only 1600x900 and looks softer, so ask for a larger original.
- The game's own marks cover the top left corner (status text) and the bottom right corner (logos, 462x185 at 1080p).
- The menu background is covered by the menu video. It shows on the load game and credits screens, and is darkened because the credits are drawn straight over it. The start screen carries the mod logo.

The seven AI-made state pictures (`gfx/state_pictures`) still have no replacement.
