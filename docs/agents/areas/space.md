# The space race

Branch `claude/project-thread-r9je0s` (Dec 2026). **Untested in game.** A race a country can lead, lose, quit or skip. No country is named, no date decides anything: goals are gated by technology, a real building and the country's own earlier flights. Prefix `cwp_space_`, event namespace `cwp_space`.

## Parts

One commit each, stacked: leaving a part out means leaving out the later ones.

| Part | Adds |
|---|---|
| 1 First into orbit | Techs `intercontinental_missiles`, `space_launch_vehicles`; `building_space_launch_complex`; program and board journal entries; review event; estimate of the rival; AI |
| 2 Crews and the Moon | Techs `crewed_spaceflight`, `heavy_lift_rockets`; crewed and Moon goals, commitment, crew loss, bureaus, probe, doubts |
| 3 Allies and spy satellites | Pact `cwp_launch_services`, treaty article `cwp_tracking_station`, reconnaissance and navigation modifiers; trigger `cwp_space_has_reconnaissance` for other content |
| 4 Stations | Tech `orbital_stations`; station goal, `je_cwp_space_station`, guest crews, joint mission |
| 5 Reusable and private launch | Reusable method (replaces the placeholder +5% on `reusable_launch_vehicles`), `building_commercial_spaceport` |
| 6 Return to the Moon | Techs `orbital_refueling`, `nuclear_thermal_propulsion`; base and Mars goals, `je_cwp_space_return`, debris, anti-satellite test, falling satellite |

## How it works

- **Program** (`je_cwp_space_program`): opened by a decision (player) or `cwp_space_ai_yearly`. Costs 2% of weekly revenue (`cwp_space_program_cost`, renewed monthly), 5% as a national priority; floors 30K and 75K.
- **Site**: event `.1` offers a coastal, an interior and an industrial state. The site modifier raises `state_building_space_launch_complex_max_level_add` by 5; the state variable `cwp_space_site_var` is the build gate.
- **Readiness** (`cwp_space_readiness`, 0-100) grows by `cwp_space_gain` a month while `cwp_space_goal_running`: 3.0 satellite, 2.4 crew, 1.2 Moon, 2.0 station, 1.2 base, 0.8 Mars.
- **Odds** (`cwp_space_odds`) = readiness - 15 + 2 per flight (max 20) - difficulty (0, 5, 15, 5, 10, 25), 5 to 95. Event `.4` stores them in `cwp_space_shown_odds` and `cwp_space_launch` rolls that number.
- **AI**: founds only with an orbital rocket known (camp leaders from `guided_missiles`) and if 30K a week is at most 5% of revenue; eight idle years end a program (`cwp_space_stalled`). Its launcher is held monthly by `cwp_space_ai_pick_method`; `ai_value` of heavy lift lies between the two launchers so that the engine should keep whichever runs (unproven: watch for monthly flips and occupancy under 0.5).
- **Lost site**: the program closes; a new one starts with a satellite again (`cwp_space_needs_first_flight`).
- **Failure**: readiness -30, pads closed three months; 30% of failures on goals 2 and 3 kill the crew.
- **Firsts**: globals `cwp_space_first_<orbit|crew|moon|station|base|mars>` hold the country. `cwp_space_reach` rewards the first and calls `cwp_space_is_beaten` for camp leaders on bad terms with the winner and for anyone on the same goal.
- **Capabilities** last only while the complex is staffed (`cwp_space_check_capabilities`, monthly, countries that reached orbit).
- **Estimate** of the main rival: every six months, with a random error that intelligence laws and satellites halve and an interior launch site widens.

## Patterns

Program: build it, then a decision under uncertainty (patterns 5 and 3); one bar, because readiness has no game value. Board: contextless race (10). Station: checklist (1). Return: competing lists (2).

## Tuning

Paper model, 700 runs on the measured `guided_missiles` dates of 14 observer runs: Soviet-type leader first in orbit 66%, first crew 67%; American-type landing by 1970 48%; first landing Soviet-type 29% (too high, research suggests 5-12%). Levers: `cwp_space_ai_threshold`, `cwp_space_gain`, the odds in event `.10` and `cwp_space_ai_yearly`, bureau split (`.13`).
Not in the model: how long the new techs take, and whether both camp leaders make enough aluminum, engines, electronics, refined fuel and computers.

## Check in game

1. `error.log`; the building's level cap and `can_build_government` gate; `start_building_construction` from script on the site.
2. `occupancy` and `building_has_goods_shortage` on a building with no output.
3. The JE panel, readiness bar tooltip, status line, review event (all text on screen), building panel, board map colors, pact and treaty article in the diplomacy panel.
4. AI: do the camp leaders found a program, build levels, keep the method, launch?
5. `state_building_..._max_level_add` cannot be lowered below built levels by anything here; if the site changes hands the program closes (hidden ending) and the building stays.
6. Prices of aluminum, engines and electronics once two level-5 complexes run.

7. A country with only a level under construction: does the AI queue a second one? Does the first level start in the same effect that raises the cap?
8. AI aims for the Moon: does the complex stay on heavy lift from month to month?

## Not built

Tracking stations have no camp condition once the treaty runs. Launch site rent after independence, rescue of a stranded crew, cost sharing in joint programs, satellite networks that require a launcher. No company owns the spaceport yet. Icons are borrowed (military research facility, telecommunications, satellite method icon), most techs use the placeholder.
