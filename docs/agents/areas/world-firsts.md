# World firsts (`cwp_first`)

Five milestones. The first country in the world to reach one gets an event with a choice of three bonuses, once per campaign. Every other player gets a notification. Built 28 Dec 2026 for the pictures a team member painted ("Well done you've implemented... Now pick a bonus"), launched 28 Dec at 578a5c8af on 0.3.3: windows, rail, airliners and tower passed. This is the version for a build with the space program, where the first satellite is won by a rocket; in that build it has not been launched yet.

## Rules

- **Any country can win.** No tag and no date: a first goes to whoever really builds the thing.
- **No pulse.** The hooks are `on_production_method_changed`, `on_building_built`, `on_building_expanded` and `on_ship_constructed`, each with its cheapest question first (`cwp_firsts_on_actions.txt`). The one loop over countries (`cwp_firsts_claim`, players only) runs once per first.
- **One modifier per option**, five years (`normal_modifier_time`), never fading.
- One picture for every winner, because each is the picture of the machine itself (the passengers in the jet airport look Western). The bullet train of `.2` passes rice fields, which suits East Asia best; a Western train is wanted (`event-art-needed.tsv`). Vanilla has no fitting stand-in: its trains are steam, and `middleeast_engineer_blueprint` is an Ottoman scholar with a pipe (seen 28 Dec).
- `cwp_high_speed_rail_picture_fits` leaves out communist countries and years before 1964; here the event itself proves the train exists, so every winner sees the picture.

| Event | First | Won by | Bonuses (each with 10 prestige unless given) |
|---|---|---|---|
| `.2` | High-speed railway | A railway runs `pm_high_speed_rail` (or maglev) | +15% railways; +15% motor industry; +10% tourism and 20 prestige |
| `.3` | Jet airliner | An aircraft factory runs `pm_passenger_jets` (or wide-body) | +15% aircraft factories; +10% tourism; +10% influence |
| `.4` | Supersonic airliner | An aircraft factory runs `pm_supersonic_jets`; also closes `.3` if nobody has won it | 40 prestige; +15% aircraft factories; +10% innovation |
| `.5` | Nuclear submarine | A `ship_type_nuclear_attack_submarine` is completed | +15% shipyards; 30 prestige and +1 Armed Forces approval; +15% nuclear power plants, offered only to a country that has one |
| `.6` | Tallest building | A skyscraper level is completed in a country with `sky_lobbies`, in a state with at least 50 levels (New York, Illinois, the Home Counties, Kanto and a few more in 1946) | +15% banks; +10% tourism and 20 prestige; +5% construction sectors |

## Seam with the space program

The first satellite belongs to the space program: `cwp_space_first_orbit` is set by its rockets, and `cwp_space.5` shows the satellite picture. The branch without the space program (`claude/project-thread-7as2zo`) has an event `cwp_first.1` for it, won by a munitions plant with missiles. When the two meet, leave out `.1`, its three modifiers, its notification and texts, the munitions branch of `cwp_firsts_check_building`, `cwp_firsts_technology_acquired` with its hook, and `cwp_firsts_triggers.txt`.

## Tested and still open

Staging, 28 Dec 2026, on the 0.3.3 version: `on_production_method_changed` already sees the new method, so each first fires on the first switch, and a second railway does nothing.

Read from the script only:

- A skyscraper level in a state under 50 does nothing: `level >= 50` is in the trigger of `cwp_firsts_tower_finished`, next to the other conditions.
- An AI winner picks by `ai_chance` (40/30/30 or close to it) and no window opens for players. Each player but the winner gets one toast.

Not seen yet: the toast itself, the nuclear submarine fired by a real ship, an AI winner. An observer run to 1975 should list who won which first and when.

In a save from before this feature, a first already reached goes to the next country that changes such a building.
